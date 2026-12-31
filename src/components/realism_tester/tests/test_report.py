"""Tests for the even-spread reference, hexagon regions and the explanations in the report (added 2026-12-31)."""
import os, sys, json, re, tempfile, unittest, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from rt.model import Model, AXON, DEND
from rt import extra, stats, grids, evenspread, explain, io_netmorph, report, compare
from test_core import tiny, SYN
from test_extra import clp

DISC = dict(name='In', shape='disc', center=[0, 0, 0], radius=200.0, thickness=40.0, volume_um3=np.pi * 200 ** 2 * 40)

def patch(gather, n=40, region=DISC):
    """n cells evenly spread in a disc, each with 40 straight neurites of 60 um: around the soma, or (gather) around the disc centre."""
    rng = np.random.default_rng(3); r = 200 * np.sqrt(rng.random(n)); a = rng.random(n) * 2 * np.pi
    soma = np.c_[r * np.cos(a), r * np.sin(a), rng.uniform(-20, 20, n)]; cell = np.repeat(np.arange(n), 40); b = rng.random(len(cell)) * 2 * np.pi
    start = soma[cell] * ([0, 0, 1] if gather else [1, 1, 1]); end = start + 60 * np.c_[np.cos(b), np.sin(b), np.zeros(len(b))]
    return Model(['a'] * n, soma, [5] * n, cell, np.full(len(cell), AXON), start, end, None, [], [], np.zeros((0, 3)), [], region=region)

def measures(m, **kw):
    G, _, _ = grids.build(m); X, _, _ = extra.compute(m, G); E, notes = evenspread.compute(m, X, **kw); X.update(E); return X, notes

class TestEvenSpread(unittest.TestCase):
    def test_even_is_one_and_gathered_is_not(self):
        even, _ = measures(patch(False)); ball, _ = measures(patch(True))
        self.assertAlmostEqual(even['pileup_crowding.axon.a']['mean'], 1.0, delta=0.15)
        self.assertGreater(ball['pileup_crowding.axon.a']['mean'], 5)
        self.assertLess(ball['pileup_cv.axon.a']['mean'], ball['pileup_cv_even.axon.a']['mean'])   # why the unevenness is not the gate: a perfect ball looks even
        self.assertEqual(even['pileup_cv_even.axon.a']['n'], evenspread.DRAWS)
    def test_repeatable_and_off(self):
        a, _ = measures(patch(True)); b, _ = measures(patch(True)); self.assertEqual(a, b)
        c, notes = measures(patch(True), draws=0); self.assertNotIn('pileup_crowding.axon.a', c); self.assertIn('turned off', notes[0])
    def test_without_region_uses_the_soma_outline(self):
        x, _ = measures(patch(False, region=None)); self.assertIn('outline of the somata', x['pileup_cv_even.axon.a']['note'])
        self.assertTrue(0.75 < x['pileup_crowding.axon.a']['mean'] < 1.05)   # the outline is smaller than the region, so the even spread is denser
    def test_one_cell_has_no_reference(self):
        x, notes = measures(patch(False, n=1)); self.assertNotIn('pileup_crowding.axon.a', x); self.assertIn('only one cell', notes[0])
    def test_each_cell_stays_in_its_own_region(self):
        m = patch(False); far = dict(DISC, name='B', center=[5000, 0, 0]); m.region = dict(shape='regions', regions=[DISC, far]); m.meta['cell_regions'] = ['In'] * 20 + ['B'] * 20
        out, src = evenspread._outlines(m, np.arange(40)); self.assertEqual([len(o[0]) for o in out], [20, 20]); self.assertIn('own region', src)
        q = evenspread._place(np.random.default_rng(1), 200, *out[1][1:]) if out[1][2][0] > 4000 else evenspread._place(np.random.default_rng(1), 200, *out[0][1:])
        self.assertTrue((q[:, 0] > 4700).all())

