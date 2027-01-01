"""Tests that the faster choice of the data mask creates the same QR codes as Segno."""
import random
from unittest import mock

import segno
from django.test import SimpleTestCase
from segno import encoder

from qr_code.qrcode import maker, segno_mask
from qr_code.qrcode.utils import QRCodeOptions


def make_with_segno_only(data, **kwargs) -> segno.QRCode:
    with mock.patch.object(encoder, "find_and_apply_best_mask", segno_mask.segno_find_and_apply_best_mask):
        return segno.make(data, **kwargs)


class TestSegnoMask(SimpleTestCase):
    def assert_same_qr_code_as_segno(self, data, **kwargs):
        expected = make_with_segno_only(data, **kwargs)
        actual = segno.make(data, **kwargs)
        self.assertEqual(actual.mask, expected.mask)
        self.assertEqual(actual.matrix, expected.matrix)

    def test_installed_segno_is_compared(self):
        # If this fails, a new release of Segno is installed: run the tests of this class with this release added to
        # COMPARED_SEGNO_VERSIONS, or remove the segno_mask module if this release is as fast.
        self.assertIn(segno.__version__, segno_mask.COMPARED_SEGNO_VERSIONS)
        self.assertIs(encoder.find_and_apply_best_mask, segno_mask.find_and_apply_best_mask)

    def test_every_version(self):
        rng = random.Random(0)
        for version in range(1, 41):
            error = "lmqh"[version % 4]
            with self.subTest(version=version, error=error):
                data = rng.randbytes(rng.randint(1, version * version // 3 + 5))
                self.assert_same_qr_code_as_segno(data, version=version, error=error, micro=False, boost_error=False)

    def test_various_data(self):
        for data in ("0" * 300, "1", "A" * 100, "HTTPS://EXAMPLE.COM/", "漢字", b"\x00" * 200, b"\xff" * 200, "Hello World! àé" * 20):
            with self.subTest(data=data):
                self.assert_same_qr_code_as_segno(data, micro=False)

    def test_first_of_two_masks_with_the_same_penalty(self):
        # The masks 2 and 5 both have the lowest penalty for this text.
        qr = segno.make("211", mode="byte", micro=False, boost_error=False)
        self.assertEqual(qr.mask, 2)
        self.assert_same_qr_code_as_segno("211", mode="byte", micro=False, boost_error=False)

    def test_penalty_for_any_proportion_of_dark_modules(self):
        # The modules of a masked QR code are almost evenly dark and light, hence random matrices for the other proportions.
        rng = random.Random(0)
        size = 25
        for percentage in range(0, 101, 4):
            with self.subTest(percentage=percentage):
                matrix = tuple(bytearray(rng.random() * 100 < percentage for _ in range(size)) for _ in range(size))
                penalty = segno_mask._get_penalty(int.from_bytes(b"".join(matrix), "big"), size)
                self.assertEqual(penalty, encoder.evaluate_mask(matrix, size, size))

    def test_micro_qr_code(self):
        self.assertTrue(segno.make("12345", micro=True).is_micro)
        self.assert_same_qr_code_as_segno("12345", micro=True)

    def test_mask_chosen_by_the_caller(self):
        for mask in range(8):
            with self.subTest(mask=mask):
                self.assertEqual(segno.make("Hello World!", micro=False, mask=mask).mask, mask)
                self.assert_same_qr_code_as_segno("Hello World!", micro=False, mask=mask)

    def test_release_of_segno_that_was_not_compared_keeps_its_function(self):
        original = segno_mask.segno_find_and_apply_best_mask
        with mock.patch.object(encoder, "find_and_apply_best_mask", original), mock.patch.object(segno, "__version__", "1.7.0"):
            segno_mask.install()
            self.assertIs(encoder.find_and_apply_best_mask, original)

    def test_make_qr_uses_the_faster_function(self):
        with mock.patch.object(segno_mask, "_get_penalty", wraps=segno_mask._get_penalty) as get_penalty:
            maker.make_qr("Hello World!", QRCodeOptions())
        self.assertEqual(get_penalty.call_count, 8)
