"""Authored CPU metadata/transport fixtures, never real inference or consent."""
import copy
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import Mock, patch

from experiments.phase2_f5_tts_dispatch import submit_one, validate_prepared_scope, validate_returned_scope
from experiments.phase2_f5_tts_scope import GATES, TTSScopeError

ROOT = Path(__file__).resolve().parents[1]


class ResearchDispatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.root = self.home/'redpad-phase2-private-20261122/f5-bengali-tts-one-job-20261203'
        self.root.mkdir(parents=True,mode=0o700)
        self.store = SimpleNamespace(path=self.root/'authored-fixture.sqlite3')
        auth = json.loads((ROOT/'verification/phase2_completion_20261203/tts-owner-amendment.json').read_text())
        auth['canonical_private_directory'] = str(self.root)
        (self.root/'owner-authorization.json').write_text(json.dumps(auth))
        self.proposal = json.loads((ROOT/'verification/phase2_final_tts_20261203/bounded-bengali-tts-proposal.json').read_text())
        self.prepared = {'profile':'indicf5','original_request':{'text':self.proposal['scope']['target_text'],'seed':1234},
            'native_call_preparation':{'consent':{'explicit_human_review_recorded':True}}}
        self.install = {'profile':'indicf5','repo':'ai4bharat/IndicF5',
            'revision':self.proposal['model']['revision'],'model_files':{'model.safetensors':{
                'bytes':1402789408,'sha256':self.proposal['model']['sha256']}}}
        p=patch('experiments.phase2_f5_tts_dispatch.Path.home',return_value=self.home)
        p.start();self.addCleanup(p.stop)

    def test_missing_real_gates_and_production_store_cannot_reach_native_queue(self):
        with patch('redpad_pipeline.native_execution.NativeExecution') as native:
            for key in ('compatible_cuda_resources_verified','full_ema_and_vocos_research_rights_verified',
                        'current_task_scoped_reference_consent_verified','existing_secure_supervisor_limits_verified'):
                with self.subTest(key=key), self.assertRaises(TTSScopeError):
                    submit_one(self.store,'fixture-prepared','fixture-install',
                        verified_gates={**dict.fromkeys(GATES,True),key:False},devices=['/dev/nvidia0'])
            with self.assertRaises(TTSScopeError):
                submit_one(SimpleNamespace(path=self.home/'outside-project.sqlite3'),'p','i',
                    verified_gates=dict.fromkeys(GATES,True),devices=['/dev/nvidia0'])
            native.assert_not_called()
        self.assertFalse((self.root/'tts-reservation.json').exists())

    def test_exact_prompt_seed_model_and_consent_required(self):
        for key,value in [('text','Different concept'),('seed',0)]:
            altered=copy.deepcopy(self.prepared);altered['original_request'][key]=value
            with self.assertRaises(TTSScopeError):validate_prepared_scope(altered,self.install,self.proposal)
        bad=copy.deepcopy(self.install);bad['revision']='0'*40
        with self.assertRaises(TTSScopeError):validate_prepared_scope(self.prepared,bad,self.proposal)
        bad=copy.deepcopy(self.prepared);bad['native_call_preparation']['consent']={}
        with self.assertRaises(TTSScopeError):validate_prepared_scope(bad,self.install,self.proposal)
        for forged in (1, 'yes'):
            bad=copy.deepcopy(self.prepared)
            bad['native_call_preparation']['consent']['explicit_human_review_recorded']=forged
            with self.assertRaises(TTSScopeError):validate_prepared_scope(bad,self.install,self.proposal)

    def test_existing_native_controller_used_once_failure_never_replenishes_job(self):
        native=Mock();native.installs.get.return_value=self.install
        native.queue.return_value='authored-native-run-id'
        native.run.return_value={'state':'FAILED','software_fixture':False,'result':None}
        with patch('redpad_pipeline.native_execution.NativeExecution',return_value=native), \
             patch('redpad_pipeline.offline_preparation.PreparedRequests') as preparation:
            preparation.return_value.get.return_value=self.prepared
            result=submit_one(self.store,'prepared-fixture','installed-fixture',
                verified_gates=dict.fromkeys(GATES,True),devices=['/dev/nvidia0'])
            self.assertFalse(result['proposal_technical_scope_passed'])
            self.assertTrue(result['independent_review_pending'])
            with self.assertRaises(TTSScopeError):
                submit_one(self.store,'prepared-fixture','installed-fixture',
                    verified_gates=dict.fromkeys(GATES,True),devices=['/dev/nvidia0'])
        native.queue.assert_called_once_with('prepared-fixture','installed-fixture')
        native.run.assert_called_once_with('authored-native-run-id',authorized=True,timeout=180,devices=['/dev/nvidia0'])
        self.assertTrue((self.root/'tts-reservation.json').exists())

    def test_mock_long_audio_or_multiple_chunks_cannot_pass_scope(self):
        result={'state':'RETURNED FOR TECHNICAL REVIEW','software_fixture':False,
            'result':{'inference_completed':True,'profile':'indicf5','model_revision':self.install['revision'],
                      'technical_validation':{'sample_rate':24000,'channels':1,'duration_seconds':3}}}
        validate_returned_scope(result,{'batches':[{'authored_metadata_only':True}]})
        for bad in ([],[{},{}]):
            with self.assertRaises(TTSScopeError):validate_returned_scope(result,{'batches':bad})
        altered=copy.deepcopy(result);altered['software_fixture']=True
        with self.assertRaises(TTSScopeError):validate_returned_scope(altered,{'batches':[{}]})
        for duration in (8.01,float('nan'),True):
            altered=copy.deepcopy(result);altered['result']['technical_validation']['duration_seconds']=duration
            with self.assertRaises(TTSScopeError):validate_returned_scope(altered,{'batches':[{}]})


if __name__ == '__main__':unittest.main()
