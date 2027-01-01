# Change Log

## 5.1.0 (2027-01-02)

### New features
* Add `get_or_make_cached_qr_code_image`, which caches the image alone (the bytes returned by `make_qr_code_image`), for instance to send a QR code in an email or to write it to a file.
* Add support for Python 3.15 (Django itself supports it from Django 6.1.3).

### Fixes
* Fix `get_or_make_cached_embedded_qr_code` returning the QR code of other data when text and bytes with the same content are both cached (e.g., `b"x"` and `"x"`). The markup already in the cache is generated again once after the upgrade, since the cache key changed. The function no longer requires the URLs of the app.

### Other changes
* Create QR codes two to three times faster: the choice of the data mask, which takes most of the time in Segno, now rates whole lines instead of single modules. The generated QR codes do not change. This replaces a private function of Segno for the whole process, only for the releases of Segno it was compared to (1.6.0 to 1.6.6): any other release keeps its own function.
* Upgrade the packages of the demo site (Brotli 1.2.1, which fixes CVE-2026-111497) and of the documentation (Sphinx, MyST-Parser, and docutils, which fixes CVE-2026-144963 and CVE-2026-144966). The package itself does not depend on them.
* Fix the demo site: its WSGI module named settings that do not exist, and `scripts/run-demo-app.sh` required the former `docker-compose` command.

## 5.0.0 (2026-10-03)

### Breaking changes
* Pillow is a new required dependency, used to draw the Swiss cross on Swiss QR codes in PNG format.
* Drop support for Django < 5.2: Django 5.2 (LTS) is now the minimum required version.
* The `cache_enabled` and `url_signature_enabled` arguments of the `qr_url_*` template tags are now converted like the other boolean options: strings such as `"false"`, `"0"`, `"no"` or `"off"` (case-insensitive) mean False. Previously, only the string `"False"` meant False and any other value (including `0`) meant True; an unrecognized value now raises an error.
* Generated QR codes change in two cases: a `VCard` without `zipcode` no longer encodes a bogus address line, and a decimal size given as a string (e.g., `size="2.5"`) is no longer replaced by the default size (see the fixes below).
* The images served by URL and cached with `QR_CODE_CACHE_ALIAS` are generated again once after the upgrade, since their cache key changed.

### New features
* Add support for the Swiss QR code of Swiss QR-bills (version 2.4 of the Swiss Implementation Guidelines, also compliant with version 2.3): `SwissQrBill` and `SwissQrBillAddress` data classes, `qr_for_swiss_qr_bill` and `qr_url_for_swiss_qr_bill` template tags, and `make_qr_reference`, `make_creditor_reference` and `is_qr_iban` helpers. The data is validated according to the specification. The Swiss cross is drawn in the middle of any QR code whose data is the data of a Swiss QR code.
* Add `EPC_QR_CODE_ARGS`, the QR code options required by the EPC QR code specification, for generating EPC QR codes with the Python API.
* Add support for Python 3.14.
* Add support for Django 6.0 and 6.1.
* Ship a `py.typed` marker (PEP 561), so that type checkers such as mypy use the type annotations of the package.

