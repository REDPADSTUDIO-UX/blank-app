"""Model-free scope and durable reservation for the separately approved TTS job.

Never imports a model, downloads anything, runs a worker, or grants production
authority. Gates must come from the existing secure controller's verified
receipts, not from user-entered checkboxes. The old decoder ledger is untouched.
"""
import hashlib
import json
import os
from pathlib import Path

AUTHORIZATION_ID = 'indicf5-bn-tts-20261203-owner-v1'
PROPOSAL = 'verification/phase2_final_tts_20261203/bounded-bengali-tts-proposal.json'
PROPOSAL_SHA256 = '2254a22f4f37e85a8480f6294a1dca635d535a3f586fe1d84cbcd32be804d0ae'
GATES = (
    'current_checkpoint_integrity_verified',
    'exact_source_runtime_binding_verified',
    'current_boot_full_isolation_verified',
    'compatible_cuda_resources_verified',
    'full_ema_and_vocos_research_rights_verified',
    'current_task_scoped_reference_consent_verified',
    'exact_reference_format_and_duration_verified',
    'exact_text_and_one_chunk_verified',
    'predicted_duration_within_eight_seconds',
    'existing_secure_supervisor_limits_verified',
)


class TTSScopeError(ValueError):
    pass


def authorization_fingerprint(authorization, proposal_bytes):
    """Bind the new permission to the old exact scope, without editing history."""
    if hashlib.sha256(proposal_bytes).hexdigest() != PROPOSAL_SHA256:
        raise TTSScopeError('Exact unchanged committed TTS proposal required.')
    if (authorization.get('id') != AUTHORIZATION_ID
            or authorization.get('approved') is not True
            or authorization.get('proposal_sha256') != PROPOSAL_SHA256
            or authorization.get('job_ceiling') != 1
            or type(authorization.get('job_ceiling')) is not int
            or authorization.get('automatic_retries') != 0
            or type(authorization.get('automatic_retries')) is not int
            or authorization.get('research_only') is not True
            or authorization.get('production_authority') is not False
            or authorization.get('old_decoder_budget_replenished') is not False):
        raise TTSScopeError('Exact separate one-job research authorization required.')
    return hashlib.sha256(json.dumps(authorization, sort_keys=True,
        separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def blocked_gates(authorization, proposal_bytes, verified_gates):
    authorization_fingerprint(authorization, proposal_bytes)
    return [name for name in GATES if verified_gates.get(name) is not True]


def reserve_once(directory, authorization, proposal_bytes, verified_gates):
    """Reserve before launch, fsync, and never release after failure/interruption.

    A reservation is not proof that inference ran. This helper does not enable
    the production runtime or substitute for its consent/isolation/QC checks.
    """
    fingerprint = authorization_fingerprint(authorization, proposal_bytes)
    missing = blocked_gates(authorization, proposal_bytes, verified_gates)
    if missing:
        raise TTSScopeError('Mandatory verified gates missing: ' + ', '.join(missing))
    root = Path(directory)
    if (not root.is_absolute() or not root.is_dir()
            or any(p.is_symlink() for p in (root, *root.parents))
            or root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077):
        raise TTSScopeError('Materialized owner-private reservation directory required.')
    # Fixed name; changing a status field or using another attempt ID is not a
    # retry mechanism. Caller must use the canonical private directory in ledger.
    target = root / 'tts-reservation.json'
    try:
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    except FileExistsError:
        raise TTSScopeError('Existing TTS reservation: recover its actual result; no retry.') from None
    with os.fdopen(fd, 'w') as stream:
        json.dump({'authorization_id': AUTHORIZATION_ID,
                   'authorization_sha256': fingerprint, 'reserved_jobs': 1,
                   'status': 'RESERVED_NOT_PROVEN_EXECUTED',
                   'production_authority': False}, stream, indent=2)
        stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    return target
