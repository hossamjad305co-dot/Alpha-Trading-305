"""Alpha Trading 305 - Master Project System Audit & AI Handover PDF Generator.

Generates:
ALPHA_TRADING_305_MASTER_PROJECT_SYSTEM_AND_AI_HANDOVER.pdf
and copies to ARCHIVE directory.
"""

import os
import sys
import subprocess
import pypdf
import datetime
import shutil

def find_browser():
    candidates = [
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        r'C:\Program Files\Microsoft\Edge\Application\msedge.exe'
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise RuntimeError('No compatible Chromium browser found.')

def generate_pdf():
    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    output_pdf = os.path.join(base_dir, 'ALPHA_TRADING_305_MASTER_PROJECT_SYSTEM_AND_AI_HANDOVER.pdf')
    archive_dir = os.path.join(base_dir, 'ARCHIVE')
    archive_pdf = os.path.join(archive_dir, 'ALPHA_TRADING_305_MASTER_PROJECT_SYSTEM_AND_AI_HANDOVER.pdf')
    html_file = os.path.join(base_dir, 'build_master_project_handover_report.html')
    
    os.makedirs(archive_dir, exist_ok=True)
    browser_exe = find_browser()
    print(f"Using browser: {browser_exe}")
    
    # Run the HTML generation script and render PDF
    cmd = [
        browser_exe,
        '--headless',
        '--disable-gpu',
        '--allow-file-access-from-files',
        '--no-sandbox',
        '--run-all-compositor-stages-before-draw',
        '--print-to-pdf-no-header',
        f'--print-to-pdf={output_pdf}',
        html_file
    ]
    
    print(f"Rendering PDF to {output_pdf}...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Browser error: {res.stderr}")
        raise RuntimeError(f"PDF rendering failed: {res.stderr}")
        
    if not os.path.exists(output_pdf):
        raise FileNotFoundError(f"PDF was not generated at {output_pdf}")
        
    # Copy to archive
    shutil.copy2(output_pdf, archive_pdf)
    print(f"Archived copy to {archive_pdf}")
    
    # PDF Validation
    reader = pypdf.PdfReader(output_pdf)
    page_count = len(reader.pages)
    file_size_bytes = os.path.getsize(output_pdf)
    file_size_kb = file_size_bytes / 1024.0
    
    print(f"=== PDF VALIDATION RESULTS ===")
    print(f"File Exists: True")
    print(f"Path: {output_pdf}")
    print(f"Archive Path: {archive_pdf}")
    print(f"Page Count: {page_count}")
    print(f"File Size: {file_size_kb:.2f} KB ({file_size_bytes} bytes)")
    
    # Extract text from first 3 pages and sample middle pages
    extracted_text_sample = ""
    for i in range(min(5, page_count)):
        extracted_text_sample += reader.pages[i].extract_text() + "\n"
        
    # Verify key sections exist
    required_phrases = [
        "ALPHA TRADING 305",
        "MASTER PROJECT AUDIT",
        "SYSTEM ARCHITECTURE",
        "PRE-TRADE RISK ENGINE",
        "DIALECTIC DEBATE",
        "BROKER REGISTRY",
        "CONTROL CENTER",
        "NEXT AI AGENT HANDOVER"
    ]
    
    all_text = ""
    for page in reader.pages:
        all_text += page.extract_text() + "\n"
        
    validation_passed = True
    for phrase in required_phrases:
        if phrase.lower() in all_text.lower():
            print(f"Verified Phrase: '{phrase}' [OK]")
        else:
            print(f"Missing Phrase: '{phrase}' [FAIL]")
            validation_passed = False
            
    print(f"Overall PDF Validation: {'PASSED' if validation_passed else 'FAILED'}")
    return {
        "output_pdf": output_pdf,
        "archive_pdf": archive_pdf,
        "page_count": page_count,
        "file_size_bytes": file_size_bytes,
        "file_size_kb": file_size_kb,
        "validation_passed": validation_passed
    }

if __name__ == '__main__':
    generate_pdf()
