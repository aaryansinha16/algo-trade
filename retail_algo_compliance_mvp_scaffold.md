# Retail Algo Compliance & Explainability — MVP Scaffold

> Purpose: runnable 2-week MVP scaffold for a Retail Algo Compliance + Explainability platform for Indian retail traders (broker-facing). Includes repo layout, setup commands, sample code skeletons, a 2‑week sprint plan with daily deliverables, and an INR cost sheet.

---

## 1) MVP — Core features (minimum to validate fast)

1. **Strategy Registry** — upload strategy code (Python script or JSON), metadata (author, objective, risk limits, instruments, timeframe), and versioning.
2. **Deterministic Backtester (Sandbox)** — replay historical data and produce order traces, P&L, drawdown, trade list and metrics.
3. **Explainability Report Generator** — turn strategy code + backtest results into a human-readable report (sections: what it does, entry/exit logic, edge-cases, risk limits, parameter sensitivity) using deterministic templates + LLM-assisted phrasing.
4. **Audit Trail** — signed artifact: PDF report + cryptographic signature of the report and the order trace JSON for compliance/audit.
5. **Mock Trading Replay** — replay the order trace in a UI to visualize ticks, orders, fills and account P&L (no real market connectivity for MVP).

---

## 2) Tech stack (lean, low-cost)

- **Backend:** Python (FastAPI), Uvicorn
- **Backtester:** custom Python module (pandas + vectorized logic). Keep it deterministic (no randomness unless seeded).
- **Vector DB (for RAG / code snippets):** Chroma (self-hosted) — lightweight and easy to run for prototype.
- **Explainability LLM (prototype):** Hosted API (OpenAI / Mistral / Anthropic). For cost control, use short prompts + templates and cache results.
- **Frontend:** React (Vite or CRA) for simple uploader, results viewer, and mock-trader visualization.
- **Auth:** API token (for prototype) — later integrate OAuth / broker SSO.
- **Storage:** local disk or S3-compatible (DigitalOcean Spaces / AWS S3) for order traces & PDFs.
- **Signing:** OpenSSL RSA keys to sign reports (private key stored securely on server).

---

## 3) Architecture (MVP)

```
User (broker web UI)
   |
   | HTTP/HTTPS
   v
Frontend (React)  <--->  Backend API (FastAPI)
                          - Upload strategy
                          - Run backtest (reads historical CSVs)
                          - Store order trace + metrics
                          - Generate explainability report (LLM call)
                          - Produce PDF & sign
                          - Store artifacts in /data or S3

Chroma (vector DB)  <--- used for RAG over code snippets/templates

Historical data (CSV files hosted on server)
```

---

## 4) Repo structure (single repo)

```
retalgo-mvp/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── api/
│   │   │   ├── strategies.py    # endpoints: upload, run, status, download
│   │   ├── services/
│   │   │   ├── backtester.py
│   │   │   ├── explain.py       # LLM + template based report generation
│   │   │   ├── signer.py        # pdf + openssl signing functions
│   │   ├── models/
│   │   └── utils/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── package.json
│   └── src/ (React app)
├── data/
│   └── historical/ (CSV per-symbol or consolidated tick CSV)
├── docker-compose.yml
├── README.md
└── infra/ (optional scripts)
```

---

## 5) Exact setup commands (Ubuntu 22.04 VPS) — quick start

> Assumes a fresh Ubuntu server. Replace `your-domain` and `you@yourmail` as needed.

1. Update + essential tools

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git curl build-essential openssl docker.io docker-compose python3 python3-venv python3-pip
sudo systemctl enable --now docker
```

2. Clone repo (once I generate it)

```bash
git clone https://github.com/yourorg/retalgo-mvp.git
cd retalgo-mvp/backend
```

3. Create Python venv and install deps

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

**requirements.txt** (starter)
```
fastapi
uvicorn[standard]
pandas
numpy
chromadb
langchain
openai
python-dotenv
reportlab
cryptography
pydantic
```

4. Start Chroma (via Docker Compose) + Backend

`docker-compose.yml` (minimal)

```yaml
version: '3.8'
services:
  chroma:
    image: chromadb/chromadb:latest
    ports:
      - '8000:8000'
    environment:
      - CHROMA_SERVER_HTTP_PORT=8000
    volumes:
      - ./data/chroma:/data

  backend:
    build: ./backend
    ports:
      - '8001:8000'
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - STORAGE_PATH=/data
    volumes:
      - ./data:/data
    depends_on:
      - chroma
