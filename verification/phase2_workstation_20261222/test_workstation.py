"""Only tests the new offline diagnostics with synthetic metadata."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare
import workstation as w
sys.path.insert(0, str(w.ROOT))

ROW = "0, RTX 4090, 555.22.01, GPU-00000000-0000-0000-0000-000000000000, 24564, 23000"


class TestDiagnostics(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.file = self.root / "candidate"
        self.file.write_text("{}")
        self.file.chmod(0o600)

    def test_command_assembly_only(self):
        from unittest.mock import patch
        from redpad_pipeline import worker_isolation as iso
        runtime = self.root / "runtime"
        output = self.root / "output"
        runtime.mkdir()
        output.mkdir()
        job = self.root / "diagnostic.json"
        job.write_text("{}")
        with patch.object(iso, "worker_source_files", return_value=[]), patch.object(
                Path, "is_file", return_value=True):
            cmd = iso.isolation_command(job, output, w.DEV, worker="native_local_worker",
                    runtime={"prefix": str(runtime), "interpreter": str(runtime / "bin/python3"),
                             "system_files": {}})
        w.check_command(cmd)
        for flag in ("--die-with-parent", "--unshare-net", "ALL", "/dev/nvidia0"):
            with self.assertRaises(ValueError):
                w.check_command(["unexpected" if word == flag else word for word in cmd])

    def test_abi_deny(self):
        import abi
        for case in ([], ["/tmp/libcuda.so.1"], ["/etc/passwd"]):
            with self.assertRaises(ValueError):
                abi.inventory(case)

    def test_worker_namespace(self):
        import subprocess
        proc = subprocess.run([sys.executable, "-I", "-B", str(w.HERE / "device_check.py")],
                              capture_output=True, timeout=5)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn(b"diagnostic condition failed", proc.stderr)

    def test_registry(self):
        plan = {x["id"]: x for x in w.matrix()}
        self.assertEqual(len(plan), 18)
        self.assertEqual(plan["wan_animate2"]["weight_bytes"], 32789901704)
        self.assertEqual(plan["wan_animate2"]["vram_gib"], 80)
        self.assertEqual(plan["indicf5"]["vram_gib"], 8)
        self.assertTrue(all(row["dependencies"] for row in plan.values()))

    def test_planning_only(self):
        gpu = dict(w.parse_gpu(ROW), available_bytes=160 * 2**30)
        self.assertNotIn("uuid", gpu)
        self.assertTrue(w.capacity(gpu, w.profiles()["wan_animate2"])["planning_blockers"])
        self.assertFalse(w.capacity(gpu, w.profiles()["indicf5"])["planning_blockers"])
        gpu.update(total_mib=81920, free_mib=73728)
        self.assertFalse(w.capacity(gpu, w.profiles()["wan_animate2"])["planning_blockers"])
        gpu["free_mib"] -= 1
        self.assertTrue(w.capacity(gpu, w.profiles()["wan_animate2"])["planning_blockers"])
        self.assertFalse(any(w.CLOSED.values()))

    def test_no_partial_or_multiple_devices(self):
        for value in ("", ROW + "\n" + ROW, ROW.replace("23000", "N/A"),
                      ROW.replace("23000", "25000"), ROW.replace("0,", "2,", 1)):
            with self.assertRaises(ValueError):
                w.parse_gpu(value)

    def test_invalid_pin(self):
        pin = w.digest(self.file)
        self.assertEqual(w.pinned(self.file, pin), {})
        self.file.write_text('{"x":1,"x":2}')
        with self.assertRaises(ValueError):
            w.pinned(self.file, pin)
        with self.assertRaises(ValueError):
            w.pinned(self.file, w.digest(self.file))

    def test_unsafe_mode(self):
        self.file.chmod(0o644)
        with self.assertRaises(ValueError):
            w.private(self.file)

    def test_no_link(self):
        (self.root / "alias").symlink_to(self.file)
        with self.assertRaises(ValueError):
            prepare.manifest(self.root)

    def test_no_hardlink(self):
        (self.root / "alias").hardlink_to(self.file)
        with self.assertRaises(ValueError):
            prepare.manifest(self.root)

    def test_no_replay(self):
        with self.assertRaises(FileExistsError):
            w.write_once(self.file, {"new": True})
        self.assertEqual(self.file.read_text(), "{}")

    def test_missing_pins(self):
        for profile in w.TARGETS:
            with self.assertRaises(ValueError):
                w.verify_source(profile, self.root, {})

    def test_metadata(self):
        entry = self.root / "lib/python3.11/site-packages/example-1.dist-info/METADATA"
        entry.parent.mkdir(parents=True)
        entry.write_text("Name: Demo_Pkg\nVersion: 1.2.3\n")
        self.assertEqual(prepare.distributions(self.root, prepare.manifest(self.root)),
                         {"demo-pkg": "1.2.3"})

    def test_boundary_parser(self):
        labels = ["PASS A private read and enumeration", "PASS B read-only input",
                  "PASS C writable output boundary", "PASS D network namespace and host loopback denied",
                  "PASS E timeout", "PASS E cancel", "PASS E controller_loss"]
        rows = labels * 2 + ["PASS F synthetic launch boundary: " + k
                             for k in ("native_local_worker", "shared_model_worker")]
        w.boundary_ok("\n".join(rows))
        for bad in (rows[:-1], rows + [rows[-1]], [rows[0]] * 16):
            with self.assertRaises(ValueError):
                w.boundary_ok("\n".join(bad))


if __name__ == "__main__":
    unittest.main()
