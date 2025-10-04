import json, os, textwrap
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# Provider config via env vars
# MODEL_PROVIDER: 'openai' (default), 'hf' (huggingface inference API)
# MODEL_NAME: model id, e.g., 'gpt-3.5-turbo' or a HF model id
# OPENAI_API_KEY or HF_API_KEY: credentials

MODEL_PROVIDER = os.environ.get('MODEL_PROVIDER', 'openai')
MODEL_NAME = os.environ.get('MODEL_NAME', 'gpt-3.5-turbo')
OPENAI_KEY = os.environ.get('OPENAI_API_KEY')
HF_API_KEY = os.environ.get('HF_API_KEY')

def _query_chroma_for_strategy(strategy_filename, strategy_content=None, top_k=3):
    try:
        from chromadb import Client
        client = Client()
        try:
            collection = client.get_collection(name='strategies')
        except Exception:
            collection = client.create_collection(name='strategies')
        query_text = strategy_content if strategy_content else strategy_filename
        results = collection.query(query_texts=[query_text], n_results=top_k)
        docs = []
        if results and 'documents' in results:
            for d in results['documents'][0]:
                if d:
                    docs.append(d)
        return docs
    except Exception:
        return []

def _call_openai_chat(system_prompt, user_prompt, model='gpt-3.5-turbo'):
    try:
        import openai
        openai.api_key = OPENAI_KEY
        messages = [
            {"role":"system","content": system_prompt},
            {"role":"user","content": user_prompt}
        ]
        resp = openai.ChatCompletion.create(model=model, messages=messages, max_tokens=800)
        text = resp['choices'][0]['message']['content'].strip()
        return text
    except Exception as e:
        print('OpenAI call failed:', e)
        return None

def _call_hf_inference(system_prompt, user_prompt, model='gpt-3.5-turbo'):
    # Uses Hugging Face Inference API - requires HF_API_KEY
    try:
        import requests
        headers = { 'Authorization': f'Bearer {HF_API_KEY}' }
        payload = { 'inputs': system_prompt + '\n\n' + user_prompt }
        # default URL - user should set MODEL_NAME to a HF model id that supports text generation
        url = f'https://api-inference.huggingface.co/models/{MODEL_NAME}'
        r = requests.post(url, headers=headers, json=payload, timeout=30)
        r.raise_for_status()
        out = r.json()
        # HF may return different structures; attempt to extract text
        if isinstance(out, dict) and 'generated_text' in out:
            return out['generated_text']
        if isinstance(out, list) and len(out) > 0 and 'generated_text' in out[0]:
            return out[0]['generated_text']
        # fallback to string join
        if isinstance(out, list) and len(out) > 0 and 'summary_text' in out[0]:
            return out[0]['summary_text']
        return str(out)
    except Exception as e:
        print('HF inference call failed:', e)
        return None

def generate_report(strategy_path, metrics_json_path, out_pdf_path):
    metrics = {}
    try:
        with open(metrics_json_path, 'r') as f:
            metrics = json.load(f)
    except Exception:
        metrics = {'start_cash': None, 'final_equity': None}

    strategy_content = ''
    try:
        with open(strategy_path, 'r', encoding='utf-8') as f:
            strategy_content = f.read()
    except Exception:
        strategy_content = ''

    docs = _query_chroma_for_strategy(os.path.basename(strategy_path), strategy_content=strategy_content, top_k=3)

    system_prompt = (
        "You are a compliance explainability assistant. Given a strategy code snippet and backtest metrics, "
        "produce a concise, factual, and non-misleading explanation. Include: a short description, entry logic, exit logic, "
        "risk controls, top 3 edge-cases, and 3 short recommendations. Keep it neutral and do not give investment advice."
    )

    user_prompt = f"Strategy filename: {os.path.basename(strategy_path)}\n\nBacktest metrics: {json.dumps(metrics)}\n\n"
    if docs:
        user_prompt += "Related code snippets / docs from the registry:\n"
        for i, d in enumerate(docs):
            excerpt = d if len(d) < 1200 else d[:1200] + '...'
            user_prompt += f"--- snippet {i+1} ---\n{excerpt}\n\n"
    else:
        user_prompt += "No related snippets found in registry. Strategy code (first 1200 chars):\n"
        user_prompt += (strategy_content[:1200] + '...') if len(strategy_content) > 1200 else strategy_content

    ai_text = None
    # provider selection
    if MODEL_PROVIDER == 'openai' and OPENAI_KEY:
        ai_text = _call_openai_chat(system_prompt, user_prompt, model=MODEL_NAME)
    elif MODEL_PROVIDER == 'hf' and HF_API_KEY:
        ai_text = _call_hf_inference(system_prompt, user_prompt, model=MODEL_NAME)

    if ai_text is None:
        final_text = textwrap.dedent(f"""
            Strategy file: {os.path.basename(strategy_path)}

            This is an auto-generated explainability report.

            Metrics:
            Start cash: {metrics.get('start_cash')}
            Final equity: {metrics.get('final_equity')}

            Limitations: Prototype report; not investment advice.
        """)
    else:
        final_text = ai_text

    # generate pdf
    c = canvas.Canvas(out_pdf_path, pagesize=letter)
    width, height = letter
    x, y = 40, height - 40
    for line in final_text.split('\n'):
        c.drawString(x, y, line)
        y -= 14
        if y < 60:
            c.showPage()
            x, y = 40, height - 40
    c.showPage()
    c.save()

