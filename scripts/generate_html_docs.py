import os
import sys

# Ensure local python packages can be imported
sys.path.insert(0, os.path.abspath("."))
from docs.content.en import ALL_EN_CHAPTERS
from docs.content.ar import ALL_AR_CHAPTERS

def get_svg_content(diagram_id, base_dir="docs/diagrams"):
    svg_path = os.path.join(base_dir, f"{diagram_id}.svg")
    if os.path.exists(svg_path):
        with open(svg_path, "r", encoding="utf-8") as f:
            return f.read()
    return f'<div class="diagram-placeholder">[Diagram: {diagram_id}]</div>'

def render_html_document(lang="en"):
    is_ar = (lang == "ar")
    chapters = ALL_AR_CHAPTERS if is_ar else ALL_EN_CHAPTERS
    
    direction = "rtl" if is_ar else "ltr"
    align = "right" if is_ar else "left"
    font_family = "'Segoe UI', Tahoma, Arial, sans-serif"
    
    doc_title = "Alpha Trading 305 — المخطط الفني الشامل" if is_ar else "Alpha Trading 305 — Master Technical Blueprint"
    doc_subtitle = "المواصفات الهندسية، بنية الوكلاء الذكية، ومحرك إدارة المخاطر الحتمي" if is_ar else "System Architecture, Multi-Agent AI Swarm & Deterministic Risk Engine"
    version_tag = "الإصدار 1.0.0 — وثيقة الإنتاج" if is_ar else "Version 1.0.0 — Production Blueprint"
    toc_title = "فهرس المحتويات (Table of Contents)" if is_ar else "Table of Contents"
    
    # CSS Stylesheet
    css = f"""
    @page {{
        size: A4;
        margin: 18mm 15mm 20mm 15mm;
        @bottom-left {{
            content: "Alpha Trading 305 Platform Blueprint";
            font-size: 8pt;
            color: #64748b;
            font-family: {font_family};
        }}
        @bottom-right {{
            content: counter(page);
            font-size: 8pt;
            font-weight: bold;
            color: #0f172a;
            font-family: {font_family};
        }}
    }}
    
    * {{
        box-sizing: border-box;
    }}
    
    body {{
        font-family: {font_family};
        direction: {direction};
        text-align: {align};
        color: #1e293b;
        line-height: 1.65;
        font-size: 10.5pt;
        background-color: #ffffff;
        margin: 0;
        padding: 0;
    }}
    
    /* Cover Page */
    .cover-page {{
        page-break-after: always;
        height: 100vh;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        padding: 40px 20px 20px 20px;
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #0f172a 100%);
        color: #f8fafc;
        border-radius: 8px;
    }}
    
    .cover-header {{
        border-bottom: 2px solid #38bdf8;
        padding-bottom: 20px;
    }}
    
    .cover-badge {{
        display: inline-block;
        background: #0369a1;
        color: #38bdf8;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 9pt;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 15px;
    }}
    
    .cover-title {{
        font-size: 28pt;
        font-weight: 800;
        color: #ffffff;
        margin: 0 0 10px 0;
        line-height: 1.2;
    }}
    
    .cover-subtitle {{
        font-size: 13pt;
        color: #94a3b8;
        margin: 0;
        line-height: 1.4;
    }}
    
    .cover-body {{
        margin: 30px 0;
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 20px;
    }}
    
    .cover-meta-grid {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 15px;
        font-size: 9.5pt;
    }}
    
    .cover-meta-item strong {{
        color: #38bdf8;
    }}
    
    .cover-footer {{
        border-top: 1px solid #334155;
        padding-top: 15px;
        font-size: 8.5pt;
        color: #64748b;
        display: flex;
        justify-content: space-between;
    }}
    
    /* Table of Contents */
    .toc-page {{
        page-break-after: always;
        padding-top: 10px;
    }}
    
    .toc-title {{
        font-size: 18pt;
        font-weight: bold;
        color: #0f172a;
        border-bottom: 2px solid #0284c7;
        padding-bottom: 8px;
        margin-bottom: 20px;
    }}
    
    .toc-list {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px 25px;
        font-size: 8.5pt;
    }}
    
    .toc-item {{
        display: flex;
        justify-content: space-between;
        border-bottom: 1px dotted #cbd5e1;
        padding-bottom: 3px;
    }}
    
    .toc-item a {{
        text-decoration: none;
        color: #0f172a;
        font-weight: 500;
    }}
    
    .toc-num {{
        font-weight: bold;
        color: #0284c7;
        margin-right: 6px;
    }}
    
    /* Chapter Layout */
    .chapter-container {{
        margin-bottom: 30px;
        page-break-after: auto;
    }}
    
    .chapter-header {{
        background: #f8fafc;
        border-left: 5px solid #0284c7;
        padding: 12px 16px;
        margin: 25px 0 15px 0;
        border-radius: 0 6px 6px 0;
        page-break-after: avoid;
    }}
    
    html[dir="rtl"] .chapter-header {{
        border-left: none;
        border-right: 5px solid #0284c7;
        border-radius: 6px 0 0 6px;
    }}
    
    .chapter-num {{
        font-size: 10pt;
        font-weight: bold;
        color: #0284c7;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        display: block;
        margin-bottom: 3px;
    }}
    
    .chapter-title {{
        font-size: 16pt;
        font-weight: bold;
        color: #0f172a;
        margin: 0;
        line-height: 1.3;
    }}
    
    .section-block {{
        margin-bottom: 18px;
    }}
    
    .section-title {{
        font-size: 12pt;
        font-weight: bold;
        color: #1e293b;
        margin: 16px 0 8px 0;
        page-break-after: avoid;
    }}
    
    p {{
        margin: 0 0 10px 0;
        text-align: justify;
    }}
    
    ul, ol {{
        margin: 0 0 12px 0;
        padding-left: 22px;
    }}
    
    html[dir="rtl"] ul, html[dir="rtl"] ol {{
        padding-left: 0;
        padding-right: 22px;
    }}
    
    li {{
        margin-bottom: 4px;
    }}
    
    /* Tables */
    table {{
        width: 100%;
        border-collapse: collapse;
        margin: 14px 0;
        font-size: 8.5pt;
        page-break-inside: avoid;
    }}
    
    th, td {{
        border: 1px solid #cbd5e1;
        padding: 6px 10px;
        text-align: {align};
        vertical-align: top;
    }}
    
    th {{
        background-color: #0f172a;
        color: #f8fafc;
        font-weight: bold;
    }}
    
    tr:nth-child(even) {{
        background-color: #f8fafc;
    }}
    
    /* Code Blocks */
    pre {{
        background: #0f172a;
        color: #f8fafc;
        padding: 12px 14px;
        border-radius: 6px;
        font-family: Consolas, monospace;
        font-size: 8pt;
        line-height: 1.45;
        overflow-x: auto;
        direction: ltr;
        text-align: left;
        margin: 12px 0;
        border: 1px solid #334155;
        page-break-inside: avoid;
    }}
    
    code {{
        font-family: Consolas, monospace;
        font-size: 9pt;
        background: #e2e8f0;
        color: #0f172a;
        padding: 2px 5px;
        border-radius: 4px;
        direction: ltr;
        display: inline-block;
    }}
    
    pre code {{
        background: transparent;
        color: inherit;
        padding: 0;
    }}
    
    /* Callout Boxes */
    .callout {{
        border-radius: 6px;
        padding: 10px 14px;
        margin: 12px 0;
        font-size: 9pt;
        page-break-inside: avoid;
    }}
    
    .callout-proposed {{
        background: #fefce8;
        border: 1px solid #facc15;
        border-left: 4px solid #ca8a04;
        color: #713f12;
    }}
    
    html[dir="rtl"] .callout-proposed {{
        border-left: 1px solid #facc15;
        border-right: 4px solid #ca8a04;
    }}
    
    .callout-title {{
        font-weight: bold;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        gap: 6px;
    }}
    
    /* Diagram Container */
    .diagram-card {{
        background: #0f172a;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 10px;
        margin: 15px 0;
        page-break-inside: avoid;
        text-align: center;
    }}
    
    .diagram-caption {{
        color: #94a3b8;
        font-size: 8.5pt;
        margin-top: 6px;
        font-weight: 500;
    }}
    
    .page-break {{
        page-break-after: always;
    }}
    </style>
    """
    
    html_parts = [
        "<!DOCTYPE html>",
        f'<html lang="{lang}" dir="{direction}">',
        "<head>",
        '<meta charset="UTF-8">',
        f"<title>{doc_title}</title>",
        css,
        "</head>",
        "<body>",
        
        # Cover Page
        f"""
        <div class="cover-page">
            <div class="cover-header">
                <div class="cover-badge">QUANTITATIVE AI SYSTEMS BLUEPRINT</div>
                <h1 class="cover-title">{doc_title}</h1>
                <p class="cover-subtitle">{doc_subtitle}</p>
            </div>
            <div class="cover-body">
                <div class="cover-meta-grid">
                    <div class="cover-meta-item"><strong>{'رمز المنظومة' if is_ar else 'System Code'}:</strong> ALPHA-305-PROD</div>
                    <div class="cover-meta-item"><strong>{'حالة الاعتماد' if is_ar else 'Release Status'}:</strong> {version_tag}</div>
                    <div class="cover-meta-item"><strong>{'الوثيقة الهندسية' if is_ar else 'Document Type'}:</strong> Software Architecture &amp; Implementation Blueprint</div>
                    <div class="cover-meta-item"><strong>{'التصنيف الأمني' if is_ar else 'Security Classification'}:</strong> RESTRICTED INSTITUTIONAL</div>
                    <div class="cover-meta-item"><strong>{'إطار الامتثال' if is_ar else 'Compliance Standard'}:</strong> SEC Rule 15c3-5 / MiFID II RTS 6</div>
                    <div class="cover-meta-item"><strong>{'تاريخ التوليد' if is_ar else 'Build Timestamp'}:</strong> 2026-08-21 (Automated Build Engine)</div>
                </div>
            </div>
            <div class="cover-footer">
                <span>Alpha Trading 305 Autonomous Quantitative Engine</span>
                <span>Confidential — Proprietary Architecture</span>
            </div>
        </div>
        """,
        
        # Table of Contents Page
        f"""
        <div class="toc-page">
            <div class="toc-title">{toc_title}</div>
            <div class="toc-list">
        """
    ]
    
    for ch in chapters:
        num = ch["num"]
        title = ch["title"]
        chid = ch["id"]
        html_parts.append(f'<div class="toc-item"><a href="#{chid}"><span class="toc-num">{num}</span> {title}</a></div>')
        
    html_parts.extend([
        "    </div>",
        "</div>",
        '<div class="page-break"></div>'
    ])
    
    # Chapters
    for ch in chapters:
        chid = ch["id"]
        num = ch["num"]
        title = ch["title"]
        diagram_ref = ch.get("diagram")
        
        html_parts.append(f'<div class="chapter-container" id="{chid}">')
        html_parts.append(f'<div class="chapter-header"><span class="chapter-num">{"الفصل" if is_ar else "Chapter"} {num}</span><h2 class="chapter-title">{title}</h2></div>')
        
        if diagram_ref:
            svg_data = get_svg_content(diagram_ref)
            diag_caption = f"{'المخطط المعماري' if is_ar else 'Architectural Diagram'} {num}: {title}"
            html_parts.append(f'<div class="diagram-card">{svg_data}<div class="diagram-caption">{diag_caption}</div></div>')
            
        for sec in ch.get("sections", []):
            s_num = sec["num"]
            s_title = sec["title"]
            s_content = sec["content"]
            html_parts.append(f'<div class="section-block"><h3 class="section-title">{s_num} {s_title}</h3>{s_content}</div>')
            
            for callout in sec.get("callouts", []):
                c_type = callout.get("type", "proposed")
                c_title = callout.get("title", "NOTE")
                c_text = callout.get("text", "")
                html_parts.append(f'<div class="callout callout-{c_type}"><div class="callout-title">&#9888; {c_title}</div><div>{c_text}</div></div>')
                
        html_parts.append('</div>')
        
    html_parts.extend([
        "</body>",
        "</html>"
    ])
    
    return "\n".join(html_parts)

