"""Tests of the cache of the image alone."""
from unittest import mock

from django.core.cache import caches
from django.test import SimpleTestCase, override_settings

from qr_code.qrcode import maker
from qr_code.qrcode.maker import get_or_make_cached_qr_code_image, make_qr_code_image
from qr_code.qrcode.utils import QRCodeOptions
from qr_code.tests import COMPLEX_TEST_TEXT, OVERRIDE_CACHES_SETTING, TEST_TEXT


@override_settings(CACHES=OVERRIDE_CACHES_SETTING, QR_CODE_CACHE_ALIAS="qr-code")
class TestCachedQRCodeImage(SimpleTestCase):
    def setUp(self):
        caches["qr-code"].clear()
        self.addCleanup(caches["qr-code"].clear)

    def test_image_is_made_once(self):
        for image_format in ("png", "svg"):
            with self.subTest(image_format=image_format):
                expected = make_qr_code_image(TEST_TEXT, QRCodeOptions(image_format=image_format))
                with mock.patch.object(maker, "make_qr_code_image", wraps=make_qr_code_image) as make_image:
                    for _ in range(3):
                        # Equal options give the same image, even if they are not the same object.
                        image = get_or_make_cached_qr_code_image(TEST_TEXT, QRCodeOptions(image_format=image_format))
                        self.assertEqual(image, expected)
                self.assertEqual(make_image.call_count, 1)

    def test_each_argument_has_its_own_image(self):
        png = QRCodeOptions(image_format="png")
        latin_1_png = QRCodeOptions(image_format="png", encoding="iso-8859-1")
        calls = [
            (TEST_TEXT, png, True),
            (COMPLEX_TEST_TEXT, png, True),
            (TEST_TEXT, QRCodeOptions(image_format="svg"), True),
            (TEST_TEXT, QRCodeOptions(image_format="png", size="l"), True),
            (TEST_TEXT, QRCodeOptions(image_format="png", border=0), True),
            (TEST_TEXT, QRCodeOptions(image_format="png", error_correction="H"), True),
            (TEST_TEXT, QRCodeOptions(image_format="png", dark_color="red"), True),
            (TEST_TEXT, QRCodeOptions(image_format="png", light_color=None), True),
            (TEST_TEXT, QRCodeOptions(image_format="png", light_color=(1, 2, 3)), True),
            ("12345", png, True),
            ("12345", png, False),
            (67890, png, False),
            ("é", latin_1_png, False),
            ("é".encode(), latin_1_png, False),
        ]
        expected = [make_qr_code_image(data, options, force_text=force_text) for data, options, force_text in calls]
        self.assertEqual(len(set(expected)), len(calls))
        for _ in range(2):
            images = [get_or_make_cached_qr_code_image(data, options, force_text=force_text) for data, options, force_text in calls]
            self.assertEqual(images, expected)

    def test_image_is_not_cached_with_a_timeout_of_zero(self):
        with mock.patch.object(maker, "make_qr_code_image", wraps=make_qr_code_image) as make_image:
            for _ in range(2):
                get_or_make_cached_qr_code_image(TEST_TEXT, QRCodeOptions(), cache_timeout=0)
        self.assertEqual(make_image.call_count, 2)

    def test_urls_of_the_app_are_not_required(self):
        with override_settings(ROOT_URLCONF="django.contrib.auth.urls"):
            self.assertEqual(get_or_make_cached_qr_code_image(TEST_TEXT, QRCodeOptions()), make_qr_code_image(TEST_TEXT, QRCodeOptions()))

    def test_cache_alias_is_required(self):
        with override_settings(QR_CODE_CACHE_ALIAS=None), self.assertRaises(RuntimeError):
            get_or_make_cached_qr_code_image(TEST_TEXT, QRCodeOptions())
