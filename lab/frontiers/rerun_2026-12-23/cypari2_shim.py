"""The chat's scripts import cypari2. On this Windows machine the same PARI library is packaged as cypari."""
from cypari import pari as _pari


def Pari():
    return _pari
