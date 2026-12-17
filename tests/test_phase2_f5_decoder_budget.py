"""New one-shot software policy tests only; never model calls or audio evidence."""
import copy
import json
from pathlib import Path
import tempfile
from concurrent.futures import ThreadPoolExecutor
import unittest

from experiments.phase2_f5_decoder_budget import (
    AUTHORIZATION_ID, SCOPE, DecoderGateError, authorization_fingerprint,
    blocked_gates, reserve_once,
)


class DecoderBudgetTests(unittest.TestCase):
    def setUp(self):
        self.auth = {'id': AUTHORIZATION_ID, 'approved': True,
                     'scope': copy.deepcopy(SCOPE), 'evidence': 'AUTHORED UNIT FIXTURE'}
        self.observed = {'same_boot': True, 'source_matches': True, 'bwrap_present': True,
                         'checkpoint_candidates': [{'exists': True, 'bytes': SCOPE['bytes'], 'symlink': False}]}
        self.gates = {'current_checkpoint_integrity_verified': True,
                      'exact_runtime_security_verified': True,
                      'applicable_research_component_rights_pass': True}

    def test_scope_cannot_increase_budget_download_gpu_or_resource_limits(self):
        for field, value in [('max_forward_calls', 2), ('new_checkpoint_downloads', True),
                             ('gpu', True), ('memory_bytes', 8*1024**3),
                             ('wall_seconds', 181), ('automatic_retries', 1),
                             ('mel_shape', [True, 100, 97])]:
            candidate = copy.deepcopy(self.auth); candidate['scope'][field] = value
            with self.subTest(field=field), self.assertRaises(DecoderGateError):
                authorization_fingerprint(candidate)

    def test_historical_447_pass_cannot_authorize_missing_checkpoint(self):
        self.observed['checkpoint_candidates'] = []
        self.observed['historical_tensor_result'] = 'PASS_TENSOR_ONLY'
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(DecoderGateError, 'CHECKPOINT_MISSING'):
                reserve_once(tmp, self.auth, self.observed, self.gates)
            self.assertFalse((Path(tmp)/'reservation.json').exists())

    def test_security_integrity_rights_and_prior_attempt_remain_separate(self):
        for key in self.gates:
            changed = dict(self.gates, **{key:False})
            self.assertTrue(blocked_gates(self.auth, self.observed, changed))
        self.observed['same_boot'] = False
        self.assertIn('CURRENT_BOOT_SOURCE_OR_RUNTIME_SECURITY_NOT_VERIFIED',
                      blocked_gates(self.auth, self.observed, self.gates))
        self.observed['same_boot'] = True
        self.observed['prior_decoder_receipts'] = {'reservation.json':{'status':'RESERVED'}}
        self.assertIn('PRIOR_DECODER_ATTEMPT_MUST_BE_RECOVERED',
                      blocked_gates(self.auth, self.observed, self.gates))

    def test_two_concurrent_controllers_can_reserve_only_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            def attempt(_):
                try: return str(reserve_once(tmp, self.auth, self.observed, self.gates))
                except DecoderGateError: return None
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(attempt, range(2)))
            self.assertEqual(sum(x is not None for x in results), 1)
            record = json.loads((Path(tmp)/'reservation.json').read_text())
            self.assertEqual(record['reserved_calls'], 1)
            self.assertEqual(record['actual_forward_result'], 'NOT_ESTABLISHED')
            self.assertFalse(record['production_authority'])

    def test_interrupted_reservation_is_not_reset_or_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = reserve_once(tmp, self.auth, self.observed, self.gates)
            original = target.read_bytes()
            with self.assertRaisesRegex(DecoderGateError, 'recover'):
                reserve_once(tmp, self.auth, self.observed, self.gates)
            self.assertEqual(target.read_bytes(), original)
