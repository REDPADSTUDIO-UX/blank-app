"""Bounded no-forward EMA compatibility controller; reuse REDPAD isolation.

This does not consume either decoder or TTS inference authority. One immutable
compatibility attempt is retained; interrupted attempts are recovered, not retried.
"""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def write(path, data):
    with path.open('x') as out:
        json.dump(data, out, indent=2); out.flush(); os.fsync(out.fileno())


def main():
    root = Path.home()/'redpad-phase2-private-20261122'
    # Version 1 remains immutable. This manual v2 experiment tests a diagnosed
    # allocation fix under identical limits; no automatic retry or inference.
    task = root/'f5-ema-strict-load-20261203-v2'
    if any(p.is_symlink() for p in (task, *task.parents)) or task.stat().st_mode & 0o077:
        raise PermissionError('Canonical private compatibility workspace required')
    if (task/'completed.json').exists():
        print('RECOVER_EXISTING='+(task/'completed.json').read_text()); return
    if (task/'launch-reservation.json').exists():
        print('RECOVER_UNRESOLVED_ATTEMPT_NO_RETRY'); return
    plan = json.loads((task/'execution-plan.json').read_text())
    for name, sha in plan['scripts'].items():
        f = task/name
        if f.is_symlink() or hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            raise PermissionError('Reviewed no-forward code changed')
    if Path('/proc/sys/kernel/random/boot_id').read_text().strip() != plan['boot']:
        raise PermissionError('Current verified security boot changed')
    if not Path('/usr/bin/bwrap').is_file():
        raise PermissionError('Mandatory Bubblewrap absent')
    available = next(int(s.split()[1]) for s in Path('/proc/meminfo').read_text().splitlines() if s.startswith('MemAvailable:'))
    if available < 5*1024**2:
        raise MemoryError('Five GiB available RAM preflight required for bounded four-GiB job')
    rights = json.loads((task/'research-rights.json').read_text())
    if (hashlib.sha256((task/'research-rights.json').read_bytes()).hexdigest() != plan['rights_sha256']
            or rights['research_execution_eligibility']['decision'] != 'ELIGIBLE_SCOPED_PUBLISHER_MIT_RESEARCH'
            or 'cpu_ema_strict_load_no_forward' not in rights['research_execution_eligibility']['operations']
            or rights['commercial_production_clearance']['cleared'] is not False):
        raise PermissionError('Exact separate research review required')
    sys.path.insert(0, str(root/'studio'))
    from redpad_pipeline.worker_isolation import RuntimeBindings, source_digest, runtime_identity, isolation_command, environment
    from redpad_pipeline.native_execution import terminate_group
    runtime = json.loads((task/'runtime-binding.json').read_text())
    if source_digest() != plan['source_sha256'] or runtime['studio_sha256'] != plan['source_sha256']:
        raise PermissionError('Exact updated source binding required')
    RuntimeBindings.validate('indicf5', runtime)
    payload = root/'model-store/indicf5-fb652a96e508091045890dae5bb99fe511facbcf/model.safetensors'
    def retained():
        s = payload.stat()
        if payload.is_symlink() or (s.st_size,s.st_ino,s.st_mtime_ns) != (1402789408,167205,1796199655652485626) or s.st_mode & 0o777 != 0o400:
            raise PermissionError('Retained authenticated checkpoint identity changed; no hash re-use')
    retained()
    source = root/'indicf5'
    if not plan['source_files']:
        raise PermissionError('Exact approved source manifest required')
    for name, row in plan['source_files'].items():
        path = source/name
        if path.is_symlink() or path.stat().st_size != row['bytes'] or hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256']:
            raise PermissionError('Pinned model source changed')
    sha = hashlib.sha256(json.dumps(runtime, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    output = task/'actual-output'; output.mkdir(mode=0o700)
    request = task/'request.json'
    write(request, {'runtime_identity':runtime_identity(runtime,sha),'parent_net_namespace':os.readlink('/proc/self/ns/net')})
    worker = task/'phase2_f5_ema_load_worker.py'
    command = isolation_command(request,output,[],runtime=runtime,worker='native_local_worker',
        source=(str(source),plan['source_files']), inputs=(payload,worker))
    command = [*command[:-3],'/redpad/input/'+worker.name,'/redpad/input/'+request.name]
    # Durable exclusive mark precedes any subprocess. Neither inference ledger
    # is opened or reset by this controller.
    write(task/'launch-reservation.json',{'scope':'cpu_ema_strict_load_no_forward','attempts':1,
        'automatic_retries':0,'wall_seconds':180,'cpu_seconds':120,'memory_bytes':4*1024**3,
        'gpu_devices':[],'speech':False,'tts_budget_consumed':False})
    process = None; start = time.monotonic()
    result = {'status':'FAILED_OR_INTERRUPTED','forward_calls':0,'new_inference_calls':0}
    signal.signal(signal.SIGTERM,lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    try:
        with (task/'worker.log').open('x') as log:
            env = {**environment(),'CUDA_VISIBLE_DEVICES':'','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}
            process = subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            write(task/'launch.json',{'pid':process.pid,'boot':plan['boot'],'network_isolated':True,'devices':[]})
            while process.poll() is None:
                if time.monotonic()-start > 180:
                    raise TimeoutError('Bounded CPU strict-load deadline exceeded')
                time.sleep(.1)
            if process.returncode:
                raise RuntimeError('No-forward worker exit '+str(process.returncode))
        loaded = json.loads((output/'ema-load-result.json').read_text())
        retained()
        if loaded['status'] != 'PASS_TRAINED_EMA_STRICT_LOAD_NO_FORWARD' or loaded['forward_calls'] != 0:
            raise RuntimeError('Strict-load evidence invalid')
        result.update(status='PASS',worker=loaded)
    except BaseException as error:
        result.update(error_type=type(error).__name__,error=str(error)[:300])
    finally:
        if process is not None:
            terminate_group(process)
        result.update(wall_seconds=time.monotonic()-start,child_reaped=process is not None and process.poll() is not None,
            child_exit_code=None if process is None else process.returncode,
            decoder_or_tts_ledger_modified=False,checkpoint_downloaded_or_hashed=False)
        write(task/'completed.json',result)
        print('RP_EMA_LOAD_RESULT='+json.dumps(result),flush=True)


if __name__ == '__main__':
    main()