```

Run:
```bash
docker compose up --build -d
```

5. Generate RSA key pair for signing reports (server-side)

```bash
cd /etc/retalgo/keys || mkdir -p /etc/retalgo/keys && cd /etc/retalgo/keys
sudo openssl genpkey -algorithm RSA -out private.pem -pkeyopt rsa_keygen_bits:2048
sudo openssl pkey -pubout -in private.pem -out public.pem
sudo chown -R $USER:$USER .
chmod 600 private.pem
```

The backend `signer.py` will call `openssl dgst -sha256 -sign private.pem -out report.sig report.pdf` to produce a signature.

---

## 6) Minimal backtester skeleton (Python)

> File: `backend/app/services/backtester.py`

```python
import pandas as pd
from typing import Dict, Any

class SimpleBacktester:
    def __init__(self, df: pd.DataFrame, cash: float = 100000):
        self.df = df.sort_values('timestamp')
        self.cash = cash
        self.position = 0
        self.trades = []

    def run(self, signals: pd.Series) -> Dict[str, Any]:
        # signals: series indexed by timestamp with 1 buy, -1 sell, 0 hold
        equity = self.cash
        for ts, signal in signals.items():
            price = float(self.df.loc[self.df['timestamp'] == ts, 'price'].iloc[0])
            if signal == 1 and self.position == 0:
                qty = equity // price
                if qty <= 0: continue
                self.position += qty
                equity -= qty * price
                self.trades.append({'timestamp': ts, 'action': 'buy', 'price': price, 'qty': qty})
            elif signal == -1 and self.position > 0:
                equity += self.position * price
                self.trades.append({'timestamp': ts, 'action': 'sell', 'price': price, 'qty': self.position})
                self.position = 0
        # final equity
        final_price = float(self.df.iloc[-1]['price'])
        final_equity = equity + self.position * final_price
        return {'start_cash': self.cash, 'final_equity': final_equity, 'trades': self.trades}
```

> The idea is to let users supply a `signals.csv` or a small function that maps prices to signals. For the MVP, we will support simple strategies expressed as a small JSON or Python script with deterministic rules.

---

## 7) Explainability generator — approach & template

**Approach:** combine a deterministic template with selectable LLM-assisted phrasing. Store the strategy code + backtest output in Chroma (for RAG) so the LLM can cite snippets.

**Template (structured):**

- Strategy name
- Author
- Description (short) — *auto-generated by analyzing code* (LLM)
- Entry conditions (explicit bullet list)
- Exit conditions
- Risk controls (position size, stop loss, daily max drawdown)
- Backtest summary (period, instruments, starting cash, final equity, CAGR, max DD, trade count)
- Limitations & edge-cases (automatically detect e.g., uses future price, insufficient fills)
- Recommendations & mitigation

**Example prompt (shortened):**
```
You are an explainability assistant. Given the following code snippet and the backtest results, produce a concise human-readable description including: entry logic, exit logic, risk controls, top 3 edge-cases, and a 3-bullet recommendation for safe production use. Keep it factual and avoid claims about future returns.

<CODE SNIPPET>

<BACKTEST JSON>

