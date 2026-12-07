.. currentmodule:: m5ui
.. _m5ui.M5Label:

M5Label
=======

.. include:: ../refs/m5ui.label.ref

M5Label is a widget that can be used to create labels in the user interface. It can display text and can be styled with different fonts, colors, and sizes.

.. important::

    **Available Fonts**: For ``m5ui`` widgets, use LVGL fonts such as
    ``lv.font_montserrat_12``, ``14``, ``16``, ``18``, ``24``, ``40``, ``44``,
    and ``48``. Some builds, such as Tab5, also include ``20``, ``22``, ``30``,
    and ``36``. Check with ``hasattr(lv, "font_montserrat_20")`` before using
    an optional size in cross-board examples.

    For 24 px text, set ``font`` to ``lv.AlibabaPuHuiTi_CN24`` for Simplified
    Chinese, ``lv.AlibabaSans_JP24`` for Japanese, or ``lv.AlibabaSans_KR24``
    for Korean. Check font availability first with a call such as
    ``hasattr(lv, "AlibabaPuHuiTi_CN24")``. ``M5.Lcd`` and ``M5.Widgets`` use
    separate font objects from ``M5.Lcd.FONTS``.

    To change the font of an existing label, call ``set_style_text_font()``
    with an LVGL font and ``lv.PART.MAIN``.

Width, Wrapping and Changing Text
---------------------------------

The constructor follows the initial text's content size and has no ``w`` or
``h`` keywords. Use ``set_width()`` to reserve a bounded area, then select
``set_long_mode(lv.label.LONG_MODE.WRAP)`` for multiple lines or ``DOTS`` for
an intentional one-line summary. ``CLIP`` hides excess text. After
``set_text()``, call ``update_layout()`` before reading the resulting height
or placing another widget below it. Verify the bottom edge against the
parent's content area and the visible screen. See
`Text Layout <../quick-reference/text-layout.html>`_ for complete examples
and 135 x 240 / 320 x 240 viewport guidance.

Call ``page0.screen_load()`` to display the new page. The example updates the
same label with ``set_text()`` and prints its final text with ``get_text()``.
If the Chinese font is unavailable, it uses English text and Montserrat.

.. code-block:: python

    import m5ui
    import lvgl as lv

    m5ui.init()
    page0 = m5ui.M5Page()
    if hasattr(lv, "AlibabaPuHuiTi_CN24"):
        font = lv.AlibabaPuHuiTi_CN24
        initial, status = "状态", "运行中"
    else:
        font = lv.font_montserrat_14
        initial, status = "Status", "Running"

    label_0 = m5ui.M5Label(initial, x=10, y=10, font=font, parent=page0)
    page0.screen_load()
    label_0.set_text(status)
    label_0.update_layout()
    print(label_0.get_text())

UiFlow2 Example
---------------

scroll label
^^^^^^^^^^^^

Open the |cores3_scroll_label_example.m5f2| project in UiFlow2.

This example demonstrates how to create a label that scrolls text in a circular manner.

UiFlow2 Code Block:

    |cores3_scroll_label_example.png|

Example output:

    None


MicroPython Example
-------------------

scroll label
^^^^^^^^^^^^

This example demonstrates how to create a label that scrolls text in a circular manner.

MicroPython Code Block:

    .. literalinclude:: ../../../examples/m5ui/label/cores3_scroll_label_example.py
        :language: python
        :linenos:

Example output:

    None


**API**
-------

M5Label
^^^^^^^^

.. note::

    Unlike ``M5Button`` and ``M5Chart``, the ``M5Label`` constructor does
    **not** accept ``w`` or ``h`` parameters. Label size is determined
    automatically by its text content. To explicitly set a label's width,
    call ``label.set_width(150)`` after creation.

