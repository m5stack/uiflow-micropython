# uiflow-micropyton tools

## NVS partition generator

`nvs_partition_gen.py` uses Python 3 and the `cryptography` package from the same
Python environment. The ESP-IDF Python environment already includes this package.
For a separate environment, install it with `python -m pip install cryptography`.
`future` and `distutils` are not required.

Run `python tools/nvs_partition_gen.py --help` from the repository root for commands.