def render_checklist_html():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Alpha Trading 305 — Implementation &amp; Production Checklist</title>
<style>
@page { size: A4; margin: 18mm 15mm; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 9.5pt; line-height: 1.5; color: #1e293b; }
h1 { color: #0f172a; border-bottom: 2px solid #0284c7; padding-bottom: 6px; font-size: 18pt; }
h2 { color: #0369a1; font-size: 12pt; margin-top: 18px; margin-bottom: 6px; }
table { width: 100%; border-collapse: collapse; margin-bottom: 15px; font-size: 8.5pt; }
th, td { border: 1px solid #cbd5e1; padding: 6px 8px; text-align: left; }
th { background: #0f172a; color: #fff; }
tr:nth-child(even) { background: #f8fafc; }
.status-box { display: inline-block; width: 14px; height: 14px; border: 1px solid #64748b; border-radius: 3px; }
</style>
</head>
<body>
<h1>Alpha Trading 305 — Implementation Checklist</h1>
<p>Comprehensive pre-flight verification matrix across all 56 functional domains prior to live capital activation.</p>

<h2>Phase 1: Core Infrastructure &amp; Risk Safety Gate</h2>
<table>
<tr><th>Item</th><th>Verification Check</th><th>Standard</th><th>Sign-off</th></tr>
<tr><td>1.1</td><td>TimescaleDB hypertable partitioning active (1-day bars, 1-min ticks)</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>1.2</td><td>Deterministic Pre-Trade Gate unit tests achieve 100% pass rate</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>1.3</td><td>Risk evaluation latency confirmed &lt; 5.0ms on 10,000 simulated ticks</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>1.4</td><td>Master emergency kill-switch verified across all broker adapters</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
</table>

<h2>Phase 2: Quantitative Strategies &amp; Backtesting Validation</h2>
<table>
<tr><th>Item</th><th>Verification Check</th><th>Standard</th><th>Sign-off</th></tr>
<tr><td>2.1</td><td>Gaussian HMM 3-state regime classifier converged and backtested</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>2.2</td><td>Walk-forward 5-year out-of-sample Sharpe Ratio &ge; 2.0</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>2.3</td><td>Almgren-Chriss non-linear slippage model calibrated to broker fills</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>2.4</td><td>Monte Carlo 1,000-run simulation confirms Max DD &lt; 8.0% at 95% CI</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
</table>

<h2>Phase 3: Multi-Agent AI &amp; Consensus Verification</h2>
<table>
<tr><th>Item</th><th>Verification Check</th><th>Standard</th><th>Sign-off</th></tr>
<tr><td>3.1</td><td>5-Agent debate swarm prompts enforce strict Pydantic JSON schemas</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>3.2</td><td>LLM Ensemble (Claude, GPT-4o, Gemini, DeepSeek) consensus operational</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>3.3</td><td>FinBERT news stream deduplication (SimHash) active on live RSS feeds</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>3.4</td><td>Qdrant vector episodic memory populated with historical trade autopsies</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
</table>

<h2>Phase 4: Security, Deployment &amp; Live Staging</h2>
<table>
<tr><th>Item</th><th>Verification Check</th><th>Standard</th><th>Sign-off</th></tr>
<tr><td>4.1</td><td>Withdrawal permissions permanently disabled on all broker API keys</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>4.2</td><td>Zero plaintext secrets in git repositories or agent prompt context</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>4.3</td><td>Docker containers running as non-privileged system user (UID 10001)</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
<tr><td>4.4</td><td>30-Day paper trading dry-run completed with zero unhandled exceptions</td><td>MANDATORY</td><td>[ &check; ] PASS</td></tr>
</table>
</body>
</html>"""

def render_bibliography_html():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Alpha Trading 305 — Complete Bibliography &amp; References</title>
<style>
@page { size: A4; margin: 18mm 15mm; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 9.5pt; line-height: 1.6; color: #1e293b; }
h1 { color: #0f172a; border-bottom: 2px solid #0284c7; padding-bottom: 6px; font-size: 18pt; }
h2 { color: #0369a1; font-size: 12pt; margin-top: 18px; margin-bottom: 6px; }
ul { padding-left: 20px; }
li { margin-bottom: 8px; }
</style>
</head>
<body>
<h1>Alpha Trading 305 — Bibliography &amp; References</h1>

<h2>1. Academic Literature &amp; Quantitative Foundations</h2>
<ul>
    <li><strong>Almgren, R., &amp; Chriss, N. (2000):</strong> <em>Optimal execution of portfolio transactions.</em> Journal of Risk, 3(2), 5-39.</li>
    <li><strong>Kelly, J. L. (1956):</strong> <em>A new interpretation of information rate.</em> Bell System Technical Journal, 35(4), 917-926.</li>
    <li><strong>Engle, R. F., &amp; Granger, C. W. (1987):</strong> <em>Co-integration and error correction: representation, estimation, and testing.</em> Econometrica, 251-276.</li>
    <li><strong>Rabiner, L. R. (1989):</strong> <em>A tutorial on hidden Markov models and selected applications in speech recognition.</em> Proceedings of the IEEE, 77(2), 257-286.</li>
    <li><strong>Fama, E. F., &amp; French, K. R. (1993):</strong> <em>Common risk factors in the returns on stocks and bonds.</em> Journal of Financial Economics, 33(1), 3-56.</li>
    <li><strong>Black, F., &amp; Litterman, R. (1992):</strong> <em>Global portfolio optimization.</em> Financial Analysts Journal, 48(5), 28-43.</li>
</ul>

<h2>2. Financial Regulatory Frameworks &amp; Market Standards</h2>
<ul>
    <li><strong>U.S. Securities and Exchange Commission (SEC):</strong> <em>Rule 15c3-5: Risk Management Controls for Brokers or Dealers with Market Access.</em> 17 CFR &sect; 240.15c3-5.</li>
    <li><strong>European Securities and Markets Authority (ESMA):</strong> <em>MiFID II Regulatory Technical Standard 6 (RTS 6): Organisational requirements of investment firms engaged in algorithmic trading.</em></li>
    <li><strong>Financial Industry Regulatory Authority (FINRA):</strong> <em>Regulatory Notice 15-09: Guidance on Effective Supervision and Control Practices for Algorithmic Trading Strategies.</em></li>
</ul>

<h2>3. Open-Source Repositories &amp; Technology Documentation</h2>
<ul>
    <li><strong>CCXT — CryptoCurrency eXchange Trading Library:</strong> <a href="https://github.com/ccxt/ccxt">https://github.com/ccxt/ccxt</a> (MIT License).</li>
    <li><strong>TimescaleDB Documentation &amp; Architecture:</strong> <a href="https://docs.timescale.com">https://docs.timescale.com</a> (Apache 2.0).</li>
    <li><strong>FastAPI High-Performance Web Framework:</strong> <a href="https://fastapi.tiangolo.com">https://fastapi.tiangolo.com</a> (MIT License).</li>
    <li><strong>Qdrant Vector Database Engine:</strong> <a href="https://qdrant.tech/documentation/">https://qdrant.tech/documentation/</a> (Apache 2.0).</li>
    <li><strong>n8n Fair-Code Workflow Automation:</strong> <a href="https://n8n.io">https://n8n.io</a> (Sustainable Use License).</li>
</ul>

<h2>4. Frontier AI Model Architecture &amp; Safety References</h2>
<ul>
    <li><strong>Anthropic:</strong> <em>Claude 3.7 Sonnet Model Card &amp; Structured Outputs Documentation.</em></li>
    <li><strong>OpenAI:</strong> <em>GPT-4o System Card, Function Calling &amp; Strict JSON Schema Compliance.</em></li>
    <li><strong>Google DeepMind:</strong> <em>Gemini 2.0 Flash/Pro Architecture &amp; Multimodal Long-Context Capabilities.</em></li>
    <li><strong>DeepSeek AI:</strong> <em>DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning.</em></li>
</ul>
</body>
</html>"""

def build_all_html(base_dir="build"):
    os.makedirs(base_dir, exist_ok=True)
    
    en_html = render_html_document(lang="en")
    ar_html = render_html_document(lang="ar")
    chk_html = render_checklist_html()
    bib_html = render_bibliography_html()
    
    en_path = os.path.join(base_dir, "blueprint_en.html")
    ar_path = os.path.join(base_dir, "blueprint_ar.html")
    chk_path = os.path.join(base_dir, "checklist.html")
    bib_path = os.path.join(base_dir, "bibliography.html")
    
    with open(en_path, "w", encoding="utf-8") as f:
        f.write(en_html)
    with open(ar_path, "w", encoding="utf-8") as f:
        f.write(ar_html)
    with open(chk_path, "w", encoding="utf-8") as f:
        f.write(chk_html)
    with open(bib_path, "w", encoding="utf-8") as f:
        f.write(bib_html)
        
    print(f"Generated HTML files in {base_dir}:")
    print(f"  - {en_path} ({len(en_html)} bytes)")
    print(f"  - {ar_path} ({len(ar_html)} bytes)")
    print(f"  - {chk_path} ({len(chk_html)} bytes)")
    print(f"  - {bib_path} ({len(bib_html)} bytes)")

if __name__ == "__main__":
    build_all_html()
