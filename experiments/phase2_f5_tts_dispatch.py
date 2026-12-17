"""One-job adapter to the EXISTING native research controller, not an engine.

No default approvals. Verified gates must be produced by the secure controller's
actual host/source/resource/consent preflight. A metadata test cannot establish
those facts. Never call this against a production store.
"""
import json
import math
import os
from pathlib import Path

from experiments.phase2_f5_tts_scope import (
    PROPOSAL, TTSScopeError, authorization_fingerprint, blocked_gates, reserve_once,
)


def validate_prepared_scope(prepared, install, proposal):
    expected = proposal['model']; scope = proposal['scope']
    request = prepared.get('original_request', {})
    if (prepared.get('profile') != 'indicf5' or install.get('profile') != 'indicf5'
            or (install.get('repo'), install.get('revision')) != (expected['repo'], expected['revision'])
            or install.get('model_files', {}).get('model.safetensors') != {
                'bytes': 1402789408, 'sha256': expected['sha256']}
            or request.get('text') != scope['target_text'] or request.get('seed') != scope['seed']):
        raise TTSScopeError('Exact existing Bengali TTS proposal/request/install required.')
    if prepared.get('native_call_preparation', {}).get('consent', {}).get('explicit_human_review_recorded') is not True:
        raise TTSScopeError('Current prepared task-scoped human reference consent required.')


def durable(path, data):
    with path.open('x') as stream:
        json.dump(data, stream, indent=2); stream.flush(); os.fsync(stream.fileno())


def validate_returned_scope(result, trace):
    """Additional proposal acceptance only; never crop audio or invent approval."""
    body = result.get('result') or {}; qc = body.get('technical_validation') or {}
    duration = qc.get('duration_seconds')
    if (result.get('state') != 'RETURNED FOR TECHNICAL REVIEW'
            or result.get('software_fixture') is not False
            or body.get('inference_completed') is not True
            or body.get('profile') != 'indicf5'
            or body.get('model_revision') != 'fb652a96e508091045890dae5bb99fe511facbcf'
            or qc.get('sample_rate') != 24000 or qc.get('channels') != 1
            or type(duration) not in (int, float) or not math.isfinite(duration)
            or not .1 <= duration <= 8
            or not isinstance(trace.get('batches'), list) or len(trace['batches']) != 1):
        raise TTSScopeError('Genuine one-chunk mono 24 kHz output <=8s required; retain failed raw evidence.')


def submit_one(store, prepared_id, install_id, *, verified_gates, devices):
    """Reserve once, queue once, dispatch once with existing gates/lifecycle.

    If queue/launch fails after reservation, it remains occupied. Recover the
    recorded native run; do not call this again as an automatic retry.
    """
    root = Path.home()/'redpad-phase2-private-20261122/f5-bengali-tts-one-job-20261203'
    if root.is_symlink() or not root.is_dir() or root.stat().st_mode & 0o077:
        raise TTSScopeError('Existing owner-private canonical TTS workspace required.')
    if (store.path.is_symlink() or not store.path.absolute().is_relative_to(root)
            or any(p.is_symlink() for p in store.path.parents)):
        raise TTSScopeError('Only the isolated canonical research store is eligible, never production.')
    auth_path = root/'owner-authorization.json'
    if auth_path.is_symlink() or not auth_path.is_file() or auth_path.stat().st_size > 16384:
        raise TTSScopeError('Original private owner authorization required.')
    auth = json.loads(auth_path.read_text())
    proposal_bytes = (Path(__file__).resolve().parents[1]/PROPOSAL).read_bytes()
    authorization_fingerprint(auth, proposal_bytes)
    if auth.get('canonical_private_directory') != str(root):
        raise TTSScopeError('Do not move the canonical one-job ledger to obtain another attempt.')
    missing = blocked_gates(auth, proposal_bytes, verified_gates)
    if missing:
        raise TTSScopeError('Mandatory research execution gates missing: '+', '.join(missing))
    from redpad_pipeline.worker_isolation import validate_worker_devices
    devices = validate_worker_devices(devices)
    if '/dev/nvidia0' not in devices:
        raise TTSScopeError('Exact selected CUDA route required; no CPU fallback.')
    from redpad_pipeline.native_execution import NativeExecution
    from redpad_pipeline.offline_preparation import PreparedRequests
    native = NativeExecution(store)
    # Existing getters revalidate source/install/task/consent identity; no raw
    # model directory or arbitrary prompt bypass is accepted by this adapter.
    prepared = PreparedRequests(store).get(prepared_id)
    install = native.installs.get(install_id)
    validate_prepared_scope(prepared, install, json.loads(proposal_bytes))
    reserve_once(root, auth, proposal_bytes, verified_gates)
    native_id = None
    try:
        native_id = native.queue(prepared_id, install_id)
        durable(root/'native-run-link.json', {'run_id': native_id, 'prepared_id': prepared_id,
            'install_id': install_id, 'inference_proven': False})
        result = native.run(native_id, authorized=True, timeout=180, devices=devices)
        # Existing native output/consent/QC gates remain authoritative. Never
        # convert a returned or failed artifact into artistic/owner approval.
        accepted = False
        if result.get('state') == 'RETURNED FOR TECHNICAL REVIEW':
            from redpad_pipeline.native_local_bundle import local_path
            trace_path = local_path(native.root/native_id/'output','text-preparation.json')
            if trace_path.stat().st_size > 512*1024:
                raise TTSScopeError('Bounded text preparation evidence required.')
            validate_returned_scope(result, json.loads(trace_path.read_text()))
            accepted = True
        durable(root/'dispatch-completion.json', {'run_id': native_id,
            'native_state': result['state'], 'reservation_remains_consumed': True,
            'proposal_technical_scope_passed': accepted,
            'independent_review_pending': True, 'production_approved': False})
        return {'native_run': result, 'proposal_technical_scope_passed': accepted,
                'independent_review_pending': True, 'production_approved': False}
    except BaseException as error:
        durable(root/'dispatch-error.json', {'run_id': native_id,
            'error_type': type(error).__name__, 'reservation_remains_consumed': True,
            'automatic_retry': False})
        raise
