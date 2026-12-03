"""Metadata-only CPU checks; no checkpoint, network or model execution."""
import json
import re
import unittest
from pathlib import Path
from unittest.mock import patch

from redpad_pipeline.agents import AgentError
from redpad_pipeline.native_local_bundle import verify_ltx_auxiliary
from redpad_pipeline.offline_specialist_preparation import LTX_AUXILIARY


class LTXPublisherIntegrityTests(unittest.TestCase):
    def setUp(self):
        path=Path(__file__).resolve().parents[1]/'verification/phase2_blocker_resolution_20261201/ltx-authoritative-integrity.json'
        self.receipt=json.loads(path.read_text())

    def test_authenticated_pointer_matches_exact_registry_tuple(self):
        r=self.receipt
        match=re.fullmatch(r'version https://git-lfs.github.com/spec/v1\noid sha256:([0-9a-f]{64})\nsize ([0-9]+)\n',r['pointer_text'])
        self.assertIsNotNone(match)
        self.assertEqual(len(r['pointer_text'].encode('utf-8')),r['pointer_text_bytes'])
        self.assertEqual((match[1],int(match[2])),(r['sha256'],r['bytes']))
        for field in ('repo','revision','path','sha256','bytes'):
            self.assertEqual(r[field],LTX_AUXILIARY[field])
        self.assertEqual(r['pointer_url'],'https://huggingface.co/'+r['repo']+'/raw/'+r['revision']+'/'+r['path'])
        self.assertEqual(r['metadata_url'],r['pointer_url'].replace('/raw/','/blob/'))
        self.assertFalse(LTX_AUXILIARY['download_approved'])
        self.assertFalse(LTX_AUXILIARY['license_approved'])
        for flag in ('payload_downloaded','payload_hashed','inference_performed','production_activated'):
            self.assertFalse(r[flag])

    def test_xet_storage_hash_cannot_replace_payload_sha256(self):
        r=self.receipt
        self.assertNotEqual(r['xet_hash_not_payload_sha256'],r['sha256'])
        with patch('socket.socket',side_effect=AssertionError('NO NETWORK')),patch('subprocess.Popen',side_effect=AssertionError('NO WORKER')):
            with self.assertRaisesRegex(AgentError,'differs'):
                verify_ltx_auxiliary({r['path']:{'bytes':r['bytes'],'sha256':r['xet_hash_not_payload_sha256']}})
