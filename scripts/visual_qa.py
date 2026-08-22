import os
import sys
import subprocess

def run_visual_qa():
    print("=" * 70)
    print("ALPHA TRADING 305 — VISUAL QUALITY ASSURANCE (QA) RUNNER")
    print("=" * 70)
    
    qa_dir = os.path.abspath("build/qa_snapshots")
    os.makedirs(qa_dir, exist_ok=True)
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_path):
        chrome_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        
    en_html_url = "file:///" + os.path.abspath("build/blueprint_en.html").replace("\\", "/")
    ar_html_url = "file:///" + os.path.abspath("build/blueprint_ar.html").replace("\\", "/")
    
    # QA Snapshots to capture
    snapshots = [
        ("qa_en_full_view.png", en_html_url, "1280,1800"),
        ("qa_ar_full_view.png", ar_html_url, "1280,1800"),
    ]
    
    for filename, url, window_size in snapshots:
        out_png = os.path.join(qa_dir, filename)
        cmd = [
            chrome_path,
            "--headless=new",
            "--disable-gpu",
            f"--screenshot={out_png}",
            f"--window-size={window_size}",
            url
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        if os.path.exists(out_png):
            size = os.path.getsize(out_png)
            print(f"  [QA SNAPSHOT] {filename} generated ({size:,} bytes)")
        else:
            print(f"  [QA FAIL] Could not capture {filename}")
            
    print("\nVisual QA snapshots generated in build/qa_snapshots/")

if __name__ == "__main__":
    run_visual_qa()
