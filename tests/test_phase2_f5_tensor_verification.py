"""Tiny authored binary fixtures only; no model weights, downloads or inference."""
import json
from pathlib import Path
import struct
import tempfile
import unittest

from experiments.phase2_f5_tensor_verification import inspect_header, VerificationError, MAX_HEADER


class F5TensorHeaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'authored-format-fixture.bin'
        self.expected = {'ema_model.manual': {'dtype': 'F32', 'shape': [2]},
                         'vocoder.manual': {'dtype': 'F32', 'shape': [1]}}

    def rows(self):
        return {'ema_model.manual': {'dtype': 'F32', 'shape': [2], 'data_offsets': [0, 8]},
                'vocoder.manual': {'dtype': 'F32', 'shape': [1], 'data_offsets': [8, 12]}}

    def write(self, rows=None, *, raw=None, data_bytes=12):
        header = raw if raw is not None else json.dumps(self.rows() if rows is None else rows).encode()
        self.path.write_bytes(struct.pack('<Q', len(header)) + header + bytes(data_bytes))

    def test_bounded_nonexecuting_header_matches_authored_fixture(self):
        self.write()
        rows, result = inspect_header(self.path, self.expected)
        self.assertEqual(set(rows), set(self.expected))
        self.assertEqual(result['tensor_payload_bytes'], 12)

    def test_truncated_or_excessive_header_is_rejected_before_json(self):
        for data in (b'123', struct.pack('<Q', MAX_HEADER + 1), struct.pack('<Q', 100) + b'{}'):
            with self.subTest(length=len(data)):
                self.path.write_bytes(data)
                with self.assertRaises(VerificationError):
                    inspect_header(self.path, self.expected)

    def test_duplicate_json_tensor_key_is_rejected(self):
        self.write(raw=b'{"ema_model.manual":{},"ema_model.manual":{}}')
        with self.assertRaisesRegex(VerificationError, 'Duplicate'):
            inspect_header(self.path, self.expected)

    def test_unexpected_or_missing_tensor_key_is_rejected(self):
        rows = self.rows()
        rows['unapproved.manual'] = rows.pop('vocoder.manual')
        self.write(rows)
        with self.assertRaisesRegex(VerificationError, 'key set'):
            inspect_header(self.path, self.expected)

    def test_overlapping_gapped_and_out_of_bounds_data_are_rejected(self):
        for offsets in ([4, 8], [9, 13], [-1, 3], [8, 10]):
            with self.subTest(offsets=offsets):
                rows = self.rows(); rows['vocoder.manual']['data_offsets'] = offsets
                self.write(rows)
                with self.assertRaises(VerificationError):
                    inspect_header(self.path, self.expected)

    def test_shape_dtype_and_boolean_dimensions_fail_closed(self):
        for change in ({'shape': [1]}, {'dtype': 'F16'}, {'shape': [True, 2]}):
            with self.subTest(change=change):
                rows = self.rows(); rows['ema_model.manual'].update(change)
                self.write(rows)
                with self.assertRaises(VerificationError):
                    inspect_header(self.path, self.expected)

    def test_unaccounted_trailing_bytes_are_rejected(self):
        self.write(data_bytes=13)
        with self.assertRaisesRegex(VerificationError, 'trailing'):
            inspect_header(self.path, self.expected)

    def test_non_string_metadata_and_extra_tensor_fields_are_rejected(self):
        for rows in (dict(self.rows(), __metadata__={'unsafe': []}),
                     {'ema_model.manual': dict(self.rows()['ema_model.manual'], remote_code='no'),
                      'vocoder.manual': self.rows()['vocoder.manual']}):
            self.write(rows)
            with self.assertRaises(VerificationError):
                inspect_header(self.path, self.expected)
