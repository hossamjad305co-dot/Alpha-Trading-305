import os
import subprocess
import sys
import pypdf

def test_engine():
    print("Testing Chrome headless PDF rendering...")
    out_dir = os.path.abspath("test_pdf_out")
    os.makedirs(out_dir, exist_ok=True)
    html_file = os.path.join(out_dir, "test_ar_en.html")
    pdf_file = os.path.join(out_dir, "test_ar_en.pdf")
    
    html_content = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<style>
@page {
    size: A4;
    margin: 20mm;
}
body {
    font-family: 'Segoe UI', Tahoma, Arial, sans-serif;
    direction: rtl;
    text-align: right;
    color: #1a1a1a;
    line-height: 1.6;
}
h1 { color: #0d3b66; }
table { width: 100%; border-collapse: collapse; margin-top: 15px; }
th, td { border: 1px solid #ccc; padding: 8px 12px; text-align: right; }
th { background-color: #f4f4f4; }
.code-box { background: #1e293b; color: #f8fafc; padding: 12px; border-radius: 6px; font-family: Consolas, monospace; direction: ltr; text-align: left; }
</style>
</head>
<body>
<h1>منصة Alpha Trading 305 — تقرير التحقق المعماري</h1>
<p>هذا اختبار شامل للتحقق من دعم اللغة العربية وتشكيل الحروف المتصلة وعلامات الترقيم والجداول التقنية ومحرك المخاطر الحتمي <strong>(Deterministic Risk Engine)</strong>.</p>
<table>
<thead>
<tr><th>المكون الأساسي</th><th>الوظيفة المعمارية</th><th>حالة الجاهزية</th></tr>
</thead>
<tbody>
<tr><td>محرك المخاطر الحتمي (Risk Engine)</td><td>التحقق الصارم قبل التنفيذ وإيقاف الخسائر</td><td>جاهز للإنتاج</td></tr>
<tr><td>موزع الأوامر (Execution Gateway)</td><td>توجيه الأوامر وتتبع التنفيذ المباشر</td><td>جاهز</td></tr>
<tr><td>شبكة الوكلاء الذكية (AI Agent Swarm)</td><td>تحليل الأسواق وتوليد الإشارات التوافقية</td><td>مكتمل</td></tr>
</tbody>
</table>
<br/>
<div class="code-box">
# Deterministic Pre-Trade Validation Example
def validate_order(order: Order, portfolio: Portfolio) -> bool:
    if order.leverage > MAX_ALLOWED_LEVERAGE:
        return False
    return True
</div>
</body>
</html>"""
    
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_path):
        chrome_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        
    print(f"Using browser: {chrome_path}")
    cmd = [
        chrome_path,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_file}",
        html_file
    ]
    
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    print("Browser return code:", res.returncode)
    if os.path.exists(pdf_file):
        size = os.path.getsize(pdf_file)
        print(f"Success! Generated PDF at {pdf_file} (Size: {size} bytes)")
        
        # Verify text extraction with pypdf
        reader = pypdf.PdfReader(pdf_file)
        print(f"PDF Page count: {len(reader.pages)}")
        text = reader.pages[0].extract_text()
        print("Extracted text preview:")
        print(text[:300])
    else:
        print("Failed to generate PDF!")

if __name__ == "__main__":
    test_engine()
