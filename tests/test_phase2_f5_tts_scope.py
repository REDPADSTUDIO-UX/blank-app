"""New TTS-job authority checks only. No weights, voice, GPU, or inference."""
from concurrent.futures import ThreadPoolExecutor
import copy
import json
from pathlib import Path
import tempfile
import unittest

from experiments import phase2_f5_tts_scope as scope

ROOT = Path(__file__).resolve().parents[1]


class NewTTSJobScopeTests(unittest.TestCase):
    def setUp(self):
        self.proposal = (ROOT / scope.PROPOSAL).read_bytes()
        self.auth = {'id': scope.AUTHORIZATION_ID, 'approved': True,
            'proposal_sha256': scope.PROPOSAL_SHA256, 'job_ceiling': 1,
            'automatic_retries': 0, 'research_only': True,
            'production_authority': False, 'old_decoder_budget_replenished': False}
        self.gates = dict.fromkeys(scope.GATES, True)  # Authored metadata, not host evidence.
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name); self.directory.chmod(0o700)

    def test_old_decoder_or_scope_expansion_cannot_authorize_tts(self):
        for key, value in [('id', 'indicf5-decoder-20261202-owner-v1'),
                           ('old_decoder_budget_replenished', True),
                           ('job_ceiling', 2), ('job_ceiling', True),
                           ('automatic_retries', 1), ('production_authority', True),
                           ('research_only', False), ('approved', 1)]:
            with self.subTest(key=key, value=value):
                with self.assertRaises(scope.TTSScopeError):
                    scope.reserve_once(self.directory, {**self.auth, key: value}, self.proposal, self.gates)
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_proposal_changes_are_rejected_before_reservation(self):
        changed = json.loads(self.proposal)
        changed['scope']['precision'] = 'BF16'
        with self.assertRaises(scope.TTSScopeError):
            scope.reserve_once(self.directory, self.auth, json.dumps(changed).encode(), self.gates)
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_every_real_gate_is_required_not_truthy(self):
        for gate in scope.GATES:
            for bad in (None, False, 1, 'PASS'):
                with self.subTest(gate=gate, bad=bad):
                    with self.assertRaises(scope.TTSScopeError):
                        scope.reserve_once(self.directory, self.auth, self.proposal, {**self.gates, gate: bad})
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_interrupted_reservation_cannot_be_resubmitted_or_reset_by_status(self):
        path = scope.reserve_once(self.directory, self.auth, self.proposal, self.gates)
        receipt = json.loads(path.read_text())
        self.assertEqual(receipt['status'], 'RESERVED_NOT_PROVEN_EXECUTED')
        self.assertFalse(receipt['production_authority'])
        path.write_text('{"status":"FAILED","reserved_jobs":0}')
        before = path.read_bytes()
        with self.assertRaises(scope.TTSScopeError):
            scope.reserve_once(self.directory, self.auth, self.proposal, self.gates)
        self.assertEqual(path.read_bytes(), before)

    def test_concurrent_requests_cannot_double_reserve(self):
        def attempt(_):
            try:
                scope.reserve_once(self.directory, self.auth, self.proposal, self.gates)
                return 'reserved'
            except scope.TTSScopeError:
                return 'rejected'
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(list(pool.map(attempt, range(2))), ['reserved', 'rejected'])

    def test_nonprivate_directory_and_existing_symlink_rejected(self):
        self.directory.chmod(0o755)
        with self.assertRaises(scope.TTSScopeError):
            scope.reserve_once(self.directory, self.auth, self.proposal, self.gates)
        self.directory.chmod(0o700)
        external = self.directory / 'authored-fixture'; external.write_text('unchanged')
        (self.directory / 'tts-reservation.json').symlink_to(external)
        with self.assertRaises(scope.TTSScopeError):
            scope.reserve_once(self.directory, self.auth, self.proposal, self.gates)
        self.assertEqual(external.read_text(), 'unchanged')

    def test_prior_diagnostic_is_not_read_or_written(self):
        sentinel = self.directory / 'reservation.json'
        sentinel.write_text('{"actual_forward_calls":1,"remaining_calls":0}')
        before = sentinel.read_bytes()
        scope.reserve_once(self.directory, self.auth, self.proposal, self.gates)
        self.assertEqual(sentinel.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
