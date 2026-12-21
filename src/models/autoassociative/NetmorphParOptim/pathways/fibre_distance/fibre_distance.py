#!/usr/bin/env python3
"""Fibre-distance check for the autoassociative interneuron pathways (lab notebook, Node 20260912140655.1).

Netmorph's synapse rule ("crossing line-piece" model, synapse_formation_model.cc) forms a synapse where
an axon piece and a dendrite piece cross, when TU <= D_synmax.<pre>.<post>. TU is the distance between
the two pieces' centrelines at the crossing; fibre radii are not subtracted. The synapses file records
both contact points (T on the axon, U on the dendrite), and the node files record every fibre piece's
diameter, so other contact rules can be applied offline to a network grown with a large D_synmax
(here 3.0 um for every pathway, so the list holds every crossing within 3 um).

For each pathway it reports:
  crossings          crossings within 3 um (unique axon piece x dendrite piece)
  overlap_share      share of those whose fibres overlap (TU < r_axon + r_dendrite): fibres growing through each other
  for each rule      synapse count (rows of the main receptor: AMPA for pyramidal presynaptic, GABA for interneuron)

Rules:
  centre:Dpp/Dint    TU <= D (as Netmorph does now); Dpp for Pyr->Pyr, Dint for every pathway with an interneuron
  surface:Dpp/Dint   TU - r_axon - r_dendrite <= D: the gap between the fibre surfaces
  surface@A:Dpp/Dint the same with every axon given diameter A um (Netmorph's Rall axons are about as thick
                     as dendrites, median 0.85 um; CA3 axons are thinner), a lower bound for the surface rule

With -measures, each rule's filtered synapse list is written to <workdir>/<rule>/ beside a link to the
neurons file, and the interneuron_pilot.py measures (recruitment, suppression) are computed on it with
the recall patterns found in that rule's own Pyr->Pyr connectome.

Example (from this folder, analysis venv):
  ~/venvs/paroptim/bin/python fibre_distance.py dsyn3.0all/ExpsDB.json -measures -out fibre_distance.csv
"""

__version__ = '0.1.0'

import argparse
import json
import math
import os
import sys

import numpy as np
import pandas as pd

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..'))          # interneuron_pilot.py
sys.path.insert(0, os.path.join(here, '..', '..', '..'))  # pattern_capacity.py
import pattern_capacity as pc  # noqa: E402
import interneuron_pilot as ip  # noqa: E402

RULES = ['centre:1.0/0.1', 'centre:1.0/0.4', 'centre:1.0/0.7', 'centre:1.0/1.0',
         'surface:1.0/0.0', 'surface:1.0/0.1', 'surface:0.5/0.1', 'surface@0.3:1.0/0.1', 'surface@0.3:0.5/0.1']
SHORT = {'pyramidal': 'Pyr', 'interneuron': 'Int'}


def load(outdir):
    types = {}
    for l in pc._zstd_lines(pc._one(outdir, '*_net.txt.neurons')):
        f = l.split(',')
        types[f[1]] = f[2]
    diam = {}
    for kind in ('continuationnodes', 'bifurcationnodes', 'growthcones'):
        for l in pc._zstd_lines(pc._one(outdir, '*_net.txt.' + kind)):
            f = l.split(',')
            diam[f[1]] = (float(f[8]), f[2], types.get(f[6]))   # diameter, fibre type, cell type
    rows = []
    for l in pc._zstd_lines(pc._one(outdir, '*_net.txt.synapses')):
        f = l.split(',')
        T = np.array(f[2:5], float); U = np.array(f[5:8], float)
        rows.append((f[1], f[8], f[9], f[10], f[11], float(np.linalg.norm(T - U)), l))
    syn = pd.DataFrame(rows, columns=['receptor', 'apiece', 'dpiece', 'pre', 'post', 'TU', 'line'])
    syn['pretype'] = syn.pre.map(types); syn['posttype'] = syn.post.map(types)
    syn['pathway'] = syn.pretype.map(SHORT) + '->' + syn.posttype.map(SHORT)
    syn['ra'] = syn.apiece.map(lambda p: diam.get(p, (np.nan,))[0] / 2)
    syn['rd'] = syn.dpiece.map(lambda p: diam.get(p, (np.nan,))[0] / 2)
    syn['gap'] = syn.TU - syn.ra - syn.rd
    return types, diam, syn


