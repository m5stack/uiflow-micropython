#########
Cardputer
#########

.. include:: ../refs/controllers.cardputer.ref


**********
Startup UI
**********

The current launcher contains ``SETTING``, ``DEVELOP``, and ``EZDATA``.
The ``APP.RUN`` and ``APP.LIST`` sections below describe earlier firmware.
For automatic program execution and the serial prompt, see :ref:`startup-repl`.

Launcher
********

|launcher.png|

``FN`` + ``LEFT`` and ``FN`` + ``RIGHT`` key cycle through the available applications.

``Enter`` launches the selected application.


Setting
*******

|setting.png|

``FN`` + ``LEFT`` and ``FN`` + ``RIGHT`` key cycle through the available applications.

``Enter`` launches the selected application.

``BtnA`` quits the application.


WLAN
====

|wlan.png|

``FN`` + ``UP`` and ``FN`` + ``DOWN`` keys select the corresponding input box or button.

``Enter`` performs the corresponding action.

``BtnA`` quits the application.


Gerneral
========

|general.png|

The ``FN`` + ``UP`` and ``FN`` + ``DOWN`` keys select menus.

``Enter`` set.

``BtnA`` quits the application.


Develop
*******

|develop.png|

``BtnA`` quits the application.


APP.RUN
*******

|apprun.png|

``FN`` + ``LEFT`` and ``FN`` + ``RIGHT`` keys select the corresponding execution action.

``Enter`` runs main.py according to the corresponding action.

``BtnA`` quits the application.


APP.LIST
********

|applist.png|

``FN`` + ``UP`` and ``FN`` + ``DOWN`` cycle through the available applications.

``Enter`` key runs the application once.

``A`` key runs the application always.

``BtnA`` quits the application.


********
Keyboard
********

Use ``hardware.MatrixKeyboard`` to read the built-in keyboard. Call
``tick()`` in each loop to scan the keys before reading. See
:ref:`cardputer-adv-key-codes` for the key codes and modifier sequences on
both models.
