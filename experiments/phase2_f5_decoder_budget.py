"""Model-free preflight/reservation for the single approved decoder diagnostic.

No downloader, model loader, inference, audio fixture or production authority.
An eligible reservation still requires the separate secure execution controller.
"""
import hashlib
import json
import os
from pathlib import Path

AUTHORIZATION_ID = 'indicf5-decoder-20261202-owner-v1'
SCOPE = {
    'repo': 'ai4bharat/IndicF5',
    'revision': 'fb652a96e508091045890dae5bb99fe511facbcf',
    'file': 'model.safetensors',
    'sha256': 'ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c',
    'bytes': 1402789408,
    'mel_shape': [1, 100, 97], 'sample_rate': 24000, 'channels': 1,
    'max_output_seconds': 2, 'device': 'cpu', 'dtype': 'float32',
    'wall_seconds': 180, 'cpu_seconds': 120, 'memory_bytes': 4 * 1024**3,
    'max_forward_calls': 1, 'automatic_retries': 0,
    'new_checkpoint_downloads': False, 'real_voices': False,
    'voice_cloning': False, 'gpu': False, 'network': False,
}


class DecoderGateError(ValueError):
    pass


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def authorization_fingerprint(authorization):
    if (authorization.get('id') != AUTHORIZATION_ID
            or authorization.get('approved') is not True
            or canonical(authorization.get('scope')) != canonical(SCOPE)):
        raise DecoderGateError('Exact existing one-forward owner scope required; no budget amendment.')
    return hashlib.sha256(canonical(authorization).encode()).hexdigest()


def blocked_gates(authorization, observation, gates):
    authorization_fingerprint(authorization)
    blocked = []
    candidates = observation.get('checkpoint_candidates', [])
    if not any(x.get('exists') is True and x.get('symlink') is False
               and x.get('bytes') == SCOPE['bytes'] for x in candidates):
        blocked.append('CHECKPOINT_MISSING_OR_INVALID_LOCAL_FILE')
    # Historical tensor PASS alone never authenticates a currently missing or
    # replaced file. Actual current-file integrity must precede any execution.
    if gates.get('current_checkpoint_integrity_verified') is not True:
        blocked.append('CURRENT_CHECKPOINT_INTEGRITY_NOT_ESTABLISHED')
    if (observation.get('same_boot') is not True
            or observation.get('source_matches') is not True
            or observation.get('bwrap_present') is not True
            or gates.get('exact_runtime_security_verified') is not True):
        blocked.append('CURRENT_BOOT_SOURCE_OR_RUNTIME_SECURITY_NOT_VERIFIED')
    if gates.get('applicable_research_component_rights_pass') is not True:
        blocked.append('COMPONENT_RIGHTS_NOT_CLEARED_FOR_THIS_EXECUTION')
    if observation.get('prior_decoder_receipts'):
        blocked.append('PRIOR_DECODER_ATTEMPT_MUST_BE_RECOVERED')
    return blocked


def reserve_once(directory, authorization, observation, gates):
    """Exclusive durable reservation; failures leave it intact, never reset it.

    This does not call a model or make a mocked result valid evidence. A prior
    reservation is retained even if the owner later edits a JSON status field.
    """
    fingerprint = authorization_fingerprint(authorization)
    blocked = blocked_gates(authorization, observation, gates)
    if blocked:
        raise DecoderGateError('; '.join(blocked))
    root = Path(directory)
    if (not root.is_absolute() or not root.is_dir()
            or any(p.is_symlink() for p in (root, *root.parents))
            or root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077):
        raise DecoderGateError('Owner-private materialized reservation directory required.')
    path = root / 'reservation.json'
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    except FileExistsError:
        raise DecoderGateError('Existing pending/completed reservation: recover it; no automatic retry.') from None
    with os.fdopen(fd, 'w') as stream:
        json.dump({'authorization_id': AUTHORIZATION_ID,
                   'authorization_sha256': fingerprint, 'status': 'RESERVED',
                   'max_forward_calls': 1, 'reserved_calls': 1,
                   'actual_forward_result': 'NOT_ESTABLISHED',
                   'production_authority': False}, stream, indent=2)
        stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
    folder_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(folder_fd)
    finally: os.close(folder_fd)
    return path
