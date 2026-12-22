"""New intake integration fixtures only: authored signal, no real consent/model."""
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import wave
from unittest.mock import patch

from experiments.phase2_f5_owner_reference import register
from redpad_pipeline.agents import AgentError,AgentStore
from redpad_pipeline.voice_consent import VoiceConsents


class OwnerReferenceIntakeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.root=self.base/'private-research';self.audio=self.base/'authored-signal.wav'
        b=io.BytesIO()
        with wave.open(b,'wb') as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(b'\x50\0'*144000)
        self.audio.write_bytes(b.getvalue());self.sha=hashlib.sha256(b.getvalue()).hexdigest()
        self.declaration={'speaker_declares_own_voice':True,'one_private_research_tts_job':True,
            'publication_or_commercial_permission':False,'transcript_supplied_by_owner':True,
            'source':'AUTHORED UNIT DECLARATION FIXTURE, NO HUMAN OR GENERATED SPEECH'}
        for target in ('redpad_pipeline.native_execution.NativeExecution.run','socket.socket','subprocess.Popen'):
            p=patch(target,side_effect=AssertionError('NO MODEL, NETWORK OR PROCESS ALLOWED'));p.start();self.addCleanup(p.stop)
    def ingest(self,**changes):
        kw={'expected_sha256':self.sha,'transcript':'ম্যানুয়াল পরীক্ষার লেখা','declaration':self.declaration};kw.update(changes)
        return register(self.root,self.audio,**kw)

    def test_real_existing_reference_consent_and_preparation_apis_are_idempotent(self):
        record=self.ingest();again=self.ingest()
        self.assertEqual(record,again)
        store=AgentStore(self.root/'agent_control.sqlite3')
        with store.tx() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM tasks').fetchone()[0],1)
            self.assertEqual(db.execute('SELECT count(*) FROM voice_consent_reviews').fetchone()[0],1)
        self.assertFalse(record['inference_executed']);self.assertFalse(record['listening_acceptance'])
        self.assertFalse(record['consent_check']['legal_authenticity_verified'])

    def test_owner_declaration_cannot_be_inferred_or_truthy(self):
        for value in (False,1,'yes'):
            altered={**self.declaration,'speaker_declares_own_voice':value}
            with self.assertRaises(AgentError):self.ingest(declaration=altered)
        self.assertFalse(self.root.exists())

    def test_unfilled_confirmation_templates_cannot_create_consent(self):
        # A checked human declaration must not turn a pasted form instruction
        # into a voice transcript, database record or prepared model request.
        for transcript in (
            '[এখানে ৫.২০ সেকেন্ডের অডিওতে বলা কথাগুলো লিখুন]',
            '  [মালিক পূরণ করবেন]  ',
        ):
            with self.subTest(transcript=transcript):
                with self.assertRaisesRegex(AgentError,'[Pp]laceholder'):
                    self.ingest(transcript=transcript)
                self.assertFalse(self.root.exists())

    def test_wrong_bytes_and_changed_transcript_do_not_rewrite_identity(self):
        with self.assertRaises(AgentError):self.ingest(expected_sha256='0'*64)
        record=self.ingest();before=(self.root/'owner-reference-registration.json').read_bytes()
        with self.assertRaises(AgentError):self.ingest(transcript='বদলে যাওয়া লেখা')
        self.assertEqual((self.root/'owner-reference-registration.json').read_bytes(),before)
        self.assertEqual(record['task_revision'],0)

    def test_revoked_consent_cannot_be_restored_by_repeating_intake(self):
        record=self.ingest();store=AgentStore(self.root/'agent_control.sqlite3')
        VoiceConsents(store).revoke(record['consent_id'],'UNIT','UNIT revoked fixture',confirmed=True)
        with self.assertRaises(AgentError):self.ingest()

    def test_reference_version_change_invalidates_registered_consent(self):
        from redpad_pipeline.producer_references import References
        record=self.ingest();store=AgentStore(self.root/'agent_control.sqlite3');refs=References(store)
        pin=record['audio_reference']
        refs.update(pin['id'],pin['version'],notes='Changed authored fixture source',confirm_invalidation=True)
        with self.assertRaises(AgentError):self.ingest()

    def test_archived_cut_reference_blocks_consent_and_prepared_request(self):
        from redpad_pipeline.producer_references import References
        from redpad_pipeline.shared_model_services import SharedServices
        record=self.ingest();store=AgentStore(self.root/'agent_control.sqlite3')
        refs=References(store);pin=record['audio_reference']
        refs.update(pin['id'],pin['version'],archived=True,
            notes='Owner reports cut ending; fixture rejected',confirm_invalidation=True)
        with self.assertRaises(AgentError):self.ingest()
        with self.assertRaises(AgentError):
            SharedServices(store).prepared_offline_request(record['prepared_id'])
        self.assertFalse(record['tts_job_reserved'])
        self.assertFalse(record['inference_executed'])

    def test_no_symlink_or_nonprivate_project_can_receive_voice(self):
        self.root.mkdir(mode=0o755)
        with self.assertRaises(AgentError):self.ingest()
        self.root.chmod(0o700)
        alias=self.base/'alias.wav';alias.symlink_to(self.audio)
        with self.assertRaises(AgentError):register(self.root,alias,expected_sha256=self.sha,
            transcript='পরীক্ষার লেখা',declaration=self.declaration)


if __name__=='__main__':unittest.main()
