import os
import sys
import subprocess
import shutil

def run_step(description, cmd, cwd=None):
    print(f"\n>>> [STEP] {description}...")
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"FAILED: {res.stderr}")
        raise RuntimeError(f"Step failed: {description}")
    print(res.stdout.strip())
    print(f"--- [DONE] {description} ---")

def main():
    print("=" * 75)
    print("ALPHA TRADING 305 — MASTER BUILD ENGINE")
    print("=" * 75)
    
    python_exe = sys.executable
    base_dir = os.path.abspath(".")
    
    # 1. Generate Diagrams
    run_step("1. Building 12 Standalone SVG & PNG Diagrams", 
             [python_exe, os.path.join(base_dir, "scripts", "generate_diagrams.py")])
             
    # 2. Compile HTML Document Sources
    run_step("2. Compiling 56-Chapter Modular English & Arabic HTML Sources", 
             [python_exe, os.path.join(base_dir, "scripts", "generate_html_docs.py")])
             
    # 3. Generate Master Word DOCX
    run_step("3. Generating Master Word DOCX Source Document", 
             [python_exe, os.path.join(base_dir, "scripts", "generate_docx.py")])
             
    # 4. Generate Master PDFs via Chromium Headless Engine
    run_step("4. Generating English, Arabic, Checklist & Bibliography PDFs", 
             [python_exe, os.path.join(base_dir, "scripts", "generate_pdfs.py")])
             
    # 5. Sync Deliverables across workspace roots
    print("\n>>> [STEP] 5. Synchronizing Deliverables to Workspace Roots...")
    src_dir = os.path.join(base_dir, "Alpha_Trading_305_Deliverables")
    sync_targets = [
        r"C:\Users\pc\.gemini\antigravity-ide\scratch\Alpha_Trading_305_Deliverables",
        r"C:\Users\pc\.gemini\antigravity-ide\Alpha_Trading_305_Deliverables"
    ]
    for target in sync_targets:
        os.makedirs(target, exist_ok=True)
        for root, dirs, files in os.walk(src_dir):
            rel = os.path.relpath(root, src_dir)
            dest_root = os.path.join(target, rel) if rel != '.' else target
            os.makedirs(dest_root, exist_ok=True)
            for f in files:
                shutil.copy2(os.path.join(root, f), os.path.join(dest_root, f))
    print(f"--- [DONE] 5. Deliverables Synchronized ---")
    
    # 6. Run Validation Suite
    run_step("6. Running Deliverables Automated Validation Suite", 
             [python_exe, os.path.join(base_dir, "scripts", "validate_deliverables.py")])
             
    print("\n" + "=" * 75)
    print("ALPHA TRADING 305 BUILD COMPLETE — ALL DELIVERABLES GENERATED SUCCESSFULLY")
    print("=" * 75)

if __name__ == "__main__":
    main()
