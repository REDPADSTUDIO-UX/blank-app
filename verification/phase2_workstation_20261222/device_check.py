"""Fixed child executed only inside the existing isolated diagnostic mount."""
import json
import os
from pathlib import Path
import sys


def check(ok):
    if not ok:
        raise RuntimeError("diagnostic condition failed")


def main():
    check(sys.argv == ["-c", "/redpad/input/diagnostic.json"])
    check(sys.executable.startswith("/redpad/runtime/bin/python"))
    check(os.environ.get("CUDA_VISIBLE_DEVICES") == "0" and not Path("/redpad/model").exists())
    check({p.name for p in Path("/dev").glob("nvidia*")} == {"nvidia0", "nvidiactl", "nvidia-uvm"})
    check(os.statvfs("/redpad/source").f_flag & os.ST_RDONLY)
    check(os.statvfs("/redpad/runtime").f_flag & os.ST_RDONLY)
    data = json.loads(Path(sys.argv[1]).read_text())
    check(data["scope"] == "model-free-import")
    for key in ("user", "mnt", "net", "pid"):
        check(data["parent"][key] and data["parent"][key] != os.readlink("/proc/self/ns/" + key))
    check(all(os.environ.get(key) == "1" for key in
              ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE", "HF_DATASETS_OFFLINE",
               "TORCH_FORCE_WEIGHTS_ONLY_LOAD", "HF_HUB_DISABLE_TELEMETRY")))
    check(not any(k.lower().endswith("_proxy") or k in ("HF_TOKEN", "OPENAI_API_KEY",
                  "HUGGING_FACE_HUB_TOKEN", "LD_PRELOAD") for k in os.environ))
    os.environ["DO_NOT_TRACK"] = "1"
    from redpad_pipeline.native_local_worker import audit_event
    from redpad_pipeline.worker_isolation import verify_running_runtime
    verify_running_runtime(data)
    sys.addaudithook(audit_event)
    import torch
    check(torch.version.cuda and torch.cuda.is_available() and torch.cuda.device_count() == 1)
    check(torch.cuda.current_device() == 0)
    profile = data["profile"]
    check(profile in ("wan_animate2", "indicf5"))
    if profile == "wan_animate2":
        check(torch.cuda.is_bf16_supported(including_emulation=False))
        dtype = torch.bfloat16
    else:
        dtype = torch.float32
    # One scalar-sized allocation, no data transfer, neural module or forward call.
    marker = torch.empty(1, device="cuda:0", dtype=dtype)
    check(marker.device.index == 0 and marker.is_cuda and marker.dtype == dtype)
    torch.cuda.synchronize()
    del marker
    import transformers
    source = Path("/redpad/source")
    if profile == "wan_animate2":
        from omegaconf import OmegaConf
        sys.path.insert(0, str(source))
        from pipelines.wan_animate_2_pipeline import WanAnimate2MPIPipeline
        check(Path(sys.modules[WanAnimate2MPIPipeline.__module__].__file__).resolve()
              == source / "pipelines/wan_animate_2_pipeline.py")
        config = OmegaConf.load(source / "infer/wan_animate_2.yaml")
        check(config.get("type") == "pipelines.wan_animate_2_pipeline.WanAnimate2MPIPipeline")
    else:
        from redpad_pipeline.native_voice_worker import require_f5_mel_runtime, f5_modules
        from redpad_pipeline.voice_native_contracts import f5_vocab
        require_f5_mel_runtime()
        f5_vocab(source / "checkpoints/vocab.txt")
        import torchaudio
        import soundfile
        import safetensors
        from vocos.feature_extractors import MelSpectrogramFeatures
        from vocos.models import VocosBackbone
        from vocos.heads import ISTFTHead
        cfm, dit, utils = f5_modules(source)
        check(callable(cfm) and callable(dit) and callable(utils.infer_process))
    print(json.dumps(dict(profile=profile, device_count=1, cuda_allocation=True,
                          source_import=True, cuda=torch.version.cuda, torch=str(torch.__version__),
                          capability=list(torch.cuda.get_device_capability(0)), precision=str(dtype))))


if __name__ == "__main__":
    main()
