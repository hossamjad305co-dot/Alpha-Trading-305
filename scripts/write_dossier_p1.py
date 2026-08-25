import os, datetime

now_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')

html_header = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<title>ALPHA TRADING 305 — MASTER INVESTMENT, TRADING & SYSTEM DOSSIER</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&display=swap');
  @page {{
    size: A4 portrait;
    margin: 11mm 13mm 14mm 13mm;
    @bottom-right {{
      content: "Alpha Trading 305 — Master Investment, Trading & System Dossier";
      font-family: 'Cairo', sans-serif;
      font-size: 7pt;
      color: #64748b;
    }}
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Cairo', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    font-size: 8.2pt;
    line-height: 1.42;
    color: #0f172a;
    background: #ffffff;
    direction: rtl;
  }}
  .en, .mono {{ direction: ltr; font-family: 'JetBrains Mono', monospace; font-size: 7.5pt; }}
  .pbreak {{ page-break-after: always; }}
  .section {{ margin-bottom: 10px; }}
  
  .cover-page {{
    page-break-after: always;
    min-height: 960px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 22px 18px;
    border: 2.5px solid #0f172a;
    border-radius: 10px;
    background: linear-gradient(180deg, #f8fafc 0%, #ffffff 100%);
  }}
  .cover-header {{ text-align: center; border-bottom: 2px solid #0f172a; padding-bottom: 12px; }}
  .cover-title {{ font-size: 23pt; font-weight: 900; color: #0f172a; letter-spacing: -0.5px; margin-bottom: 4px; }}
  .cover-sub {{ font-size: 11.5pt; font-weight: 800; color: #2563eb; margin-bottom: 4px; }}
  .cover-desc {{ font-size: 8.5pt; color: #475569; font-weight: 600; }}
  
  .audience-ribbon {{
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 6px;
    background: #0f172a;
    color: #ffffff;
    padding: 6px 10px;
    border-radius: 5px;
    margin: 8px 0;
    font-size: 7.6pt;
    font-weight: 700;
  }}
  .audience-ribbon span {{ margin: 0 3px; }}
  
  .meta-box {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 10px 14px;
    margin: 8px 0;
  }}
  .meta-row {{ display: flex; justify-content: space-between; padding: 3.5px 0; border-bottom: 1px solid #f1f5f9; font-size: 8pt; }}
  .meta-row:last-child {{ border-bottom: none; }}
  .meta-lbl {{ font-weight: 800; color: #475569; width: 35%; }}
  .meta-val {{ font-weight: 700; color: #0f172a; }}
  
  .hero-verdict {{
    background: #f0fdf4;
    border: 2px solid #16a34a;
    border-radius: 7px;
    padding: 10px;
    text-align: center;
    margin-top: 8px;
  }}
  .hero-verdict-title {{ font-size: 8.8pt; font-weight: 800; color: #166534; }}
  .hero-verdict-val {{ font-size: 14pt; font-weight: 900; color: #15803d; margin: 2px 0; }}
  .hero-verdict-sub {{ font-size: 7.8pt; color: #166534; font-weight: 600; }}
  
  h2 {{
    font-size: 10.5pt;
    font-weight: 800;
    color: #0f172a;
    border-bottom: 1.5px solid #0f172a;
    padding-bottom: 2px;
    margin: 8px 0 4px 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  h3 {{ font-size: 8.8pt; font-weight: 700; color: #1e293b; margin: 5px 0 2px 0; }}
  p {{ margin-bottom: 4px; text-align: justify; }}
  
  table.tbl {{
    width: 100%;
    border-collapse: collapse;
    margin: 4px 0 7px 0;
    font-size: 7.4pt;
  }}
  table.tbl th, table.tbl td {{
    border: 1px solid #cbd5e1;
    padding: 3px 4.5px;
    text-align: right;
  }}
  table.tbl th {{ background: #0f172a; color: #ffffff; font-weight: 700; }}
  table.tbl tr:nth-child(even) {{ background: #f8fafc; }}
  
  .badge {{ display: inline-block; padding: 1.2px 4px; border-radius: 3px; font-weight: 700; font-size: 6.6pt; }}
  .badge-impl {{ background: #dcfce7; color: #15803d; border: 1px solid #86efac; }}
  .badge-part {{ background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }}
  .badge-nodeploy {{ background: #e0e7ff; color: #3730a3; border: 1px solid #a5b4fc; }}
  .badge-lock {{ background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }}
  .badge-none {{ background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; }}
  .badge-unver {{ background: #fdf2f8; color: #9d174d; border: 1px solid #fbcfe8; }}
  
  .card {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-right: 3.5px solid #2563eb;
    border-radius: 0 5px 5px 0;
    padding: 5px 8px;
    margin: 4px 0;
    font-size: 7.8pt;
  }}
  .card-danger {{ border-right-color: #dc2626; background: #fef2f2; }}
  .card-success {{ border-right-color: #16a34a; background: #f0fdf4; }}
  .card-warning {{ border-right-color: #d97706; background: #fffbeb; }}
  
  .diagram-box {{
    background: #0f172a;
    color: #f8fafc;
    border-radius: 5px;
    padding: 6px 8px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 6.4pt;
    line-height: 1.3;
    direction: ltr;
    text-align: left;
    white-space: pre;
    margin: 4px 0;
    overflow-x: auto;
  }}
  
  .grid2 {{ display: flex; gap: 6px; margin: 4px 0; }}
  .col2 {{ flex: 1; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 5px 7px; font-size: 7.4pt; }}
  .col2-title {{ font-weight: 800; color: #0f172a; border-bottom: 1.5px solid #2563eb; padding-bottom: 1px; margin-bottom: 3px; }}

  .rule-box {{
    background: #f1f5f9;
    border: 1px solid #94a3b8;
    border-radius: 5px;
    padding: 5px 8px;
    margin: 4px 0;
    font-size: 7.6pt;
  }}
  .rule-box ol {{ padding-right: 14px; line-height: 1.4; }}
  .rule-box li {{ margin-bottom: 2px; }}
</style>
</head>
<body>
'''

with open('build_master_investment_dossier.html', 'w', encoding='utf-8') as f:
    f.write(html_header)

print("Part 1: Header written successfully")
