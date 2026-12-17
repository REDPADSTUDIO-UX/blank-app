"""Exact owner-approved IndicF5 restore; no tensor loading or model execution.

Run in the existing private Cloud Shell, using its pinned CPU interpreter.
Credentials are entered in that terminal, held in memory, and never saved.
This does not reserve or consume the separately approved decoder forward.
"""
import getpass
import hashlib
import json
import logging
import os
from pathlib import Path
import shutil
import signal
import sys

REPO = 'ai4bharat/IndicF5'
REVISION = 'fb652a96e508091045890dae5bb99fe511facbcf'
SIZE = 1402789408
SHA256 = 'ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c'
URL = f'https://huggingface.co/{REPO}/resolve/{REVISION}/model.safetensors'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(8 * 1024**2), b''):
            h.update(chunk)
    return h.hexdigest()


def private_directory(path):
    path.mkdir(mode=0o700, exist_ok=True)
    if path.is_symlink() or not path.is_dir() or path.stat().st_uid != os.getuid():
        raise RuntimeError('Materialized owner-private directory required')
    if path.stat().st_mode & 0o077:
        raise RuntimeError('Directory is accessible by another user')


def write(path, data):
    temp = path.with_suffix('.json.tmp')
    with temp.open('w') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def main():
    workspace = Path.home() / 'redpad-phase2-private-20261122'
    private_directory(workspace)
    task = workspace / 'f5-checkpoint-restore-20261202'
    private_directory(task)
    authorization = json.loads((task / 'restore-authorization.json').read_text())
    if authorization != {
        'approved': True, 'repo': REPO, 'revision': REVISION,
        'file': 'model.safetensors', 'bytes': SIZE, 'sha256': SHA256,
        'private_retention': True, 'model_execution': False,
        'source': 'Owner restore authorization, 2026-12-02',
    }:
        raise RuntimeError('Exact current restore authorization required')
    boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    host_dir = workspace / 'host-recovery-20261202-2e9fdb21'
    host = json.loads((host_dir / 'host-check.json').read_text())
    binding = json.loads((host_dir / 'github-source-binding.json').read_text())
    if (host['boot_id'] != boot or binding['boot_id'] != boot
            or host['kernel_contract'] != 'PASS'
            or binding['status'] != 'PASS_CURRENT_SOURCE_RUNTIME_VALIDATION'):
        raise RuntimeError('Current verified kernel/source receipt required')
    sys.path.insert(0, str(workspace / 'studio'))
    from redpad_pipeline.worker_isolation import RuntimeBindings, source_digest
    runtime = json.loads((host_dir / 'github-runtime-manifest.json').read_text())
    if (source_digest() != binding['current_studio_sha256']
            or runtime['dependency_lock']['torch'] != '2.7.1+cpu'):
        raise RuntimeError('Exact reviewed source and CPU runtime required')
    RuntimeBindings.validate('indicf5', runtime)
    store = workspace / 'model-store'
    private_directory(store)
    store = store / ('indicf5-' + REVISION)
    private_directory(store)
    payload = store / 'model.safetensors'
    if any(p.is_symlink() for p in store.rglob('*')):
        raise RuntimeError('Symlink within private model storage')
    state = {
        'status': 'PREFLIGHT_PASS', 'repo': REPO, 'revision': REVISION,
        'expected_bytes': SIZE, 'expected_sha256': SHA256,
        'persistent_path': str(payload), 'boot_id': boot,
        'current_runtime_manifest': 'PASS', 'source_binding': 'PASS',
        'credential_saved': False, 'model_weights_loaded': False,
        'forward_calls': 0, 'tensor_benchmark_repeated': False,
        'home_free_bytes': shutil.disk_usage(store).free,
        'rights_for_decoder': 'UNRESOLVED_NOT_EXECUTED',
    }
    if payload.exists():
        if not payload.is_file() or payload.stat().st_size != SIZE or digest(payload) != SHA256:
            raise RuntimeError('Existing payload does not match; preserve for investigation')
        payload.chmod(0o400)
        state.update(status='RESTORED_VERIFIED_EXISTING', actual_bytes=SIZE, actual_sha256=SHA256)
        write(task / 'restore-result.json', state)
        print(json.dumps(state), flush=True)
        return
    if shutil.disk_usage(store).free < SIZE + 128 * 1024**2:
        raise RuntimeError('Insufficient private persistent storage including headroom')
    write(task / 'restore-progress.json', state)
    if '--preflight-only' in sys.argv:
        print(json.dumps(state), flush=True)
        return
    if not sys.stdin.isatty():
        raise RuntimeError('Private terminal required for hidden authentication')
    # Do not infer completion from a timeout. Recover this durable attempt first.
    attempt = task / 'download-attempt.json'
    with attempt.open('x') as stream:
        json.dump({'status': 'AWAITING_PRIVATE_AUTH', 'boot_id': boot,
                   'forward_reserved': False, 'retry_automatic': False}, stream)
        stream.flush()
        os.fsync(stream.fileno())
    logging.disable(logging.CRITICAL)
    os.environ.update(HF_HUB_DISABLE_XET='1', HF_HUB_DISABLE_TELEMETRY='1',
                      HF_HUB_DISABLE_PROGRESS_BARS='1', HF_HUB_DOWNLOAD_TIMEOUT='30')
    from huggingface_hub import get_hf_file_metadata, hf_hub_download
    print('Exact IndicF5 restore only; no tensor benchmark or decoder launch.', flush=True)
    token = getpass.getpass('Hugging Face read token (hidden input, not saved): ')
    try:
        if not token:
            raise RuntimeError('Read authentication required')
        metadata = get_hf_file_metadata(URL, token=token, timeout=20)
        if (metadata.commit_hash, metadata.size, metadata.etag) != (REVISION, SIZE, SHA256):
            raise RuntimeError('Provider metadata differs from the exact approval')
        write(task / 'authenticated-access.json', {
            'revision': metadata.commit_hash, 'bytes': metadata.size,
            'sha256': metadata.etag, 'credential_saved': False,
        })
        state['status'] = 'DOWNLOADING_EXACT_APPROVED_FILE'
        write(task / 'restore-progress.json', state)
        signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError()))
        signal.alarm(900)
        try:
            downloaded = Path(hf_hub_download(REPO, 'model.safetensors', revision=REVISION,
                              local_dir=str(store), token=token, endpoint='https://huggingface.co'))
        finally:
            signal.alarm(0)
        if downloaded != payload or payload.is_symlink() or payload.stat().st_size != SIZE:
            raise RuntimeError('Unexpected downloaded artifact')
        actual = digest(payload)
        if actual != SHA256:
            raise RuntimeError('Full payload SHA256 mismatch; do not load')
        payload.chmod(0o400)
        state.update(status='RESTORED_VERIFIED', actual_bytes=payload.stat().st_size,
                     actual_sha256=actual, home_free_bytes=shutil.disk_usage(store).free)
        write(task / 'restore-result.json', state)
        write(task / 'restore-progress.json', state)
        write(attempt, {'status': 'COMPLETED_VERIFIED', 'forward_reserved': False,
                        'credential_saved': False})
        print(json.dumps(state), flush=True)
    finally:
        token = None


if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        # Provider exception strings can contain credential-bearing redirect URLs.
        print('RP_RESTORE_STOPPED: ' + type(exc).__name__ + '; recover private task receipts before retry.', flush=True)
        raise SystemExit(1)
