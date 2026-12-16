"""(added 2026-12-15) spike_analysis/fscore.py, the generic functional scorer of the Atlas pilots, in the tester's dynamic block.
- The file is byte-identical to the version pinned by sha256 in the Atlas preregistrations (1bf7afe93f4b).
- Golden: Atlas c01 run D1 reproduces its stored score.json / score.md exactly.
- Synthetic XOR-like run: per-condition table (rate, Wilson CI, FP/FN, latency) and every criterion stat, PASS and FAIL.
- Several simulations at once (pairs file, '-' as second argument)."""
import os, sys, json, hashlib, subprocess, tempfile, unittest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SA = os.path.join(HERE, 'spike_analysis'); sys.path.insert(0, SA)
import fscore as F
GOLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'fscore_c01_D1')
PINNED = '1bf7afe93f4b'

def run(*args):
    return subprocess.run([sys.executable, os.path.join(SA, 'fscore.py')] + list(args), capture_output=True, text=True)

# XOR-like: arm 'design' answers XOR on readout cell 9; arm 'null' responds to everything. Onsets every 100 ms.
EXP = {'00': 0, '01': 1, '10': 1, '11': 0}
def trials(arm, reps=4, t0=0.0):
    T, t = [], t0
    for r in range(reps):
        for c, e in EXP.items(): T.append(dict(id='%s-%s-%d' % (arm, c, r), t_on_ms=t, arm=arm, condition=c, expected=e, readout=[9])); t += 100.0
    return T
def spikes(T, respond, lat=10.0, n=1):
    s = {}
    for tr in T:
        if respond(tr): s.setdefault('9', []).extend(tr['t_on_ms'] + lat + k for k in range(n))
    s.setdefault('3', []).append(1e6)                                       # another cell, outside every window: ignored
    return s
CRIT = {'window_ms': [5, 40], 'respond_min_spikes': 1, 'criteria': [
    {'id': 'TT', 'arm': 'design', 'conditions': ['00', '01', '10', '11'], 'stat': 'frac_correct', 'min': 0.95, 'each': True, 'role': 'gate'},
    {'id': 'TTpool', 'arm': 'null', 'conditions': ['00', '01', '10', '11'], 'stat': 'frac_correct', 'min': 0.6, 'each': False, 'role': 'report'},
    {'id': 'NULL', 'arm': 'null', 'conditions': ['00', '01', '10', '11'], 'stat': 'any_condition_below', 'max': 0.95, 'role': 'gate'},
    {'id': 'RMIN', 'arm': 'design', 'conditions': ['01', '10'], 'stat': 'rate_min', 'min': 1.0},
    {'id': 'RMAX', 'arm': 'design', 'conditions': ['00', '11'], 'stat': 'rate_max', 'max': 0.0},
    {'id': 'SEL', 'arm': 'design', 'stat': 'rate_diff', 'a': ['01'], 'b': ['00'], 'min': 0.5, 'role': 'report'},
    {'id': 'RATIO', 'arm': 'null', 'stat': 'count_ratio', 'a': ['11'], 'b': ['01'], 'min': 1.5, 'role': 'report'}]}

