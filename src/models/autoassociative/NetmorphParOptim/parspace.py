"""Moved to src/components/paroptim/parspace.py.

This file forwards to it, so that scripts which add this directory to their
path (such as the mushroom body's Drosophila_phase1.py) keep working.
"""
import os as _os
import sys as _sys

_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', '..', 'components', 'paroptim'))
_sys.modules.pop('parspace', None)
from parspace import *  # noqa: E402,F401,F403
from parspace import save_parspace, load_levels, levels_from_samples, build_grid, check_in_range  # noqa: E402,F401
