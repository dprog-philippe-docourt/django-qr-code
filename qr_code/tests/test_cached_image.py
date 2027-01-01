"""Tests of the functions that cache a QR code: the image alone, or its HTML markup."""
from datetime import timedelta
from decimal import Decimal
from unittest import mock

from django.core.cache import caches
from django.test import SimpleTestCase, override_settings

from qr_code.qrcode import constants, maker
from qr_code.qrcode.maker import (
    get_or_make_cached_embedded_qr_code,
    get_or_make_cached_qr_code_image,
    make_embedded_qr_code,
    make_qr_code_image,
)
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

    def test_text_and_bytes_have_their_own_qr_code(self):
        for force_text, encoding in ((True, "utf-8"), (False, "iso-8859-1")):
            options = QRCodeOptions(image_format="png", encoding=encoding)
            for data in ("é".encode(), "é", str("é".encode())):
                with self.subTest(force_text=force_text, data=data):
                    self.assertEqual(
                        get_or_make_cached_embedded_qr_code(data, options, force_text=force_text),
                        make_embedded_qr_code(data, options, force_text=force_text),
                    )
                    self.assertEqual(
                        get_or_make_cached_qr_code_image(data, options, force_text=force_text),
                        make_qr_code_image(data, options, force_text=force_text),
                    )

    def test_digits_have_their_own_markup_as_text_and_as_a_number(self):
        expected = [make_embedded_qr_code("12345", QRCodeOptions(), force_text=force_text) for force_text in (True, False)]
        self.assertNotEqual(*expected)
        markups = [get_or_make_cached_embedded_qr_code("12345", QRCodeOptions(), force_text=force_text) for force_text in (True, False)]
        self.assertEqual(markups, expected)

    def test_image_is_made_again_when_the_generated_output_changes(self):
        later = constants.QR_CODE_GENERATION_VERSION_DATE + timedelta(days=1)
        with mock.patch.object(maker, "make_qr_code_image", wraps=make_qr_code_image) as make_image:
            get_or_make_cached_qr_code_image(TEST_TEXT, QRCodeOptions())
            with mock.patch.object(constants, "QR_CODE_GENERATION_VERSION_DATE", later):
                get_or_make_cached_qr_code_image(TEST_TEXT, QRCodeOptions())
        self.assertEqual(make_image.call_count, 2)

    def test_data_whose_content_is_unknown_is_refused(self):
        for make in (get_or_make_cached_qr_code_image, get_or_make_cached_embedded_qr_code):
            for data in ((part for part in ("A", "1")), ["A", "1"], None):
                with self.subTest(make=make.__name__, data=data), self.assertRaisesRegex(TypeError, "force_text"):
                    make(data, QRCodeOptions(), force_text=False)

    def test_any_type_of_size_and_color(self):
        for kwargs in ({"size": Decimal("2.5")}, {"size": 2.5}, {"size": "2.5"}, {"dark_color": (1, 2, 3, 128)}):
            with self.subTest(**kwargs):
                options = QRCodeOptions(image_format="png", **kwargs)
                self.assertEqual(get_or_make_cached_qr_code_image(TEST_TEXT, options), make_qr_code_image(TEST_TEXT, options))
                self.assertEqual(get_or_make_cached_embedded_qr_code(TEST_TEXT, options), make_embedded_qr_code(TEST_TEXT, options))

    def test_image_is_not_cached_with_a_timeout_of_zero(self):
        with mock.patch.object(maker, "make_qr_code_image", wraps=make_qr_code_image) as make_image:
            for _ in range(2):
                get_or_make_cached_qr_code_image(TEST_TEXT, QRCodeOptions(), cache_timeout=0)
        self.assertEqual(make_image.call_count, 2)

    def test_urls_of_the_app_are_not_required(self):
        with override_settings(ROOT_URLCONF="django.contrib.auth.urls"):
            self.assertEqual(get_or_make_cached_qr_code_image(TEST_TEXT, QRCodeOptions()), make_qr_code_image(TEST_TEXT, QRCodeOptions()))
            self.assertEqual(get_or_make_cached_embedded_qr_code(TEST_TEXT, QRCodeOptions()), make_embedded_qr_code(TEST_TEXT, QRCodeOptions()))

    def test_cache_alias_is_required(self):
        with override_settings(QR_CODE_CACHE_ALIAS=None), self.assertRaises(RuntimeError):
            get_or_make_cached_qr_code_image(TEST_TEXT, QRCodeOptions())
