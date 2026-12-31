"""Finding, reading and measuring spike data (rt/recordings.py, rt/dynamics.py; added 2026-12-31)."""
import gzip, hashlib, io, json, os, re, shutil, sys, tarfile, tempfile, unittest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stored_item as SI, realism_tester as RT
from rt import dynamics as DY, explain, nes_metadata as NM, recordings as RC, report
import test_core as TC
GOLD = os.path.join(HERE, 'tests', 'data', 'fscore_c01_D1')

# cells 0-5 principal (0-3 chosen for the memory; 4 is recruited in encoding), 6-7 interneurons
def recall_doc(**kw):
    ev = [dict(t=1000.0, kind='p50', cue=[0, 1]), dict(t=4000.0, kind='p50', cue=[2, 3]), dict(t=7000.0, kind='unrel', cue=[5])]
    sp = {'0': [1000.0, 1004.0, 4010.0], '1': [1000.0], '2': [1005.0, 4000.0], '3': [1009.0, 1200.0, 4000.0], '4': [4020.0], '5': [1030.0, 7000.0, 9400.0], '6': [1007.0], '7': [900.0]}
    return dict(dict(tag='net_tr_Gon', members=[0, 1, 2, 3], pyr=[0, 1, 2, 3, 4, 5], ints=[6, 7], events=ev, spikes=sp, run_ms=10000.0, n_setstd=0, design=dict(gaba=True), train_raw='runs/net_tr/raw_net_tr.json'), **kw)
TRAIN = dict(tag='net_tr', members=[0, 1, 2, 3], spikes_per_cell={'0': 9, '1': 9, '2': 9, '3': 9, '4': 2, '6': 5})

def folder(**files):
    d = tempfile.mkdtemp()
    for n, x in files.items():
        p = os.path.join(d, n.replace('__', '/').replace('_DOT_', '.')); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w') as f: f.write(x if isinstance(x, str) else json.dumps(x))
    return d

def liftest(cued=True):
    """The data science stack's files: 2 training trials, 2 cue trials 70 ms apart, 4 principal cells and 1 interneuron."""
    T = [dict(trial=i, phase=p, pattern=0, t_ms=t, window_ms=70.0, stimulated=s) for i, (p, t, s) in enumerate([('encode', 0.0, [0, 1, 2, 3]), ('encode', 70.0, [0, 1, 2, 3]), ('retrieve', 140.0, [0, 1]), ('retrieve', 210.0, [2, 3])])]
    rows = [(c, t + 1.0) for t in (0, 70) for c in range(4)] + [(0, 141.0), (1, 141.0), (2, 146.0), (3, 147.0), (4, 148.0), (2, 211.0), (3, 211.0)]
    f = {'groundtruth-spikes_DOT_csv': 'neuron_id,spike_time_ms\n' + ''.join('%d,%s\n' % r for r in rows), 'groundtruth-Vm_DOT_csv': 't_ms,neuron_id,field,value\n0,0,Vm_mV,-60\n',
         'trial_map_DOT_json': [dict(rep=0, case='train_P0', t_start=0.0, t_end=140.0), dict(rep=0, case='cue_P0', t_start=140.0, t_end=280.0)],
         'network_config_DOT_json': dict(neurons={str(i): dict(label='n%d' % i, role='principal' if i < 4 else 'interneuron', pattern=0 if i < 4 else -1) for i in range(5)})}
    if cued: f['trials_DOT_json'] = dict(pattern_neurons=[[0, 1, 2, 3]], trials=T)
    return folder(**f)

