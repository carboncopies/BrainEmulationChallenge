#!/usr/bin/env python3
"""usage: fix_member_block.py raw.json : writes <rundir>/member_block_posttrim.json with the per-member totals taken from the NES read-back record (cell_excitatory_input_readback), next to the pre-trim values in flags.member_block. The raw file is not modified."""
import sys, json, os
fn = sys.argv[1]; d = json.load(open(fn)); cr = d['cell_excitatory_input_readback']; out = {}
for m, r in d['flags']['member_block'].items():
    a, n, t = cr[m]; out[m] = dict(d=r.get('d'), pretrim_ampa_plus_nmda=r.get('ampa_plus_nmda'), readback_ampa=a, readback_nmda=n, readback_ampa_plus_nmda=t, diff=round(r.get('ampa_plus_nmda', t) - t, 3))
json.dump(dict(tag=d['tag'], note='flags.member_block is computed before the Addendum 10 pair trim (pre-trim); readback_* are the NES read-back values (authoritative)', members=out), open(os.path.dirname(fn) + '/member_block_posttrim.json', 'w'), indent=1)
print(d['tag'], 'members with diff > 0.01:', sum(1 for v in out.values() if v['diff'] > 0.01), 'max diff', max(v['diff'] for v in out.values()))
