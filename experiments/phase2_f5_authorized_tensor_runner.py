"""One approved IndicF5 file and bounded isolated CPU tensor verification.

Interactive HF read credential stays in memory in the download process. It is
never saved or passed to the offline child. No speech/model construction occurs.
"""
import getpass
import hashlib
import json
import logging
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time

REPO = 'ai4bharat/IndicF5'
REVISION = 'fb652a96e508091045890dae5bb99fe511facbcf'
SIZE = 1402789408
SHA256 = 'ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c'
URL = 'https://huggingface.co/' + REPO + '/resolve/' + REVISION + '/model.safetensors'


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def validated_completion(receipt):
    return (receipt.get('status') == 'PASS_TENSOR_ONLY'
            and receipt.get('revision') == REVISION
            and receipt.get('actual_sha256') == SHA256
            and receipt.get('tensor_count') == 447
            and receipt.get('groups') == {'ema_model': 364, 'vocoder': 83}
            and receipt.get('all_keys_shapes_dtypes_match') is True
            and receipt.get('all_values_finite') is True)


def current_host(workspace, receipt_dir, boot):
    if receipt_dir.is_symlink() or receipt_dir.parent != workspace or not receipt_dir.name.startswith('host-recovery-'):
        raise RuntimeError('Exact private host receipt directory required')
    host = json.loads((receipt_dir / 'host-check.json').read_text())
    binding = json.loads((receipt_dir / 'current-binding.json').read_text())
    if (host['boot_id'] != boot or binding['boot_id'] != boot
            or host['kernel_contract'] != 'PASS'
            or binding['status'] != 'PASS_RESTORED_CURRENT_BINDING'):
        raise RuntimeError('Current exact-boot security receipt required')
    return binding


def descendant_rss_kib(pid):
    """Include the namespaced Python child, not only Bubblewrap's reaper."""
    pending, seen, total = [pid], set(), 0
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        if len(seen) > 32:
            raise RuntimeError('Unexpected CPU verification process fanout')
        root = Path('/proc') / str(current)
        try:
            total += next((int(s.split()[1]) for s in (root / 'status').read_text().splitlines() if s.startswith('VmRSS:')), 0)
            pending.extend(int(x) for x in (root / 'task' / str(current) / 'children').read_text().split())
        except FileNotFoundError:
            continue
    return total