class TestMeasures(unittest.TestCase):
    def test_recall(self):
        rs, notes = RC.read(folder(net_tr_Gon__raw_net_tr_Gon_DOT_json=recall_doc(), net_tr__raw_net_tr_DOT_json=TRAIN, net_tr_Gon__readback_DOT_json=dict(pairs=[])))
        self.assertEqual((len(rs), notes, rs[0].format), (1, [], 'recall')); d = DY.measure(rs[0], ['p'] * 6 + ['i'] * 2)
        self.assertEqual(d['encoding'], [dict(pattern=None, chosen=4, encoded=5, recruited=1, missing=0)])
        g, u = d['recall']; self.assertEqual((g['cue'], g['events'], g['uncued'], g['recalled']), ('p50', 2, [3, 3], [2, 2]))   # uncued members: {2,3,4}, then {0,1,4}
        self.assertEqual((g['core'], g['sometimes'], g['never'], g['members_tested']), (3, 1, 1, 5))    # 0, 2, 3 always; 4 in one of two; 1 never
        self.assertEqual((g['latency_ms'], g['latency_sd_ms']), (11.0, 3.5)); self.assertEqual(g['inhibition_delay_ms'], 2.0)   # medians of 7, 15 and of 2, 5; 1007 - 1005
        self.assertEqual(g['duration_ms'], [200.0, 20.0]); self.assertEqual(g['late_spikes'], [1, 0]); self.assertEqual(g['spurious'], [1, 0])   # 1200; cell 5 at 1030
        self.assertEqual((g['spikes_per_member'], g['burst_fraction']), (1, 1 / 8)); self.assertIsNone(g['spikes_per_cue_spike'])
        self.assertEqual((u['cue'], u['spikes_per_cue_spike'], u['late_spikes']), ('unrel', [0.0], [1]))
        self.assertEqual(d['background'], dict(spikes=1, seconds=8.5, rate_hz=1 / 6 / 8.5)); self.assertIs(d['background_input'], False)   # 9400; interneuron at 900 not counted
        self.assertEqual([(a['type'], a['cells'], a['fired'], a['spikes']) for a in d['activity']], [('i', 2, 2, 2), ('p', 6, 6, 13)])
        self.assertTrue(DY.text(d))
    def test_without_training_the_chosen_cells_are_the_members(self):
        r = RC.read(folder(a_DOT_json=recall_doc()))[0][0]; self.assertIn('training run (raw_net_tr) was not found', r.notes[0]); d = DY.measure(r)
        self.assertEqual(d['recall'][0]['uncued'], [2, 2]); self.assertIsNone(d['encoding'][0]['encoded'])
        self.assertEqual([a['type'] for a in d['activity']], ['interneurons', 'principal cells'])
    def test_windows_end_at_the_next_onset(self):
        ev = [dict(t=0.0, kind='p50', cue=[0]), dict(t=30.0, kind='p50', cue=[1])]
        d = DY.measure(RC.read(folder(a_DOT_json=recall_doc(events=ev, members=[0, 1], spikes={'0': [0.0, 35.0], '1': [30.0]})))[0][0]); g = d['recall'][0]
        self.assertEqual(g['recalled'], [0, 1]); self.assertEqual(g['late_spikes'][0], None); self.assertEqual(g['duration_ms'], [0.0, 5.0]); self.assertTrue(DY.text(d))
    def test_data_science_files(self):
        r = RC.read(liftest())[0]; self.assertEqual([(x.name, x.format) for x in r], [('groundtruth-spikes', 'data-science')]); d = DY.measure(r[0]); g = d['recall'][0]
        self.assertEqual((g['cue'], g['recall_fraction'], g['late_spikes']), ('cue 2 of 4', [1.0, 0.0], [None, None])); self.assertEqual(d['encoding'][0]['encoded'], 4)
        self.assertEqual(d['background']['spikes'], 0); self.assertAlmostEqual(d['background']['seconds'], 0.0)      # training time is not background
        d = DY.measure(RC.read(liftest(cued=False))[0][0]); self.assertEqual(d['recall'], []); self.assertIn('not known', d['notes'][0]); self.assertEqual(sum(a['spikes'] for a in d['activity']), 15)
    def test_trials_are_scored(self):
        d = DY.measure(RC.read(GOLD)[0][0]); self.assertEqual([(c['id'], c['verdict']) for c in d['score']['criteria']], [('TT', 'FAIL'), ('NULL', 'PASS'), ('SEL', 'FAIL')])
        with open(os.path.join(GOLD, 'expected_score.json')) as f: self.assertEqual(json.loads(json.dumps(d['score']['table'])), json.load(f)['table'])
    def test_spike_times_and_compressed(self):
        d = folder(nes_DOT_json=dict(StatusCode=0, SpikeTimes={'0': dict(tSpike_ms=[5.0, 1.0]), '3': dict(tSpike_ms=[])}))
        with open(os.path.join(d, 'nes.json'), 'rb') as a, gzip.open(os.path.join(d, 'two.json.gz'), 'wb') as b: shutil.copyfileobj(a, b)
        rs, _ = RC.read(d); self.assertEqual([r.name for r in rs], ['nes', 'two'])
        for r in rs: self.assertEqual((r.format, r.spikes), ('spike times', {0: [1.0, 5.0], 3: []}))
        a = DY.measure(rs[0])['activity'][0]; self.assertEqual((a['cells'], a['rate_hz'], a['fired']), (None, None, 1))   # how many cells there are is not known
    def test_a_recording_of_another_model(self):
        r = RC.read(folder(a_DOT_json=recall_doc()))[0][0]
        self.assertIn('ID 7, but the model has 5 cells', DY.measure(r, ['p'] * 5)['misfit']); self.assertIn('same type (p)', DY.measure(r, ['p'] * 8)['misfit']); self.assertTrue(DY.text(DY.measure(r, ['p'] * 5)))
    def test_other_and_damaged_files(self):
        rs, n = RC.read(folder(a_DOT_json='{"spikes": ', b_DOT_json=dict(x=1), c_DOT_json=[1, 2], d_DOT_json=recall_doc(events=[dict(kind='p50')])))
        self.assertEqual(rs, []); self.assertEqual(len(n), 2); self.assertEqual(RC.read(tempfile.mkdtemp()), ([], []))