class TestFscore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = self.tmp.name
    def tearDown(self): self.tmp.cleanup()
    def write(self, name, obj):
        p = os.path.join(self.d, name)
        with open(p, 'w') as f: json.dump(obj, f)
        return p

    def test_pinned_hash(self):
        with open(os.path.join(SA, 'fscore.py'), 'rb') as f: self.assertEqual(hashlib.sha256(f.read()).hexdigest()[:12], PINNED)

    def test_golden_c01_D1(self):
        out = os.path.join(self.d, 'out'); crit = os.path.join(self.d, 'criteria.json')
        with open(os.path.join(GOLD, 'criteria.json')) as a, open(crit, 'w') as b: b.write(a.read())
        p = run(os.path.join(GOLD, 'trials.json'), os.path.join(GOLD, 'spikes.json'), crit, out); self.assertEqual(p.returncode, 0, p.stderr)
        with open(os.path.join(out, 'score.json')) as f: got = json.load(f)
        with open(os.path.join(GOLD, 'expected_score.json')) as f: exp = json.load(f)
        self.assertEqual(got.pop('criteria_file'), crit); exp.pop('criteria_file'); self.assertEqual(got, exp)
        with open(os.path.join(out, 'score.md')) as a, open(os.path.join(GOLD, 'expected_score.md')) as b: self.assertEqual(a.read(), b.read())
        self.assertEqual([(c['id'], c['verdict']) for c in got['criteria']], [('TT', 'FAIL'), ('NULL', 'PASS'), ('SEL', 'FAIL')])

    def test_table_and_criteria(self):
        Td, Tn = trials('design'), trials('null', t0=10000.0)
        s = spikes(Td, lambda tr: EXP[tr['condition']] == 1)
        s2 = spikes(Tn, lambda tr: True, lat=20.0, n=2)
        for k, v in s2.items(): s.setdefault(k, []).extend(v)
        rows = F.score_trials([(Td + Tn, s)], CRIT); tab = F.table(rows)
        d01 = tab['design']['01']; d00 = tab['design']['00']; n11 = tab['null']['11']
        self.assertEqual((d01['n'], d01['n_respond'], d01['rate'], d01['frac_correct'], d01['fp'], d01['fn'], d01['median_latency_ms']), (4, 4, 1.0, 1.0, 0, 0, 10.0))
        self.assertEqual((d00['rate'], d00['frac_correct'], d00['median_latency_ms']), (0.0, 1.0, None))
        self.assertEqual((n11['rate'], n11['frac_correct'], n11['fp'], n11['mean_count']), (1.0, 0.0, 4, 2.0))
        self.assertEqual(d01['rate_ci95'], F.wilson(4, 4)); self.assertEqual(F.wilson(4, 4), [0.5101, 1.0]); self.assertEqual(F.wilson(0, 0), [None, None])
        v = {c['id']: F.judge(tab, c) for c in CRIT['criteria']}
        self.assertEqual({k: x[0] for k, x in v.items()}, dict(TT=True, TTpool=False, NULL=True, RMIN=True, RMAX=True, SEL=True, RATIO=False))
        self.assertAlmostEqual(v['TTpool'][1], 0.5); self.assertEqual(v['SEL'][1], dict(a=1.0, b=0.0)); self.assertEqual(v['RATIO'][1], dict(a=2.0, b=2.0))
        with self.assertRaises(ValueError): F.judge(tab, dict(arm='design', stat='nope'))

    def test_window_and_threshold(self):
        T = trials('design', reps=1); s = {'9': [T[1]['t_on_ms'] + 4.9, T[2]['t_on_ms'] + 40.0, T[3]['t_on_ms'] + 39.9]}   # [5, 40): 4.9 and 40.0 are outside
        tab = F.table(F.score_trials([(T, s)], CRIT))
        self.assertEqual([tab['design'][c]['n_respond'] for c in ('00', '01', '10', '11')], [0, 0, 0, 1])
        tab2 = F.table(F.score_trials([(T, {'9': [T[1]['t_on_ms'] + 10]})], dict(CRIT, respond_min_spikes=2)))
        self.assertEqual(tab2['design']['01']['n_respond'], 0)

    def test_cli_pairs_mode(self):
        Ta, Tb = trials('design', reps=2), trials('design', reps=2)
        good = spikes(Ta, lambda tr: EXP[tr['condition']] == 1); bad = spikes(Tb, lambda tr: True)   # second sim: responds to 00 and 11 too
        pairs = [dict(trials=self.write('ta.json', dict(trials=Ta)), spikes=self.write('sa.json', good)), dict(trials=self.write('tb.json', dict(trials=Tb)), spikes=self.write('sb.json', bad))]
        crit = self.write('crit.json', dict(CRIT, criteria=CRIT['criteria'][:1])); out = os.path.join(self.d, 'o')
        p = run(self.write('pairs.json', pairs), '-', crit, out); self.assertEqual(p.returncode, 0, p.stderr)
        with open(os.path.join(out, 'score.json')) as f: r = json.load(f)
        self.assertEqual(r['scorer_sha256_12'], PINNED); self.assertEqual(len(r['rows']), 16)
        self.assertEqual(r['table']['design']['00']['frac_correct'], 0.5); self.assertEqual(r['criteria'][0]['verdict'], 'FAIL')
        self.assertTrue(os.path.exists(os.path.join(out, 'score.md')))

if __name__ == '__main__': unittest.main()