Output in JSON: {"description":"...","entry":"...","exit":"...","risks":"...","edge_cases":[...],"recommendations":[...]}
```

> Use LangChain to manage prompt templates + RAG to fetch relevant code snippets from Chroma.

---

## 8) PDF report + cryptographic signing (audit trail)

1. Use ReportLab to generate a PDF report containing the structured explainability text and backtest charts (matplotlib saved as PNGs).
2. Save `order_trace.json` alongside `report.pdf`.
3. Generate signature:

```bash
openssl dgst -sha256 -sign /etc/retalgo/keys/private.pem -out report.sig report.pdf
# To verify later
openssl dgst -sha256 -verify /etc/retalgo/keys/public.pem -signature report.sig report.pdf
```

Include the signature file and public.pem in the audit packet.

---

## 9) Frontend minimal features (React)

- Upload strategy (file + metadata form)
- Run backtest button (POST to backend)
- Status & logs view while backtest runs (poll or websockets)
- Download artifacts (report PDF + order trace + signature)
- Mock-trader replay: simple chart (price vs time) with markers for trades

Use `chart.js` or `recharts` for plotting.

---

## 10) Sample FastAPI endpoint (upload & run)

> File: `backend/app/api/strategies.py`

```python
from fastapi import APIRouter, UploadFile, File, BackgroundTasks
from services.backtester import SimpleBacktester
from services.explain import generate_report_async

router = APIRouter()

@router.post('/upload')
async def upload_strategy(file: UploadFile = File(...), metadata: dict = None, background: BackgroundTasks = None):
    content = await file.read()
    # save strategy file to disk
    path = f"/data/strategies/{file.filename}"
    with open(path, 'wb') as f:
        f.write(content)
    # enqueue a background job to run test
    background.add_task(run_and_generate, path, metadata)
    return {'status': 'accepted', 'path': path}

async def run_and_generate(path, metadata):
    # load historical CSV depending on metadata, run SimpleBacktester
    # produce report & signature
    pass
