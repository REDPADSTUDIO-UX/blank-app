"""Offline REDPAD Phase 2 diagnostics. Never creates an approval or launches a model."""
import argparse
import ast
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import resource
import signal
import stat
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ASSETS = ROOT / "assets/professional"
PROBE = ROOT / "verification/kernel_phase1_20261121/probe.py"
BASE = "dad9d6da88a2b29c89711b17669fda674e430a71"
TARGETS = ("wan_animate2", "indicf5")
DEV = ["/dev/nvidia0", "/dev/nvidiactl", "/dev/nvidia-uvm"]
ENV = {"PATH": "/usr/bin:/bin", "LANG": "C", "HOME": "/nonexistent"}
CLOSED = {"inference": False, "phase3": False, "production": False, "runtime_accepted": False}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(items):
    result = dict(items)
    require(len(result) == len(items), "duplicate JSON key")
    return result


def read(path):
    return json.loads(path.read_text(), object_pairs_hook=unique)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def profiles():
    return read(ASSETS / "phase3_candidates.json")["profiles"]


def matrix():
    tree = ast.parse((ROOT / "redpad_pipeline/worker_isolation.py").read_text())
    packages = next(ast.literal_eval(x.value.args[0]) for x in tree.body
                    if isinstance(x, ast.Assign) and isinstance(x.targets[0], ast.Name)
                    and x.targets[0].id == "RUNTIME_PACKAGES")
    rows = []
    for key, p in profiles().items():
        deps = packages.get(key) or packages[p["adapter"]]
        rows.append(dict(id=key, repo=p["repo"], revision=p["revision"],
                         ram_gib=p["planning_ram_gib"], vram_gib=p["planning_gpu_gib"],
                         adapter=p["adapter"], dependencies=sorted(deps),
                         weight_bytes=p["selected_weight_bytes"]))
    return rows


def private(path, directory=False):
    st = path.lstat()
    require(path.is_absolute() and path.resolve(strict=True) == path and
            st.st_uid == os.getuid() and st.st_mode & 0o077 == 0 and
            (stat.S_ISDIR(st.st_mode) if directory else
             stat.S_ISREG(st.st_mode) and st.st_nlink == 1), "unsafe private path")


def pinned(path, expected):
    private(path)
    require(path.stat().st_size <= 64 * 1024**2 and digest(path) == expected,
            "reviewed file SHA256 mismatch")
    result = read(path)
    require(digest(path) == expected, "receipt changed")
    return result


def safe_binary(path):
    st = Path(path).stat()
    require(stat.S_ISREG(st.st_mode) and st.st_uid == 0 and not st.st_mode & 0o6022,
            "unsafe system executable")
    return digest(Path(path))


def host():
    require(platform.system() == "Linux" and platform.machine() == "x86_64"
            and os.getuid() == os.geteuid() != 0, "use unprivileged x86_64 Linux")
    require(sys.flags.isolated and not sys.flags.optimize and sys.dont_write_bytecode,
            "invoke with -I -B, no optimization")
    require(sys.version_info >= (3, 11), "Python 3.11+ controller required")
    require(not any(x in os.environ for x in ("LD_PRELOAD", "LD_LIBRARY_PATH",
            "CUDA_VISIBLE_DEVICES", "NVIDIA_VISIBLE_DEVICES", "CUDA_FORCE_PTX_JIT")),
            "start in clean environment")
    require(digest(PROBE) == "ca4e9fba61451ccc41059e322b4b4632b329552b411af7a909b3f9a58fc7167c"
            and digest(ROOT / "redpad_pipeline/worker_isolation.py") ==
            "55c9c23163b4a66d0d26b9348a03fa66a52f02519c5b0ba2f203e2c8965601aa",
            "unreviewed isolation source change")
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    require(boot != "9859de22-8ffc-454f-8022-94c6bfd6384e", "Cloud Shell already tested")
    for tool in ("findmnt", "uname", "bwrap"):
        safe_binary("/usr/bin/" + tool)
    for item in ("user", "mnt", "net", "pid"):
        require(Path("/proc/self/ns", item).exists(), "namespace missing")
    return dict(boot=boot, kernel=platform.release(), controller=digest(Path(sys.executable)),
                probe=digest(PROBE), bwrap=digest(Path("/usr/bin/bwrap")),
                diagnostic=digest(HERE / "workstation.py"), child=digest(HERE / "device_check.py"))


def parse_gpu(raw):
    rows = list(csv.reader(raw.splitlines(), skipinitialspace=True))
    require(len(rows) == 1 and len(rows[0]) == 6, "one NVIDIA GPU required")
    index, name, driver, uuid, total, free = rows[0]
    require(index == "0" and re.fullmatch(r"GPU-[0-9a-fA-F-]{36}", uuid)
            and re.fullmatch(r"\d+(\.\d+){1,3}", driver), "unknown GPU or driver")
    total, free = int(total), int(free)
    require(0 < free <= total, "invalid free memory")
    return dict(name=name, driver=driver, gpu_hash=hashlib.sha256(uuid.encode()).hexdigest(),
                total_mib=total, free_mib=free)


