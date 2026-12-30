"""Testing a stored item by kind, owner and ID (stored_item.py, added 2026-12-29)."""
import io, json, os, sys, tarfile, tempfile, unittest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stored_item as SI
from rt import nes_metadata as NM
import test_core as TC


def storage():
    """<base>/alice/NetmorphOutput/out-1/ (a tiny grown network) and <base>/bob/Models/m1, linked to it."""
    base = tempfile.mkdtemp(); out = os.path.join(base, 'alice', 'NetmorphOutput', 'out-1'); os.makedirs(out)
    models = os.path.join(base, 'bob', 'Models'); os.makedirs(models); model = os.path.join(models, 'm1')
    with open(model, 'wb') as f: f.write(b'model')
    with open(NM.metadata_path(model), 'w') as f: json.dump({'format': 1, 'links': {'netmorph_output': 'out-1'}}, f)
    return base, out, model


class TestStoredItem(unittest.TestCase):
    def test_profiles(self):
        ids = [p['id'] for p in SI.profiles()]
        self.assertIn('ca3_verified', ids); self.assertNotIn('ca3', ids)      # replaced by its verified copy
        b = io.BytesIO(); SI.main(['--profiles'], b); d = json.loads(b.getvalue()); self.assertEqual([p['id'] for p in d['profiles']], ids); self.assertTrue(d['version'])

    def test_only_names_of_stored_items(self):
        base, out, model = storage()
        self.assertEqual(SI.item_path(base, 'NetmorphOutput', 'alice', 'out-1'), out); self.assertEqual(SI.item_path(base, 'Model', 'bob', 'm1'), model)
        for kind, owner, item in (('Model', '..', 'm1'), ('Model', 'bob', '../../alice/NetmorphOutput/out-1'), ('Model', '', 'm1'), ('Model', 'bob', '.x'), ('Model', 'bob', 'm2'),
                                  ('Model', 'alice', 'm1'), ('Model', 'bob/Models', 'm1')):
            with self.assertRaises(SystemExit, msg=(kind, owner, item)): SI.item_path(base, kind, owner, item)
        os.makedirs(os.path.join(base, 'bob', 'Models', 'folder'))
        with self.assertRaises(SystemExit): SI.item_path(base, 'Model', 'bob', 'folder')

    def test_region_of_a_model_from_its_link(self):
        base, out, model = storage()
        self.assertNotIn('--region-from', SI.tester_arguments(model, 'Model', 'm1', 'ca3_verified', '/o'))   # the output has no region file
        open(os.path.join(out, 'x.nibr.clp.zst'), 'wb').close()
        a = SI.tester_arguments(model, 'Model', 'm 1', 'ca3_verified', '/o'); self.assertEqual(a[a.index('--region-from') + 1], out); self.assertEqual(a[a.index('--name') + 1], 'm_1')
        self.assertNotIn('--region-from', SI.tester_arguments(out, 'NetmorphOutput', 'out-1', 'ca3_verified', '/o'))

    def test_report_to_stdout(self):
        base, out, _ = storage(); TC.write_netmorph(out)
        b = io.BytesIO(); SI.main(['--base', base, '--kind', 'NetmorphOutput', '--owner', 'alice', '--profile', 'ca3_verified', 'out-1'], b)
        with tarfile.open(fileobj=io.BytesIO(b.getvalue())) as t:
            self.assertEqual(t.getnames(), ['report.html', 'summary.txt', 'results.json', 'run.json'])
            run = json.load(t.extractfile('run.json')); self.assertEqual((run['owner'], run['id'], run['profile'], run['region_from']), ('alice', 'out-1', 'ca3_verified', None))
            self.assertIn(b'<!doctype html>', t.extractfile('report.html').read(100))

    def test_unknown_profile(self):
        base, _, _ = storage()
        for p in ('nope', '../profiles/ca3_verified', 'ca3'):
            with self.assertRaises(SystemExit): SI.main(['--base', base, '--kind', 'Model', '--owner', 'bob', '--profile', p, 'm1'], io.BytesIO())


if __name__ == '__main__': unittest.main()