class TestHexagon(unittest.TestCase):
    def test_region(self):
        r = io_netmorph.read_region(clp('shape=regions;\nregions=In;\nIn.shape=hexagon;\nIn.centerZ=-300;\nIn.shape.radius=110;\nIn.shape.thickness=20;\n'))
        self.assertEqual(r['shape'], 'hexagon'); self.assertAlmostEqual(r['volume_um3'], 1.5 * 3 ** 0.5 * 110 ** 2 * 20)
        self.assertAlmostEqual(np.pi * r['radius'] ** 2 * 20, r['volume_um3']); self.assertEqual(r['corner_radius'], 110)
        self.assertEqual(io_netmorph.in_outline(r, [0, 109, 94, 96, 0], [109, 0, 0, 0, 111]).tolist(), [True, False, True, False, False])   # corners at +y / -y, sides at 95.3
    def test_outline_area_and_union(self):
        r = io_netmorph.read_region(clp('regions=A B;\n' + ''.join('%s.shape=hexagon;\n%s.shape.radius=100;\n%s.shape.thickness=10;\n' % (n, n, n) for n in 'AB')))
        self.assertAlmostEqual(r['volume_um3'], 1.5 * 3 ** 0.5 * 1e5); q = np.random.default_rng(1).uniform(-100, 100, (200000, 2))
        self.assertAlmostEqual(io_netmorph.in_outline(r['regions'][0], q[:, 0], q[:, 1]).mean() * 4e4 / (1.5 * 3 ** 0.5 * 1e4), 1.0, places=2)
        a = r['regions'][0]; b = dict(a, radius=30.0, corner_radius=33.0); self.assertAlmostEqual(io_netmorph.union_volume([a, b], step=1.0) / a['volume_um3'], 1.0, places=2)

class TestExplanations(unittest.TestCase):
    def test_every_metric_is_explained(self):
        m = tiny(); m.syn_g = np.ones(len(SYN)); m.syn_post_path = np.ones(len(SYN)); m.region = DISC
        m.tips = dict(cell=np.array([0, 1]), kind=np.array([AXON, DEND]), path=np.array([70.0, 20.0]), euclid=np.array([50.0, 20.0]))
        X, _ = stats.compute(m); G, _, pr = grids.build(m); Y, _, _ = extra.compute(m, G, expected_pathways=['exc->exc']); X.update(Y); X.update(evenspread.compute(m, X)[0])
        X.update({'ball_index.' + k: v for k, v in pr['ball_index'].items()})
        self.assertGreater(len({explain.family(k) for k in X}), 25); self.assertEqual([k for k in X if explain.family(k) is None], [])
        self.assertEqual([k for k in G if k.split('.')[0] not in explain.GRIDS and '_volfrac.' not in k], [])
        self.assertEqual(explain.family('targets_frac.a.to.b'), 'targets_frac'); self.assertEqual(explain.family('length.axon.a'), 'length.axon')
    def test_profile_entries_are_explained(self):
        for p in ('ca3_verified', 'drosophila_mushroom_body_verified', 'v1_verified'):
            self.assertEqual([e['metric'] for e in compare.load_profile(p)['literature'] if explain.family(e['metric']) is None], [], p)
    def test_page_uses_every_text(self):
        for k in explain.TABS: self.assertIn('EX.tabs.' + k, report.PAGE)
        rows = re.search(r'const rows=\[(\[.*?\])\];', report.PAGE, re.S).group(1); self.assertEqual(set(re.findall(r"\['([^']+)',", rows)), set(explain.MODEL_ROWS))
        d = tempfile.mkdtemp(); f = os.path.join(d, 'r.html'); report.write(f, [], compare.load_profile('ca3_verified'), 'now')
        data = json.loads(re.search(r'const DATA=(.*);\n', open(f).read()).group(1).replace('<\\/', '</')); self.assertEqual(len(data['explain']['families']), len(explain.FAMILIES))

if __name__ == '__main__': unittest.main()
