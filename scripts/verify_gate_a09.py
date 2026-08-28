"""Alpha Trading 305 - Gate A09 (NVIDIA NIM Provider) Verification Engine."""
import os
import sys
import subprocess
import asyncio
from datetime import datetime, timezone

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

EVIDENCE_FILE = os.path.join(PROJECT_ROOT, "docs", "acceptance", "A09-nvidia", "a09_nvidia_evidence.txt")

async def test_nvidia_integration():
    from core.ai.registry import AIModelRegistry
    from core.ai.nvidia_adapter import NVIDIAAdapter
    from core.ai.base_adapter import ModelRequest

    registry = AIModelRegistry.get_instance()
    adapter = registry.get_adapter("nvidia")
    
    # 1. Connection Test
    conn_result = await adapter.test_connection(credentials={"api_key": "mock-test-key-305"})
    
    # 2. Model Discovery
    models = await adapter.discover_models(credentials={"api_key": "mock-test-key-305"})
    model_ids = [m.model_id for m in models]
    
    # 3. Inference Generation & Fallback
    req = ModelRequest(
        model_id="meta/llama-3.1-70b-instruct",
        messages=[{"role": "user", "content": "Analyze macro EUR/USD trend for demo simulation"}],
        temperature=0.2,
    )
    resp = await adapter.generate(request=req, credentials={"api_key": "mock-test-key-305"})
    
    return {
        "adapter_found": adapter is not None,
        "conn_result": conn_result,
        "models_count": len(models),
        "model_ids": model_ids,
        "gen_model_used": resp.model_used,
        "gen_text_len": len(resp.text),
        "gen_usage": resp.usage.model_dump(),
    }

def execute_a09():
    evidence = []
    evidence.append("================================================================================")
    evidence.append("ALPHA TRADING 305 — GATE A09: NVIDIA NIM INTEGRATION ACCEPTANCE EVIDENCE")
    evidence.append(f"Timestamp UTC: {datetime.now(timezone.utc).isoformat()}")
    evidence.append("================================================================================\n")

    # 1. Run AI Model Modernization Unit Tests
    evidence.append("--- 1. AI MODEL REGISTRY & ADAPTERS UNIT TESTS ---")
    res = subprocess.run("py -m pytest tests/unit/test_ai_model_modernization.py -v --tb=short", shell=True, capture_output=True, text=True, cwd=PROJECT_ROOT)
    evidence.append(f"pytest exit code: {res.returncode}")
    evidence.append(f"Output:\n{res.stdout + res.stderr}\n")
    ai_tests_ok = res.returncode == 0

    # 2. Direct NVIDIA NIM Adapter Async Execution Test
    evidence.append("--- 2. NVIDIA NIM ADAPTER INTERACTION TEST ---")
    try:
        data = asyncio.run(test_nvidia_integration())
        evidence.append(f"NVIDIA Adapter Found in Registry: {data['adapter_found']}")
        evidence.append(f"Test Connection Output: {data['conn_result']}")
        evidence.append(f"Discovered Models Count: {data['models_count']}")
        evidence.append(f"Supported Models: {data['model_ids']}")
        evidence.append(f"Sample Generation Model: {data['gen_model_used']}")
        evidence.append(f"Sample Token Usage: {data['gen_usage']}\n")
        adapter_ok = data['adapter_found'] and data['models_count'] >= 5
    except Exception as e:
        evidence.append(f"Direct test failed: {e}\n")
        adapter_ok = False

    is_pass = ai_tests_ok and adapter_ok
    status_str = "PASS" if is_pass else "FAIL"
    evidence.append(f"================================================================================")
    evidence.append(f"GATE A09 FINAL VERDICT: {status_str}")
    evidence.append(f"================================================================================")

    final_text = "\n".join(evidence)
    with open(EVIDENCE_FILE, "w", encoding="utf-8") as f:
        f.write(final_text)
    print(final_text)

if __name__ == "__main__":
    execute_a09()