def main():
    workspace = Path(sys.argv[1]).resolve(strict=True)
    task = workspace / 'f5-payload-verification-20261201'
    started = time.monotonic()
    safe = {'status': 'PREPARING', 'repo': REPO, 'revision': REVISION,
            'file': 'model.safetensors', 'expected_bytes': SIZE, 'expected_sha256': SHA256,
            'model_inference': False, 'speech_generation': False, 'gpu_used': False,
            'production_activation': False, 'credential_saved': False,
            'commercial_provenance_cleared': False}
    token = None
    try:
        authorization = json.loads((task / 'owner-authorization.json').read_text())
        if not authorization['approved'] or (authorization['repo'], authorization['revision'], authorization['file'], authorization['bytes'], authorization['sha256']) != (REPO, REVISION, 'model.safetensors', SIZE, SHA256):
            raise RuntimeError('Exact owner authorization required')
        if any(authorization[x] for x in ('speech_generation', 'gpu', 'production_activation')):
            raise RuntimeError('CPU tensor-only scope required')
        prior = task / 'completed.json'
        if prior.exists():
            if not validated_completion(json.loads(prior.read_text())):
                raise RuntimeError('Existing completion is not this exact verified payload')
            print('RP_EXISTING_COMPLETION_RECOVERED', flush=True)
            return 0
        boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
        binding = current_host(workspace, Path(sys.argv[2]), boot)
        sys.path.insert(0, str(workspace / 'studio'))
        from redpad_pipeline.worker_isolation import RuntimeBindings, environment, isolation_command, runtime_identity, source_digest
        from redpad_pipeline.native_execution import terminate_group
        runtime = json.loads((workspace / 'f5-candidate/runtime-manifest.json').read_text())
        if source_digest() != binding['source_digest'] or not runtime['dependency_lock']['torch'].endswith('+cpu'):
            raise RuntimeError('Retained exact source and CPU runtime required')
        RuntimeBindings.validate('indicf5', {**runtime, 'profile': 'indicf5', 'revision': REVISION})
        session_file = task / 'session.json'
        if session_file.exists():
            session = json.loads(session_file.read_text())
            if session['boot_id'] != boot:
                raise RuntimeError('Previous VM payload session must be recovered explicitly')
            folder = Path(session['payload_directory'])
            if folder.parent != Path('/tmp') or not folder.name.startswith('redpad-indicf5-verify-'):
                raise RuntimeError('Unexpected private payload directory')
        else:
            folder = Path(tempfile.mkdtemp(prefix='redpad-indicf5-verify-', dir='/tmp'))
            write(session_file, {'payload_directory': str(folder), 'boot_id': boot})
        if folder.is_symlink() or not folder.is_dir() or folder.stat().st_mode & 0o077:
            raise RuntimeError('Private materialized payload directory required')
        payload = folder / 'model.safetensors'
        if not payload.exists():
            if shutil.disk_usage(folder).free < SIZE + 1024**3:
                raise RuntimeError('Insufficient free private temporary storage')
            logging.disable(logging.CRITICAL)
            from huggingface_hub import get_hf_file_metadata, hf_hub_download
            # The earlier normal cached-auth request was 401. Owner enters a
            # read token directly in this private terminal; never via chat/argv.
            if not sys.stdin.isatty():
                raise RuntimeError('Private interactive terminal required for authentication')
            safe['status'] = 'AWAITING_PRIVATE_HF_AUTHENTICATION'
            write(task / 'progress.json', safe)
            print('REDPAD IndicF5 exact checkpoint only. Credential is not saved.', flush=True)
            token = getpass.getpass('Hugging Face read token (hidden input): ')
            if not token:
                raise RuntimeError('Authentication was not supplied')
            metadata = get_hf_file_metadata(URL, token=token, timeout=20)
            if (metadata.commit_hash, metadata.size, metadata.etag) != (REVISION, SIZE, SHA256):
                raise RuntimeError('Authenticated provider metadata differs from approved artifact')
            write(task / 'authenticated-access.json', {'status': 'PASS', 'revision': metadata.commit_hash,
                  'bytes': metadata.size, 'sha256': metadata.etag, 'credential_saved': False})
            safe['status'] = 'DOWNLOADING_EXACT_APPROVED_FILE'
            write(task / 'progress.json', safe)
            # One fixed filename/revision; no snapshot, auto model or code loader.
            signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError('Bounded download timeout')))
            signal.alarm(900)
            try:
                downloaded = Path(hf_hub_download(REPO, 'model.safetensors', revision=REVISION,
                                  local_dir=str(folder), token=token, endpoint='https://huggingface.co'))
            finally:
                signal.alarm(0)
                token = None
            if downloaded != payload:
                raise RuntimeError('Unexpected downloaded file path')
        token = None
        if payload.is_symlink() or not payload.is_file() or payload.stat().st_size != SIZE:
            raise RuntimeError('Exact downloaded payload size required')
        payload.chmod(0o400)
        safe.update({'status': 'ISOLATED_CPU_VERIFICATION', 'payload_bytes': payload.stat().st_size})
        write(task / 'progress.json', safe)
        output = task / 'cpu-result'
        output.mkdir(exist_ok=True, mode=0o700)
        identity = runtime_identity(runtime, hashlib.sha256(json.dumps(runtime, sort_keys=True, separators=(',', ':')).encode()).hexdigest())
        identity_path = task / 'runtime-identity.json'
        write(identity_path, identity)
        job = task / 'request.json'
        job.write_text('{}')
        verifier = task / 'phase2_f5_tensor_verification.py'
        expected = workspace / 'indicf5-checkpoint-metadata.json'
        scripts = json.loads((task / 'verification-scripts.json').read_text())
        for path in (Path(__file__), verifier):
            if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != scripts[path.name]:
                raise RuntimeError('Reviewed verification source hash changed')
        if hashlib.sha256(expected.read_bytes()).hexdigest() != scripts['expected_metadata_sha256']:
            raise RuntimeError('Pinned tensor metadata receipt changed')
        attempt = task / 'cpu-attempt.json'
        # Preserve interrupted attempts; never blindly submit the tensor worker twice.
        with attempt.open('x') as reserve:
            json.dump({'status': 'RESERVED', 'boot_id': boot, 'model_inference': False}, reserve)
        command = isolation_command(job, output, [], runtime=runtime, worker='native_local_worker',
                                    inputs=(payload, expected, verifier, identity_path))
        command = [*command[:-3], '/redpad/input/' + verifier.name,
                   '--payload', '/redpad/input/model.safetensors',
                   '--metadata', '/redpad/input/' + expected.name,
                   '--runtime-identity', '/redpad/input/' + identity_path.name,
                   '--parent-net-namespace', os.readlink('/proc/self/ns/net'),
                   '--output', '/redpad/output/tensor-verification.json']
        child_env = {**environment(), 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1',
                     'MKL_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}
        peak = 0
        launched = time.monotonic()
        with (task / 'cpu-worker.log').open('w') as log:
            with subprocess.Popen(command, env=child_env, stdout=log, stderr=subprocess.STDOUT,
                                  start_new_session=True) as child:
                try:
                    while child.poll() is None:
                        if time.monotonic() - launched > 240:
                            raise TimeoutError('Bounded CPU verification timeout')
                        # Existing kernel PID isolation/lifecycle tears down
                        # namespace descendants on controller loss or cancellation.
                        rss = descendant_rss_kib(child.pid)
                        peak = max(peak, rss)
                        if rss > 4 * 1024**2:
                            raise RuntimeError('CPU verification memory bound exceeded')
                        time.sleep(.2)
                    if child.returncode:
                        raise RuntimeError('Isolated tensor worker failed; inspect safe worker receipt')
                finally:
                    if child.poll() is None:
                        terminate_group(child)
        result = json.loads((output / 'tensor-verification.json').read_text())
        if result['status'] != 'PASS_TENSOR_ONLY' or result['cpu_tensors_loaded'] != 447:
            raise RuntimeError('Tensor-only acceptance receipt incomplete')
        safe.update({'status': 'PASS_TENSOR_ONLY', 'actual_sha256': result['actual_sha256'],
                     'tensor_count': 447, 'groups': result['groups'], 'all_keys_shapes_dtypes_match': True,
                     'all_values_finite': True, 'cpu_worker_wall_seconds': time.monotonic() - launched,
                     'worker_peak_rss_kib': result['peak_rss_kib'], 'observed_supervisor_peak_rss_kib': peak})
        write(task / 'completed.json', safe)
    except BaseException as exc:
        token = None
        safe.update({'status': 'CANCELLED' if isinstance(exc, KeyboardInterrupt) else 'BLOCKED_OR_FAILED',
                     'error_type': type(exc).__name__,
                     'http_status': getattr(getattr(exc, 'response', None), 'status_code', None)})
        # Exception strings/URLs are intentionally omitted from credential/network
        # errors so temporary signed URLs or credential material cannot enter logs.
        write(task / 'failure.json', safe)
    safe['total_wall_seconds'] = time.monotonic() - started
    write(task / 'progress.json', safe)
    print('RP_F5_PAYLOAD_RESULT ' + json.dumps(safe), flush=True)
    return 0 if safe['status'] == 'PASS_TENSOR_ONLY' else 1


if __name__ == '__main__':
    for name, value in {'HF_HUB_DISABLE_XET': '1', 'HF_HUB_DISABLE_TELEMETRY': '1',
                        'HF_HUB_DISABLE_PROGRESS_BARS': '1', 'HF_HUB_DOWNLOAD_TIMEOUT': '30',
                        'CUDA_VISIBLE_DEVICES': ''}.items():
        os.environ[name] = value
    raise SystemExit(main())
