# Retail Algo Compliance MVP - Runnable Scaffold

This is a minimal runnable scaffold for the Retail Algo Compliance & Explainability MVP.
It contains:
- backend/ : FastAPI backend with simple upload, backtest, explain endpoints
- frontend/: Minimal React app (Vite) to upload strategy and view status
- docker-compose.yml : runs Chroma + backend
- simple sample data under data/historical/

## Quick start (local)

Requirements: Docker & Docker Compose

1. Build and start services:
   ```bash
   docker compose up --build
   ```
2. Backend API will be available at http://localhost:8001
   Frontend is a simple static app (for prototype you can open frontend/index.html or run with `npm` locally)

## Notes
- The explainability uses a deterministic template if OPENAI_API_KEY is not set.
- This scaffold is for demonstration and testing only. Do NOT use in production without proper security, validation, and legal review.


## RAG demo & local startup

1. Start services (Docker Compose):

   ```bash
   # from repo root
   docker compose up --build -d
   ```

2. (Optional) Export API keys for OpenAI or Hugging Face Inference:

   ```bash
   export OPENAI_API_KEY=sk-...   # if you want to use OpenAI for generation/embeddings
   export HF_API_KEY=hf_...       # if using Hugging Face inference
   export MODEL_PROVIDER=openai   # or 'hf'
   export MODEL_NAME=gpt-3.5-turbo  # or a HF model id
   ```

3. Install Python deps locally (if you want to run scripts without Docker):

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r backend/requirements.txt
   ```

4. Run the ingest demo to add demo documents into Chroma and test RAG:

   ```bash
   python backend/scripts/ingest_demo.py
   ```

5. Upload a strategy from the frontend (open frontend/index.html), then poll /status/<sid>, and download the report when ready.
