"""New model-independent acceptance safeguards; authored signals are not TTS."""
import hashlib
import math
from pathlib import Path
import tempfile
import unicodedata
import unittest
import wave

from redpad_pipeline.agents import AgentError
from redpad_pipeline.voice_native_contracts import prepare_f5_text,pcm_voice_metrics,f5_vocab


class BengaliTTSPreparationTests(unittest.TestCase):
    target='আজ বিকেলে আমরা নদীর ধারে যাব।'
    reference='আমি বাড়ি থেকে এসেছি'

    def vocab(self,*extra):
        chars=set(unicodedata.normalize('NFC',self.target)+self.reference+'. '+''.join(extra))
        return {char:i for i,char in enumerate(sorted(chars))}

    def prepare(self,text=None,ref=None,**kwargs):
        return prepare_f5_text(self.vocab(),text or self.target,ref or self.reference,
          tokenize=kwargs.get('tokenize',lambda rows:[list(s) for s in rows]),
          chunk_text=kwargs.get('chunk_text',lambda s,**kw:[s]),reference_samples=kwargs.get('samples',120000))

    def test_original_consent_hash_and_punctuation_trace_are_distinct(self):
        row=self.prepare()
        self.assertEqual(row['consent_transcript_sha256'],hashlib.sha256(self.reference.encode()).hexdigest())
        self.assertEqual(row['reference_for_infer_process'],self.reference+'. ')
        self.assertNotEqual(row['consent_transcript_sha256'],row['batch_reference_sha256'])
        self.assertFalse(row['pronunciation_or_artistic_quality_verified'])
        self.assertTrue(row['publisher_signal_processing']['reference_scaled_in_memory_if_below_target'])

    def test_bengali_nfc_is_explicit_and_original_hash_preserved(self):
        original='বাড়ি';normalized=unicodedata.normalize('NFC',original)
        vocab={c:i for i,c in enumerate(sorted(set(normalized+self.reference+'. ')))}
        row=prepare_f5_text(vocab,original,self.reference,tokenize=lambda x:[list(s) for s in x],chunk_text=lambda s,**kw:[s],reference_samples=120000)
        self.assertEqual(row['text'],normalized)
        self.assertEqual(row['original_target_sha256'],hashlib.sha256(original.encode()).hexdigest())
        self.assertEqual(row['batches'][0]['token_count'],len(self.reference+'.  '+normalized))

    def test_unknown_symbol_is_not_silently_replaced_with_space(self):
        with self.assertRaisesRegex(AgentError,'unknown-to-space'):
            self.prepare(text=self.target+'🧪')

    def test_exact_processed_tokens_not_only_raw_text_are_checked(self):
        with self.assertRaises(AgentError):self.prepare(tokenize=lambda rows:[['UNREVIEWED_TOKEN']])

    def test_bad_batch_and_token_callback_results_rejected(self):
        for callback in (lambda s,**kw:[],lambda s,**kw:['']):
            with self.assertRaises(AgentError):self.prepare(chunk_text=callback)
        with self.assertRaises(AgentError):self.prepare(tokenize=lambda rows:'not a token batch')

    def test_control_syntax_and_reference_bounds_fail_before_callbacks(self):
        def forbidden(*a,**kw):raise AssertionError('Callback must not run')
        for args in ({'text':'<|hidden|>'},{'samples':0},{'samples':360001}):
            with self.assertRaises(AgentError):self.prepare(tokenize=forbidden,**args)

    def test_duplicate_vocabulary_indices_cannot_be_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'vocab.txt';p.write_text(' \nব\nা\nং\nল\nব\n')
            with self.assertRaisesRegex(AgentError,'Duplicate'):f5_vocab(p)

    def audio(self,path,samples,rate=24000):
        import array
        with wave.open(str(path),'wb') as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
            raw=array.array('h',samples)
            import sys
            if sys.byteorder!='little':raw.byteswap()
            w.writeframes(raw.tobytes())

    def test_audio_metrics_measure_manual_signal_without_artistic_promotion(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'manual-not-speech.wav';self.audio(p,[1000,-1000]*1200)
            before=p.read_bytes();qc=pcm_voice_metrics(p)
            self.assertEqual(qc['samples'],2400);self.assertAlmostEqual(qc['rms'],1000/32768)
            self.assertEqual(qc['samples_at_pcm_rail'],0);self.assertFalse(qc['artistic_accepted'])
            self.assertEqual(p.read_bytes(),before)

    def test_audio_rails_and_silence_reported_without_normalizing(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'manual-rails.wav';self.audio(p,[32767,-32768]*1200)
            self.assertEqual(pcm_voice_metrics(p)['samples_at_pcm_rail'],2400)
            p=Path(tmp)/'manual-silence.wav';self.audio(p,[0]*2400)
            qc=pcm_voice_metrics(p);self.assertEqual(qc['rms'],0);self.assertIsNone(qc['rms_dbfs'])

    def test_qc_wrong_rate_truncation_and_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'manual.wav';self.audio(p,[1]*2400,rate=48000)
            with self.assertRaises(AgentError):pcm_voice_metrics(p)
            self.audio(p,[1]*2400);p.write_bytes(p.read_bytes()[:-2])
            with self.assertRaises(AgentError):pcm_voice_metrics(p)
            alias=Path(tmp)/'alias.wav';alias.symlink_to(p)
            with self.assertRaises(AgentError):pcm_voice_metrics(alias)

    def test_qc_oversized_file_rejected_before_wave_or_hash_read(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'oversized-authored-fixture.wav'
            with p.open('wb') as f:f.truncate(2*1024*1024+1)
            with patch('redpad_pipeline.voice_native_contracts.wave.open',side_effect=AssertionError('Must reject before reading')):
                with self.assertRaises(AgentError):pcm_voice_metrics(p)
