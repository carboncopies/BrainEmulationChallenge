"""Cell types from NES stored-item metadata (rt/nes_metadata.py, added 2026-12-16)."""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rt import nes_metadata as NM

LABELS = ['100', '101', '102']
NEURONS = '# index, label, type, region, x, y, z, r\n0,100,pyramidal,PN,0,0,0,5\n1,101,pyramidal,KC,1,0,0,5\n2,102,interneuron,APL,2,0,0,5\n'


def storage():
    """<base>/alice/NetmorphOutput/out-1/ and <base>/bob/Models/m1, as NES 1.9.0 keeps them."""
    base = tempfile.mkdtemp()
    out = os.path.join(base, 'alice', 'NetmorphOutput', 'out-1'); os.makedirs(out)
    open(os.path.join(out, 'x_net.txt.neurons'), 'w').write(NEURONS)
    models = os.path.join(base, 'bob', 'Models'); os.makedirs(models)
    open(os.path.join(models, 'm1'), 'wb').write(b'model')
    return base, out, os.path.join(models, 'm1')


def write_meta(path, cell_types, links=None):
    p = NM.metadata_path(path)
    json.dump({'format': 1, 'nes': {}, 'user': {'cell_types': cell_types} if cell_types else {}, 'links': links or {}}, open(p, 'w'))


class TestNESMetadataCellTypes(unittest.TestCase):
    def test_paths(self):
        self.assertEqual(NM.metadata_path('/s/a/Models/m1.zst'), '/s/a/Models/m1.metadata.json')
        d = tempfile.mkdtemp(); self.assertEqual(NM.metadata_path(d), os.path.join(d, 'metadata.json'))

    def test_netmorph_by_region(self):
        base, out, _ = storage()
        write_meta(out, {'by': 'region', 'map': {'PN': 'PN', 'KC': 'KC', 'APL': 'APL'}})
        t, src = NM.cell_types(out, LABELS, ['PN', 'KC', 'APL'])
        self.assertEqual(t, ['PN', 'KC', 'APL']); self.assertIn('by region', src)

    def test_by_neuron(self):
        base, out, _ = storage()
        write_meta(out, {'by': 'neuron', 'map': {'100': 'A', '101': 'B', '102': 'C'}})
        self.assertEqual(NM.cell_types(out, LABELS)[0], ['A', 'B', 'C'])

    def test_model_by_region_through_link(self):
        base, out, model = storage()
        write_meta(model, {'by': 'region', 'map': {'PN': 'projection', 'KC': 'kenyon', 'APL': 'inhibitory'}}, {'netmorph_output': 'out-1'})
        t, src = NM.cell_types(model, LABELS)
        self.assertEqual(t, ['projection', 'kenyon', 'inhibitory']); self.assertIn('linked Netmorph output', src)

    def test_missing_cases(self):
        base, out, model = storage()
        self.assertIsNone(NM.cell_types(out, LABELS)[0])                       # no metadata
        write_meta(out, None); self.assertIsNone(NM.cell_types(out, LABELS)[0])  # no cell_types
        write_meta(out, {'by': 'region', 'map': {'PN': 'PN'}})
        t, why = NM.cell_types(out, LABELS, ['PN', 'KC', 'APL'])
        self.assertIsNone(t); self.assertIn('2 of 3', why)                    # a map that does not cover every cell
        write_meta(model, {'by': 'region', 'map': {'PN': 'PN'}}, {'netmorph_output': '../alice'})
        self.assertIsNone(NM.cell_types(model, LABELS)[0])                     # a link that is not an ID


if __name__ == '__main__':
    unittest.main()
