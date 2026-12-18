#!/usr/bin/env python3
"""Write what a batch was for, and what it found, into the NES metadata of its outputs.

NES (1.9.0 and later) keeps a metadata file beside every stored Netmorph output
(NES Docs/Metadata.md). NES and PythonClient fill in how it was made; the "user"
section is ours. gen_autonm_labels.py (0.4.1 and later) writes it during a
batch (-batch, -tags, -description, -keep). This script does the same for
outputs that exist already, from the batch's ExpsDB file, and adds labels
computed later (relabel_patterns.py) under each label definition. Anyone who
finds an output in NES storage, or lists outputs by tag, then sees what it was
for, what it scored and why it is kept.

    annotate_storage.py --expsdb ExpsDB.json [...] [--batch NAME]
        [--tags a,b] [--description TEXT] [--doc PATH] [--keep REASON]
        [--relabel 'definitions/*/phase0.json' ...] [--no-results] [--write]

For each sample in the ExpsDB files, the latest run that has labels (else the
latest run) is the one annotated. User fields set:
    batch, sample, parameters, randomseed, labeler, results    from the ExpsDB
    tags, description, doc                                     from the arguments
    results_by_definition: {tag: {label: value}}               from --relabel files
    label_definitions_by_tag: {tag: definition}                 from --relabel files
--keep marks the output do_not_delete with that reason. Fields not named are
left as they are; every change is logged in the item's "changes".

A --relabel file (relabel_patterns.py output) holds a definition and labels by
sample. Its tag is the folder it sits in (definitions/<tag>/... ; a "replicates"
folder is skipped). A file named ...-RS<seed>.json applies only to runs with that
seed.

Without --write it only reports. Only the owner of an output or an admin may
change it: refusals are counted and listed, nothing else stops.

Run it with the repository venv (it uses PythonClient); the login comes from the
credentials file, as for the labeler.
"""

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'PythonClient'))

LABELS = ('usable_conns1', 'usable_conns2', 'usable_conns2_pyrint', 'robust_patterns', 'recall_patterns')


def entries(path):
    with open(path) as f:
        db = json.load(f)
    for group in db.values():
        for e in group:
            yield e


def latest_runs(paths):
    """{(file, sample): entry}: per sample the latest run with labels, else the latest run."""
    best = {}
    for p in paths:
        for e in entries(p):
            IN, OUT = e.get('IN', {}), e.get('OUT', {})
            if not OUT.get('NetmorphOutputDirectory'):
                continue
            k = (p, str(IN.get('sample')))
            score = (any(x in OUT for x in LABELS), str(IN.get('datetime', [''])[-1]))
            if k not in best or score >= best[k][0]:
                best[k] = (score, e)
    return {k: v[1] for k, v in best.items()}


def relabel_sets(paths):
    out = []
    for p in paths:
        with open(p) as f:
            r = json.load(f)
        parts = [x for x in os.path.normpath(os.path.dirname(os.path.abspath(p))).split(os.sep) if x != 'replicates']
        m = re.search(r'-RS(\d+)\.json$', p)
        out.append({'tag': parts[-1], 'seed': int(m.group(1)) if m else None, 'definition': r.get('definition', {}),
                    'samples': r.get('samples', {}), 'file': p})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--expsdb', nargs='+', action='extend', required=True, help='ExpsDB file(s) of the batch')
    ap.add_argument('--batch', help='batch name (default: leave the field as it is)')
    ap.add_argument('--tags', default='', help='comma-separated tags')
    ap.add_argument('--description', default='', help='what the batch was for and what came of it')
    ap.add_argument('--doc', default='', help='where it is written up (a path in the repository or a link)')
    ap.add_argument('--keep', default='', help='mark do_not_delete with this reason')
    ap.add_argument('--relabel', nargs='*', default=[], help='relabel_patterns.py output files (globs allowed)')
    ap.add_argument('--no-results', action='store_true',
                    help='leave "results" as it is (e.g. labels of an older labeler, explained in --description)')
    ap.add_argument('--write', action='store_true', help='write; without it, only report')
    ap.add_argument('-Host', default='localhost')
    ap.add_argument('-Port', default=8000, type=int)
    a = ap.parse_args()

    runs = latest_runs(a.expsdb)
    rel = relabel_sets([f for pat in a.relabel for f in sorted(glob.glob(pat))])
    tags = [t.strip() for t in a.tags.split(',') if t.strip()]
    plans = []
    for (p, sample), e in sorted(runs.items(), key=lambda kv: (kv[0][0], int(kv[0][1]) if kv[0][1].isdigit() else 0)):
        IN, OUT = e['IN'], e['OUT']
        oid = os.path.basename(os.path.normpath(OUT['NetmorphOutputDirectory']))
        f = {'sample': int(sample) if sample.isdigit() else sample, 'parameters': IN.get('pars', {}),
             'randomseed': IN.get('randomseed'), 'labeler': ', '.join(IN.get('scriptversion', [])),
             'results': {k: OUT[k] for k in LABELS if k in OUT}}
        if a.no_results:
            del f['results']
        if a.batch:
            f['batch'] = a.batch
        if tags:
            f['tags'] = tags
        if a.description:
            f['description'] = a.description
        if a.doc:
            f['doc'] = a.doc
        byd, defs = {}, {}
        for r in rel:
            if r['seed'] is not None and r['seed'] != IN.get('randomseed'):
                continue
            s = r['samples'].get(str(sample))
            if s is None:
                continue
            byd[r['tag']] = {k: v for k, v in s.items() if k in LABELS}
            defs[r['tag']] = r['definition']
        if byd:
            f['results_by_definition'] = byd
            f['label_definitions_by_tag'] = defs
        plans.append((oid, f))

    print(f'{len(plans)} outputs from {len(a.expsdb)} ExpsDB file(s); {len(rel)} relabel file(s).')
    if plans:
        oid, f = plans[0]
        show = dict(f)
        if 'label_definitions_by_tag' in show:
            show['label_definitions_by_tag'] = f'<{len(show["label_definitions_by_tag"])} definitions>'
        print(f'First: {oid}\n' + json.dumps(show, indent=1))
        print('do_not_delete:', repr(a.keep) if a.keep else 'not changed')
    if not a.write:
        print('Nothing written (add --write).')
        return

    from BrainGenix.Tools.BatchRun.BatchRun import ConnectClient
    c = ConnectClient(a.Host, a.Port, False)
    done, refused = Counter(), []
    for oid, f in plans:
        try:
            c.Storage_SetMetadata('NetmorphOutput', oid, **f)
            if a.keep:
                c.Storage_SetDoNotDelete('NetmorphOutput', oid, True, a.keep)
            done['ok'] += 1
        except Exception as e:
            refused.append((oid, str(e)[-200:]))
    print(f'Written: {done["ok"]}; refused: {len(refused)}.')
    for oid, err in refused[:10]:
        print(f'  {oid}: {err}')


if __name__ == '__main__':
    main()
