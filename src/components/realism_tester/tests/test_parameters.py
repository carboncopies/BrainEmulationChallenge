"""(added 2026-12-15) profile 'parameters': normalised from a list or a dict, reported in summary.txt / results.json / report.html, never gated.
A profile without parameters must give exactly the output it gave before (no new summary lines)."""
import os, sys, json, tempfile, unittest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rt import compare, report
import realism_tester as RT

LIST = [dict(name='GABA per-contact conductance', value=0.8, unit='nS', range=[0.2, 2.0], source='platform paper Table 2', verified=True, how='read'),
        dict(name='weight cap', value=3.0, range=[0, 1], source='model protection', verified=False),
        dict(name='LIFC defaults', value='E_L -70 mV, Vth -50 mV', source='NES source', verified=True),
        dict(name='GABA weight', value=1.0, range=[0, 1], source='STEP1 COMP-09', verified=True, declared_compensation=True, reason='B-05 needs 84-140 nS per pyramid', extra_field='kept')]

TMP = None
def setUpModule():
    global TMP; TMP = tempfile.TemporaryDirectory()
def tearDownModule(): TMP.cleanup()

def profile(params):
    p = os.path.join(TMP.name, 'p.json')
    prof = dict(name='t', type_map={}, literature=[])
    if params is not None: prof['parameters'] = params
    with open(p, 'w') as f: json.dump(prof, f)
    return compare.load_profile(p)

class TestParameters(unittest.TestCase):
    def test_list_form(self):
        P = profile(LIST)['parameters']
        self.assertEqual([e['status'] for e in P], ['in range', 'outside', 'declared', 'in range'])
        self.assertEqual(P[3]['declared_compensation'], True); self.assertEqual(P[0]['declared_compensation'], False); self.assertEqual(P[3]['extra_field'], 'kept')
        c = compare.parameter_counts(profile(LIST))
        self.assertEqual(c, dict(parameters=4, parameters_verified=3, parameters_unverified=1, parameters_without_source=0, parameters_compensations=1))
    def test_dict_form_has_no_provenance(self):
        P = profile({'K': 15, 'tau_ms': 2.5})['parameters']
        self.assertEqual([(e['name'], e['value'], e['source'], e['verified'], e['status']) for e in P], [('K', 15, None, None, 'declared'), ('tau_ms', 2.5, None, None, 'declared')])
        self.assertEqual(compare.parameter_counts(profile({'K': 15}))['parameters_without_source'], 1)
        self.assertIn('NO SOURCE', '\n'.join(compare.parameter_lines(profile({'K': 15}))))
    def test_no_parameters_no_lines(self):
        for prof in (profile(None), profile([]), profile({}), compare.load_profile('ca3_verified')):
            self.assertEqual(prof['parameters'], []); self.assertEqual(compare.parameter_lines(prof), [])
    def test_summary_lines(self):
        L = compare.parameter_lines(profile(LIST)); t = '\n'.join(L)
        self.assertIn('profile parameters (4: 3 verified, 1 unverified, 0 without source; reported, not gated)', t)
        self.assertIn('declared compensations (1;', t); self.assertIn('GABA weight = 1.0: B-05 needs 84-140 nS per pyramid', t)
        self.assertIn('outside', L[4])                            # weight cap 3 vs range 0-1
    def test_summary_text_unchanged_without_parameters(self):
        M = dict(name='m', meta=dict(input_format='netmorph', path='/x'), info=dict(types={'a': 1}, volume_um3=1.0, volume_source='s', n_contacts=0), notes=[], comparisons=[], tables={})
        base = RT.summary_text([M], profile(None)); self.assertNotIn('profile parameters', base)
        withp = RT.summary_text([M], profile(LIST)).split('\n'); old = base.split('\n')
        self.assertEqual(withp[0], old[0]); self.assertEqual(withp[-len(old) + 1:], old[1:])   # same text, new block after the header line only
    def test_report_payload(self):
        f = os.path.join(TMP.name, 'r.html')
        M = dict(name='m', metrics={}, comparisons=[], comments={}, notes=[], defaults=dict(sd_k=2, tolerance_rel=0.5), type_map={}, meta={}, grid={}, grids={}, radial={})
        report.write(f, [M], profile(LIST), 'now')
        with open(f) as fh: h = fh.read()
        self.assertIn('"declared_compensation":true', h); self.assertIn('Profile parameters', h)

if __name__ == '__main__': unittest.main()