def gpu():
    safe_binary("/usr/bin/nvidia-smi")
    for name in DEV:
        p = Path(name)
        require(p.is_char_device() and not p.is_symlink() and os.access(p, os.R_OK | os.W_OK),
                "missing or inaccessible NVIDIA device")
    query = ["/usr/bin/nvidia-smi", "--query-gpu=index,name,driver_version,uuid,memory.total,memory.free",
             "--format=csv,noheader,nounits"]
    data = parse_gpu(subprocess.check_output(query, env=ENV, text=True, timeout=10))
    data["nodes"] = {name: Path(name).stat().st_rdev for name in DEV}
    mem = Path("/proc/meminfo").read_text()
    available = int(re.search(r"^MemAvailable: +([0-9]+) kB", mem, re.M)[1]) * 1024
    base = Path("/sys/fs/cgroup")
    group = next(x[3:] for x in Path("/proc/self/cgroup").read_text().splitlines()
                 if x.startswith("0::"))
    node = base / group.lstrip("/")
    require(".." not in node.parts and node.is_dir(), "cgroup v2 path required")
    while node != base:
        limit = (node / "memory.max").read_text().strip()
        if limit != "max":
            available = min(available, max(0, int(limit) - int((node / "memory.current").read_text())))
        node = node.parent
    data["available_bytes"] = available
    return data


def capacity(g, p):
    from redpad_pipeline.shared_model_services import resource_preflight
    snapshot = {"gpus": [{"total_bytes": g["total_mib"] * 2**20,
                          "free_bytes": g["free_mib"] * 2**20}],
                "host_memory": {"MemAvailable_bytes": g["available_bytes"]}}
    result = resource_preflight(p, snapshot)
    return dict(planning_blockers=result["blockers"], measured_peak=False)


def boundary_ok(log):
    lines = [x for x in log.splitlines() if x.startswith("PASS ")]
    expected = ["PASS A private read and enumeration", "PASS B read-only input",
                "PASS C writable output boundary", "PASS D network namespace and host loopback denied",
                "PASS E timeout", "PASS E cancel", "PASS E controller_loss"]
    require(Counter(lines) == Counter(expected * 2 + ["PASS F synthetic launch boundary: " + w
            for w in ("native_local_worker", "shared_model_worker")]), "incomplete boundary evidence")


def limits():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_FSIZE, (1048576, 1048576))
    resource.setrlimit(resource.RLIMIT_CPU, (90, 90))


def invoke(cmd, env, folder):
    with tempfile.TemporaryFile(dir=folder) as log:
        proc = subprocess.Popen(cmd, cwd=folder, env=env, stdin=subprocess.DEVNULL,
                                stdout=log, stderr=subprocess.STDOUT, close_fds=True,
                                start_new_session=True, preexec_fn=limits)
        try:
            code = proc.wait(timeout=100)
        except BaseException:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
            raise
        log.seek(0)
        raw = log.read(1048576)
        require(code == 0 and len(raw) < 1048576, "child blocked or log limit reached")
        return raw.decode("utf-8")


