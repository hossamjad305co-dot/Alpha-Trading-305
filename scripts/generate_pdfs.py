import os
import sys
import subprocess
import pypdf

def find_browser():
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise RuntimeError("No compatible Chromium browser found for PDF generation.")

def html_to_pdf(browser_path, html_path, pdf_path):
    os.makedirs(os.path.dirname(os.path.abspath(pdf_path)), exist_ok=True)
    file_url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
    
    cmd = [
        browser_path,
        "--headless=new",
        "--disable-gpu",
        "--run-all-compositor-stages-before-draw",
        "--no-pdf-header-footer",
        f"--print-to-pdf={os.path.abspath(pdf_path)}",
        file_url
    ]
    
    print(f"Generating PDF: {pdf_path} ...")
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
    if res.returncode != 0:
        print(f"Error generating {pdf_path}: {res.stderr}")
        return False
        
    if os.path.exists(pdf_path):
        size = os.path.getsize(pdf_path)
        reader = pypdf.PdfReader(pdf_path)
        pages = len(reader.pages)
        print(f"  -> Success! Generated {pdf_path} ({pages} pages, {size:,} bytes)")
        return True
    else:
        print(f"  -> Failed: Output file {pdf_path} does not exist.")
        return False

def build_all_pdfs():
    browser_path = find_browser()
    print(f"Using rendering engine: {browser_path}")
    
    base_dir = os.path.abspath(".")
    build_dir = os.path.join(base_dir, "build")
    deliverables_dir = os.path.join(base_dir, "Alpha_Trading_305_Deliverables")
    
    jobs = [
        ("blueprint_en.html", "Alpha_Trading_305_Master_Blueprint_EN.pdf"),
        ("blueprint_ar.html", "Alpha_Trading_305_Master_Blueprint_AR.pdf"),
        ("checklist.html", "Alpha_Trading_305_Implementation_Checklist.pdf"),
        ("bibliography.html", "Alpha_Trading_305_Bibliography.pdf"),
    ]
    
    success_count = 0
    for html_file, pdf_file in jobs:
        src = os.path.join(build_dir, html_file)
        dst = os.path.join(deliverables_dir, pdf_file)
        if not os.path.exists(src):
            print(f"HTML source {src} missing, please run generate_html_docs.py first.")
            continue
        if html_to_pdf(browser_path, src, dst):
            success_count += 1
            
    print(f"\nPDF Generation Complete: {success_count}/{len(jobs)} files generated.")

if __name__ == "__main__":
    build_all_pdfs()
