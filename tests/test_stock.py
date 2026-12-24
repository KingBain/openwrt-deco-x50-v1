import hashlib
import io
import unittest
import zipfile

from scripts import inspect_stock as stock


class StockTests(unittest.TestCase):
    def test_archive_integrity(self):
        entry = {"bytes": 3, "sha256": hashlib.sha256(b"abc").hexdigest()}
        stock.verify(io.BytesIO(b"abc"), entry)
        for invalid in (b"ab", b"abd"):
            with self.assertRaises(ValueError):
                stock.verify(io.BytesIO(invalid), entry)

    def test_selected_member_and_digest(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("other.bin", b"other")
            archive.writestr("expected.bin", b"abc")
        entry = dict(member="expected.bin", image_bytes=3,
                     image_sha256=hashlib.sha256(b"abc").hexdigest())
        self.assertEqual(stock.read_image(stream, entry), b"abc")
        for field, value in (("image_bytes", 4), ("image_sha256", "bad")):
            with self.assertRaises(ValueError):
                stock.read_image(stream, {**entry, field: value})

    def test_markers(self):
        result = stock.inspect(bytes(20) + b"fw-type:Cloud\nUBI#")
        self.assertTrue(result["cloud_header"])
        self.assertEqual(result["first_marker_offsets"]["UBI"], 34)
        self.assertEqual(result["first_marker_offsets"]["FDT"], -1)
        self.assertFalse(result["x50_ca_entry"])

    def test_invalid_ubi(self):
        with self.assertRaises(ValueError):
            stock.recovery_layout(bytes(8192))
