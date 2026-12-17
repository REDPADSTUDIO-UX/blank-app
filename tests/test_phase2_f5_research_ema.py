"""New constructor/research-boundary tests; no model or checkpoint imports."""
import ast
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from redpad_pipeline.native_voice_worker import selected_f5_ema
from redpad_pipeline.voice_native_contracts import F5_DIT, F5_MEL
from experiments.phase2_f5_tts_scope import blocked_gates, GATES, PROPOSAL

ROOT = Path(__file__).resolve().parents[1]


class ResearchEMATests(unittest.TestCase):
    def test_one_constructor_preserves_exact_native_architecture(self):
        calls = {}
        def dit(**kw):
            calls['dit'] = kw
            return 'authored-transformer-placeholder'
        def cfm(**kw):
            calls['cfm'] = kw
            return 'authored-model-placeholder'
        vocab = {' ': 0, 'ব': 1}
        self.assertEqual(selected_f5_ema(cfm, dit, vocab), 'authored-model-placeholder')
        self.assertEqual(calls['dit'], {**F5_DIT, 'text_num_embeds': 2, 'mel_dim': 100})
        self.assertEqual(calls['cfm'], {'transformer': 'authored-transformer-placeholder',
            'mel_spec_kwargs': F5_MEL, 'odeint_kwargs': {'method': 'euler'}, 'vocab_char_map': vocab})

    def test_commercial_clearance_does_not_replace_research_rights(self):
        auth = json.loads((ROOT/'verification/phase2_completion_20261203/tts-owner-amendment.json').read_text())
        gates = dict.fromkeys(GATES, True)
        gates['commercial_production_cleared'] = False
        self.assertEqual(blocked_gates(auth, (ROOT/PROPOSAL).read_bytes(), gates), [])
        gates['full_ema_and_vocos_research_rights_verified'] = False
        gates['commercial_production_cleared'] = True
        self.assertEqual(blocked_gates(auth, (ROOT/PROPOSAL).read_bytes(), gates),
            ['full_ema_and_vocos_research_rights_verified'])

    def test_no_forward_load_worker_has_no_sampling_or_vocoder_entry(self):
        source = (ROOT/'experiments/phase2_f5_ema_load_worker.py').read_text()
        tree = ast.parse(source)
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
        names = {n.func.attr for n in calls if isinstance(n.func, ast.Attribute)}
        self.assertFalse(names & {'forward', 'sample', 'decode', 'infer_process', 'generate', 'to'})
        self.assertIn('load_state_dict', names)
        self.assertIn("prefix = 'ema_model._orig_mod.'", source)
        self.assertNotIn('get_tensor(key) for key in source.keys()', source)
        self.assertNotIn('from vocos', source)


class LoadControllerRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.task = self.home/'redpad-phase2-private-20261122/f5-ema-strict-load-20261203-v2'
        self.task.mkdir(parents=True, mode=0o700)
        self.home_patch = patch('experiments.phase2_f5_ema_load_run.Path.home', return_value=self.home)
        self.home_patch.start(); self.addCleanup(self.home_patch.stop)

    def test_completed_load_is_recovered_without_another_launch(self):
        from experiments.phase2_f5_ema_load_run import main
        receipt = {'status':'PASS','forward_calls':0,'authored_fixture':True}
        target = self.task/'completed.json'; target.write_text(json.dumps(receipt))
        original = target.read_bytes()
        with patch('subprocess.Popen', side_effect=AssertionError('No duplicate launch')), contextlib.redirect_stdout(io.StringIO()) as out:
            main()
        self.assertIn('RECOVER_EXISTING=', out.getvalue())
        self.assertEqual(target.read_bytes(), original)

    def test_unresolved_attempt_blocks_retry_without_releasing_reservation(self):
        from experiments.phase2_f5_ema_load_run import main
        target = self.task/'launch-reservation.json'; target.write_text('{"attempts":1}')
        with patch('subprocess.Popen', side_effect=AssertionError('No retry')), contextlib.redirect_stdout(io.StringIO()) as out:
            main()
        self.assertIn('RECOVER_UNRESOLVED_ATTEMPT_NO_RETRY', out.getvalue())
        self.assertEqual(target.read_text(), '{"attempts":1}')
        self.assertFalse((self.task/'completed.json').exists())

    def test_source_tampering_fails_before_resources_or_checkpoint_access(self):
        from experiments.phase2_f5_ema_load_run import main
        (self.task/'execution-plan.json').write_text(json.dumps({'scripts':{'authored-worker.py':'0'*64}}))
        (self.task/'authored-worker.py').write_text('raise AssertionError("must never execute")')
        with patch('subprocess.Popen', side_effect=AssertionError('No launch')):
            with self.assertRaisesRegex(PermissionError,'code changed'):
                main()
        self.assertFalse((self.task/'launch-reservation.json').exists())


if __name__ == '__main__':
    unittest.main()
