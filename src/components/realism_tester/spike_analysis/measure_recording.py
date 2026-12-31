#!/usr/bin/env python3
"""The dynamic measures of a recording as text, without a model: measure_recording.py FILE_OR_FOLDER [...]
The same measures as in the tester's report (rt/dynamics.py), from any format rt/recordings.py knows. A recall run and its training run: give the folder."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rt import dynamics, recordings

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1].startswith('-'): raise SystemExit(__doc__)
    for p in sys.argv[1:]:
        rs, notes = recordings.read(p)
        for n in notes: print('NOTE', n)
        if not rs: print('n/a: no spike data found in', p)
        for r in rs: print('\n'.join(dynamics.text(dynamics.measure(r))), end='\n\n')
