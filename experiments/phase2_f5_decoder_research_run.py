"""Single authorized research decoder supervisor, using existing sandbox policy.

No download, production binding, CUDA, speech or historical tensor benchmark.
"""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())


def rss_tree_kib(pid):
    pending, seen, rss = [pid], set(), 0
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        if len(seen) > 16:
            raise RuntimeError('Unexpected decoder worker process fanout')
        root = Path('/proc') / str(current)
        try:
            rss += next((int(row.split()[1]) for row in (root / 'status').read_text().splitlines() if row.startswith('VmRSS:')), 0)
            pending.extend(int(x) for x in (root / 'task' / str(current) / 'children').read_text().split())
        except FileNotFoundError:
            continue
    return rss


def checkpoint_unchanged(payload, prior):
    if payload.is_symlink() or not payload.is_file():
        raise RuntimeError('Retained exact checkpoint absent or symlinked')
    actual = payload.stat()
    if (actual.st_size != prior['bytes'] or actual.st_ino != prior['inode']
            or actual.st_mtime_ns != prior['mtime_ns']
            or actual.st_mode & 0o777 != 0o400 or actual.st_uid != os.getuid()):
        raise RuntimeError('Checkpoint identity changed; previous digest cannot be reused')


def validate_research_rights(rights):
    if (rights['research_test_decision'] != 'SUFFICIENT_FOR_ONE_SCOPED_NONCOMMERCIAL_DECODER_DIAGNOSTIC'
            or rights['commercial_production_cleared'] is not False
            or rights['scope'] != {'model_revision': 'fb652a96e508091045890dae5bb99fe511facbcf',
                                   'payload_sha256': 'ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c',
                                   'vocoder_tensors_only': 83, 'ema_tensors': 0,
                                   'max_forward_calls': 1, 'synthetic_mel_shape': [1, 100, 97],
                                   'commercial_use': False, 'real_voice': False}):
        raise RuntimeError('Exact limited research rights review required')


