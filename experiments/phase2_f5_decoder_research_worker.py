"""One offline synthetic Vocos decode, not a TTS or production entry point."""
import hashlib
import json
import os
from pathlib import Path
import resource
import struct
import sys
import time


def durable(path, data):
    with path.open('x') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())


def main():
    started = time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (120, 120))
    resource.setrlimit(resource.RLIMIT_AS, (4 * 1024**3, 4 * 1024**3))
    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024**2, 2 * 1024**2))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    request = json.loads(Path(sys.argv[1]).read_text())
    from redpad_pipeline.worker_isolation import verify_running_runtime
    verify_running_runtime(request['runtime_identity'])
    if (os.readlink('/proc/self/ns/net') == request['parent_net_namespace']
            or list(Path('/dev').glob('nvidia*'))
            or os.environ.get('HF_HUB_OFFLINE') != '1'
            or os.environ.get('TRANSFORMERS_OFFLINE') != '1'):
        raise PermissionError('Existing offline CPU namespace boundary required')

    def deny_network(event, _):
        if event in ('socket.connect', 'socket.getaddrinfo', 'socket.sendto'):
            raise PermissionError('Offline synthetic decoder worker')

    sys.addaudithook(deny_network)
    import importlib.metadata
    if (importlib.metadata.version('vocos') != '0.1.0+redpad.mel1'
            or importlib.metadata.version('torch') != '2.7.1+cpu'):
        raise PermissionError('Exact reviewed mel-only CPU runtime required')
    try:
        importlib.metadata.version('encodec')
    except importlib.metadata.PackageNotFoundError:
        pass
    else:
        raise PermissionError('Encodec must not be present')
    import torch
    from safetensors import safe_open
    from vocos import Vocos
    from vocos.feature_extractors import MelSpectrogramFeatures
    from vocos.models import VocosBackbone
    from vocos.heads import ISTFTHead
    if torch.version.cuda is not None or 'encodec' in sys.modules:
        raise PermissionError('CPU/Encodec-free route required')
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    payload = Path('/redpad/input/model.safetensors')
    if payload.stat().st_size != 1402789408:
        raise ValueError('Exact authenticated artifact size required')
    metadata = json.loads(Path('/redpad/input/indicf5-checkpoint-metadata.json').read_text())
    if (metadata['revision'] != 'fb652a96e508091045890dae5bb99fe511facbcf'
            or metadata['sha256'] != 'ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c'):
        raise ValueError('Exact approved metadata required')
    prefix = 'vocoder._orig_mod.'
    expected = {k: v for k, v in metadata['tensors'].items() if k.startswith(prefix)}
    if len(expected) != 83:
        raise ValueError('Exact embedded decoder state required')
    model = Vocos(
        feature_extractor=MelSpectrogramFeatures(sample_rate=24000, n_fft=1024,
                                                hop_length=256, n_mels=100, padding='center'),
        backbone=VocosBackbone(input_channels=100, dim=512, intermediate_dim=1536, num_layers=8),
        head=ISTFTHead(dim=512, n_fft=1024, hop_length=256, padding='center'),
    ).cpu().float().eval()
    actual_state = model.state_dict()
    if set(actual_state) != {k[len(prefix):] for k in expected}:
        raise ValueError('Constructed decoder keys differ')
    state = {}
    with safe_open(str(payload), framework='pt', device='cpu') as source:
        # Only the approved 83 vocoder tensors are materialized. No EMA loading,
        # whole-file load_file/torch.load, pretrained download or TTS wrapper.
        for key, row in expected.items():
            tensor = source.get_tensor(key)
            stripped = key[len(prefix):]
            if (tensor.dtype != torch.float32 or tensor.device.type != 'cpu'
                    or list(tensor.shape) != row['shape']
                    or tensor.shape != actual_state[stripped].shape
                    or not bool(torch.isfinite(tensor).all())):
                raise ValueError('Embedded decoder state differs from reviewed contract')
            state[stripped] = tensor
        model.load_state_dict(state, strict=True)
    mel = torch.full((1, 100, 97), -5.0, dtype=torch.float32, device='cpu')
    mel_sha = hashlib.sha256(mel.numpy().tobytes()).hexdigest()
    output = Path('/redpad/output')
    durable(output / 'strict-load.json', {
        'status': 'PASS', 'loaded_vocoder_tensors': 83, 'loaded_ema_tensors': 0,
        'strict': True, 'cpu_fp32': True, 'input_shape': [1, 100, 97],
        'input_definition': 'constant -5.0 log-mel, no voice or recording',
        'synthetic_input_sha256': mel_sha,
    })
    # Durable mark precedes the one and only forward. Interrupted attempts are
    # never retried automatically, even if no final waveform is recovered.
    durable(output / 'forward-start.json', {'forward_attempt': 1, 'automatic_retries': 0})
    forward_started = time.monotonic()
    with torch.inference_mode():
        wave = model.decode(mel)
    forward_seconds = time.monotonic() - forward_started
    if (wave.dtype != torch.float32 or wave.device.type != 'cpu'
            or list(wave.shape) != [1, 24576] or not bool(torch.isfinite(wave).all())):
        raise ValueError('Decoder waveform shape/dtype/finite contract failed')
    samples = wave.shape[-1]
    if samples > 48000:
        raise ValueError('Approved two-second maximum exceeded')
    raw = wave.contiguous().numpy().astype('<f4', copy=False).tobytes()
    peak = float(wave.abs().max())
    rms = float(wave.square().mean().sqrt())
    clipping = int((wave.abs() > 1).sum())
    # Preserve unmodified FP32 samples as an IEEE-float WAVE with fact chunk.
    fmt = struct.pack('<HHIIHH', 3, 1, 24000, 96000, 4, 32)
    chunks = (b'fmt ' + struct.pack('<I', len(fmt)) + fmt
              + b'fact' + struct.pack('<II', 4, samples)
              + b'data' + struct.pack('<I', len(raw)) + raw)
    wav = b'RIFF' + struct.pack('<I', 4 + len(chunks)) + b'WAVE' + chunks
    with (output / 'synthetic-decoder.wav').open('xb') as stream:
        stream.write(wav)
        stream.flush()
        os.fsync(stream.fileno())
    result = {
        'status': 'PASS_SYNTHETIC_DECODER' if clipping == 0 and rms > 1e-8 else 'FAIL_AUDIO_RANGE_OR_SILENCE',
        'actual_forward_calls': 1, 'loaded_vocoder_tensors': 83, 'loaded_ema_tensors': 0,
        'device': 'cpu', 'dtype': 'float32', 'input_shape': [1, 100, 97],
        'synthetic_input_sha256': mel_sha, 'sample_rate': 24000, 'channels': 1,
        'samples': samples, 'duration_seconds': samples / 24000,
        'all_values_finite': True, 'peak_absolute': peak, 'rms': rms,
        'samples_outside_unit_range': clipping, 'samples_rewritten': False,
        'waveform_sha256': hashlib.sha256(wav).hexdigest(), 'waveform_bytes': len(wav),
        'forward_wall_seconds': forward_seconds, 'worker_wall_seconds': time.monotonic() - started,
        'worker_cpu_seconds': resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime,
        'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'torch_version': torch.__version__, 'vocos_version': importlib.metadata.version('vocos'),
        'network_namespace_isolated': True, 'cuda_build': torch.version.cuda,
        'speech_generation': False, 'human_listening_review': 'NOT_PERFORMED_SYNTHETIC_DIAGNOSTIC',
        'commercial_production_cleared': False, 'professional_voice_quality_proven': False,
    }
    durable(output / 'decoder-result.json', result)
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        durable(Path('/redpad/output/worker-error.json'), {'status': 'FAIL_OR_INTERRUPTED', 'error_type': type(exc).__name__, 'error': str(exc)[:500]})
        raise
