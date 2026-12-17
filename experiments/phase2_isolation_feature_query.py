"""Read-only Linux isolation feature queries; NEVER a worker/sandbox backend.

Only Landlock VERSION and seccomp GET_ACTION_AVAIL are queried. No ruleset,
filter, namespaces, device access, network, model imports or policy installation.
Run queries in a bounded disposable child so a provider SIGSYS cannot kill the
notebook kernel. Positive feature results never authorize a REDPAD worker.
"""
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys


def metadata(path, limit=65536):
    try:
        with open(path, 'rb') as stream:
            raw = stream.read(limit + 1)
        return raw.decode() if len(raw) <= limit else None
    except (OSError, UnicodeError):
        return None


def security_status():
    body = metadata('/proc/self/status') or ''
    wanted = {'NoNewPrivs', 'Seccomp', 'Seccomp_filters', 'CapEff'}
    return {key: value.strip() for line in body.splitlines() if ':' in line
            for key, value in [line.split(':', 1)] if key in wanted}


def query_current_process():
    before = security_status()
    result = {'kernel': platform.release(), 'architecture': platform.machine(),
              'security_before': before, 'policy_installed': False,
              'security_equivalence_verified': False, 'worker_launch_authorized': False,
              'model_import_or_inference': False, 'namespace_probe_executed': False}
    result['binaries'] = {name: shutil.which(name) for name in
                          ('runsc', 'docker', 'podman', 'nvidia-ctk', 'bwrap')}
    result['device_metadata_only'] = {
        name: {'exists': Path(name).exists(), 'read_access_reported': os.access(name, os.R_OK),
               'write_access_reported': os.access(name, os.W_OK)}
        for name in ('/dev/kvm', '/dev/fuse')}
    result['nvidia_driver_metadata'] = metadata('/proc/driver/nvidia/version', 4096)
    # A syscall number is used only after matching its literal local UAPI header.
    header = metadata('/usr/include/x86_64-linux-gnu/asm/unistd_64.h')
    numbers = {'landlock_create_ruleset': 444, 'seccomp': 317}
    if platform.system() != 'Linux' or platform.machine() != 'x86_64' or not header:
        result['query_status'] = 'UNSUPPORTED_PLATFORM_OR_UAPI_HEADER; no syscall guessed'
    elif any(not re.search(r'^#define __NR_' + name + r'\s+' + str(nr) + r'\s*$',
                           header, re.M) for name, nr in numbers.items()):
        result['query_status'] = 'UAPI_NUMBER_MISMATCH; no syscall executed'
    else:
        libc = ctypes.CDLL(None, use_errno=True)
        libc.syscall.restype = ctypes.c_long
        ctypes.set_errno(0)
        # LANDLOCK_CREATE_RULESET_VERSION=1, attr=NULL, size=0: no ruleset FD.
        abi = libc.syscall(ctypes.c_long(444), ctypes.c_void_p(),
                           ctypes.c_size_t(0), ctypes.c_uint(1))
        err = ctypes.get_errno() if abi < 0 else 0
        result['landlock_version_query'] = {'return': abi, 'errno': err,
            'errno_name': errno.errorcode.get(err), 'available': abi >= 1,
            'query_only': True, 'ruleset_created': False}
        action = ctypes.c_uint32(0x80000000)  # SECCOMP_RET_KILL_PROCESS
        ctypes.set_errno(0)
        # SECCOMP_GET_ACTION_AVAIL=2: NEVER SET_MODE_FILTER (operation 1).
        code = libc.syscall(ctypes.c_long(317), ctypes.c_uint(2),
                            ctypes.c_uint(0), ctypes.byref(action))
        err = ctypes.get_errno() if code < 0 else 0
        result['seccomp_action_query'] = {'return': code, 'errno': err,
            'errno_name': errno.errorcode.get(err), 'query_only': True,
            'filter_installed': False, 'filter_install_permission_verified': False}
        result['query_status'] = 'QUERIES_RETURNED_NOT_SECURITY_ACCEPTANCE'
    result['security_after'] = security_status()
    result['observed_security_metadata_unchanged'] = before == result['security_after']
    return result


def main():
    if sys.argv[1:] == ['--query-child']:
        print(json.dumps(query_current_process(), sort_keys=True))
        return 0
    if sys.argv[1:]:
        raise SystemExit('No configurable syscall, policy or worker arguments allowed.')
    source = Path(__file__).resolve()
    result = {'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
              'query_process_wall_limit_seconds': 15, 'model_calls': 0,
              'policy_installed': False, 'security_equivalence_verified': False}
    try:
        child = subprocess.run([sys.executable, '-I', '-S', '-B', str(source), '--query-child'],
            capture_output=True, text=True, timeout=15, close_fds=True,
            env={'PATH': os.defpath, 'LANG': 'C.UTF-8'})
        result['exit_code'] = child.returncode
        if child.returncode == 0:
            result['features'] = json.loads(child.stdout)
        else:
            result['status'] = 'FEATURE_QUERY_BLOCKED_OR_FAILED; no retry/fallback'
            result['error_tail'] = child.stderr[-2000:]
    except subprocess.TimeoutExpired:
        result['status'] = 'FEATURE_QUERY_TIMEOUT; no retry/fallback'
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
