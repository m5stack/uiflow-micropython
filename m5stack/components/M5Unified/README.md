# UiFlow2 M5Unified bindings

## Default fonts on Unit C6L

On Unit C6L (board ID 25), `mpy_default_font.hpp` selects the monochrome
`DejaVu9` bitmap font. This matches the existing `Montserrat12` alias exposed
by `Widgets.FONTS` and `M5.Lcd.FONTS`. Display initialization, Label and Title
use this default when the caller omits the font. Explicit fonts and the
defaults on other boards stay unchanged.

See the [Unit C6L guide](../../../docs/source/controllers/unit_c6l.rst).
