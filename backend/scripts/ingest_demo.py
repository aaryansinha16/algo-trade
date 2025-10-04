"""Ingest demo documents into Chroma with embeddings and run a sample RAG query.
Usage (local):
  - Ensure docker compose is running (chroma + backend)
  - Optionally set OPENAI_API_KEY or HF_API_KEY if you want to use remote embeddings/models.
  - Run: python ingest_demo.py
This script will:
  - Read files from ../../data/docs_demo (create sample files if missing)
  - Chunk text, compute embeddings (OpenAI if key set, else sentence-transformers locally)
  - Add documents + embeddings to a Chroma collection named 'docs'
  - Run a simple query against the collection and print top results
"""

import os, sys, pathlib, json
from chromadb import Client
from chromadb.config import Settings

BASE = pathlib.Path(__file__).resolve().parents[2]
DOCS_DIR = BASE / 'data' / 'docs_demo'
DOCS_DIR.mkdir(parents=True, exist_ok=True)

# create sample docs if none
sample1 = DOCS_DIR / 'broker_policy.txt'
sample2 = DOCS_DIR / 'strategy_notes.txt'
if not sample1.exists():
    sample1.write_text('Broker compliance policy: All algos must have max daily drawdown limits, pre-trade risk checks, and signed reports.')
if not sample2.exists():
    sample2.write_text('Sample strategy notes: This is a momentum strategy that uses 1-minute ticks and a 20-period moving average for entries.')

# simple chunker
def chunk_text(text, max_chars=800):
    return [text[i:i+max_chars] for i in range(0, len(text), max_chars)]

# embedding provider: OPENAI if OPENAI_API_KEY set else local sentence-transformers
OPENAI = os.environ.get('OPENAI_API_KEY')
HF_API_KEY = os.environ.get('HF_API_KEY')

def get_embeddings(texts):
    if OPENAI:
        try:
            import openai
            openai.api_key = OPENAI
            resp = openai.Embedding.create(model='text-embedding-3-small', input=texts)
            return [r['embedding'] for r in resp['data']]
        except Exception as e:
            print('OpenAI embeddings failed, falling back to local model:', e)
    # fallback: sentence-transformers
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        embs = model.encode(texts, show_progress_bar=False)
        return [e.tolist() if hasattr(e, 'tolist') else list(e) for e in embs]
    except Exception as e:
        print('Local sentence-transformers failed:', e)
        raise

# connect to local Chroma
client = Client(Settings(chroma_api_impl='rest', chroma_server_host='localhost', chroma_server_http_port='8000'))
try:
    coll = client.get_collection('docs')
except Exception:
    coll = client.create_collection('docs')

all_texts = []
metadatas = []
ids = []
for f in sorted(DOCS_DIR.iterdir()):
    t = f.read_text()
    chunks = chunk_text(t)
    for i, chunk in enumerate(chunks):
        all_texts.append(chunk)
        metadatas.append({'source': f.name, 'chunk': i})
        ids.append(f'{f.name}_{i}')

print('Computing embeddings for', len(all_texts), 'chunks...')
embs = get_embeddings(all_texts)
print('Adding to Chroma collection...')
coll.add(documents=all_texts, metadatas=metadatas, ids=ids, embeddings=embs)
print('Done. Running a sample query for "momentum strategy"')
q = 'momentum strategy'
res = coll.query(query_texts=[q], n_results=3)
print('Query results:')
for i, doc in enumerate(res['documents'][0]):
    print('-', res['metadatas'][0][i], '->', doc[:200])
print('Finished ingest_demo')
