"""New diagnostic scope checks only; no torch, weights, waveform or network."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from experiments.phase2_f5_decoder_research_run import validate_research_rights, checkpoint_unchanged


class ResearchScopeTests(unittest.TestCase):
    def setUp(self):
        self.rights = json.loads((Path(__file__).resolve().parents[1] / 'verification/phase2_indicf5_research_rights_20261202/research-rights-review-v1.json').read_text())

    def test_research_does_not_require_or_grant_production(self):
        validate_research_rights(self.rights)
        altered = copy.deepcopy(self.rights)
        altered['commercial_production_cleared'] = True
        with self.assertRaises(RuntimeError):
            validate_research_rights(altered)

    def test_ema_voice_retry_and_scope_drift_rejected(self):
        for key, value in [('ema_tensors', 364), ('real_voice', True), ('max_forward_calls', 2), ('commercial_use', True), ('synthetic_mel_shape', [1, 100, 256])]:
            with self.subTest(key=key):
                altered = copy.deepcopy(self.rights)
                altered['scope'][key] = value
                with self.assertRaises(RuntimeError):
                    validate_research_rights(altered)

    def test_changed_payload_cannot_reuse_old_digest_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'authored-fixture.txt'
            path.write_bytes(b'not a model')
            path.chmod(0o400)
            stat = path.stat()
            receipt = {'bytes': stat.st_size, 'inode': stat.st_ino, 'mtime_ns': stat.st_mtime_ns}
            checkpoint_unchanged(path, receipt)
            for key in receipt:
                changed = {**receipt, key: receipt[key] + 1}
                with self.assertRaises(RuntimeError):
                    checkpoint_unchanged(path, changed)
            path.chmod(0o600)
            with self.assertRaises(RuntimeError):
                checkpoint_unchanged(path, receipt)

    def test_symlink_payload_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / 'original.txt'
            original.write_bytes(b'authored fixture')
            alias = Path(directory) / 'alias.txt'
            alias.symlink_to(original)
            with self.assertRaises(RuntimeError):
                checkpoint_unchanged(alias, {})
