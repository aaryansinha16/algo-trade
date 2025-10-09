import os
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, Form, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from app.services.backtester import SimpleBacktester
from app.services.explain import generate_report
from app.services.auth import auth_service
from app.api import ai_generator, marketplace, paper_trading, auth
import uuid, json, pathlib

app = FastAPI(title="ClearTrade - Algorithmic Trading Platform")

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(ai_generator.router, prefix="/ai", tags=["AI Generator"])
app.include_router(marketplace.router, prefix="/marketplace", tags=["Marketplace"])
app.include_router(paper_trading.router, prefix="/paper-trading", tags=["Paper Trading"])

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STORAGE = os.environ.get("STORAGE_PATH", "/data")
PATH = pathlib.Path(STORAGE)
PATH.mkdir(parents=True, exist_ok=True)
STRATEGIES = PATH / "strategies"
STRATEGIES.mkdir(exist_ok=True)
ARTIFACTS = PATH / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)

@app.get('/')
def root():
    return {"status":"ok", "note":"ClearTrade API - Algorithmic Trading Platform"}

@app.post('/upload')
async def upload_strategy(
    background: BackgroundTasks, 
    file: UploadFile = File(...), 
    name: str = Form(...), 
    cash: float = Form(100000.0),
    current_user = Depends(auth_service.get_current_user)
):
    # Check usage limit
    if not auth_service.check_usage_limit(current_user, "strategies"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "Usage limit exceeded",
                "message": f"You've reached your limit of strategies on the {current_user.role.upper()} plan.",
                "current_usage": current_user.strategies_used,
                "upgrade_required": True
            }
        )
    
    content = await file.read()
    sid = str(uuid.uuid4())
    strategy_path = STRATEGIES / f"{sid}_{file.filename}"
    strategy_path.write_bytes(content)
    
    # Increment usage counter
    auth_service.increment_usage(current_user.id, "strategies")
    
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
    import pandas as pd
    import sys
    import importlib.util
    
    # Load historical data - use real market data if available
    market_data_path = PATH / 'market_data' / 'nifty50_daily.csv'
    if market_data_path.exists():
        df = pd.read_csv(market_data_path)
        print(f"Using real market data: NIFTY50 ({len(df)} days)")
    else:
        df = pd.read_csv(PATH / 'historical' / 'sample_prices.csv')
        print(f"Using sample data ({len(df)} points)")
    
    prices = df['price'].tolist()
    
    # Try to load and execute the uploaded strategy
    signals = {}
    try:
        # Load the strategy module dynamically
        spec = importlib.util.spec_from_file_location("user_strategy", strategy_path)
        strategy_module = importlib.util.module_from_spec(spec)
        sys.modules["user_strategy"] = strategy_module
        spec.loader.exec_module(strategy_module)
        
        # Check if strategy has generate_signals function
        if hasattr(strategy_module, 'generate_signals'):
            # Execute the strategy's signal generation
            signal_list = strategy_module.generate_signals(prices)
            print(f"Strategy generated {len(signal_list)} signals")
            
            # Count signal types for debugging
            buy_signals = sum(1 for s in signal_list if s == 1)
            sell_signals = sum(1 for s in signal_list if s == -1)
            hold_signals = sum(1 for s in signal_list if s == 0)
            print(f"Signals: {buy_signals} BUY, {sell_signals} SELL, {hold_signals} HOLD")
            
            # Convert to dictionary with timestamps
            for idx, (_, row) in enumerate(df.iterrows()):
                if idx < len(signal_list):
                    signals[row['timestamp']] = signal_list[idx]
                else:
                    signals[row['timestamp']] = 0
        else:
            # Fallback: simple momentum strategy
            prev = None
            for _, row in df.iterrows():
                ts = row['timestamp']
                price = row['price']
                if prev is None:
                    signals[ts] = 0
                else:
                    signals[ts] = 1 if price > prev else -1
                prev = price
    except Exception as e:
        # If strategy execution fails, use fallback
        print(f"Strategy execution failed: {e}. Using fallback signals.")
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

@app.get('/metrics/{sid}')
def get_metrics(sid: str):
    artifact_base = ARTIFACTS / sid
    metrics_file = artifact_base / 'metrics.json'
    if not metrics_file.exists():
        return JSONResponse({"error":"metrics not found"}, status_code=404)
    with open(metrics_file, 'r') as f:
        return json.load(f)

@app.get('/trades/{sid}')
def get_trades(sid: str):
    artifact_base = ARTIFACTS / sid
    trades_file = artifact_base / 'order_trace.json'
    if not trades_file.exists():
        return JSONResponse({"error":"trades not found"}, status_code=404)
    with open(trades_file, 'r') as f:
        return json.load(f)
