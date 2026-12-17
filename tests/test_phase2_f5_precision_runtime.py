"""New precision/dependency regression fixtures; no Torch, weights or inference."""
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from redpad_pipeline.agents import AgentError
from redpad_pipeline.native_voice_worker import build_selected_f5, run


class F5PrecisionRuntimeTests(unittest.TestCase):
    def attempt(self, dtype):
        calls = []
        class Module:
            def load_state_dict(self, state, strict):
                calls.append(('load', state, strict))
            def to(self, **kwargs):
                calls.append(('device', kwargs))
                return self
            def eval(self):
                return self
        class Tensor:
            def __init__(self): self.dtype = dtype
            def numel(self): return 1
        torch = SimpleNamespace(nn=SimpleNamespace(Module=Module), Tensor=Tensor,
                                float32='F32', isfinite=lambda _: SimpleNamespace(all=lambda: True))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'checkpoints').mkdir()
            (root/'checkpoints/vocab.txt').write_text(' \nব\nা\nং\nল\n')
            (root/'model.safetensors').write_text('AUTHORED PLACEHOLDER, NEVER PARSED')
            state = {'ema_model._orig_mod.w': Tensor(), 'vocoder._orig_mod.w': Tensor()}
            try:
                build_selected_f5(torch, lambda **_: object(), lambda **_: object(),
                                  object(), root, lambda *_, **__: state)
            except AgentError:
                self.assertEqual(calls, [], 'No strict load/device move after precision failure')
                raise
        return calls

    def test_non_fp32_cannot_silently_cast_during_strict_load(self):
        for dtype in ('F16', 'BF16', 'I64', None):
            with self.subTest(dtype=dtype), self.assertRaisesRegex(AgentError, 'FP32'):
                self.attempt(dtype)

    def test_fp32_preserves_strict_mapping_and_existing_device_contract(self):
        calls = self.attempt('F32')
        self.assertEqual(set(calls[0][1]), {'ema_model.w', 'vocoder.w'})
        self.assertIs(calls[0][2], True)
        self.assertEqual(calls[1], ('device', {'dtype': 'F32', 'device': 'cuda'}))

    def test_stock_unknown_or_missing_vocos_runtime_is_rejected(self):
        from redpad_pipeline.native_voice_worker import require_f5_mel_runtime
        for versions in ({}, {'vocos':'0.1.0'}, {'vocos':'0.1.0+other'}, {'vocos':'0.2.0'}):
            with self.subTest(versions=versions), self.assertRaisesRegex(AgentError, 'mel-only'):
                require_f5_mel_runtime(versions)

    def test_encodec_distribution_cannot_enter_selected_f5_runtime(self):
        from redpad_pipeline.native_voice_worker import require_f5_mel_runtime
        with self.assertRaisesRegex(AgentError, 'Encodec'):
            require_f5_mel_runtime({'vocos':'0.1.0+redpad.mel1', 'encodec':'0.1.1'})

    def test_exact_mel_runtime_check_has_no_inference_or_license_approval(self):
        from redpad_pipeline.native_voice_worker import require_f5_mel_runtime
        self.assertIsNone(require_f5_mel_runtime({'vocos':'0.1.0+redpad.mel1'}))

    def test_runtime_guard_runs_before_heavy_imports(self):
        import builtins
        original = builtins.__import__
        def guarded(name, *args, **kwargs):
            if name.split('.')[0] in ('torch', 'vocos', 'soundfile', 'numpy'):
                raise AssertionError('Heavy import before model-free dependency guard')
            return original(name, *args, **kwargs)
        with patch('redpad_pipeline.voice_native_contracts.require_voice_job'), \
             patch('redpad_pipeline.native_voice_worker.require_f5_mel_runtime', side_effect=AgentError('unit guard')), \
             patch('builtins.__import__', side_effect=guarded):
            with self.assertRaisesRegex(AgentError, 'unit guard'):
                run({'profile':'indicf5'})