def main():
    workspace = Path.home() / 'redpad-phase2-private-20261122'
    task = workspace / 'f5-decoder-bounded-20261202'
    if task.is_symlink() or not task.is_dir() or task.stat().st_mode & 0o077:
        raise RuntimeError('Existing canonical private one-shot task directory required')
    # Recover prior work before any launch; never create a fresh attempt folder.
    if any((task / name).exists() for name in ('reservation.json', 'completed.json', 'launch.json', 'actual-decoder-output')):
        print('EXISTING_DECODER_RESERVATION: recover original result; no launch', flush=True)
        return 2
    plan = json.loads((task / 'execution-plan-v1.json').read_text())
    for name, expected in plan['reviewed_scripts'].items():
        path = task / name
        if path.is_symlink() or digest(path) != expected:
            raise RuntimeError('Reviewed diagnostic source changed')
    rights = json.loads((task / 'research-rights-review-v1.json').read_text())
    if digest(task / 'research-rights-review-v1.json') != plan['rights_sha256']:
        raise RuntimeError('Exact limited research rights review required')
    validate_research_rights(rights)
    auth = json.loads((task / 'owner-authorization.json').read_text())
    sys.path.insert(0, str(task))
    from phase2_f5_decoder_budget import blocked_gates, reserve_once, authorization_fingerprint
    if authorization_fingerprint(auth) != 'e3286ddfb50c5089ecba595e1f1196bd9dead41598f76f9e58c62b9287f93c68':
        raise RuntimeError('Existing owner authorization changed')
    host_dir = workspace / 'host-recovery-20261202-2e9fdb21'
    host = json.loads((host_dir / 'host-check.json').read_text())
    binding = json.loads((host_dir / 'github-source-binding.json').read_text())
    boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    if boot != host['boot_id'] or boot != binding['boot_id'] or host['kernel_contract'] != 'PASS':
        raise RuntimeError('Current verified kernel boot required; do not replay tests')
    sys.path.insert(0, str(workspace / 'studio'))
    from redpad_pipeline.worker_isolation import RuntimeBindings, source_digest, runtime_identity, environment, isolation_command
    from redpad_pipeline.native_execution import terminate_group
    if source_digest() != binding['current_studio_sha256']:
        raise RuntimeError('Source differs from the exact verified binding')
    runtime = json.loads((host_dir / 'github-runtime-manifest.json').read_text())
    RuntimeBindings.validate('indicf5', runtime)
    restored = json.loads((workspace / 'f5-checkpoint-restore-20261202/restore-result.json').read_text())
    if (restored['actual_sha256'] != auth['scope']['sha256'] or restored['actual_bytes'] != auth['scope']['bytes']
            or restored['revision'] != auth['scope']['revision'] or restored['boot_id'] != boot):
        raise RuntimeError('Exact current restored payload receipt required')
    payload = Path(restored['persistent_path'])
    checkpoint_unchanged(payload, plan['verified_payload_stat'])
    metadata = workspace / 'indicf5-checkpoint-metadata.json'
    if digest(metadata) != plan['metadata_sha256']:
        raise RuntimeError('Pinned state metadata changed')
    observation = {'checkpoint_candidates': [{'exists': True, 'symlink': False, 'bytes': payload.stat().st_size}],
                   'same_boot': True, 'source_matches': True, 'bwrap_present': Path('/usr/bin/bwrap').is_file(),
                   'prior_decoder_receipts': []}
    gates = {'current_checkpoint_integrity_verified': True, 'exact_runtime_security_verified': True,
             'applicable_research_component_rights_pass': True}
    blocked = blocked_gates(auth, observation, gates)
    if blocked:
        raise RuntimeError('; '.join(blocked))
    output = task / 'actual-decoder-output'
    output.mkdir(mode=0o700)
    identity = runtime_identity(runtime, hashlib.sha256(json.dumps(runtime, sort_keys=True, separators=(',', ':')).encode()).hexdigest())
    request = task / 'decoder-request.json'
    write(request, {'runtime_identity': identity, 'parent_net_namespace': os.readlink('/proc/self/ns/net'),
                    'authorization_id': auth['id'], 'rights_review_sha256': plan['rights_sha256']})
    worker = task / 'phase2_f5_decoder_research_worker.py'
    command = isolation_command(request, output, [], runtime=runtime, worker='native_local_worker',
                                inputs=(payload, metadata, worker))
    command = [*command[:-3], '/redpad/input/' + worker.name, '/redpad/input/' + request.name]
    # Exclusive/fsynced canonical reservation precedes process creation and
    # remains consumed/occupied on failure, timeout, cancellation or interruption.
    reserve_once(task, auth, observation, gates)
    child = None
    peak = 0
    started = time.monotonic()
    result = {'status': 'RESERVED_NOT_COMPLETED', 'forward_budget_ceiling': 1,
              'reserved_calls': 1, 'automatic_retries': 0, 'production_authority': False,
              'checkpoint_rehashed': False, 'historical_tensor_test_repeated': False}
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    try:
        child_env = {**environment(), 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1',
                     'MKL_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'NUMEXPR_NUM_THREADS': '1'}
        with (task / 'decoder-worker.log').open('x') as log:
            child = subprocess.Popen(command, env=child_env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            write(task / 'launch.json', {'pid': child.pid, 'boot_id': boot, 'wall_seconds_limit': 180,
                                       'cpu_seconds_limit': 120, 'memory_bytes_limit': 4 * 1024**3,
                                       'gpu_devices_bound': [], 'network': 'unshared', 'private_source_bound': False})
            while child.poll() is None:
                if time.monotonic() - started > 180:
                    raise TimeoutError('Approved decoder wall limit exceeded')
                peak = max(peak, rss_tree_kib(child.pid))
                if peak > 4 * 1024**2:
                    raise MemoryError('Approved worker-tree memory limit exceeded')
                time.sleep(0.1)
            if child.returncode:
                raise RuntimeError('Decoder worker exit ' + str(child.returncode))
        decoded = json.loads((output / 'decoder-result.json').read_text())
        checkpoint_unchanged(payload, plan['verified_payload_stat'])
        if decoded['actual_forward_calls'] != 1:
            raise RuntimeError('Unexpected forward count')
        result.update(status=decoded['status'], worker_result=decoded)
    except BaseException as error:
        result.update(status='FAILED_OR_INTERRUPTED_NO_RETRY', error_type=type(error).__name__, error=str(error)[:500])
    finally:
        if child is not None and child.poll() is None:
            terminate_group(child)
        result.update(wall_seconds=time.monotonic() - started, observed_peak_worker_tree_rss_kib=peak,
                      child_reaped=child is not None and child.poll() is not None,
                      child_exit_code=None if child is None else child.returncode,
                      forward_dispatch_mark_present=(output / 'forward-start.json').exists(),
                      remaining_unreserved_forward_calls=0)
        write(task / 'completed.json', result)
        print('RP_DECODER_RESULT ' + json.dumps(result), flush=True)
    return 0 if result['status'] == 'PASS_SYNTHETIC_DECODER' else 1


if __name__ == '__main__':
    raise SystemExit(main())
