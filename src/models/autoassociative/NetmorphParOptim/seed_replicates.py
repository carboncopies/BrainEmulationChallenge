#!/usr/bin/env python3
"""Moved to src/components/paroptim/seed_replicates.py. This forwards to it."""
import os
import runpy
import sys

target = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'components', 'paroptim', 'seed_replicates.py')
sys.argv[0] = target
runpy.run_path(target, run_name='__main__')