def write_once(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    fd = os.open(path.parent, os.O_DIRECTORY | os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def verify_source(profile, root, files):
    if profile == "wan_animate2":
        pins = read(ASSETS / "phase3_native_source_lock.json")["files"][profile]
    else:
        pins = {k: v["sha256"] for k, v in read(ASSETS /
                "phase3_voice_selected_source_lock.json")["models"][profile]["files"].items()
                if (k.startswith("f5_tts/") and k.endswith(".py")) or k == "checkpoints/vocab.txt"}
    require(pins and all(files.get(k, {}).get("sha256") == v for k, v in pins.items()),
            "source lock mismatch")
    require(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(),
            "invalid source root")
    for path in root.rglob("*"):
        require(not path.is_symlink() and (path.is_dir() or (path.is_file() and
                path.stat().st_nlink == 1 and path.relative_to(root).as_posix() in files)),
                "unreviewed source entry")
    for key in files:
        require(str(Path(key)) == key and not Path(key).is_absolute() and
                ".." not in Path(key).parts and ".git" not in Path(key).parts and
                not key.endswith((".bin", ".pt", ".pth", ".safetensors", ".ckpt", ".pyc")),
                "source-only mount required")


def check_command(cmd):
    require(cmd[0] == "/usr/bin/bwrap" and cmd[-3:] == [
        "-m", "redpad_pipeline.native_local_worker", "/redpad/input/diagnostic.json"],
        "worker launcher changed")
    require(all(x in cmd for x in ("--unshare-all", "--unshare-user", "--unshare-net",
            "--die-with-parent", "--new-session", "--remount-ro", "--cap-drop"))
            and cmd[cmd.index("--cap-drop") + 1] == "ALL", "isolation flags missing")
    require([cmd[i+1:i+3] for i, x in enumerate(cmd) if x == "--dev-bind"]
            == [[x, x] for x in DEV] and "/redpad/model" not in cmd,
            "unexpected device or model mount")


def diagnostic(profile, spec, folder, iso):
    from redpad_pipeline.native_local_bundle import verify_tree
    receipt = spec["runtime"]
    require(any(Path(k).name.startswith("libcuda.so.") for k in receipt["system_files"]),
            "driver ABI absent")
    iso.RuntimeBindings.validate(profile, receipt)
    lock = receipt["dependency_lock"]
    if profile == "indicf5":
        require(lock.get("vocos") == "0.1.0+redpad.mel1" and "encodec" not in lock,
                "reviewed mel-only Vocos required")
    source, files = Path(spec["source_root"]), spec["source_files"]
    verify_source(profile, source, files)
    verify_tree(source, files, allow_empty=True)
    roots = (source, Path(receipt["prefix"]), folder, ROOT)
    require(all(not x.is_relative_to(y) for i, x in enumerate(roots)
                for j, y in enumerate(roots) if i != j), "disjoint mounts required")
    require(spec["revision"] == (read(ASSETS / "phase3_native_source_lock.json")
            ["revisions"][profile] if profile == "wan_animate2" else profiles()[profile]["revision"]),
            "wrong source revision")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp)
        output = work / "out"
        output.mkdir()
        job = work / "diagnostic.json"
        write_once(job, dict(profile=profile, dependency_lock=lock, scope=spec["scope"],
                              parent={k: os.readlink("/proc/self/ns/" + k)
                                      for k in ("user", "mnt", "net", "pid")},
                              interpreter=iso.runtime_identity(receipt, "")["interpreter"]))
        cmd = iso.isolation_command(job, output, DEV, runtime=receipt,
                worker="native_local_worker", source=(source, files))
        check_command(cmd)
        child = (HERE / "device_check.py").read_text()
        raw = invoke(cmd[:-3] + ["-c", child, cmd[-1]], iso.environment(gpu=True), work)
        require(not list(output.iterdir()), "unexpected diagnostic writes")
        result = json.loads(raw, object_pairs_hook=unique)
        require(result["profile"] == profile and result["device_count"] == 1
                and result["cuda_allocation"] is True and result["source_import"] is True,
                "missing CUDA evidence")
        return result


def run(args):
    if args.stage == "plan":
        return matrix()
    os.umask(0o077)
    identity = host()
    sys.path.insert(0, str(ROOT))
    from redpad_pipeline import worker_isolation as iso
    identity["studio"] = iso.source_digest()
    if args.stage == "inventory":
        return identity
    folder = args.state
    require(folder is not None, "private state directory required")
    private(folder, True)
    stamp = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    base = folder / ("boundary-" + stamp + ".json")
    if args.stage == "boundary":
        require(not base.exists(), "boundary already recorded")
        require(Path(sys.base_prefix).resolve() not in map(Path, ("/", "/usr", "/usr/local"))
                and sys.prefix == sys.base_prefix, "dedicated standalone controller required")
        write_once(base.with_suffix(".started"), identity)
        raw = invoke([sys.executable, "-I", "-B", str(PROBE)], ENV, folder)
        boundary_ok(raw)
        result = dict(host=identity, checks=16, log_sha256=hashlib.sha256(raw.encode()).hexdigest())
        write_once(base, result)
        return result
    private(base)
    previous = read(base)
    require(previous["host"] == identity and previous["checks"] == 16, "new boundary required")
    device = gpu()
    if args.stage == "device":
        return dict(device=device, plan={k: capacity(device, profiles()[k]) for k in TARGETS})
    require(args.spec and args.sha256 and args.profile, "reviewed spec, digest and profile required")
    spec = pinned(args.spec, args.sha256)
    require(set(spec) == {"runtime", "source_root", "source_files", "revision", "host",
                          "gpu_hash", "driver", "scope", "nodes"} and spec["scope"] == "model-free-import"
            and spec["host"] == identity and spec["driver"] == device["driver"]
            and spec["gpu_hash"] == device["gpu_hash"] and spec["nodes"] == device["nodes"], "reviewed hardware or scope mismatch")
    key = args.profile + "-" + stamp + "-" + args.sha256
    require(not (folder / (key + ".json")).exists(), "diagnostic already recorded")
    write_once(folder / (key + ".started"), dict(host=identity, spec=args.sha256))
    evidence = diagnostic(args.profile, spec, folder, iso)
    require(host() == {k: v for k, v in identity.items() if k != "studio"}
            and iso.source_digest() == identity["studio"], "host changed")
    require(all(Path(name).stat().st_rdev == device["nodes"][name] for name in DEV),
            "device nodes changed")
    result = dict(host=identity, device=device, spec=args.sha256, evidence=evidence,
                  capacity=capacity(device, profiles()[args.profile]), **CLOSED)
    write_once(folder / (key + ".json"), result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["plan", "inventory", "boundary", "device", "cuda"])
    parser.add_argument("--state", type=Path)
    parser.add_argument("--profile", choices=TARGETS)
    parser.add_argument("--spec", type=Path)
    parser.add_argument("--sha256")
    try:
        print(json.dumps(dict(result=run(parser.parse_args()), **CLOSED), indent=2))
    except Exception as exc:
        print("BLOCKED", type(exc).__name__, str(exc) if type(exc) is ValueError else
              "inspect the private workstation setup before proceeding", file=sys.stderr)
        sys.exit(2)
