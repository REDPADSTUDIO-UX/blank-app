"""New metadata/fork fail-closed tests; no Torch, gated code or inference."""
import copy
import io
import json
from pathlib import Path
import unittest
import zipfile
from experiments.phase2_f5_metadata_contract import inspect_metadata,require_trained_acceptance
from experiments.phase2_vocos_mel_package import build,VERSION

ROOT=Path(__file__).resolve().parents[1]

class F5FinalContractTests(unittest.TestCase):
    def setUp(self):
        self.metadata=json.loads((ROOT/'verification/phase2_final_two_20261122/indicf5-checkpoint-metadata.json').read_text())
        self.architecture=json.loads((ROOT/'verification/phase2_host_resolution_20261122/vocos-meta-key-shapes.json').read_text())

    def test_checkpoint_identity_cannot_be_inferred_from_matching_shapes(self):
        for key,value in (('revision','0'*40),('sha256','0'*64),('bytes',1)):
            x=copy.deepcopy(self.metadata);x[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):inspect_metadata(x,self.architecture)

    def test_incomplete_and_wrong_precision_metadata_are_rejected(self):
        x=copy.deepcopy(self.metadata);x['tensors'].pop(next(iter(x['tensors'])))
        with self.assertRaises(ValueError):inspect_metadata(x,self.architecture)
        x=copy.deepcopy(self.metadata);next(iter(x['tensors'].values()))['dtype']='BF16'
        with self.assertRaises(ValueError):inspect_metadata(x,self.architecture)

    def test_changed_decoder_shape_and_mixed_prefix_rejected(self):
        x=copy.deepcopy(self.metadata);x['tensors']['vocoder._orig_mod.head.out.weight']['shape']=[1024,512]
        with self.assertRaises(ValueError):inspect_metadata(x,self.architecture)
        x=copy.deepcopy(self.metadata);x['tensors']['vocoder.head.out.weight']=x['tensors'].pop('vocoder._orig_mod.head.out.weight')
        with self.assertRaises(ValueError):inspect_metadata(x,self.architecture)

    def test_successful_metadata_cannot_authorize_trained_or_commercial_runtime(self):
        report=inspect_metadata(self.metadata,self.architecture)
        self.assertTrue(report['all_83_vocoder_keys_and_shapes_match'])
        self.assertFalse(report['checkpoint_payload_verified'])
        with self.assertRaises(ValueError):require_trained_acceptance(report)

    def test_distinct_mit_fork_has_no_encodec_or_automatic_loader(self):
        base=ROOT/'verification/phase2_final_three_20261122'
        raw=build((base/'vocos_mel_candidate.py.txt').read_bytes(),(base/'public-vocos-source/LICENSE').read_bytes())
        with zipfile.ZipFile(io.BytesIO(raw)) as wheel:
            metadata=wheel.read('vocos-'+VERSION+'.dist-info/METADATA').decode()
            self.assertIn('Version: 0.1.0+redpad.mel1',metadata)
            self.assertNotIn('encodec',metadata.lower())
            self.assertNotIn('from_pretrained',wheel.read('vocos/_redpad_mel.py').decode())
            self.assertIn(b'Charactr Inc.',wheel.read('vocos-'+VERSION+'.dist-info/LICENSE'))

    def test_changed_candidate_and_missing_attribution_cannot_be_packaged(self):
        base=ROOT/'verification/phase2_final_three_20261122';source=(base/'vocos_mel_candidate.py.txt').read_bytes();license=(base/'public-vocos-source/LICENSE').read_bytes()
        with self.assertRaises(ValueError):build(source+b' ',license)
        with self.assertRaises(ValueError):build(source,b'')

if __name__=='__main__':unittest.main()
