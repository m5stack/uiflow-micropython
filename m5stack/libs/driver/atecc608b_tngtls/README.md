# ATECC608B TNGTLS driver: source and licensing

This directory contains the UiFlow2 MicroPython adaptation of the ATECC driver
and certificate helpers. Its source headers credit Arduino SA, Brent Rubell for
Adafruit Industries, and M5Stack.

## Source references

Upstream project:
[Adafruit CircuitPython ATECC](https://github.com/adafruit/Adafruit_CircuitPython_ATECC).

The following fixed upstream commit was inspected when preparing this notice:
[`6e7988a4d46784558e7c66f01a42c0e490038aa7`](https://github.com/adafruit/Adafruit_CircuitPython_ATECC/tree/6e7988a4d46784558e7c66f01a42c0e490038aa7).
It is a verification reference available before the local import. The exact
upstream revision used for that import has not been established.

Corresponding files at that reference:

- `atecc.py`: [`adafruit_atecc/adafruit_atecc.py`](https://github.com/adafruit/Adafruit_CircuitPython_ATECC/blob/6e7988a4d46784558e7c66f01a42c0e490038aa7/adafruit_atecc/adafruit_atecc.py).
- `atecc_asn1.py`: [`adafruit_atecc/adafruit_atecc_asn1.py`](https://github.com/adafruit/Adafruit_CircuitPython_ATECC/blob/6e7988a4d46784558e7c66f01a42c0e490038aa7/adafruit_atecc/adafruit_atecc_asn1.py).
- `atecc_cert_util.py`: [`adafruit_atecc/adafruit_atecc_cert_util.py`](https://github.com/adafruit/Adafruit_CircuitPython_ATECC/blob/6e7988a4d46784558e7c66f01a42c0e490038aa7/adafruit_atecc/adafruit_atecc_cert_util.py).
- The local `__init__.py` contains copyright and license notices only.

The four local Python files were introduced in UiFlow2 commit
`a1df3bbd9dfabbff1ec41ec96ce527b8903ebbf7`
("libs/unit/id.py: Integrated with ATECC608B hardware cryptographic chip.").
The later driver change is commit
`03f5dc6efb0b7fe0aa61edef28889160d3ec1fd6`
("lib/unit: Add Unit ID ECHD & AES function.").

## Existing local adaptations

The local implementation differs from the inspected CircuitPython reference:

- `atecc.py` uses MicroPython I2C operations (`writeto`, `readfrom_into`) and
  standard `binascii` in place of CircuitPython bus-device/binascii helpers.
  The default device address is `0x35`, and `serial_number` is exposed as a method.
- `atecc_cert_util.py` imports the renamed local modules and uses standard
  `binascii`; its CSR code calls the local `serial_number()` method.
- The local modules retain their existing M5Stack attribution and type hints.
- Commit `03f5dc6e` updates the `_send_command` data argument annotation/default,
  normalizes whitespace in the notices, and rewrites the CRC byte-order
  expression without changing its result.

These points describe observed adaptations and recorded history. They are not
an exhaustive comparison with an exact original upstream revision.

## Preserved upstream license

[`LICENSE`](LICENSE) is copied verbatim from the
[upstream license at the verification reference](https://github.com/adafruit/Adafruit_CircuitPython_ATECC/blob/6e7988a4d46784558e7c66f01a42c0e490038aa7/LICENSE).
Its SHA-256 is:

```text
2592406cd298fb17d88290d9819efea90ca22f5da7b28940f751b5edaced8edc
```

That file preserves both the Arduino LGPL version 2.1-or-later notice and the
Adafruit MIT license text. The inspected upstream source files also contain
MIT SPDX identifiers alongside LGPL notices. The local Python files retain
their existing copyright and license declarations.

## Licensing basis for the adaptation

ArduinoECCX08 sources from before the Adafruit import explicitly carry
LGPL-2.1-or-later notices, including
[`ASN1Utils.cpp`](https://github.com/arduino-libraries/ArduinoECCX08/blob/8fb63cea34f2ea58e4cdaa7128db20fea39b73a7/src/utility/ASN1Utils.cpp)
and [`ECCX08CSR.cpp`](https://github.com/arduino-libraries/ArduinoECCX08/blob/8fb63cea34f2ea58e4cdaa7128db20fea39b73a7/src/utility/ECCX08CSR.cpp).
The Adafruit [initial implementation import](https://github.com/adafruit/Adafruit_CircuitPython_ATECC/commit/7f91693689747205adebec6e41657a8fe77805f3)
preserves the Arduino LGPL notice together with the Adafruit MIT text.

The later [MIT SPDX addition](https://github.com/adafruit/Adafruit_CircuitPython_ATECC/commit/bb794d96f0ec70322611e8311a447457f46542ee)
and [PR #17](https://github.com/adafruit/Adafruit_CircuitPython_ATECC/pull/17)
retain the LGPL notice and do not document permission from Arduino to relicense
its derived code solely under MIT. In a comparison made on 2026-11-23, all nine
local ASN.1 function bodies matched the initial Adafruit implementation after
removing function docstrings and type annotations. This is evidence of the
implementation lineage, not identification of the exact imported revision.

For compliance handling, treat this Arduino-derived adaptation as subject to
LGPL-2.1-or-later, while retaining the Adafruit and M5Stack copyright and MIT
notices. The existing mixed notices are not evidence of an unrestricted
`MIT OR LGPL` choice. This documentation records a compliance approach; it
does not grant new rights, determine the scope of each contributor's rights,
or relicense the original code.

The upstream [`LICENSE`](LICENSE) is retained verbatim.
[`COPYING.LESSER`](COPYING.LESSER) contains the full GNU Lesser General Public
License version 2.1, copied from the
[GNU publication](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.txt).
The repository-level M5Stack MIT license does not override third-party terms.

## Recorded M5Stack changes

The first UiFlow2 import commit `a1df3bbd9dfabbff1ec41ec96ce527b8903ebbf7`
has an author date of 2024-08-27 and a committer date of 2024-09-13. The
per-file modification notices use the 2024-09-13 commit date to identify that
recorded adaptation; it is not a claim about the date each edit was made.
That import already contains the adaptations listed above, including attribution,
type hints and API documentation. The `__init__.py` file contains notices only.

Commit `03f5dc6efb0b7fe0aa61edef28889160d3ec1fd6` records the later
`atecc.py` change on 2025-06-26, as described above.

## Firmware distribution

When distributing this library, include its applicable copyright notices and
license texts, the source corresponding to the version shipped, and the
modification information. If conveying it in frozen bytecode or firmware form,
also assess the relevant LGPL 2.1 Sections 4 and 6 requirements: recipients
must receive the applicable notices and materials, and the distribution terms
must permit modification for their own use and reverse engineering for
debugging those modifications.

Provide and verify a suitable way for recipients to use an interface-compatible
modified library, or provide the source/object code and utilities needed for
the applicable rebuild/relink route. Do not assume placing an individual module
in `/flash/libs` overrides an already-loaded frozen package.

A shipped firmware must be tied to a specific source revision and the
applicable replacement or rebuild instructions and materials, accessible to its
recipients. This notice update supplies license and provenance material only;
it does not certify that any particular firmware's source delivery or
replacement/rebuild requirements have been fulfilled.
