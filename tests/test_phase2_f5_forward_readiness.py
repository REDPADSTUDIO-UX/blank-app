"""Model-free guard fixtures: no trained state, CUDA or forward execution."""
import unittest
from types import SimpleNamespace
from redpad_pipeline.agents import AgentError
from redpad_pipeline.native_voice_worker import require_f5_forward_ready


class ForwardReadinessTests(unittest.TestCase):
    def model(self,*,meta=False,device='cuda',index=0,dtype='F32',training=False,missing=False):
        tensor=lambda **kw:SimpleNamespace(is_meta=False,device=SimpleNamespace(type=device,index=index),dtype=dtype,**kw)
        p=tensor();a=tensor();b=tensor();b.is_meta=meta
        buffers=[('ema_model.mel_spec.dummy',a),('ema_model.transformer.text_embed.freqs_cis',b)]
        return SimpleNamespace(training=training,named_parameters=lambda:[('ema_model.transformer.weight',p)],
            named_buffers=lambda:buffers[:1] if missing else buffers)
    def test_loaded_state_with_unmaterialized_transient_buffer_is_rejected(self):
        with self.assertRaisesRegex(AgentError,'materialized'):
            require_f5_forward_ready(SimpleNamespace(float32='F32'),self.model(meta=True))
    def test_cpu_and_other_device_cannot_be_silent_fallback(self):
        for device,index in [('cpu',None),('cuda',1)]:
            with self.subTest(device=device,index=index),self.assertRaises(AgentError):
                require_f5_forward_ready(SimpleNamespace(float32='F32'),self.model(device=device,index=index))
    def test_precision_training_or_missing_buffer_cannot_pass(self):
        for kw in ({'dtype':'BF16'},{'training':True},{'missing':True}):
            with self.subTest(kw=kw),self.assertRaises(AgentError):
                require_f5_forward_ready(SimpleNamespace(float32='F32'),self.model(**kw))
    def test_only_materialized_eval_fp32_fixture_passes_guard_without_forward(self):
        self.assertIsNone(require_f5_forward_ready(SimpleNamespace(float32='F32'),self.model()))


if __name__=='__main__':unittest.main()
