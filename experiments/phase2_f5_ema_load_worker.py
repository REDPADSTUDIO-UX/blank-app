"""One bounded CPU trained-EMA strict load. No forward, vocoder, voice or CUDA."""
import importlib.metadata
import json
import os
from pathlib import Path
import resource
import sys
import time


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (120, 120))
    resource.setrlimit(resource.RLIMIT_AS, (4 * 1024**3, 4 * 1024**3))
    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024**2, 2 * 1024**2))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    begin = time.monotonic()
    request = json.loads(Path(sys.argv[1]).read_text())
    from redpad_pipeline.worker_isolation import verify_running_runtime
    verify_running_runtime(request['runtime_identity'])
    if (request['parent_net_namespace'] == os.readlink('/proc/self/ns/net')
            or list(Path('/dev').glob('nvidia*'))
            or os.environ.get('HF_HUB_OFFLINE') != '1'
            or importlib.metadata.version('torch') != '2.7.1+cpu'):
        raise PermissionError('Verified offline CPU-only boundary required')

    def audit(event, _):
        if event in ('socket.connect', 'socket.getaddrinfo', 'socket.sendto',
                     'subprocess.Popen', 'os.system', 'os.exec', 'os.posix_spawn'):
            raise PermissionError('No network or subprocess in EMA load-only worker')

    sys.addaudithook(audit)
    import torch
    from safetensors import safe_open
    from redpad_pipeline.native_voice_worker import f5_modules, selected_f5_ema
    from redpad_pipeline.voice_native_contracts import f5_vocab
    if torch.version.cuda is not None:
        raise PermissionError('Exact CPU build required')
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    cfm, dit, _ = f5_modules('/redpad/source')
    vocab, size = f5_vocab('/redpad/source/checkpoints/vocab.txt')
    # The exact same constructor is used by build_selected_f5; no substitute
    # generic F5 model, decoder or .to(cuda) path is used in this diagnostic.
    # Construct storage-free, then assign the actual authenticated CPU tensors.
    # This avoids a second full trained-state allocation inside the same 4 GiB
    # address-space limit; it does not relax dtype, key, shape or source checks.
    with torch.device('meta'):
        model = selected_f5_ema(cfm, dit, vocab)
    model.eval()
    forward_calls = []

    def no_forward(*_):
        forward_calls.append(True)
        raise PermissionError('Any forward is outside this load-only scope')

    hooks = [module.register_forward_pre_hook(no_forward) for module in model.modules()]
    prefix = 'ema_model._orig_mod.'
    expected = set(model.state_dict())
    payload = Path('/redpad/input/model.safetensors')
    if payload.stat().st_size != 1402789408:
        raise ValueError('Retained exact checkpoint required')
    with safe_open(str(payload), framework='pt', device='cpu') as source:
        keys = [key for key in source.keys() if key.startswith(prefix)]
        if len(keys) != 364 or {key[len(prefix):] for key in keys} != expected:
            raise ValueError('Exact trained EMA state layout required')
        state = {}
        for key in keys:
            value = source.get_tensor(key)
            if value.dtype != torch.float32 or value.device.type != 'cpu':
                raise ValueError('Exact EMA CPU FP32 state required')
            state[key[len(prefix):]] = value
        loaded = model.load_state_dict(state, strict=True, assign=True)
    if loaded.missing_keys or loaded.unexpected_keys or forward_calls:
        raise ValueError('Strict EMA load failed or unauthorized forward detected')
    if any(p.device.type != 'cpu' or p.dtype != torch.float32 for p in model.parameters()):
        raise ValueError('All trained EMA parameters must be actual CPU FP32 tensors')
    meta_buffers = [name for name, value in model.named_buffers() if value.is_meta]
    result = {'status': 'PASS_TRAINED_EMA_STRICT_LOAD_NO_FORWARD',
        'construction': 'exact shared constructor on meta; strict assign of actual CPU FP32 state',
        'nonpersistent_meta_buffers': meta_buffers,
        'forward_runtime_ready': False,
        'loaded_ema_entries': len(state), 'loaded_vocoder_entries': 0,
        'missing_keys': list(loaded.missing_keys), 'unexpected_keys': list(loaded.unexpected_keys),
        'device': 'cpu', 'dtype': 'float32', 'vocabulary_entries': size,
        'forward_calls': len(forward_calls), 'speech_generation': False,
        'cuda_initialized': False, 'tts_budget_consumed': False,
        'historical_447_auditor_repeated': False, 'payload_hashed': False,
        'strict_load_wall_seconds': time.monotonic() - begin,
        'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'cpu_seconds': resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime,
        'commercial_production_cleared': False}
    target = Path('/redpad/output/ema-load-result.json')
    with target.open('x') as stream:
        json.dump(result, stream, indent=2); stream.flush(); os.fsync(stream.fileno())
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