def keep(syn, rule):
    kind, d = rule.split(':')
    dpp, dint = (float(x) for x in d.split('/'))
    D = np.where(syn.pathway == 'Pyr->Pyr', dpp, dint)
    if kind == 'centre':
        return syn.TU <= D
    if kind.startswith('surface@'):
        return syn.TU - float(kind[8:]) / 2 - syn.rd <= D
    return syn.gap <= D


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('expsdb', help='ExpsDB.json of the network grown with every D_synmax at 3.0 um')
    ap.add_argument('-out', default='fibre_distance.csv')
    ap.add_argument('-measures', action='store_true', help='also compute the interneuron_pilot measures per rule')
    ap.add_argument('-workdir', default='work', help='where filtered synapse lists go (def: work)')
    a = ap.parse_args()
    outdir = json.load(open(a.expsdb))['reservoir'][-1]['OUT']['NetmorphOutputDirectory']
    types, diam, syn = load(outdir)
    missing = int(syn.ra.isna().sum() + syn.rd.isna().sum())
    print(f'{outdir}: {len(syn)} synapse rows, {len(diam)} fibre pieces with a diameter, '
          f'{missing} synapse ends without a diameter')

    # diameters of fibre pieces that carry synapses, per cell type and fibre type
    dd = pd.DataFrame(diam.values(), columns=['diameter', 'fibre', 'cell'])
    print('\nFibre diameters (um), all pieces:')
    print(dd.groupby(['cell', 'fibre']).diameter.describe(percentiles=[.1, .5, .9]).round(2).to_string())

    main_rec = np.where(syn.pretype == 'pyramidal', 'AMPAR', 'GABAR')
    syn['main'] = syn.receptor == main_rec
    contacts = syn.drop_duplicates(['apiece', 'dpiece'])
    out = {}
    for pw, g in contacts.groupby('pathway'):
        out[pw] = {'crossings_3um': len(g), 'overlap_share': round(float((g.gap < 0).mean()), 3),
                   'TU_median': round(float(g.TU.median()), 3), 'ra_median': round(float(g.ra.median()), 3),
                   'rd_median': round(float(g.rd.median()), 3), 'rsum_p10': round(float((g.ra + g.rd).quantile(.1)), 3)}
    m = syn[syn.main]
    for rule in RULES:
        k = keep(m, rule)
        for pw, g in m[k].groupby('pathway'):
            out[pw][rule] = len(g)
        # overlap among the synapses this rule keeps
        for pw, g in contacts[keep(contacts, rule)].groupby('pathway'):
            out[pw]['overlap_share ' + rule] = round(float((g.gap < 0).mean()), 3)
    res = pd.DataFrame(out).T
    pd.set_option('display.width', 250)
    print('\nPer pathway:'); print(res.T.to_string())
    res.T.to_csv(a.out)

    if a.measures:
        neurons = pc._one(outdir, '*_net.txt.neurons')
        rows = []
        pars = {'recruit_syn': 15, 'suppress_syn': 45}
        for rule in RULES:
            wd = os.path.join(a.workdir, rule.replace(':', '_').replace('/', '-').replace('@', 'A'))
            os.makedirs(wd, exist_ok=True)
            link = os.path.join(wd, 'rule_net.txt.neurons')
            if not os.path.exists(link):
                os.symlink(neurons, link)
            with open(os.path.join(wd, 'rule_net.txt.synapses'), 'w') as f:
                f.write('\n'.join(syn.line[keep(syn, rule)]) + '\n')
            U = pc.usable_from_netmorph(wd, 8)
            r = pc.pattern_count(U, 8, 12, 4, 0.5)
            row = ip.pilot_one((rule, wd, r['patterns'], pars))
            row['recall_patterns'] = r['count']
            rows.append(row)
        mm = pd.DataFrame(rows).set_index('sample')
        print('\nMeasures per rule (weight 1: 15 AMPA synapses recruit, 45 GABA synapses suppress):')
        print(mm.T.to_string())
        mm.to_csv(os.path.splitext(a.out)[0] + '_measures.csv')


if __name__ == '__main__':
    main()
