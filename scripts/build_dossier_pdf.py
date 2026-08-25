import os, sys, subprocess, pypdf

def find_browser():
    candidates = [
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        r'C:\Program Files\Microsoft\Edge\Application\msedge.exe'
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise RuntimeError('No compatible browser found')

def compile_pdf(html_path, pdf_path):
    browser = find_browser()
    cmd = [
        browser,
        '--headless=new',
        '--disable-gpu',
        '--run-all-compositor-stages-before-draw',
        '--no-pdf-header-footer',
        f'--print-to-pdf={os.path.abspath(pdf_path)}',
        'file:///' + os.path.abspath(html_path).replace('\\', '/')
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and os.path.exists(pdf_path):
        size = os.path.getsize(pdf_path)
        reader = pypdf.PdfReader(pdf_path)
        print('SUCCESS')
        print(f'PDF_FILE: {os.path.abspath(pdf_path)}')
        print(f'FILE_SIZE: {size}')
        print(f'PAGE_COUNT: {len(reader.pages)}')
    else:
        print('ERROR:', res.stderr)

if __name__ == '__main__':
    html_file = 'build_dossier.html'
    pdf_file = 'ALPHA_TRADING_305_INVESTOR_ENGINEERING_TRADING_SYSTEM_DOSSIER.pdf'
    compile_pdf(html_file, pdf_file)
