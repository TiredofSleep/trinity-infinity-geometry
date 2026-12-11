"""Old module name, kept for 0.3.x only (removed in 0.4): use orthojump.proofpanel.

This module is the same object as orthojump.proofpanel, so module-level settings such as MAX_CERT_ITEMS set through
either name take effect in both.
"""
import sys

from . import proofpanel as _proofpanel

sys.modules[__name__] = _proofpanel