```

---

## 11) 2‑Week MVP plan (day-by-day)

**Goal:** Produce a demo that registers one strategy, runs a deterministic backtest on uploaded historical CSV, generates a signed PDF explainability report, and allows download.

**Week 1**
- Day 1: Finalize 3 sample strategies and the metadata schema (see `SEBI metadata` below). Wireframe basic UI.
- Day 2: Setup VPS, Docker, repo skeleton; start Chroma service.
- Day 3: Implement strategy upload endpoint and file storage.
- Day 4: Implement the SimpleBacktester and ability to run it synchronously on CSV.
- Day 5: Persist order trace JSON and basic metrics; build minimal front-end upload form.
- Day 6: Implement explainability template and integrate a hosted LLM call (OpenAI or Mistral) to produce the description JSON.
- Day 7: Generate a PDF using ReportLab with basic charts; wire up signature generation using OpenSSL.

**Week 2**
- Day 8: Implement background job handling (FastAPI BackgroundTasks or Celery) and status endpoints.
- Day 9: Add Chroma ingestion of code snippets + basic RAG retrieval for the LLM prompt.
- Day 10: Improve the front-end: show progress, display metrics, allow download of artifacts.
- Day 11: Build mock-trader replay visualization.
- Day 12: End-to-end testing with 3 sample strategies and public historical CSVs.
- Day 13: Prepare demo deck + short pitch; create outreach email list.
- Day 14: Demo to one small broker / prop desk; collect feedback and iterate.

Deliverables at end of 2 weeks: running demo on VPS, 3 strategies tested, 3 signed reports, frontend upload + download, repo with README and infra notes.

---

## 12) SEBI / compliance metadata (recommended fields)

- Strategy ID
- Owner (trader/broker)
- Strategy name
- Strategy type (market-making / momentum / mean-reversion / options hedging / other)
- Instruments allowed
- Timeframe (tick / minute / hourly / EOD)
- Max position size (in ₹ or % of equity)
- Stop-loss rules
- Max daily drawdown (% or ₹)
- Allowed order types (market / limit)
- Execution venue / broker details
- Version & changelog
- Date registered

> Capture these fields in the registry so the report and audit trail can reference them.

---

## 13) Data sources (where to get historical data for the prototype)

- Public: free CSV from vendor-supplied demo datasets, or sample minute/EOD data from e.g., Yahoo Finance (EOD) for broad testing.
- For exchange-level tick data you will need to buy data or partner with a broker — for MVP you can use limited-resolution CSVs.

**Note:** when moving to pilot with brokers, get sandbox/market replay datasets from them (they often provide test environments).

---

## 14) Cost sheet (INR) — prototype & first 3 months (ballpark)

> These are conservative estimates for India as of a prototype stage (adjust later after you choose specific vendors). All numbers are monthly unless stated.

**One-time / setup**
- VPS initial setup (one-time configuration & domain): ₹2,000
- Historic dataset purchase (if needed): ₹2,000–15,000 (varies by provider & tick granularity)
- Initial legal review (brief): ₹10,000–25,000 (highly recommended before pilots)

**Monthly (approx)**
- VPS (1 small droplet / t2.nano equivalent): ₹1,000–3,000
- Storage (S3 or Spaces): ₹500–2,000
- Chroma / Backend ops (self-hosted) — included in VPS cost
- LLM API for explainability (OpenAI / Mistral): ₹3,000–12,000 (depends on usage; prototype light usage)
- Domain & certs: ₹200–600
- Data refresh or streaming (if using vendor APIs): ₹2,000–6,000
- Misc (monitoring, backups, incidentals): ₹500–2,000

**Projected monthly total (prototype):** **₹7,000–30,000** (you can keep it under your ₹25–30k constraint if you control LLM API usage and data costs)

**If you decide to buy a GPU for local inference later**
- RTX 4090 (one-time approximate India retail): **₹150,000–300,000** (one-time capital)
- Monthly ops (power, backup): ₹2,000–8,000

---

## 15) Outreach email templates (short)

**To a small broker (pilot request)**

_Subject:_ Pilot offer: Retail Algo Compliance & Explainability — quick demo

_Body:_
Hello <Name>,

I'm building a lightweight platform to help brokers onboard and audit retail algorithmic strategies with signed explainability reports and deterministic backtesting. We can run a no-cost pilot using your sandbox data and produce three sample signed reports for your review. The prototype will demonstrate reproducible backtests, audit trail, and human-readable explainability you can share with compliance teams.

Would you be open to a 20‑minute demo next week? I can run a test using your sandbox if you're willing to share access or sample data.

Regards,
Aaryan

**To a prop desk / trading educator (feedback & beta test)**

_Subject:_ Quick pilot: produce signed explainability reports for algos

Hi <Name>,

I'm building a tool that produces reproducible backtests and signed explainability reports for retail algos. I’d love to run 1–3 of your strategies through the demo and get feedback. This helps us ensure the reports are useful for traders and compliance teams.

Thanks,
Aaryan

---

## 16) Risks & mitigations

- **Regulatory change / liability:** Mitigate via clear Terms of Service, disclaimers, and early legal review.
- **Data quality & lookahead bias:** Build strict guards (no future data leakage) and deterministic replay; run unit tests that detect obvious lookahead.
- **Third-party LLM hallucination:** Keep templates deterministic; use LLM only for phrasing and always include raw code+backtest data in the report. Keep an audit field that records the exact prompt and LLM output hash.
- **Broker trust:** Build trust by offering signed artifacts and demonstrating reproducibility on sandbox data.

---

## 17) Test checklist (before demo)

- [ ] End-to-end upload -> backtest -> report -> PDF -> signature
- [ ] Verify signature verification works (public key validates sig)
- [ ] Run 3 strategies and confirm consistent results across runs
- [ ] Measure resource usage (CPU, memory) and LLM token cost per report
- [ ] QA the explainability report for accuracy (no false claims)

---

## 18) Next immediate actions I can do for you (choose any)
- Generate the **runnable repo scaffold** (I will produce files for backend, frontend stub, docker-compose, and basic README). I can package it as a zip you can download.
- Generate the **exact commands** and scripts to deploy to a cheap VPS provider (DigitalOcean / Linode) — along with a 3-month spend projection in a spreadsheet.
- Write the **detailed backend code** for `backtester.py` and `explain.py` (end-to-end), ready to run locally.

Tell me which of the three above you'd like me to produce _right now_ and I will create it in the repo and provide the downloadable package.

---

*End of scaffold*

