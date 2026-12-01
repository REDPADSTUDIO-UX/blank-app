"""Receipt-only checks: no imports of Torch, weights, network or model code."""
import json
from pathlib import Path
import tempfile
import unittest

from experiments.phase2_f5_authorized_tensor_runner import (
    current_host, validated_completion, REVISION, SHA256,
)


class F5TensorResumeTests(unittest.TestCase):
    def test_only_exact_complete_payload_receipt_can_prevent_duplicate_execution(self):
        good = dict(status='PASS_TENSOR_ONLY', revision=REVISION,
                    actual_sha256=SHA256, tensor_count=447,
                    groups={'ema_model': 364, 'vocoder': 83},
                    all_keys_shapes_dtypes_match=True, all_values_finite=True)
        self.assertTrue(validated_completion(good))
        for field, value in [('status', 'PREPARING'), ('revision', 'other'),
                             ('actual_sha256', 'other'), ('tensor_count', 446),
                             ('groups', {'vocoder': 447}),
                             ('all_values_finite', False),
                             ('all_keys_shapes_dtypes_match', False)]:
            with self.subTest(field=field):
                self.assertFalse(validated_completion(dict(good, **{field: value})))

    def test_new_boot_cannot_reuse_previous_kernel_or_binding_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            receipt = root / 'host-recovery-authored'
            receipt.mkdir()
            (receipt / 'host-check.json').write_text(json.dumps(
                dict(boot_id='current', kernel_contract='PASS')))
            binding = dict(boot_id='current', status='PASS_RESTORED_CURRENT_BINDING')
            (receipt / 'current-binding.json').write_text(json.dumps(binding))
            self.assertEqual(current_host(root, receipt, 'current'), binding)
            with self.assertRaisesRegex(RuntimeError, 'exact-boot'):
                current_host(root, receipt, 'replacement')
            (receipt / 'current-binding.json').write_text(json.dumps(
                dict(binding, boot_id='stale')))
            with self.assertRaisesRegex(RuntimeError, 'exact-boot'):
                current_host(root, receipt, 'current')

    def test_symlink_and_external_host_receipts_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            real = root / 'host-recovery-real'
            real.mkdir()
            link = root / 'host-recovery-link'
            link.symlink_to(real, target_is_directory=True)
            with self.assertRaisesRegex(RuntimeError, 'private host'):
                current_host(root, link, 'current')
            with self.assertRaisesRegex(RuntimeError, 'private host'):
                current_host(root / 'different', real, 'current')
