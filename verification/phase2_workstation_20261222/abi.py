"""Inventory only the named trusted system ABI paths. Does not execute them."""
import argparse
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workstation as w
sys.path.insert(0, str(w.ROOT))
from redpad_pipeline.worker_isolation import SYSTEM_LIBRARY, SYSTEM_TOOLS, system_component


def inventory(labels):
    result = {}
    for label in labels:
        w.require(label not in result and (SYSTEM_LIBRARY.fullmatch(label) or label in SYSTEM_TOOLS),
                  "duplicate or disallowed ABI name")
        path = Path(label).resolve(strict=True)
        w.require((SYSTEM_LIBRARY.fullmatch(str(path)) or str(path) in SYSTEM_TOOLS) and
                  path.is_file() and path.stat().st_uid == 0 and not path.stat().st_mode & 0o022,
                  "untrusted ABI target")
        result[label] = {"bytes": path.stat().st_size, "sha256": w.digest(path)}
        system_component(label, result[label])
    w.require(any(Path(label).name.startswith("libcuda.so.") for label in result),
              "missing CUDA driver SONAME")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("allowlist", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    w.private(args.allowlist)
    w.private(args.destination.parent, True)
    w.write_once(args.destination, inventory(args.allowlist.read_text().splitlines()))
    print("Unapproved ABI inventory created")
