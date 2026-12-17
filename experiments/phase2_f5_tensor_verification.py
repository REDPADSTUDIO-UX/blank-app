"""Pinned IndicF5 payload inspection, never model construction or inference.

Run only inside the existing authorized CPU sandbox. No downloader, pickle,
remote code, audio processing or CUDA path exists in this verifier.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import struct
import time

REVISION = 'fb652a96e508091045890dae5bb99fe511facbcf'
SIZE = 1402789408
SHA256 = 'ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c'
MAX_HEADER = 1024 * 1024


class VerificationError(ValueError):
    pass


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise VerificationError('Duplicate safetensors JSON key')
        result[key] = value
    return result


def inspect_header(path, expected):
    """Read bounded JSON metadata only; caller must authenticate payload first."""
    path = Path(path)
    size = path.stat().st_size
    with path.open('rb') as stream:
        prefix = stream.read(8)
        if len(prefix) != 8:
            raise VerificationError('Truncated safetensors prefix')
        length = struct.unpack('<Q', prefix)[0]
        if not 2 <= length <= MAX_HEADER or length > size - 8:
            raise VerificationError('Invalid bounded safetensors header length')
        try:
            header = json.loads(stream.read(length), object_pairs_hook=unique_object)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise VerificationError('Invalid safetensors JSON') from exc
    if not isinstance(header, dict):
        raise VerificationError('Safetensors header must be an object')
    metadata = header.pop('__metadata__', {})
    if not isinstance(metadata, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in metadata.items()):
        raise VerificationError('Non-string safetensors metadata')
    if set(header) != set(expected):
        raise VerificationError('Trained tensor key set differs from pinned publisher metadata')
    end = size - length - 8
    intervals = []
    for key, row in header.items():
        if not isinstance(row, dict) or set(row) != {'dtype', 'shape', 'data_offsets'}:
            raise VerificationError('Unexpected tensor header fields')
        shape, offsets = row['shape'], row['data_offsets']
        if row['dtype'] != 'F32' or row['dtype'] != expected[key]['dtype'] or shape != expected[key]['shape']:
            raise VerificationError('Tensor shape or dtype differs from pinned metadata: ' + key)
        if not isinstance(shape, list) or any(type(n) is not int or not 0 <= n <= 2**31 for n in shape):
            raise VerificationError('Invalid bounded tensor dimensions')
        if not isinstance(offsets, list) or len(offsets) != 2 or any(type(n) is not int for n in offsets):
            raise VerificationError('Invalid tensor offsets')
        start, stop = offsets
        if not 0 <= start <= stop <= end or stop - start != math.prod(shape) * 4:
            raise VerificationError('Tensor byte span differs from shape or payload')
        intervals.append((start, stop))
    cursor = 0
    for start, stop in sorted(intervals):
        if start != cursor:
            raise VerificationError('Overlapping or gapped tensor payload')
        cursor = stop
    if cursor != end:
        raise VerificationError('Unaccounted trailing tensor bytes')
    return header, {'header_bytes': length, 'tensor_payload_bytes': end}


def digest_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--payload', required=True)
    parser.add_argument('--metadata', required=True)
    parser.add_argument('--runtime-identity', required=True)
    parser.add_argument('--parent-net-namespace', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    started = time.monotonic()
    result = {'status': 'FAIL', 'revision': REVISION, 'speech_generation': False,
              'model_constructed': False, 'commercial_provenance_cleared': False,
              'production_activation': False, 'gpu_used': False}
    try:
        from redpad_pipeline.worker_isolation import verify_running_runtime
        verify_running_runtime(json.loads(Path(args.runtime_identity).read_text()))
        if os.readlink('/proc/self/ns/net') == args.parent_net_namespace or list(Path('/dev').glob('nvidia*')):
            raise VerificationError('CPU-only isolated network/device boundary required')
        if os.environ.get('HF_HUB_OFFLINE') != '1' or os.environ.get('TRANSFORMERS_OFFLINE') != '1':
            raise VerificationError('Offline environment required')
        resource.setrlimit(resource.RLIMIT_CPU, (180, 180))
        resource.setrlimit(resource.RLIMIT_AS, (6 * 1024**3, 6 * 1024**3))
        resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
        payload = Path(args.payload)
        expected = json.loads(Path(args.metadata).read_text())
        if payload.is_symlink() or not payload.is_file() or payload.stat().st_size != SIZE:
            raise VerificationError('Exact regular checkpoint payload size required')
        if (expected['repo'], expected['revision'], expected['path'], expected['bytes'], expected['sha256']) != (
                'ai4bharat/IndicF5', REVISION, 'model.safetensors', SIZE, SHA256):
            raise VerificationError('Pinned expected metadata changed')
        # No safetensors parsing, torch import or tensor read before full SHA256.
        actual_sha = digest_file(payload)
        result.update({'payload_bytes': payload.stat().st_size, 'actual_sha256': actual_sha})
        if actual_sha != SHA256:
            raise VerificationError('Actual payload SHA256 mismatch')
        header, dimensions = inspect_header(payload, expected['tensors'])
        groups = {prefix: sum(k.startswith(prefix + '.') for k in header)
                  for prefix in ('ema_model', 'vocoder')}
        if len(header) != 447 or groups != {'ema_model': 364, 'vocoder': 83}:
            raise VerificationError('Pinned tensor counts differ')
        import torch
        from safetensors import safe_open
        if torch.version.cuda is not None:
            raise VerificationError('Retained CPU-only Torch build required')
        torch.set_num_threads(1)
        inspected = []
        with safe_open(str(payload), framework='pt', device='cpu') as checkpoint:
            if set(checkpoint.keys()) != set(header):
                raise VerificationError('Safe loader keys differ from inspected header')
            for key in sorted(header):
                tensor = checkpoint.get_tensor(key)
                if tensor.device.type != 'cpu' or tensor.dtype != torch.float32 or list(tensor.shape) != header[key]['shape']:
                    raise VerificationError('Loaded CPU tensor contract differs: ' + key)
                if not bool(torch.isfinite(tensor).all()):
                    raise VerificationError('Nonfinite trained tensor: ' + key)
                inspected.append({'key': key, 'shape': list(tensor.shape), 'dtype': 'F32',
                                  'device': 'cpu', 'elements': tensor.numel(), 'finite': True})
                del tensor
        result.update({'status': 'PASS_TENSOR_ONLY', 'payload_sha256_verified': True,
                       'tensor_count': len(inspected), 'groups': groups,
                       'all_keys_shapes_dtypes_match': True, 'all_values_finite': True,
                       'cpu_tensors_loaded': len(inspected), 'torch_version': torch.__version__,
                       'address_space_limit_bytes': 6 * 1024**3,
                       'tensors': inspected, **dimensions})
    except Exception as exc:
        result.update({'error_type': type(exc).__name__, 'error': str(exc)[:500]})
    result['wall_seconds'] = time.monotonic() - started
    result['peak_rss_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    Path(args.output).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'tensors'}), flush=True)
    return 0 if result['status'] == 'PASS_TENSOR_ONLY' else 1


if __name__ == '__main__':
    raise SystemExit(main())
