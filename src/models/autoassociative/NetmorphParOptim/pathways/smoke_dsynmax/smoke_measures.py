#!/usr/bin/env python3
"""Pathway measures for the D_synmax smoke test: for each dsyn<value>/ExpsDB.json, read the grown
network's Netmorph output, find its recall patterns (pattern_capacity.pattern_count, the
recall_patterns definition: 8-12 cells, cue 4, 50% of cues, 8 AMPA synapses per usable pair) and
compute the interneuron_pilot.py measures. Writes smoke_measures.csv beside this script.
Run from this folder with the analysis venv:  ~/venvs/paroptim/bin/python smoke_measures.py
"""
import glob
import json
import os
import sys

import pandas as pd

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..'))          # interneuron_pilot.py
sys.path.insert(0, os.path.join(here, '..', '..', '..'))  # pattern_capacity.py
import pattern_capacity as pc  # noqa: E402
import interneuron_pilot as ip  # noqa: E402

pars = {'recruit_syn': 15, 'suppress_syn': 45}
rows = []
for db in sorted(glob.glob(os.path.join(here, 'dsyn*', 'ExpsDB.json'))):
    d = os.path.basename(os.path.dirname(db))
    e = json.load(open(db))['reservoir'][-1]
    outdir = e['OUT'].get('NetmorphOutputDirectory')
    U = pc.usable_from_netmorph(outdir, 8)
    r = pc.pattern_count(U, 8, 12, 4, 0.5)
    row = ip.pilot_one((0, outdir, r['patterns'], pars))
    row.update({'D_synmax_um': float(d[4:]), 'recall_patterns': r['count'], 'outputdir': outdir})
    rows.append(row)
out = pd.DataFrame(rows).set_index('D_synmax_um').sort_index()
out.to_csv(os.path.join(here, 'smoke_measures.csv'))
pd.set_option('display.width', 250)
print(out.drop(columns=['outputdir', 'sample']).T.to_string())