### Fixes
* Fix QR code images served by URL (`qr_url_*` tags, `make_qr_code_url`) for options that did not survive their encoding into the URL: a transparent color (e.g., `light_color=None`) or a color given as an `(R, G, B)` / `(R, G, B, A)` tuple made the request fail, and a decimal size (e.g., `size=2.5`) was replaced by the default size.
* Fix a decimal size given as a string (e.g., `size="2.5"` in a template tag) being replaced by the default size.
* Fix the `qr_for_epc` and `qr_url_for_epc` template tags not enforcing the QR code options required by the EPC QR code specification (e.g., the error correction level "M") when the options are given as an `options` object.
* Fix crash when rendering a QR code with an unknown size letter (e.g., `size="xyz"`): it now falls back to the default size, as documented.
* Fix `VCard` without `zipcode` encoding a bogus `ADR:;;;;;None;` address line.
* Fix the return type annotation of `EpcData.make_qr_code_data`, which returns bytes (encoded in UTF-8), not a string.
* Fix crash when generating the default alternative text of a PNG or data URI QR code for bytes data whose `encoding` is not one of `utf-8`, `iso-8859-1` or `shift-jis` in lower case (e.g., `UTF-8` or `cp1252`).
* Fix default `DTSTAMP` of `VEvent` being offset by the local time zone when `dtstamp` is not provided (replace deprecated `datetime.utcnow()`).
* Fix `get_or_make_cached_embedded_qr_code` returning stale markup when called with the same data and options but a different `alt_text` or `class_names`: both are now part of the cache key.
* Fix `class_names` not being HTML-escaped in the `class` attribute of embedded `<img>` QR codes.
* Fix import of the app requiring `SECRET_KEY` to be set (e.g., when running `collectstatic`): the random part of the URL protection token is now generated on first use instead of at import time (#53).
* Fix serving QR code images when the cache referenced by `QR_CODE_CACHE_ALIAS` does not define `TIMEOUT`: the default timeout of the cache backend is now used instead of failing with an HTTP 500 error.
* Ignore unknown query arguments when serving QR code images (e.g., tracking parameters such as `utm_source` added to the URL by a third party) instead of failing with an HTTP 500 error. Note that each distinct URL is still cached separately.
* Respond with HTTP 400 Bad Request instead of HTTP 500 when serving a QR code image for invalid query arguments (e.g., `micro=abc`, `border=abc`, an invalid color or an unknown encoding) or for options that cannot be applied to the data (e.g., data too long for the requested `version`).
* Fix broken cross-document link in the documentation when built with recent versions of Sphinx.

### Other changes
* Migrate packaging from `setup.py` to `pyproject.toml` (PEP 621), with an SPDX license expression (PEP 639).
* Upgrade dependencies (Pydantic, mypy, django-stubs, Sphinx, MyST-Parser, Gunicorn, etc.).

## 4.2.0 (2025-05-09)
* Add support for Django 5.2.
* Add support for Python 3.13.
* Add support for caching embedded QR code `<img>` or `<svg>` tags with `get_or_make_cached_embedded_qr_code`.

## 4.1.0 (2024-06-01)
* Upgrade dependencies and drop support for Python < 3.10 and Pydantic <2.7.
* Add the capability to generate embedded Base64 SVG images as data URIs through template tags (in addition to the API capability introduced in version 4.0.1).
* Add support for alternative text customization (both template tags and API).
* Add support for CSS classes injection (both template tags and API).
* Reorganize and improve documentation.

## 4.0.1 (2024-01-04)
* Upgrade dependencies, and drop support for Pydantic <2.5, Django<4.2, Python 3.8
* Remove dependency to pytz.
* Add support for Python 3.12.
* Add support for Django 5.0.
* Introduce support for floating point size QR code modules.
* Introduce embedded Base64 SVG image as data URI.
* Behavior change: white background is no longer interpreted as transparent for SVG output (#41). If you want to avoid path fill of SVG to reduce the size of the SVG image, you have to explicitly set `light_color` to `None` in `QRCodeOptions`.

## 3.1.2 (2023-04-10)
* Fix bug in `WifiConfig` data class (#43).
* Fix typo in documentation (#45)
* Add support for Django 4.1 and Django 4.2.
* Add support for Python 3.11.
* Improved documentation.

## 3.1.1 (2022-07-28)
* Fix regression in demo site due to improper runtime type validation on `QRCodeOptions`.
* Minor improvements to documentation.
* Modernize code syntax for Python >= 3.7.

## 3.1.0 (2022-06-26)
* Add support for more properties for vCard: cellphone (TEL;TYPE=CELL), homephone (TEL;TYPE=HOME), workphone (TEL;TYPE=WORK)
* Add support for simple iCalendar event (VEVENT). (#38)
* Add support for Django 4.0.
* BREAKING CHANGES:
  * Introduce type validation at runtime with pydantic. Existing code might need some type-related fixes.
  * Drop support for Django 2.2.

## 3.0.0 (2021-11-27)
* Add support for European Payments Council Quick Response Code (EPC QR Code) version 002.
* Add support for vCard v3 QR code.
* Revamp support for MeCARD QR code to provide a cleaner API (old API remains available for compatibility).
* Introduce `qr_from_data` and `qr_url_from_data` to allow optimized encoding of alphanumeric, numeric, and byte data (adopt appropriate encoding mode depending on data content).
* Introduce support for `boost_error` flag.
* Introduce support for `encoding` parameter.
* Several breaking changes in API and generated QR codes:
  * `text` parameters renamed to `data`;
  * class methods `make_qr_text` renamed to `make_qr_data`;
  * uses UTF-8 encoding by default for application and text QR codes (you must set the new `encoding` option or use the new `qr_from_data` and `qr_url_from_data` template tags to emulate old behavior);
  * encoded geolocations always contain a decimal separator.
* Improve API documentation.
* Add support for Python 3.10
* Drop support for Python 3.6.
* Drop support for Django 3.1.

## 2.3.0 (2021-11-07)
* Add support for `ECI mode` to control bytes encoding.
* Fix handling of `micro` QR code option when using URLs to serve image via `{% qr_url_from_text %}`.
* Fix handling of `cache_enabled` option when using URLs to serve image via `{% qr_url_from_text %}`.
* Fix handling of `url_signature_enabled` option when using URLs to serve image via `{% qr_url_from_text %}`.

## 2.2.0 (2021-06-03)
* Change encoding from URL-safe Base64 to standard Base64 for `text` query argument (used for serving QR code images).
* Fix #31 by passing the border parameter for segno.QRCode.save.
* Ensure compatibility with Django 3.2.
* Drop support for Django 3.0.

## 2.1.0 (2021-01-23)
* Change encoding from URL-safe Base64 to standard Base64 for `text` query argument (used for serving QR code images).
* Introduce setting `SERVE_QR_CODE_IMAGE_PATH` to configure the path under which QR Code images are served.
* Reorganize and improve documentation.
* Fix #23
* Introduce usage of type hints.

## 2.0.1 (2020-11-24)
* Update the install_requires after the move from qrcode to Segno.

## 2.0.0 (2020-11-22)
* Remove dependency to Pillow / qrcode
* Switch to [Segno](https://pypi.org/project/segno/) for generating QR Codes
* Add support for QR Codes with multiple colors
* Add support for Micro QR Codes
* Stable SVG format for QR code between 32-bit and 64-bit architecture (#19)
* Use hyphens in URLs (#16)
* Add support for Python 3.9

## 1.3.1 (2020-09-07)
* Fix local testing script.
* Fix date of release 1.3.0 in readme. 
* Code cleanup.

## 1.3.0 (2020-09-05)
* Drop support for Django 2.1.
* Ensure compatibility with Django 3.1.

## 1.2.0 (2020-04-26)
* Ensure compatibility with Django 3.0.
* Upgrade Pillow requirement to 7.1.
* Drop support for Python 3.5.
* Drop support for Django <2.2.
* More modern build environment and configuration for ReadTheDocs.

## 1.1.0 (2019-11-16)
* Ensure compatibility with Django 2.1.
* Ensure compatibility with Django 2.2.
* Upgrade qr_code library from 5.3 to 6.1 (several fixes).
* Drop support for Python 3.4.
* Fixed error when generating qr code from lazy text. (#1)
* Add support for customizing usage of URL signature token via template tags (allows to generate URLs for serving QR code images that do not include a signature token). (#4)
* The caching of QR codes images could allow to bypass checking the user when external access is active.
* Upgrade Pillow requirement to 6.2.0 (CVE-2019-16865).
* Adopt a dedicated logger, and move message "Pillow is not installed. No support available for PNG format." from info to debug. (#6)

## 1.0.0 (2018-03-23)
* BREAKING CHANGES:
    * QR code options have been factorized and now use the `QRCodeOptions` class.
    * The context for rendering a QR code encoding a Wi-Fi configuration uses the dedicated `WifiConfig` class.
    * The context for rendering a QR code encoding a contact detail uses the dedicated `ContactDetail` class.
    * `qr_for_contact` and `qr_url_for_contact` keyword arg has been renamed from `contact_dict` to `contact_detail`.
    * `qr_for_wifi` and `qr_url_for_wifi` keyword arg has been renamed from `wifi_dict` to `wifi_config`.
    * Reorganize code and split qr_code.py into several modules.

The changes mentioned above might break the compatibility with code using qr_code.py's API directly, but template tags are not impacted, except for `qr_for_contact`, `qr_url_for_contact`, `qr_for_wifi`, and `qr_url_for_wifi` if they were using a keyword argument.
* Other changes:
    * Added support for `error_correction` parameter when generating a QR code.
    * Added support for `coordinates` keyword argument to `qr_for_geolocation`, `qr_for_google_maps`, `qr_url_for_geolocation`, and `qr_url_for_google_maps`.
    * Additions to documentation.
    * Added ability to use a `QRCodeOptions` instance with `options` keyword argument in all tags.
* Bug fixes:
    * Fixed non-closed `<img>` tag when generating embedded PNG image.
    * Escape colon char (':') if it appears within a contact detail or a wifi configuration.
    * Add a second terminal semi-colon at the end of the text representing a wifi configuration, as recommended in some sources.

## 0.4.1 (2018-03-10)
* Fixed unescaped chars when generating QR code for a contact.
* Simplify handling of default values for QR code options.
* Add documentation about what a QR code can encode.

## 0.4.0 (2018-03-09)
* Added support for multiple new tags:
    * `qr_for_email` and `qr_url_for_email`
    * `qr_for_tel` and `qr_url_for_tel`
    * `qr_for_sms` and `qr_url_for_sms`
    * `qr_for_geolocation` and `qr_url_for_geolocation`
    * `qr_for_google_maps` and `qr_url_for_google_maps`
    * `qr_for_youtube` and `qr_url_for_youtube`
    * `qr_for_google_play` and `qr_url_for_google_play`
    * `qr_for_contact` and `qr_url_for_contact`
    * `qr_for_wifi` and `qr_url_for_wifi`
* Reformat documentation on the demo site for better readability.
* Drop support for Django <1.11.

## 0.3.3 (2017-08-16)
* Added `app_name` namespace to `qr_code.urls` (better compatibility with `include()` function provided with Django >= 1.9).
* Update documentation regarding the inclusion of `qr_code.urls` for distinct versions of Django.
* Minor improvements to the documentation.

## 0.3.2 (2017-08-13)
* Allows optional installation of Pillow (PNG format unavailable, fallback to SVG).
* Fixed caching of images (not working due protection against external queries).
* Fixed conditional view processing (HTTP 304) for rendered QR codes (not working due protection against external queries).

## 0.3.1 (2017-08-12)
* Added a mention about Pillow library requirement in documentation.
* Minor improvements to the documentation and the demo application.

## 0.3.0 (2017-08-12)
* Added new tag qr_url_from_text:
    * Separate image from the page displaying the image
    * Handle caching of images
    * Conditional view processing (HTTP 304) for rendered QR codes
    * Protection against external requests
    * Settings to configure URLs accesses as a service for generating QR code images
    * Add documentation for new features
    * Add tests for new features
    * Add examples to demo site
* More robust testing of make_embedded_qr_code's arguments.
* Improved documentation.
* Demo site is compatible with Django 1.8.
* Added support for Docker Compose for running the demo application and running the tests.

## 0.2.1 (2017-08-05)
* Added support for Django 1.8.
* Fixed version specifiers for Django requirement so that it wont force the installation of Django 1.11.
* Added badges for PyPi, Read the Docs and Travis CI to readme file.
* Several additions to the documentation.

## 0.2.0 (2017-08-04)
* Add support for PNG image format via an `img` tag.
* Add documentation for users and developers.
* Improve examples in demo app.

## 0.1.1 (2017-08-02)
First public release.
