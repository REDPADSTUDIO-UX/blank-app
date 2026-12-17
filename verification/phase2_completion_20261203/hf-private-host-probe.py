"""Private model-free host eligibility check; never loads models or requests CUDA."""
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import time
import gradio as gr

RECEIPT = Path("phase2-host-eligibility.json")

def inspect_host():
    if RECEIPT.exists():
        return json.loads(RECEIPT.read_text())
    result = {
        "scope": "new HF private ZeroGPU Space CPU startup eligibility only",
        "timestamp_unix": time.time(),
        "python": platform.python_version(),
        "machine": platform.machine(),
        "uid": os.getuid(),
        "bwrap_path": shutil.which("bwrap"),
        "unshare_path": shutil.which("unshare"),
        "model_weights_read": False,
        "cuda_requested": False,
        "gpu_enumeration_executed": False,
        "private_studio_source_uploaded": False,
        "models_downloaded": False,
        "worker_accepted": False,
    }
    unshare = result["unshare_path"]
    if not unshare:
        result.update(status="BLOCKED", blocker="UNSHARE_UNAVAILABLE")
    else:
        command = [unshare, "--user", "--map-root-user", "--mount", "--pid", "--fork", "--net", "/bin/true"]
        result["command"] = command
        try:
            proc = subprocess.run(command, env={"PATH": "/usr/bin:/bin", "LANG": "C"}, capture_output=True, text=True, timeout=10, check=False)
            result.update(returncode=proc.returncode, stdout=proc.stdout[:2048], stderr=proc.stderr[:2048])
            result["status"] = "PREFLIGHT_ONLY" if proc.returncode == 0 else "BLOCKED"
            result["blocker"] = "FULL_SANDBOX_AND_EXACT_RUNTIME_NOT_YET_VERIFIED" if proc.returncode == 0 else "REQUIRED_NAMESPACE_CREATION_DENIED"
        except subprocess.TimeoutExpired:
            result.update(status="BLOCKED", blocker="NAMESPACE_PROBE_TIMEOUT")
    with RECEIPT.open("x") as f:
        json.dump(result, f, indent=2)
    print("REDPAD_HOST_ELIGIBILITY=" + json.dumps(result), flush=True)
    return result

receipt = inspect_host()
with gr.Blocks() as demo:
    gr.Markdown("# Private REDPAD Phase 2 host eligibility\nModel-free CPU namespace preflight only. No CUDA, weights, production data, or credentials.")
    gr.JSON(value=receipt, label="Actual host receipt")
    gr.Markdown("A preflight is not secure GPU acceptance. On failure, no inference or download is permitted.")
demo.launch()
