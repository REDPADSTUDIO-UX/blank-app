"""Build an unapproved diagnostic spec from a frozen runtime and source only."""
import argparse
from email.parser import BytesParser
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workstation as w


def manifest(root):
    w.require(root.is_absolute() and root.is_dir() and root.resolve() == root and
              root != Path("/") and not root.is_relative_to(w.ROOT), "dedicated tree required")
    files = {}
    for p in root.rglob("*"):
        w.require(not p.is_symlink() and p.name not in {".git", "__pycache__"} and
                  p.suffix != ".pyc" and not p.stat().st_mode & 0o022,
                  "unsafe tree entry or group/world writable")
        if p.is_dir():
            continue
        w.require(p.is_file() and p.stat().st_nlink == 1, "regular unlinked files only")
        files[p.relative_to(root).as_posix()] = dict(bytes=p.stat().st_size, sha256=w.digest(p))
    return files


def distributions(root, files):
    versions = {}
    for name in files:
        if re.fullmatch(r"lib/python3\.\d+/site-packages/[^/]+\.dist-info/METADATA", name):
            metadata = BytesParser().parsebytes((root / name).read_bytes(), headersonly=True)
            key = re.sub(r"[-_.]+", "-", (metadata["Name"] or "").lower())
            w.require(key and metadata["Version"] and key not in versions, "bad package metadata")
            versions[key] = metadata["Version"]
    return versions


def prepare(a):
    os.umask(0o077)
    w.private(a.state, True)
    w.private(a.abi)
    inventory = w.read(a.inventory)
    device = w.read(a.device)["result"]["device"]
    current = w.host()
    sys.path.insert(0, str(w.ROOT))
    from redpad_pipeline import worker_isolation as iso
    current["studio"] = iso.source_digest()
    w.require(current == inventory["result"], "inventory changed")
    prefix = a.python.parent.parent
    files = manifest(prefix)
    abi = w.read(a.abi)
    w.require(isinstance(abi, dict) and any("libcuda.so" in k for k in abi),
              "reviewed system ABI map with CUDA driver required")
    receipt = dict(profile=a.profile, revision=w.profiles()[a.profile]["revision"],
                   prefix=str(prefix), interpreter=str(a.python), files=files, system_files=abi,
                   studio_sha256=current["studio"], dependency_lock=distributions(prefix, files))
    iso.RuntimeBindings.validate(a.profile, receipt)
    source = manifest(a.source)
    w.verify_source(a.profile, a.source, source)
    revision = (w.read(w.ASSETS / "phase3_native_source_lock.json")["revisions"][a.profile]
                if a.profile == "wan_animate2" else receipt["revision"])
    spec = dict(runtime=receipt, source_root=str(a.source), source_files=source,
                host=current, nodes=device["nodes"], driver=device["driver"], gpu_hash=device["gpu_hash"],
                scope="model-free-import", revision=revision)
    path = a.state / (a.profile + ".candidate.json")
    w.write_once(path, spec)
    print("CANDIDATE ONLY. Review every entry independently before use.", path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=w.TARGETS, required=True)
    for arg in ("python", "source", "abi", "inventory", "device", "state"):
        parser.add_argument("--" + arg, type=Path, required=True)
    prepare(parser.parse_args())