.. autoclass:: m5ui.label.M5Label
    :members:

    .. py:method:: set_flag(flag, value)

        Set a flag on the object. If ``value`` is True, the flag is added; if False, the flag is removed.

        :param int flag: The flag to set.
        :param bool value: If True, the flag is added; if False, the flag is removed.
        :return: None

        UiFlow2 Code Block:

            |set_flag.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_flag(lv.obj.FLAG.HIDDEN, True)

    .. py:method:: toggle_flag(flag)

        Toggle a flag on the object. If the flag is set, it is removed; if not set, it is added.

        :param int flag: The flag to toggle.
        :return: None

        UiFlow2 Code Block:

            |toggle_flag.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.toggle_flag(lv.obj.FLAG.HIDDEN)

    .. py:method:: set_state(state, value)

        Set the state of the label. If ``value`` is True, the state is set; if False, the state is unset.

        :param int state: The state to set.
        :param bool value: If True, the state is set; if False, the state is unset.
        :return: None

        UiFlow2 Code Block:

            |set_state.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_state(lv.STATE.PRESSED, True)

    .. py:method:: toggle_state(state)

        Toggle the state of the label. If the state is set, it is unset; if not set, it is set.

        :param int state: The state to toggle.
        :return: None

        UiFlow2 Code Block:

            |toggle_state.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.toggle_state(lv.STATE.PRESSED)

    .. py:method:: set_style_text_font(font, part)

        Set the font of the label text. For Chinese, Japanese, or Korean text,
        pass ``lv.AlibabaPuHuiTi_CN24``, ``lv.AlibabaSans_JP24``, or
        ``lv.AlibabaSans_KR24`` when the firmware provides them.

        :param lv.lv_font_t font: The font to set.
        :param int part: The part of the object to apply the style to (e.g., lv.PART.MAIN).
        :return: None

        UiFlow2 Code Block:

            |set_style_text_font.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_style_text_font(lv.font_montserrat_14, lv.PART.MAIN | lv.STATE.DEFAULT)


    .. py:method:: set_text(text)

        Set the text displayed by the label. Call ``update_layout()`` after
        changing the text before reading the new height.

        If the label has a shadow, call ``set_shadow()`` again with the same
        arguments after ``set_text()``. The shadow keeps a copy of the
        previous text until you refresh it.

        :param str text: The new text to display.
        :return: None

        UiFlow2 Code Block:

            |set_text.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_text("Running")


    .. py:method:: get_text()

        Get the text displayed by the label.

        :return: The text displayed by the label.
        :rtype: str

        UiFlow2 Code Block:

            |get_text.png|

        MicroPython Code Block:

            .. code-block:: python

                print(label_0.get_text())


    .. py:method:: set_text_color(color, opa, part)

        Set the color of the text.

        :param int color: The color to set.
        :param int opa: The opacity of the color.
        :param int part: The part of the object to apply the style to (e.g., lv.PART.MAIN).
        :return: None

        UiFlow2 Code Block:

            |set_text_color.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_text_color(lv.color_hex(0x000000), 255, lv.PART.MAIN | lv.STATE.DEFAULT)


    .. py:method:: set_bg_color(color, opa, part)

        Set the background color of the label.

        :param int color: The color to set.
        :param int opa: The opacity of the color.
        :param int part: The part of the object to apply the style to (e.g., lv.PART.MAIN).
        :return: None

        UiFlow2 Code Block:

            |set_text_color.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_bg_color(lv.color_hex(0x000000), 255, lv.PART.MAIN | lv.STATE.DEFAULT)


    .. py:method:: set_pos(x, y)

        Set the position of the label.

        :param int x: The x-coordinate of the label.
        :param int y: The y-coordinate of the label.
        :return: None

        UiFlow2 Code Block:

            |set_pos.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_pos(100, 100)


    .. py:method:: set_x(x)

        Set the x-coordinate of the label.

        :param int x: The x-coordinate of the label.
        :return: None

        UiFlow2 Code Block:

            |set_x.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_x(100)


    .. py:method:: set_y(y)

        Set the y-coordinate of the label.

        :param int y: The y-coordinate of the label.
        :return: None

        UiFlow2 Code Block:

            |set_y.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_y(100)


    .. py:method:: set_size(width, height)

        Set the size of the label.

        :param int width: The width of the label.
        :param int height: The height of the label.
        :return: None

        UiFlow2 Code Block:

            |set_size.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_size(100, 50)


    .. py:method:: set_width(width)

        Set the width of the label.

        :param int width: The width of the label.
        :return: None

        UiFlow2 Code Block:

            |set_width.png|

            |set_width1.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.set_width(100)


    .. py::method:: get_width()

        Get the width of the label.

        :return: The width of the label.
        :rtype: int

        UiFlow2 Code Block:

            |get_width.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.get_width()


    .. py:method:: align_to(obj, align, x, y)

        Align the label to another object.

        :param lv.obj obj: The object to align to.
        :param int align: The alignment type.
        :param int x: The x-offset from the aligned object.
        :param int y: The y-offset from the aligned object.
        :return: None

        UiFlow2 Code Block:

            |align_to.png|

        MicroPython Code Block:

            .. code-block:: python

                label_0.align_to(page_0, lv.ALIGN.CENTER, 0, 0)
