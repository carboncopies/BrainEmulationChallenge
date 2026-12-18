#!/usr/bin/env python3
"""Pilot of draft labels for the Pyr->Int, Int->Pyr and Int->Int pathways, from stored
Netmorph output: no growing. For every completed sample of a labeled batch, it reads the
Netmorph neurons and synapses files and the patterns that recall_patterns found, and
writes one row per sample with:

  n_pyr, n_int                     cells by type
  syn_<pathway>                    synapse counts: pyrpyr_AMPA, pyrint_AMPA, intpyr_GABA, intint_GABA
  pyrint_in_median                 AMPA synapses each interneuron gets from all pyramidal cells (median over interneurons)
  pat_int_syn_max                  most AMPA synapses one interneuron gets from one pattern's cells (max over patterns
                                   and interneurons); the best case for recruitment
  pat_int_syn_median               median over patterns of the best-connected interneuron's count
  recruited_min, recruited_median  interneurons a fully active pattern recruits (>= -recruit_syn AMPA synapses from its
                                   cells), min and median over patterns
  intpyr_all_median                GABA synapses a pyramidal cell gets from all interneurons (median over cells): the
                                   upper bound of inhibition if every interneuron fired
  intpyr_all_share                 share of pyramidal cells that get >= -suppress_syn GABA synapses from all interneurons
  outside_suppressed_median        share of cells outside a pattern that get >= -suppress_syn GABA synapses from the
                                   interneurons that pattern recruits (median over patterns)
  intint_in_median                 GABA synapses an interneuron gets from other interneurons (median over interneurons)

Synapse thresholds come from the NES measurements (inhibition_requirements.py 0.1.0): an
interneuron fires with 14.0 nS = 15 AMPA synapses at weight 1 (0.98 nS each); stopping a
cell driven at 27.44 nS takes 36 nS of GABA arriving with the excitation = 45 GABA
synapses at weight 1 (0.8 nS each). A -weight below 1 scales both.

Example (from src/models/autoassociative):
  NetmorphParOptim/pathways/interneuron_pilot.py ExpsDB_phase0_nm2026.11.0.json \\
      NetmorphParOptim/Phase0_700_samples_nm2026.11.0-labeled-20261207-RS20240628-recall.xlsx \\
      NetmorphParOptim/Phase0_700_samples_nm2026.11.0-labeled-20261207-RS20240628-recall.json \\
      NetmorphParOptim/pathways/pilot/phase0_pilot.csv -workers 16
"""

import argparse
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import pattern_capacity as pc  # noqa: E402

AMPA_NS = 0.98
GABA_NS = 0.8


def connectome(outputdir):
    """Cell types in file order and synapse-count matrices per receptor type."""
    labels, types = [], []
    for l in pc._zstd_lines(pc._one(outputdir, '*_net.txt.neurons')):
        f = l.split(',')
        labels.append(f[1]); types.append(f[2])
    index = {lab: i for i, lab in enumerate(labels)}
    n = len(labels)
    M = {'AMPAR': np.zeros((n, n), np.int32), 'GABAR': np.zeros((n, n), np.int32), 'NMDAR': np.zeros((n, n), np.int32)}
    for l in pc._zstd_lines(pc._one(outputdir, '*_net.txt.synapses')):
        f = l.split(',')
        if f[1] in M:
            i, j = index.get(f[10]), index.get(f[11])
            if i is not None and j is not None and i != j:
                M[f[1]][i, j] += 1
    return np.array(types), M


