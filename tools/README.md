# uiflow-micropyton tools

## NVS partition generator

`nvs_partition_gen.py` uses Python 3 and the `cryptography` package from the same
Python environment. The ESP-IDF Python environment already includes this package.
For a separate environment, install it with `python -m pip install cryptography`.
`future` and `distutils` are not required.

Run `python tools/nvs_partition_gen.py --help` from the repository root for commands.

## Basic release images

Build each Basic variant with `make -C m5stack BOARD=<board> pack_all`.
The shorter `pack` image preserves user data during `make flash` and has no
release filename. On Basic 4 MB, the user partition also contains the UI.
