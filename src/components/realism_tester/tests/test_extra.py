"""Tests for rt/extra.py and the several-region reader (added 2026-12-11). Run: python3 -m unittest discover -s tests -v"""
import os, sys, tempfile, unittest, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from rt.model import Model, AXON, DEND
from rt import extra, io_netmorph, grids
from test_core import tiny, SYN

def clp(text):
    d = tempfile.mkdtemp(); open(os.path.join(d, 'x_.nibr.clp'), 'w').write(text); return d

class TestRegions(unittest.TestCase):
    def test_space_separated_distinct(self):
        r = io_netmorph.read_region(clp('shape=regions;\nregions=A B;\nA.shape=disc;\nA.centerZ=0;\nA.shape.radius=100;\nA.shape.thickness=10;\n'
                                        'B.shape=disc;\nB.centerZ=-500;\nB.shape.radius=200;\nB.shape.thickness=20;\n'))
        self.assertEqual(r['shape'], 'regions'); self.assertEqual([d['name'] for d in r['regions']], ['A', 'B'])
        self.assertAlmostEqual(r['volume_um3'], np.pi * 100 ** 2 * 10 + np.pi * 200 ** 2 * 20)   # apart: plain sum
        self.assertNotIn('center', r)
    def test_identical_discs_keep_geometry(self):
        r = io_netmorph.read_region(clp('regions=In In_int;\nIn.shape=disc;\nIn.shape.radius=200;\nIn.shape.thickness=50;\n'
                                        'In_int.shape=disc;\nIn_int.shape.radius=200;\nIn_int.shape.thickness=50;\n'))
        self.assertAlmostEqual(r['volume_um3'], np.pi * 200 ** 2 * 50); self.assertEqual(r['radius'], 200)
    def test_overlap_counted_once(self):
        a = dict(center=[0, 0, 0], radius=100, thickness=10, volume_um3=np.pi * 1e5, shape='disc')
        b = dict(center=[0, 0, 0], radius=50, thickness=10, volume_um3=np.pi * 2.5e4 * 10 / 10 * 1, shape='disc')
        self.assertAlmostEqual(io_netmorph.union_volume([a, b], step=1.0) / (np.pi * 100 ** 2 * 10), 1.0, places=2)
    def test_single_region_unchanged(self):
        r = io_netmorph.read_region(clp('regions=In;\nIn.shape=disc;\nIn.shape.radius=100;\nIn.shape.thickness=10;\n'))
        self.assertEqual(r['shape'], 'disc'); self.assertAlmostEqual(r['volume_um3'], np.pi * 1e5)

class TestExtra(unittest.TestCase):
    def setUp(self):
        self.m = tiny(); self.G, _, _ = grids.build(self.m, voxel=10.0)
    def test_pathways_and_off_share(self):
        r, t, _ = extra.compute(self.m, self.G, expected_pathways=['exc->exc', 'exc->inh'])
        # contacts without autapses: exc->exc 3 (0->1 x2, 1->0), exc->inh 1, inh->exc 4 -> off-pathway share 4/8
        self.assertAlmostEqual(r['pathway.off_share']['mean'], 0.5)
        rows = {(x['pre'], x['post']): x for x in t['pathways']}; self.assertEqual(rows[('inh', 'exc')]['contacts'], 4); self.assertFalse(rows[('inh', 'exc')]['expected'])
    def test_type_names_say_what_the_model_calls_them(self):
        from realism_tester import type_names
        m = tiny(); tmap = {'exc': 'pyramidal', 'inh': 'inh'}
        self.assertEqual(type_names(m, tmap), [dict(name='pyramidal', model_type='exc', n=2, regions=[]), dict(name='inh', model_type='inh', n=1, regions=[])])
        m.meta['cell_regions'] = ['In', 'In', 'In_int']
        self.assertEqual([t['regions'] for t in type_names(m, tmap)], [['In'], ['In_int']])
    def test_targets_frac(self):
        r, _, _ = extra.compute(self.m, self.G)
        # exc cells: 0 -> {1}, 1 -> {0}: each contacts 1 of the 1 other exc cell
        self.assertAlmostEqual(r['targets_frac.exc.to.exc']['mean'], 1.0); self.assertAlmostEqual(r['targets_frac.inh.to.exc']['mean'], 1.0)
    def test_tips_tortuosity(self):
        m = tiny(); m.tips = dict(cell=np.array([0, 1]), kind=np.array([AXON, AXON]), path=np.array([70.0, 20.0]), euclid=np.array([50.0, 20.0]))
        r, _, _ = extra.compute(m, self.G)
        self.assertAlmostEqual(r['tortuosity.axon.exc']['mean'], (70 / 50 + 1) / 2); self.assertAlmostEqual(r['tip_path.axon.exc']['max'], 70)
    def test_conductance(self):
        m = tiny(); m.syn_g = np.array([0.5 if s > 0 else 2.0 for _, _, s in SYN])
        r, _, _ = extra.compute(m, self.G)
        # inhibitory onto exc: cell 0 gets 3 x 2.0, cell 1 gets 1 x 2.0
        self.assertAlmostEqual(r['g_inh.exc']['mean'], 4.0); self.assertAlmostEqual(r['g_in.exc.from.inh']['max'], 6.0)
        self.assertAlmostEqual(r['g_exc.inh']['mean'], 0.5)
    def test_pileup_even_vs_ball(self):
        rng = np.random.default_rng(1)
        def model(points):
            n = len(points); return Model(['a'], [[0, 0, 0]], [5], np.zeros(n, int), np.full(n, AXON), points, points + [1, 0, 0], None, [], [], np.zeros((0, 3)), [])
        even = rng.uniform([-200, -200, 0], [200, 200, 20], (4000, 3))
        ball = np.vstack([rng.uniform([-200, -200, 0], [200, 200, 20], (400, 3)), rng.normal(0, 8, (3600, 3)) + [0, 0, 10]])
        out = {}
        for nm, pts in (('even', even), ('ball', ball)):
            m = model(pts); G, _, _ = grids.build(m, voxel=20.0); r, _, _ = extra.compute(m, G); out[nm] = r
        self.assertLess(out['even']['pileup_top10.axon.a']['mean'], 0.3); self.assertGreater(out['ball']['pileup_top10.axon.a']['mean'], 0.7)
        self.assertEqual(out['even']['pileup_clusters.axon.a']['mean'], 0); self.assertEqual(out['ball']['pileup_clusters.axon.a']['mean'], 1)

if __name__ == '__main__': unittest.main()