def pilot_one(job):
    sample, outputdir, patterns, a = job
    try:
        types, M = connectome(outputdir)
        pyr = np.where(types == 'pyramidal')[0]
        itn = np.where(types == 'interneuron')[0]
        A, G = M['AMPAR'], M['GABAR']
        PI = A[np.ix_(pyr, itn)]    # pyramidal (pattern index order) -> interneuron
        IP = G[np.ix_(itn, pyr)]    # interneuron -> pyramidal
        II = G[np.ix_(itn, itn)]
        r = {'sample': sample, 'n_pyr': len(pyr), 'n_int': len(itn),
             'syn_pyrpyr_AMPA': int(A[np.ix_(pyr, pyr)].sum()), 'syn_pyrint_AMPA': int(PI.sum()),
             'syn_intpyr_GABA': int(IP.sum()), 'syn_intint_GABA': int(II.sum()),
             'pyrint_in_median': float(np.median(PI.sum(0))) if len(itn) else 0.0,
             'intint_in_median': float(np.median(II.sum(0))) if len(itn) else 0.0}
        allg = IP.sum(0)
        r['intpyr_all_median'] = float(np.median(allg))
        r['intpyr_all_share'] = float(np.mean(allg >= a['suppress_syn']))
        best, recruited, outside = [], [], []
        for p in patterns:
            p = np.array(p)
            from_pattern = PI[p].sum(0)               # AMPA synapses per interneuron from the pattern's cells
            best.append(int(from_pattern.max()) if len(itn) else 0)
            rec = np.where(from_pattern >= a['recruit_syn'])[0]
            recruited.append(len(rec))
            mask = np.ones(len(pyr), bool); mask[p] = False
            g_out = IP[rec][:, mask].sum(0) if len(rec) else np.zeros(mask.sum())
            outside.append(float(np.mean(g_out >= a['suppress_syn'])))
        r['n_patterns'] = len(patterns)
        r['pat_int_syn_max'] = max(best) if best else 0
        r['pat_int_syn_median'] = float(np.median(best)) if best else 0.0
        r['recruited_min'] = min(recruited) if recruited else 0
        r['recruited_median'] = float(np.median(recruited)) if recruited else 0.0
        r['outside_suppressed_median'] = float(np.median(outside)) if outside else 0.0
        return r
    except Exception as e:
        return {'sample': sample, 'error': str(e)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('expsdb')
    ap.add_argument('labeled', help='labeled sheet with the sampled parameters')
    ap.add_argument('patterns', help='JSON of patterns per sample written by relabel_patterns.py -recall')
    ap.add_argument('output', help='CSV to write; must not exist')
    ap.add_argument('-workers', type=int, default=8)
    ap.add_argument('-weight', type=float, default=1.0, help='synaptic weight assumed for Pyr->Int and Int->Pyr (def: 1.0)')
    ap.add_argument('-threshold_nS', type=float, default=14.0, help='interneuron firing threshold, one volley (def: 14.0)')
    ap.add_argument('-suppress_nS', type=float, default=36.0, help='GABA that stops a cell driven at 27.44 nS (def: 36.0)')
    a = ap.parse_args()
    if os.path.exists(a.output):
        sys.exit(f'{a.output} exists: not overwriting it.')
    pars = {'recruit_syn': math.ceil(a.threshold_nS / (AMPA_NS * a.weight) - 1e-9),
            'suppress_syn': math.ceil(a.suppress_nS / (GABA_NS * a.weight) - 1e-9)}
    print('Synapses needed: recruit an interneuron %d AMPA, suppress a cell %d GABA (weight %.2f)'
          % (pars['recruit_syn'], pars['suppress_syn'], a.weight))

    df = pd.read_excel(a.labeled)
    entries = {int(e['IN']['sample']): e for e in json.load(open(a.expsdb))['reservoir']}
    pats = json.load(open(a.patterns))['samples']
    jobs = []
    for s in range(len(df)):
        if str(s) not in pats or df.loc[s, 'usable_conns2'] < 0:
            continue
        jobs.append((s, entries[s]['OUT'].get('NetmorphOutputDirectory'), pats[str(s)]['patterns'], pars))
    with Pool(a.workers) as pool:
        rows = pool.map(pilot_one, jobs, chunksize=4)
    out = pd.DataFrame(rows).set_index('sample')
    parcols = [c for c in ('days', 'pyramidal', 'interneuron', 'minneuronseparation', 'shape.radius',
                           'shape.thickness', 'dm.weight', 'recall_patterns') if c in df.columns]
    out = df[parcols].join(out, how='inner')
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    out.to_csv(a.output)
    meta = {'script': 'interneuron_pilot.py', 'version': '0.1.0', 'args': vars(a), 'synapses_needed': pars,
            'errors': int(out['error'].notna().sum()) if 'error' in out else 0}
    with open(os.path.splitext(a.output)[0] + '.meta.json', 'w') as f:
        json.dump(meta, f, indent=1)
    print('Wrote %s (%d samples, %d errors)' % (a.output, len(out), meta['errors']))


if __name__ == '__main__':
    main()
