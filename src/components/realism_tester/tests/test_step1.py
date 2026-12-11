"""(added 2026-12-07) step-1 file evaluation: targets come only from the file."""
import os, sys, unittest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rt import stats, step1
from test_core import tiny

class TestStep1(unittest.TestCase):
    def setUp(self):
        self.raw = {}; self.r, _ = stats.compute(tiny(dict(volume_um3=1e6, name='r', shape='box', source='test')), raw=self.raw)
    def doc(self, **t):
        return dict(name='S', version='vT', date='x', _path='mem', entries=[dict(id='G', title='g', role='gate', status='d', tester=[t]),
                    dict(id='R', title='r', role='report', status='d', tester=[t]), dict(id='N', title='n', role='gate', status='d', tester_note='open')])
    def test_band_and_tolerance(self):
        # syn_per_pair.exc.to.exc mean 1.5 ; band 1..1.2 fails, with 25 % tolerance (0.75..1.5) passes
        rows = step1.evaluate(self.doc(metric='syn_per_pair.exc.to.exc', stat='mean', range=[1, 1.2]), self.r, self.raw)
        self.assertEqual([x['status'] for x in rows], ['FAIL', 'REPORT', 'NOT EVALUATED'])
        rows = step1.evaluate(self.doc(metric='syn_per_pair.exc.to.exc', stat='mean', range=[1, 1.2], tolerance_rel=0.25, report=[{'frac_ge': 2}]), self.r, self.raw)
        self.assertEqual(rows[0]['status'], 'PASS'); self.assertAlmostEqual(rows[0]['reported']['frac_ge_2'], 0.5)
    def test_frac_ge(self):
        # inhibitory contacts per exc cell: cell0 3, cell1 1 -> fraction >= 2 is 0.5
        rows = step1.evaluate(self.doc(metric='syn_dendrite.exc.from.inh', stat='frac_ge', threshold=2, min_fraction=0.5), self.r, self.raw)
        self.assertEqual(rows[0]['status'], 'PASS'); self.assertAlmostEqual(rows[0]['value'], 0.5)
        rows = step1.evaluate(self.doc(metric='syn_dendrite.exc.from.inh', stat='frac_ge', threshold=2, min_fraction=0.9), self.r, self.raw)
        self.assertEqual(rows[0]['status'], 'FAIL')
    def test_missing_metric(self):
        rows = step1.evaluate(self.doc(metric='nope', stat='mean', range=[0, 1]), self.r, self.raw); self.assertEqual(rows[0]['status'], 'n/a')
