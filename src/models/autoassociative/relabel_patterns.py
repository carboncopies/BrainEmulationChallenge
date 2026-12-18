#!/usr/bin/env python3
"""Add the pattern-capacity label to an already labeled batch, from stored Netmorph output.

For every sample of a labeled spreadsheet, find its Netmorph output directory in
the experiments database (ExpsDB, the last entry per sample), rebuild the
usable Pyr->Pyr connections from the synapse file, and count the disjoint robust
patterns (see pattern_capacity.py). Writes a new spreadsheet with the labels
as gen_autonm_labels.py 0.3.0 defines them, and a JSON file with the patterns
found and the label definition:

  usable_conns2          usable pyramidal-to-pyramidal pairs, from the Netmorph files
  usable_conns2_pyrint   usable pyramidal-to-interneuron pairs: the input's
                         usable_conns2 (0.2.0 and earlier: pyramidal to any cell)
                         minus the above
  robust_patterns        best count over the search seeds (-1: sample failed)
  robust_patterns_seeds  the count per search seed, e.g. "6,7,7,6,..."

New runs of gen_autonm_labels.py compute robust_patterns directly.

Example (from src/models/autoassociative):
  ./relabel_patterns.py ExpsDB_phase0_nm2026.11.0.json \\
      NetmorphParOptim/Phase0_700_samples_nm2026.11.0-labeled-20261207-RS20240628.xlsx \\
      NetmorphParOptim/Phase0_700_samples_nm2026.11.0-labeled-20261207-RS20240628-patterns.xlsx -workers 16
"""

import argparse
import json
import os
import sys
import time
from multiprocessing import Pool

import pandas as pd

import pattern_capacity as pc


def label_one(job):
    sample, outputdir, a = job
    t0 = time.time()
    try:
        U = pc.usable_from_netmorph(outputdir, a['min_ampa_synapses'])
        r = pc.robust_pattern_count(U, a['pattern_size'], a['cue_size'], seeds=a['seeds'], tries=a['tries'])
        return sample, {'robust_patterns': r['count'], 'robust_patterns_seeds': ','.join(map(str, r['per_seed'])),
                        'usable_pyrpyr': int(U.sum()), 'patterns': r['patterns'], 'n_pyramidal': len(U),
                        'seconds': round(time.time() - t0, 1)}
    except Exception as e:
        return sample, {'error': f'{type(e).__name__}: {e}'}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('expsdb')
    ap.add_argument('labeled')
    ap.add_argument('output', help='new spreadsheet; must not exist')
    ap.add_argument('-workers', type=int, default=8)
    ap.add_argument('-min_ampa_synapses', type=int, default=8, help='AMPA synapses that make a pair usable (def: 8 = 6.86 nS)')
    ap.add_argument('-pattern_size', type=int, default=8)
    ap.add_argument('-cue_size', type=int, default=4)
    ap.add_argument('-seeds', type=int, nargs='+', default=list(pc.DEFAULT_SEARCH_SEEDS))
    ap.add_argument('-tries', type=int, default=pc.DEFAULT_TRIES)
    a = ap.parse_args()
    if os.path.exists(a.output):
        sys.exit(f'{a.output} exists: not overwriting it.')

    df = pd.read_excel(a.labeled)
    entries = {}
    for e in json.load(open(a.expsdb))['reservoir']:
        entries[int(e['IN']['sample'])] = e  # last entry per sample
    pars = {k: getattr(a, k) for k in ('min_ampa_synapses', 'pattern_size', 'cue_size', 'seeds', 'tries')}
    jobs = []
    for s in range(len(df)):
        if df.loc[s, 'usable_conns2'] < 0:
            continue
        outdir = entries[s]['OUT'].get('NetmorphOutputDirectory')
        jobs.append((s, outdir, pars))

    old_usable = df['usable_conns2'].copy()
    df['usable_conns2_pyrint'] = -1
    df['robust_patterns'] = -1
    df['robust_patterns_seeds'] = ''
    details = {}
    t0 = time.time()
    with Pool(a.workers) as pool:
        for k, (s, r) in enumerate(pool.imap_unordered(label_one, jobs), 1):
            details[s] = r
            if 'error' in r:
                print(f'sample {s}: {r["error"]}', flush=True)
            else:
                for c in ('robust_patterns', 'robust_patterns_seeds'):
                    df.loc[s, c] = r[c]
                df.loc[s, 'usable_conns2'] = r['usable_pyrpyr']
                df.loc[s, 'usable_conns2_pyrint'] = old_usable[s] - r['usable_pyrpyr']
                if old_usable[s] < r['usable_pyrpyr']:
                    print(f'sample {s}: usable_conns2 {old_usable[s]} is below the Pyr-Pyr count {r["usable_pyrpyr"]}: '
                          'the input labels are not pyramidal-to-any-cell counts', flush=True)
            if k % 25 == 0 or k == len(jobs):
                print(f'{k}/{len(jobs)} samples, {time.time() - t0:.0f} s', flush=True)

    with open(a.output, 'xb') as f:
        df.to_excel(f, index=False)
    meta = {'labeled_input': os.path.basename(a.labeled), 'expsdb': os.path.basename(a.expsdb),
            'definition': pc.definition(a.pattern_size, a.cue_size, a.seeds, a.tries) | {'min_ampa_synapses': a.min_ampa_synapses},
            'samples': {str(s): details[s] for s in sorted(details)}}
    with open(os.path.splitext(a.output)[0] + '.json', 'x') as f:
        json.dump(meta, f, indent=1)
    errors = sum(1 for r in details.values() if 'error' in r)
    print(f'Wrote {a.output} ({len(jobs)} samples, {errors} errors) in {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
