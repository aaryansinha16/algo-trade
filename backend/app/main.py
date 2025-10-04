import os
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, Form
from fastapi.responses import JSONResponse, FileResponse
from app.services.backtester import SimpleBacktester
from app.services.explain import generate_report
import uuid, json, pathlib

app = FastAPI(title="Retail Algo Compliance MVP")

STORAGE = os.environ.get("STORAGE_PATH", "/data")
PATH = pathlib.Path(STORAGE)
PATH.mkdir(parents=True, exist_ok=True)
STRATEGIES = PATH / "strategies"
STRATEGIES.mkdir(exist_ok=True)
ARTIFACTS = PATH / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)

@app.get('/')
def root():
    return {"status":"ok", "note":"Retail Algo Compliance MVP backend"}

@app.post('/upload')
async def upload_strategy(background: BackgroundTasks, file: UploadFile = File(...), name: str = Form(...), cash: float = Form(100000.0)):
    content = await file.read()
    sid = str(uuid.uuid4())
    strategy_path = STRATEGIES / f"{sid}_{file.filename}"
    strategy_path.write_bytes(content)
    
    # Attempt to ingest strategy content into Chroma (if available)
    try:
        from chromadb import Client
        client = Client()
        try:
            collection = client.get_collection(name="strategies")
        except Exception:
            collection = client.create_collection(name="strategies")
        # read content
        try:
            content_text = content.decode('utf-8') if isinstance(content, (bytes, bytearray)) else str(content)
        except Exception:
            content_text = ''
        collection.add(documents=[content_text], metadatas=[{"sid": sid, "filename": file.filename}], ids=[sid])
    except Exception as e:
        # chroma not available or failed - ignore for prototype
        pass

    # enqueue background job
    background.add_task(run_backtest_and_report, sid, str(strategy_path), cash)
    return {"status":"accepted", "strategy_id": sid}

async def run_backtest_and_report(sid, strategy_path, cash):
    # For prototype: load sample CSV and run a toy backtest using a simple signal rule:
    import pandas as pd
    df = pd.read_csv(PATH / 'historical' / 'sample_prices.csv')
    # Simple example: buy when price increased compared to previous tick
    signals = {}
    prev = None
    for _, row in df.iterrows():
        ts = row['timestamp']
        price = row['price']
        if prev is None:
            signals[ts] = 0
        else:
            signals[ts] = 1 if price > prev else -1
        prev = price
    from app.services.backtester import SimpleBacktester
    res = SimpleBacktester(df, cash=float(cash)).run(pd.Series(signals))
    # save artifacts
    artifact_base = ARTIFACTS / sid
    artifact_base.mkdir(parents=True, exist_ok=True)
    (artifact_base / 'order_trace.json').write_text(json.dumps(res['trades'], indent=2))
    (artifact_base / 'metrics.json').write_text(json.dumps({'start_cash':res['start_cash'],'final_equity':res['final_equity']}))
    # generate report (uses deterministic template or OpenAI if configured)
    report_path = artifact_base / 'report.pdf'
    generate_report(strategy_path, artifact_base / 'metrics.json', str(report_path))
    # write a marker file
    (artifact_base / 'done').write_text('true')

@app.get('/status/{sid}')
def status(sid: str):
    artifact_base = ARTIFACTS / sid
    if not artifact_base.exists():
        return JSONResponse({"status":"not found"}, status_code=404)
    done = (artifact_base / 'done').exists()
    return {"sid": sid, "done": bool(done)}

@app.get('/download/{sid}')
def download(sid: str):
    artifact_base = ARTIFACTS / sid
    report = artifact_base / 'report.pdf'
    if report.exists():
        return FileResponse(str(report), media_type='application/pdf', filename=f'report_{sid}.pdf')
    return JSONResponse({"error":"report not ready"}, status_code=404)
