"""Tests for the onset delays (added 2026-12-31)."""
import os, sys, tempfile, unittest, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from rt import delays, io_nes, compare, explain
from test_core import tiny, SYN, write_nes_labelled

# contacts of tiny(): 0->1 x2, 0->2, 1->0, 2->0 x3, 2->1, 0->0 (autapse, left out)
def model(d, path=None):
    m = tiny(); m.syn_delay = np.asarray(d, float); m.meta['netmorph_index'] = [0, 1, 2]
    if path is not None: m.syn_pre_path = np.asarray(path, float)
    return m

class TestDelays(unittest.TestCase):
    def test_one_value_everywhere(self):
        r, rows, notes = delays.compute(model([1.1] * 9))
        self.assertEqual(r['onset_delay.exc.to.exc']['n'], 3); self.assertAlmostEqual(r['onset_delay.exc.to.exc']['mean'], 1.1)
        self.assertEqual({v['mean'] for k, v in r.items() if k.startswith('onset_delay_distinct')}, {1.0})
        self.assertFalse([k for k in r if k.startswith(('delay_speed', 'delay_dist_corr', 'delay_no_reason'))])
        self.assertIn('same onset delay, 1.1 ms', notes[0]); self.assertEqual(rows[0]['contacts'], 4); self.assertEqual(rows[0]['values'], [[1.1, 4]])
        self.assertEqual(sum(x['contacts'] for x in rows), 8)   # without the autapse
    def test_speed_from_axon_path(self):
        path = np.array([50, 150, 20, 400, 10, 200, 90, 60, 5.0]); r, rows, notes = delays.compute(model(0.5 + path / 1000 / 0.25, path))   # 0.25 m/s
        for k in ('exc.to.exc', 'inh.to.exc'):
            self.assertAlmostEqual(r['delay_speed.' + k]['mean'], 0.25); self.assertAlmostEqual(r['delay_dist_corr.' + k]['mean'], 1.0)
        self.assertNotIn('delay_speed.exc.to.inh', r); self.assertEqual(notes, []); self.assertIn('along the axon', rows[0]['distance_kind'])   # one contact: no slope
    def test_no_speed_without_a_relation(self):
        path = np.array([100, 200, 0, 300, 100, 200, 300, 400, 0.0]); d = np.array([1, 1, 1, 1, 2, 1, 1, 2, 1.0])
        r, rows, _ = delays.compute(model(d, path)); self.assertIn('delay_dist_corr.inh.to.exc', r); self.assertNotIn('delay_speed.inh.to.exc', r)
        d[4:8] = [4, 3, 2, 1]; r, _, _ = delays.compute(model(d, path)); self.assertNotIn('delay_speed.inh.to.exc', r)   # gets shorter with distance
    def test_straight_line_without_trees(self):
        _, rows, _ = delays.compute(model(np.arange(9))); self.assertIn('straight line', rows[0]['distance_kind'])
        _, rows, _ = delays.compute(model(np.arange(9), [np.nan] * 9)); self.assertIn('straight line', rows[0]['distance_kind'])
    def test_reasons(self):
        m = model([1, 2, 1, 1, 3, 3, 3, 3, 9]); m.meta['netmorph_index'] = [-1] * 3; tm = {'exc': 'E', 'inh': 'I'}
        self.assertIn('should give a reason', ' '.join(delays.compute(m, tm)[2]))
        prof = dict(set=[dict(pathway='E->E', ms=1.0, reason='design'), dict(pathway='I->E', ms=3.0, reason='late'), dict(pathway='E->I', ms=1.0, reason=' ')])
        r, rows, notes = delays.compute(m, tm, prof); by = {x['pre'] + x['post']: x for x in rows}
        self.assertEqual((by['EE']['no_reason'], by['IE']['no_reason'], by['EI']['no_reason']), (1, 0, 1)); self.assertAlmostEqual(r['delay_no_reason']['mean'], 2 / 8)
        self.assertEqual(by['IE']['reasons'], [dict(ms=3.0, reason='late', contacts=4)]); self.assertEqual(notes, [])
    def test_input_without_delays(self):
        r, rows, notes = delays.compute(tiny()); self.assertEqual((r, rows), ({}, [])); self.assertIn('not in this input', notes[0])
    def test_every_metric_is_explained_and_renamed(self):
        r, _, _ = delays.compute(model(np.arange(9)), profile_delays=dict(set=[])); self.assertEqual([k for k in r if explain.family(k) is None], [])
        for f in ('onset_delay_distinct.a.to.b', 'delay_speed.a.to.b'): self.assertEqual(explain.family(f), f.split('.')[0])
        pm, _ = compare.rename_types(r, {'exc': 'pyramidal', 'inh': 'interneuron'}, ['exc', 'inh']); self.assertIn('onset_delay.pyramidal.to.interneuron', pm)

class TestFromModelFile(unittest.TestCase):
    def setUp(self): self.p = tempfile.mktemp()
    def tearDown(self):
        if os.path.exists(self.p): os.remove(self.p)
    def test_delay_and_axon_path(self):
        write_nes_labelled(self.p); m = io_nes.load(self.p); np.testing.assert_allclose(m.syn_delay, 1.0); self.assertEqual(m.meta['nmda_other_delay'], 0)
        # contacts at (1,1,1), on the first axon segment of each cell: cell 0 runs along x from the soma, so 1 um; cell 2 starts at y=100, so its start is nearest
        pre = np.array([s[0] for s in SYN]); np.testing.assert_allclose(m.syn_pre_path[pre == 0], 1.0, atol=1e-6); np.testing.assert_allclose(m.syn_pre_path[pre == 2], 0.0, atol=1e-6)
    def test_nmda_with_another_delay_is_counted(self):
        r = np.zeros(4, io_nes.REC); r['NT'] = [0, 2, 0, 2]; r['Src'] = [1, 1, 2, 2]; r['Delay'] = [1, 1, 1, 4]; self.assertEqual(io_nes._nmda_other_delay(r), 1)

if __name__ == '__main__': unittest.main()
