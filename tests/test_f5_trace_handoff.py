"""New metadata handoff checks only, never generated/audio acceptance evidence."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import unicodedata

from redpad_pipeline.agents import AgentError
from redpad_pipeline.voice_native_contracts import f5_evidence_sidecars


class TraceHandoffTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.request={'text':'আজ বিকেলে যাব।','reference_transcript':'আমি অপেক্ষা করছি।'}
        sha=lambda x:hashlib.sha256(x.encode()).hexdigest()
        self.trace={'original_target_sha256':sha(self.request['text']),
          'normalized_target_sha256':sha(unicodedata.normalize('NFC',self.request['text'])),
          'consent_transcript_sha256':sha(self.request['reference_transcript']),
          'unknown_token_fallback_used':False,'pronunciation_or_artistic_quality_verified':False}
        # Deliberately not a WAV: this suite checks hash handoff only. Actual
        # WAV validity is checked separately by the existing native supervisor.
        fixture=b'AUTHORED METADATA FIXTURE; NOT AUDIO OR MODEL OUTPUT'
        (self.root/'voice.wav').write_bytes(fixture)
        self.qc={'wav_sha256':hashlib.sha256(fixture).hexdigest(),
          'listening_reviewed':False,'speaker_verified':False,'artistic_accepted':False,'audio_rewritten':False}
        self.save()

    def save(self):
        (self.root/'text-preparation.json').write_text(json.dumps(self.trace))
        (self.root/'audio-qc.json').write_text(json.dumps(self.qc))

    def test_original_identity_and_both_receipts_preserved(self):
        declared=f5_evidence_sidecars(self.root,self.request)
        self.assertEqual(set(declared),{'text_preparation','audio_qc'})
        self.assertEqual(f5_evidence_sidecars(self.root,self.request,declared),declared)
        with self.assertRaises(AgentError):f5_evidence_sidecars(self.root,{**self.request,'reference_transcript':'পরিবর্তিত'},declared)

    def test_modified_missing_or_escaped_sidecars_cannot_cross_handoff(self):
        declared=f5_evidence_sidecars(self.root,self.request)
        self.trace['extra_fixture_note']='changed after return';self.save()
        with self.assertRaises(AgentError):f5_evidence_sidecars(self.root,self.request,declared)
        (self.root/'audio-qc.json').unlink()
        with self.assertRaises(AgentError):f5_evidence_sidecars(self.root,self.request,declared)
        self.save();declared['audio_qc']['path']='../audio-qc.json'
        with self.assertRaises(AgentError):f5_evidence_sidecars(self.root,self.request,declared)

    def test_audio_tampering_and_automatic_acceptance_are_rejected(self):
        declared=f5_evidence_sidecars(self.root,self.request)
        (self.root/'voice.wav').write_bytes(b'changed authored fixture')
        with self.assertRaises(AgentError):f5_evidence_sidecars(self.root,self.request,declared)
        self.qc['wav_sha256']=hashlib.sha256((self.root/'voice.wav').read_bytes()).hexdigest()
        self.qc['artistic_accepted']=True;self.save()
        with self.assertRaises(AgentError):f5_evidence_sidecars(self.root,self.request)
