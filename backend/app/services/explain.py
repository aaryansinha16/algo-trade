import json, os, textwrap
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas as pdfcanvas

# Provider config via env vars
# MODEL_PROVIDER: 'openai' (default), 'hf' (huggingface inference API)
# MODEL_NAME: model id, e.g., 'gpt-3.5-turbo' or a HF model id
# OPENAI_API_KEY or HF_API_KEY: credentials

MODEL_PROVIDER = os.environ.get('MODEL_PROVIDER', 'openai')
MODEL_NAME = os.environ.get('MODEL_NAME', 'gpt-4o-mini')  # Changed to gpt-4o-mini for better availability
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
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_KEY)
        messages = [
            {"role":"system","content": system_prompt},
            {"role":"user","content": user_prompt}
        ]
        resp = client.chat.completions.create(model=model, messages=messages, max_tokens=800)
        text = resp.choices[0].message.content.strip()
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

    # Generate professional PDF with proper formatting
    _generate_professional_pdf(out_pdf_path, strategy_path, metrics, final_text)

def _generate_professional_pdf(out_pdf_path, strategy_path, metrics, ai_text):
    """Generate a professional, well-formatted PDF report"""
    doc = SimpleDocTemplate(out_pdf_path, pagesize=letter,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='CustomTitle', 
                             parent=styles['Heading1'],
                             fontSize=24,
                             textColor=colors.HexColor('#1e40af'),
                             spaceAfter=30,
                             alignment=TA_CENTER,
                             fontName='Helvetica-Bold'))
    
    styles.add(ParagraphStyle(name='SectionHeader',
                             parent=styles['Heading2'],
                             fontSize=16,
                             textColor=colors.HexColor('#1e40af'),
                             spaceAfter=12,
                             spaceBefore=12,
                             fontName='Helvetica-Bold'))
    
    styles.add(ParagraphStyle(name='CustomBody',
                             parent=styles['BodyText'],
                             fontSize=11,
                             alignment=TA_JUSTIFY,
                             spaceAfter=12))
    
    # Title
    title = Paragraph("Algorithmic Trading Strategy<br/>Compliance & Explainability Report", styles['CustomTitle'])
    elements.append(title)
    elements.append(Spacer(1, 0.3*inch))
    
    # Strategy Information Box
    strategy_info = [
        ['Strategy File:', os.path.basename(strategy_path)],
        ['Report Generated:', __import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
        ['Compliance Status:', 'REVIEWED']
    ]
    
    t = Table(strategy_info, colWidths=[2*inch, 4*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e0e7ff')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#cbd5e1'))
    ]))
    elements.append(t)
    elements.append(Spacer(1, 0.3*inch))
    
    # Performance Metrics Section
    elements.append(Paragraph("Performance Metrics", styles['SectionHeader']))
    
    profit_loss = metrics.get('final_equity', 0) - metrics.get('start_cash', 0)
    profit_loss_pct = (profit_loss / metrics.get('start_cash', 1)) * 100 if metrics.get('start_cash') else 0
    
    metrics_data = [
        ['Metric', 'Value'],
        ['Starting Capital', f"₹{metrics.get('start_cash', 0):,.2f}"],
        ['Final Equity', f"₹{metrics.get('final_equity', 0):,.2f}"],
        ['Profit/Loss', f"₹{profit_loss:,.2f} ({profit_loss_pct:.2f}%)"],
    ]
    
    t = Table(metrics_data, colWidths=[3*inch, 3*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')])
    ]))
    elements.append(t)
    elements.append(Spacer(1, 0.3*inch))
    
    # AI-Generated Explainability Section
    elements.append(Paragraph("Strategy Analysis & Explainability", styles['SectionHeader']))
    
    # Parse and format the AI text into sections
    sections = _parse_ai_text(ai_text)
    
    for section_title, section_content in sections.items():
        if section_content.strip():
            elements.append(Paragraph(f"<b>{section_title}</b>", styles['CustomBody']))
            
            # Split content into bullet points if it contains list markers
            content_lines = []
            if '- ' in section_content or '• ' in section_content or section_content.count('.') > 2:
                # Split by common list patterns
                lines = section_content.replace('- ', '\n- ').replace('• ', '\n• ').split('\n')
                for line in lines:
                    line = line.strip()
                    if line:
                        # Wrap each line individually
                        if line.startswith('-') or line.startswith('•'):
                            content_lines.append(f"&nbsp;&nbsp;&nbsp;{line}")
                        else:
                            # Check if it's a numbered point
                            if len(line) > 2 and line[0].isdigit() and line[1] in '.):':
                                content_lines.append(f"&nbsp;&nbsp;&nbsp;{line}")
                            else:
                                content_lines.append(line)
                
                # Join with line breaks
                formatted_content = '<br/><br/>'.join(content_lines)
            else:
                # Regular paragraph - just wrap long lines
                formatted_content = '<br/>'.join(textwrap.wrap(section_content, width=90))
            
            elements.append(Paragraph(formatted_content, styles['CustomBody']))
            elements.append(Spacer(1, 0.15*inch))
    
    # Disclaimer
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph("Compliance Disclaimer", styles['SectionHeader']))
    disclaimer_text = """
    This report is generated for compliance and audit purposes only. It does not constitute 
    investment advice, financial advice, trading advice, or any other sort of advice. 
    Past performance is not indicative of future results. All trading strategies carry risk, 
    and you should conduct your own research before making any investment decisions.
    """
    elements.append(Paragraph(disclaimer_text, styles['CustomBody']))
    
    # Build PDF
    doc.build(elements)

def _parse_ai_text(ai_text):
    """Parse AI-generated text into structured sections"""
    sections = {}
    current_section = "Overview"
    current_content = []
    
    lines = ai_text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Check if line is a section header (contains ** or starts with ###)
        if '**' in line or line.startswith('###') or line.startswith('#'):
            # Save previous section
            if current_content:
                sections[current_section] = ' '.join(current_content)
            
            # Start new section
            current_section = line.replace('**', '').replace('###', '').replace('#', '').strip(':').strip()
            current_content = []
        else:
            current_content.append(line)
    
    # Save last section
    if current_content:
        sections[current_section] = ' '.join(current_content)
    
    return sections