class TestStorage(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp(); self.model = self.item('bob', 'Models', 'm1', links=dict(simulation='S1'), nes=dict(files=[dict(name='m1', sha256='new')])); self.out = self.item('alice', 'NetmorphOutput', 'out-1')
    def tearDown(self): shutil.rmtree(self.base)
    def item(self, owner, kind, name, **doc):
        p = os.path.join(self.base, owner, kind, name); os.makedirs(os.path.dirname(p), exist_ok=True)
        if kind == 'Models': open(p, 'w').close()
        else: os.makedirs(p)
        with open(NM.metadata_path(p), 'w') as f: json.dump(dict(doc, format=1), f)
        return p
    def names(self, path): f, n = RC.in_storage(path); return [os.path.basename(x[0]) for x in f], [bool(x[1]) for x in f], n
    def test_links(self):
        L = lambda **k: dict(loaded_from=dict(dict(kind='Model', id='m1', owner='bob', sha256='new'), **k))
        for name, links in (('a', L()), ('b', L(owner='eve')), ('c', L(sha256='old')), ('d', L(kind='SavedSimulation')), ('e', L(id='m2')), ('f', dict(simulation='S1')), ('g', dict(netmorph_output='out-1')), ('h', {})): self.item('carol', 'Recordings', name, links=links)
        os.makedirs(os.path.join(self.base, 'carol', 'Recordings', 'unfinished'))
        got, noted, left = self.names(self.model); self.assertEqual((got, noted), (['a', 'f'], [False, True])); self.assertEqual(len(left), 1); self.assertIn('Recording c', left[0])
        self.assertEqual(self.names(self.out), (['g'], [True], [])); self.assertEqual(RC.in_storage(os.path.join(self.base, 'x')), ([], []))
    def run_item(self, *extra):
        b = io.BytesIO(); SI.main(['--base', self.base, '--kind', 'NetmorphOutput', '--owner', 'alice', '--profile', 'ca3_verified', 'out-1'], b)
        with tarfile.open(fileobj=io.BytesIO(b.getvalue())) as t: return {n: t.extractfile(n).read() for n in t.getnames()}
    def test_report_of_a_stored_item(self):
        TC.write_netmorph(self.out); f = self.run_item(); self.assertIn(b'n/a: no spike data found', f['summary.txt']); self.assertEqual(json.loads(f['run.json'])['recordings'], [])
        r = self.item('alice', 'Recordings', 'r1', links=dict(netmorph_output='out-1'))
        with open(os.path.join(r, 'spikes.json'), 'w') as g: json.dump({'0': [1.0, 2.0]}, g)
        f = self.run_item(); d = json.loads(f['results.json'])['models'][0]['dynamics']; self.assertEqual(d['status'], '1 recording'); self.assertEqual(json.loads(f['run.json'])['recordings'], [r])
        self.assertEqual(sum(a['spikes'] for a in d['recordings'][0]['activity']), 2); self.assertIn(b'recording spikes', f['summary.txt'])
        with open(os.path.join(r, 'criteria.json'), 'w') as g: json.dump(dict(window_ms=[0, 5], criteria=[dict(id='x', arm='a', stat='no such test')]), g)
        with open(os.path.join(r, 'trials.json'), 'w') as g: json.dump(dict(trials=[dict(id=0, t_on_ms=0, arm='a', condition='c', expected=1, readout=[0])]), g)
        f = self.run_item(); d = json.loads(f['results.json'])['models'][0]; self.assertIn('could not be measured', d['dynamics']['notes'][0]); self.assertTrue(d['comparisons'])   # the structure report is there all the same
    def test_command_line(self):
        TC.write_netmorph(self.out); o = tempfile.mkdtemp(); rec = folder(s_DOT_json={'0': [1.0]}); base = ['--model', self.out, '--even-draws', '0', '--out', o]
        status = lambda *a: (RT.main(base + list(a)), json.load(open(os.path.join(o, 'results.json')))['models'][0]['dynamics']['status'])[1]
        self.assertEqual(status('--recording', rec, '--recording', os.path.join(rec, 's.json')), '2 recordings'); self.assertIn('turned off', status('--no-recordings'))
        for bad in (['--recording', '/no/such'], ['--recording', rec, '--model', self.out]):
            with self.assertRaises(SystemExit), open(os.devnull, 'w') as n:
                e, sys.stderr = sys.stderr, n
                try: RT.main(base + bad)
                finally: sys.stderr = e

class TestReport(unittest.TestCase):
    def test_every_column_is_explained_and_shown(self):
        g = DY.measure(RC.read(folder(a_DOT_json=recall_doc()))[0][0])['recall'][0]; ids = [f[0] for f in explain.DYNAMICS]
        self.assertEqual(set(ids), set(g) - {'pattern', 'cue', 'events', 'recalled', 'uncued', 'sometimes', 'never', 'members_tested'})
        cells = re.search(r'const DCELL=\{(.*?)\};\n', report.PAGE, re.S).group(1); self.assertEqual(set(re.findall(r'(\w+):g=>', cells)), set(ids))

if __name__ == '__main__': unittest.main()
