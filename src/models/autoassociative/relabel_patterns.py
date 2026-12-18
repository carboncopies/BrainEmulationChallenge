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

With -recall, it adds the general pattern label instead (pattern_count in
pattern_capacity.py: patterns of -min_size to -max_size cells, each recalled
from -cue_fraction of its cues, each keeping min_size cells of its own):

  recall_patterns        best count over the search seeds (-1: sample failed)
  recall_patterns_seeds  the count per search seed

and keeps the other columns as they are, so it can run on a sheet that already
has the 0.3.0 columns. New runs of gen_autonm_labels.py compute both directly.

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
        if a['recall']:
            r = pc.pattern_count(U, a['min_size'], a['max_size'], a['cue_size'], a['cue_fraction'],
                                 seeds=a['seeds'], tries=a['tries'])
            return sample, {'recall_patterns': r['count'], 'recall_patterns_seeds': ','.join(map(str, r['per_seed'])),
                            'usable_pyrpyr': int(U.sum()), 'patterns': r['patterns'], 'n_pyramidal': len(U),
                            'seconds': round(time.time() - t0, 1)}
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
    ap.add_argument('-recall', action='store_true', help='add the general label recall_patterns instead')
    ap.add_argument('-min_size', type=int, default=8, help='-recall: smallest pattern (def: 8)')
    ap.add_argument('-max_size', type=int, default=12, help='-recall: largest pattern tried (def: 12)')
    ap.add_argument('-cue_fraction', type=float, default=0.5, help='-recall: fraction of cues that must recall (def: 0.5)')
    ap.add_argument('-seeds', type=int, nargs='+', default=list(pc.DEFAULT_SEARCH_SEEDS))
    ap.add_argument('-tries', type=int, default=pc.DEFAULT_TRIES)
    a = ap.parse_args()
    if os.path.exists(a.output):
        sys.exit(f'{a.output} exists: not overwriting it.')

    df = pd.read_excel(a.labeled)
    entries = {}
    for e in json.load(open(a.expsdb))['reservoir']:
        entries[int(e['IN']['sample'])] = e  # last entry per sample
    pars = {k: getattr(a, k) for k in ('min_ampa_synapses', 'pattern_size', 'cue_size', 'seeds', 'tries',
                                       'recall', 'min_size', 'max_size', 'cue_fraction')}
    jobs = []
    for s in range(len(df)):
        if df.loc[s, 'usable_conns2'] < 0:
            continue
        outdir = entries[s]['OUT'].get('NetmorphOutputDirectory')
        jobs.append((s, outdir, pars))

    old_usable = df['usable_conns2'].copy()
    if a.recall:
        df['recall_patterns'] = -1
        df['recall_patterns_seeds'] = ''
    else:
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
            elif a.recall:
                for c in ('recall_patterns', 'recall_patterns_seeds'):
                    df.loc[s, c] = r[c]
                if 'usable_conns2_pyrint' in df.columns and df.loc[s, 'usable_conns2'] != r['usable_pyrpyr']:
                    print(f'sample {s}: usable_conns2 {df.loc[s, "usable_conns2"]} differs from the Netmorph files '
                          f'({r["usable_pyrpyr"]})', flush=True)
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
            'definition': (pc.general_definition(a.min_size, a.max_size, a.cue_size, a.cue_fraction, None, a.seeds, a.tries)
                           if a.recall else pc.definition(a.pattern_size, a.cue_size, a.seeds, a.tries))
                          | {'min_ampa_synapses': a.min_ampa_synapses},
            'samples': {str(s): details[s] for s in sorted(details)}}
    with open(os.path.splitext(a.output)[0] + '.json', 'x') as f:
        json.dump(meta, f, indent=1)
    errors = sum(1 for r in details.values() if 'error' in r)
    print(f'Wrote {a.output} ({len(jobs)} samples, {errors} errors) in {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
