"""Compare the copies of one seq_repeat.py run with R1A4's determinism comparer (helpers of R1A4/r1a4_compare.py, used unchanged:
seedcmp + identical = Netmorph files with pointer labels masked, pair table, receptor digest, cylinder positions and radii).
Pairs: copy 1 vs every later copy (same NES, one after another); with --ref <R1A4 round> also copy 1 vs that round's grown model of
the same network (other NES lifetime). Usage: seq_compare.py <runs/seq_*.json> [--ref s1]  -> <run>_compare.json; exit 0 if all identical, else 6."""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, '..', 'R1A4', 'r1a4_compare.py')
src = open(C).read(); cut = src.index("if sys.argv[1] == 'det':")
_argv = sys.argv; sys.argv = [C]; G = dict(__file__=C, __name__='r1a4_compare_helpers'); exec(compile(src[:cut], C, 'exec'), G); sys.argv = _argv
if len(sys.argv) < 2 or not os.path.isfile(sys.argv[1]):
    print('seq_compare: no run file given or found (%s): nothing to compare, skipped' % (sys.argv[1:] or 'none')); sys.exit(0)
run = json.load(open(sys.argv[1])); ref = sys.argv[sys.argv.index('--ref') + 1] if '--ref' in sys.argv else None
cp = run['copies']; base = cp['1']; out = dict(run=os.path.abspath(sys.argv[1]), recipe=run['recipe'], seed=run['seed'], growth_order=run.get('growth_order'), pairs={})
def add(label, Sa, Sb):
    if not (Sa.get('model_grown') and Sb.get('model_grown')): out['pairs'][label] = dict(error='missing grown model'); return
    c = G['seedcmp'](Sa, Sb); c['identical'] = G['identical'](c); out['pairs'][label] = c
    print(label, 'identical', c['identical'], 'pairs', c['pair_table']['pairs'], 'only_one', c['pair_table']['only_one'], 'digest', c['digest_identical'], 'grow_s', c['grow_s'])
for k in sorted(cp, key=int)[1:]: add('copy1_vs_copy%s' % k, base, cp[k])
if ref:
    R = G['run_of'](ref); hits = [S for S in R['seeds'].values() if S['name'] == os.path.splitext(os.path.basename(run['recipe']))[0]]
    if hits: add('copy1_vs_R1A4_%s' % ref, base, hits[0])
out['all_identical'] = bool(out['pairs']) and all(v.get('identical') for v in out['pairs'].values())
o = os.path.splitext(sys.argv[1])[0] + '_compare.json'; json.dump(out, open(o, 'w'), indent=1, default=str); print('all_identical', out['all_identical'], o)
sys.exit(0 if out['all_identical'] else 6)
