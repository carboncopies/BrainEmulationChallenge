"""Core-statistics tests on a tiny synthetic model (hand-computable numbers), plus round trips through both input adapters.
Run: python3 -m unittest discover -s tests -v   (from the realism_tester folder)."""
import os, sys, json, struct, tempfile, unittest, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
from rt.model import Model, AXON, DEND, UNCL
from rt import stats, grids, extra, compare, io_netmorph, io_nes, report

# 3 cells on the x axis: cell 0 'exc' at (0,0,0), cell 1 'exc' at (100,0,0), cell 2 'inh' at (0,100,0)
SOMA = [[0, 0, 0], [100, 0, 0], [0, 100, 0]]; TYPES = ['exc', 'exc', 'inh']
# segments (cell, kind, p0, p1)
SEGS = [(0, AXON, [0, 0, 0], [30, 0, 0]), (0, AXON, [30, 0, 0], [30, 40, 0]),      # cell 0 axon: 30 + 40 = 70, reach max |(30,40,0)| = 50
        (0, DEND, [0, 0, 0], [0, 0, 10]),                                          # cell 0 dendrite 10, reach 10
        (1, AXON, [100, 0, 0], [100, 20, 0]),                                      # cell 1 axon 20, reach 20
        (1, DEND, [100, 0, 0], [110, 0, 0]), (1, DEND, [110, 0, 0], [130, 0, 0]),  # cell 1 dendrite 30, reach 30
        (2, AXON, [0, 100, 0], [0, 160, 0]),                                       # cell 2 axon 60, reach 60
        (2, DEND, [0, 100, 0], [0, 100, -5])]                                      # cell 2 dendrite 5, reach 5
# contacts: 0->1 x2, 0->2 x1, 1->0 x1, 2->0 x3, 2->1 x1, 0->0 x1 (autapse)
SYN = [(0, 1, 1), (0, 1, 1), (0, 2, 1), (1, 0, 1), (2, 0, -1), (2, 0, -1), (2, 0, -1), (2, 1, -1), (0, 0, 1)]

def tiny(region=None):
    c = [s[0] for s in SEGS]; k = [s[1] for s in SEGS]; p0 = [s[2] for s in SEGS]; p1 = [s[3] for s in SEGS]
    pre = [s[0] for s in SYN]; post = [s[1] for s in SYN]; sign = [s[2] for s in SYN]; xyz = [[1, 1, 1]] * len(SYN)
    return Model(TYPES, SOMA, [5, 5, 5], c, k, p0, p1, None, pre, post, xyz, sign, region, {})

class TestStats(unittest.TestCase):
    def setUp(self): self.m, self.info = None, None; self.r, self.info = stats.compute(tiny(dict(volume_um3=1e6, name='r', shape='box', source='test')))
    def test_proportions_volume(self):
        self.assertAlmostEqual(self.r['proportion.exc']['mean'], 2 / 3); self.assertAlmostEqual(self.r['proportion.inh']['mean'], 1 / 3)
        self.assertAlmostEqual(self.r['cells_per_volume']['mean'], 3 / 1e-3)          # 1e6 um^3 = 1e-3 mm^3
        self.assertAlmostEqual(self.r['cells_per_volume.exc']['mean'], 2 / 1e-3)
    def test_lengths_mean_median(self):
        a = self.r['length.axon.exc']; self.assertEqual(a['n'], 2); self.assertAlmostEqual(a['mean'], 45); self.assertAlmostEqual(a['median'], 45); self.assertAlmostEqual(a['max'], 70)
        self.assertAlmostEqual(self.r['length.dendrite.exc']['mean'], 20); self.assertAlmostEqual(self.r['length.axon.inh']['mean'], 60)
    def test_reach(self):
        self.assertAlmostEqual(self.r['reach_max.axon.exc']['mean'], 35); self.assertAlmostEqual(self.r['reach_max.axon.exc']['max'], 50)
        self.assertAlmostEqual(self.r['reach_max.dendrite.exc']['mean'], 20)
        # cell 2 axon: one segment 0..60 along y -> length-weighted mean distance of midpoints = 30
        self.assertAlmostEqual(self.r['reach_mean.axon.inh']['mean'], 30)
    def test_targets_sources(self):
        # targets (no autapse): cell0 -> {1,2} = 2, cell1 -> {0} = 1, cell2 -> {0,1} = 2
        self.assertAlmostEqual(self.r['targets.exc']['mean'], 1.5); self.assertAlmostEqual(self.r['targets.inh']['mean'], 2)
        self.assertAlmostEqual(self.r['targets.exc.to.exc']['mean'], 1.0); self.assertAlmostEqual(self.r['targets.exc.to.inh']['mean'], 0.5)
        # sources: cell0 <- {1,2} = 2, cell1 <- {0,2} = 2, cell2 <- {0} = 1
        self.assertAlmostEqual(self.r['sources.exc']['mean'], 2); self.assertAlmostEqual(self.r['sources.inh']['mean'], 1)
        self.assertAlmostEqual(self.r['sources.exc.from.inh']['mean'], 1)
    def test_synapse_counts(self):
        # outgoing incl. autapse: cell0 = 4, cell1 = 1, cell2 = 4 ; incoming: cell0 = 1+3+1 = 5, cell1 = 3, cell2 = 1
        self.assertAlmostEqual(self.r['syn_axon.exc']['mean'], 2.5); self.assertAlmostEqual(self.r['syn_axon.inh']['mean'], 4)
        self.assertAlmostEqual(self.r['syn_dendrite.exc']['mean'], 4); self.assertAlmostEqual(self.r['syn_dendrite.inh']['mean'], 1)
        self.assertAlmostEqual(self.r['syn_dendrite.exc.from.inh']['mean'], 2)        # cell0 3, cell1 1
        self.assertEqual(self.info['n_autapse_contacts'], 1); self.assertAlmostEqual(self.r['autapses.exc']['mean'], 0.5)
    def test_pairs(self):
        self.assertAlmostEqual(self.r['conn_prob.exc.to.exc']['mean'], 1.0)          # 0->1 and 1->0 of 2 possible
        self.assertAlmostEqual(self.r['conn_prob.inh.to.exc']['mean'], 1.0); self.assertAlmostEqual(self.r['conn_prob.exc.to.inh']['mean'], 0.5)
        sp = self.r['syn_per_pair.exc.to.exc']; self.assertEqual(sp['n'], 2); self.assertAlmostEqual(sp['mean'], 1.5)    # 0->1: 2, 1->0: 1
        self.assertAlmostEqual(self.r['syn_per_pair.inh.to.exc']['median'], 2)       # pairs 2->0: 3, 2->1: 1

class TestGrids(unittest.TestCase):
    def test_length_conserved_and_units(self):
        m = tiny(); G, meta, prof = grids.build(m, voxel=10.0, rbin=10.0)
        for kn in ('axon', 'dendrite'):
            self.assertAlmostEqual(meta['length_check_um']['segments'][kn], meta['length_check_um']['deposited'][kn], places=3)
        self.assertAlmostEqual(G['axon_length.all'].sum() * 1000, 150, places=3)      # 70 + 20 + 60 um, density in um/um^3 x 1000 um^3
        self.assertAlmostEqual(G['soma.all'].sum() * 1000 * 1e-9, 3, places=6)
    def test_ball_index(self):
        # many radial segments: a centre-heavy 'ball' must give an index far above 1, a uniform ring of segments near 1
        rng = np.random.default_rng(0); n = 4000
        ang = rng.uniform(0, 2 * np.pi, n); r_ball = np.abs(rng.normal(0, 15, n)); r_uni = np.sqrt(rng.uniform(0, 120 ** 2, n))
        def mk(rr):
            p0 = np.c_[rr * np.cos(ang), rr * np.sin(ang), np.zeros(n)]; p1 = p0 + [1, 0, 0]
            return Model(['a'], [[0, 0, 0]], [5], np.zeros(n, int), np.zeros(n, int), p0, p1, None, [], [], np.zeros((0, 3)), [],
                         dict(center=[0, 0, 0], radius=120.0, thickness=30.0, volume_um3=1.0, shape='disc', source='t'), {})
        b = grids.build(mk(r_ball), 10.0)[2]['ball_index']['axon.a']; u = grids.build(mk(r_uni), 10.0)[2]['ball_index']['axon.a']
        self.assertGreater(b, 20); self.assertTrue(0.7 < u < 1.4, u)
    def test_quantise_roundtrip(self):
        g = np.zeros((4, 3, 2), np.float32); g[1, 2, 1] = 5.0; g[3, 0, 0] = 0.01; d = report.quantise(g); back = report.dequantise(d, (4, 3, 2))
        self.assertAlmostEqual(back[1, 2, 1], 5.0, places=4); self.assertAlmostEqual(back[3, 0, 0], 0.01, delta=0.01 * 0.05); self.assertEqual(back[0, 0, 0], 0)

class TestCompare(unittest.TestCase):
    def test_status_and_type_map(self):
        prof = dict(name='t', type_map={'exc': 'pyr', 'inh': 'int'}, defaults=dict(tolerance_rel=0.5, sd_k=2.0), comments={},
                    literature=[dict(metric='length.axon.pyr', range=[40, 50]), dict(metric='length.axon.int', value=100, sd=10), dict(metric='length.axon.int', value=80),
                                dict(metric='length.dendrite.pyr', value=None, range=None), dict(metric='length.dendrite.int', value=1, comparable=False), dict(metric='no.such.metric', value=3)])
        r, _ = stats.compute(tiny()); pm, tm = compare.rename_types(r, prof['type_map'], ['exc', 'inh'])
        st = [x['status'] for x in compare.compare(pm, prof)]
        self.assertEqual(st, ['pass', 'flag', 'pass', 'unknown', 'info', 'n/a'])     # 45 in [40,50]; 60 vs 100+-20; 60 within 50% of 80
    def test_profiles_load(self):
        for n in ('ca3', 'drosophila_mushroom_body', 'v1'):
            p = compare.load_profile(n); self.assertTrue(p['literature'])
            for e in p['literature']:
                for f in ('metric', 'reference', 'evidence', 'verified', 'derived_estimate'): self.assertIn(f, e, (n, e))

class TestProfileDefault(unittest.TestCase):
    def test_default_is_verified_profile_with_counts(self):
        import realism_tester as RT, argparse
        src = open(RT.__file__).read(); self.assertIn("'--profile', default='ca3_verified'", src)
        c = compare.verification_counts(compare.load_profile('ca3_verified')); self.assertEqual(c['entries'], c['verified'] + c['unverified']); self.assertGreater(c['verified'], 0)
        self.assertEqual(compare.verification_counts(compare.load_profile('ca3'))['verified'], 0)
        self.assertIn('verified', compare.verification_text(compare.load_profile('ca3_verified')))

def write_netmorph(d):
    """The tiny model as a Netmorph output folder d."""
    labs = ['100', '101', '102']
    with open(os.path.join(d, 'x_net.txt.neurons'), 'w') as f:
        f.write('# header\n'); [f.write('%d,%s,%s,In,%g,%g,%g,5\n' % (i, labs[i], {'exc': 'pyramidal', 'inh': 'interneuron'}[TYPES[i]], *SOMA[i])) for i in range(3)]
    # node files: one root node per segment chain start; nodes keyed by coordinates
    nodes = {}; rows = {'rootnodes': [], 'continuationnodes': []}; nid = [0]
    def node(cell, kind, p, parent):
        key = (cell, kind, tuple(p))
        if key in nodes: return nodes[key]
        nid[0] += 1; nodes[key] = nid[0]
        if parent is None: rows['rootnodes'].append('%d,1,%s,%g,%g,%g,%s,0\n' % (nid[0], kind, *p, labs[cell]))
        else: rows['continuationnodes'].append('%d,1,%s,%g,%g,%g,%s,%d,0\n' % (nid[0], kind, *p, labs[cell], parent))
        return nid[0]
    for c, k, p0, p1 in SEGS:
        kn = 'axon' if k == AXON else 'dendrite'; a = nodes.get((c, kn, tuple(p0))) or node(c, kn, p0, None); node(c, kn, p1, a)
    for ext, r in rows.items(): open(os.path.join(d, 'x_net.txt.' + ext), 'w').write('# h\n' + ''.join(r))
    with open(os.path.join(d, 'x_net.txt.synapses'), 'w') as f:
        f.write('# h\n')
        for i, (a, b, s) in enumerate(SYN):
            f.write('%d,%s,1,1,1,1,1,1,0,0,%s,%s,0,BASAL\n' % (i, 'AMPAR' if s > 0 else 'GABAR', labs[a], labs[b]))
            if s > 0: f.write('%d,NMDAR,1,1,1,1,1,1,0,0,%s,%s,0,BASAL\n' % (i, labs[a], labs[b]))
    open(os.path.join(d, 'x_.nibr.clp'), 'w').write('regions=In;\nIn.shape=disc;\nIn.centerZ=0;\nIn.shape.radius=100;\nIn.shape.thickness=10;\n')

class TestAdapters(unittest.TestCase):
    def test_netmorph_roundtrip(self):
        d = tempfile.mkdtemp(); write_netmorph(d)
        self.assertTrue(io_netmorph.is_netmorph_dir(d)); n = io_netmorph.load(d)
        self.assertEqual(len(n.syn_pre), len(SYN)); self.assertAlmostEqual(n.region['volume_um3'], np.pi * 100 ** 2 * 10)
        r, _ = stats.compute(n); self.assertAlmostEqual(r['length.axon.pyramidal']['mean'], 45); self.assertAlmostEqual(r['targets.interneuron']['mean'], 2)
        # the same folder with its files compressed one by one (as on the VM since Dec 5 2026): .zst, plus one .gz
        import gzip, shutil, subprocess
        if shutil.which('zstd'):
            for f in sorted(os.listdir(d)):
                p = os.path.join(d, f)
                if f.endswith('.rootnodes'): open(p + '.gz', 'wb').write(gzip.compress(open(p, 'rb').read())); os.remove(p)
                else: subprocess.run(['zstd', '-q', '--rm', p], check=True)
            self.assertFalse([f for f in os.listdir(d) if not f.endswith(('.zst', '.gz'))])
            self.assertTrue(io_netmorph.is_netmorph_dir(d)); z = io_netmorph.load(d)
            self.assertEqual(len(z.meta['compressed']), 5); self.assertAlmostEqual(z.region['volume_um3'], n.region['volume_um3'])
            rz, _ = stats.compute(z); self.assertEqual(json.dumps(rz, sort_keys=True, default=str).replace('.clp.zst', '.clp'), json.dumps(r, sort_keys=True, default=str))

    def test_nes_duplicated_roundtrip(self):
        """synthetic NES file in the duplicated-geometry form found in the converted models: dend list == axon list (same cylinders)."""
        segs = [s for s in SEGS]; N = 3
        sph = []; cyl = []; sg = []; comp = []; flats = []; recs = []; box = []
        def add_geo(t, rec, lst): sg.append((t, 0, len(lst))); lst.append(rec); return len(sg) - 1
        lists = []
        for c in range(N):
            sid = add_geo(1, (0, len(sg), 1, SOMA[c], 5.0, c + 1), sph); comp.append(sid); soma_ids = [len(comp) - 1]
            mine = [s for s in segs if s[0] == c]; block = []
            for rep in range(2):          # duplicated: two identical blocks
                ids = []
                for (_, k, p0, p1) in mine:
                    g = add_geo(2, (0, len(sg), 2, [0, 0, 0], 1.0, p0, 1.0, p1, 0), cyl); comp.append(g); ids.append(len(comp) - 1)
                block.append(ids)
            lists.append((soma_ids, block[0], block[1], [s[1] for s in mine]))
        for (a, b, sgn) in SYN:   # receptor Src = a's axon comp (2nd block), Dst = b's dendrite comp (2nd block)
            ax = [i for i, k in zip(lists[a][2], lists[a][3]) if k == AXON][0]; de = [i for i, k in zip(lists[b][2], lists[b][3]) if k == DEND][0]
            bx = add_geo(3, (0, len(sg), 3, [1, 1, 1], [0.01] * 3, [0, 0, 0], 0), box)
            recs.append((len(recs), bx, ax, de, 0, 1, 3, 1, 1, 1, 0, (0, 0, 0), 0, 0, 0, 0, 0, 0, 0 if sgn > 0 else 1))
        for (soma_ids, d1, d2, _) in lists:
            name = b'cell\0'; hdr_len = 36; off_name = hdr_len; off_s = off_name + len(name); off_s += (-off_s) % 4
            off_d = off_s + 4 * len(soma_ids); off_a = off_d + 4 * len(d1); size = off_a + 4 * len(d2)
            buf = bytearray(size); struct.pack_into('<9I', buf, 0, size, len(name), off_name, len(soma_ids), off_s, len(d1), off_d, len(d2), off_a)
            buf[off_name:off_name + len(name)] = name
            for o, ids in ((off_s, soma_ids), (off_d, d1), (off_a, d2)): buf[o:o + 4 * len(ids)] = np.array(ids, '<i4').tobytes()
            flats.append(bytes(buf))
        p = tempfile.mktemp()
        with open(p, 'wb') as f:
            f.write(struct.pack('<i', 2)); f.write(struct.pack('<9Q', len(sg), len(sph), len(cyl), len(box), len(comp), len(recs), N, 0, 0))
            f.write(np.array(sg, io_nes.SG).tobytes())
            f.write(np.array([(0, i, s, c, r, pa) for (_, i, s, c, r, pa) in sph], io_nes.SPH).tobytes())
            f.write(np.array(cyl, io_nes.CYL).tobytes()); f.write(np.array(box, io_nes.BOX).tobytes())
            f.write(np.array([(i, g, (0,) * 6) for i, g in enumerate(comp)], io_nes.COMP).tobytes())
            f.write(np.array(recs, io_nes.REC).tobytes()); f.write(np.array([len(x) for x in flats], '<u4').tobytes()); [f.write(x) for x in flats]
        self.assertTrue(io_nes.is_nes_model(p)); m = io_nes.load(p)
        self.assertEqual(m.meta['geometry_mode'], 'duplicated'); self.assertEqual(len(m.seg_cell), len(SEGS))
        self.assertEqual(m.cell_type, ['excitatory', 'excitatory', 'inhibitory'])
        r, _ = stats.compute(m); self.assertAlmostEqual(r['length.axon.excitatory']['mean'], 45); self.assertAlmostEqual(r['length.dendrite.excitatory']['mean'], 20)
        self.assertAlmostEqual(r['syn_dendrite.inhibitory']['mean'], 1); self.assertAlmostEqual(r['targets.inhibitory']['mean'], 2)
        # the same file compressed (.gz always; .zst when the zstd command is installed) gives the same numbers
        import gzip, shutil, subprocess
        open(p + '.gz', 'wb').write(gzip.compress(open(p, 'rb').read())); comp = [p + '.gz']
        if shutil.which('zstd'): subprocess.run(['zstd', '-q', '-k', '-f', p, '-o', p + '.zst'], check=True); comp.append(p + '.zst')
        for q in comp:
            self.assertTrue(io_nes.is_nes_model(q)); rz, _ = stats.compute(io_nes.load(q))
            self.assertEqual(json.dumps(rz, sort_keys=True, default=str), json.dumps(r, sort_keys=True, default=str)); os.remove(q)
        os.remove(p)

def write_nes_labelled(path, version=1, cut=0, gaba=2.0, parents_of=(0, 1, 2)):
    """synthetic LIFC model file as NES writes it from 2026-12-16 (Docs/SaveModel.md): each neurite segment once, in its cell's dendrite or
    axon list; two regions (PN: cells 0, 1; IN: cell 2) with their circuits; version 1 adds Netmorph index, label, type and parents
    (of the cells in parents_of; -1 for the others, as NES writes for neurons Netmorph did not build)."""
    N = 3; sg = []; sph = []; cyl = []; box = []; comp = []; lists = []; parents = []; seg_comp = {}
    def add_geo(t, lst, rec): sg.append((t, 0, len(lst))); lst.append(rec); return len(sg) - 1
    for c in range(N):
        comp.append(add_geo(1, sph, (0, len(sg), 1, SOMA[c], 5.0, c + 1))); parents.append(-1); soma = len(comp) - 1; d = []; a = []
        for i, (cc, k, p0, p1) in enumerate(SEGS):
            if cc != c: continue
            comp.append(add_geo(2, cyl, (0, len(sg), 2, [0, 0, 0], 1.0, p0, 1.0, p1, 0))); seg_comp[i] = len(comp) - 1
            prev = [j for j, s in enumerate(SEGS[:i]) if s[0] == c and s[1] == k and s[3] == p0]   # the segment it grows from
            parents.append(-1 if c not in parents_of else seg_comp[prev[0]] if prev else soma); (a if k == AXON else d).append(len(comp) - 1)
        lists.append(([soma], d, a))
    recs = []
    for (pre, post, sgn) in SYN:
        ax = lists[pre][2][0]; de = lists[post][1][0]; bx = add_geo(3, box, (0, len(sg), 3, [1, 1, 1], [0.01] * 3, [0, 0, 0], 0))
        recs.append((len(recs), bx, ax, de, 0, 1, 3, 2.0 if sgn > 0 else gaba, 0.5, 1, 0, (0, 0, 0), 0, 0, 0, 0, 0, 0, 0 if sgn > 0 else 1))
    flats = []
    for k, (s_, d, a) in enumerate(lists):
        name = ('PN-%d' % k if k < 2 else 'IN-0').encode() + b'\0'; off_s = 36 + 152 + len(name); off_d = off_s + 4 * len(s_); off_a = off_d + 4 * len(d)
        buf = bytearray(off_a + 4 * len(a)); struct.pack_into('<9I', buf, 0, len(buf), len(name), 188, len(s_), off_s, len(d), off_d, len(a), off_a)
        buf[188:188 + len(name)] = name
        for o, ids in ((off_s, s_), (off_d, d), (off_a, a)): buf[o:o + 4 * len(ids)] = np.array(ids, '<i4').tobytes()
        flats.append(bytes(buf))
    circs = []
    for cid, (rid, members) in enumerate(((0, [0, 1]), (1, [2]))):
        circs.append(struct.pack('<IIIii', 20 + 4 * len(members), len(members), 20, cid, rid) + np.array(members, '<i4').tobytes())
    regs = np.array([(0, 0, b'PN'), (1, 1, b'IN')], io_nes.REG)
    out = bytearray()
    out += struct.pack('<4sIIiII', b'NESM', version, 24, 2, 1, 0) if version >= 1 else struct.pack('<i', 2)
    out += struct.pack('<9Q', len(sg), len(sph), len(cyl), len(box), len(comp), len(recs), N, len(regs), len(circs))
    out += np.array(sg, io_nes.SG).tobytes() + np.array(sph, io_nes.SPH).tobytes() + np.array(cyl, io_nes.CYL).tobytes() + np.array(box, io_nes.BOX).tobytes()
    out += np.array([(i, g, (0,) * 6) for i, g in enumerate(comp)], io_nes.COMP).tobytes() + np.array(recs, io_nes.REC).tobytes() + regs.tobytes()
    out += np.array([len(x) for x in flats] + [len(x) for x in circs], '<u4').tobytes() + b''.join(flats) + b''.join(circs)
    if version >= 1:
        strings = b''; info = []
        for k in range(N):
            lab = ('L%d' % k).encode(); typ = (b'pyramidal' if k < 2 else b'interneuron')
            info.append((k, 0 if k < 2 else 1, len(strings), len(lab), len(strings) + len(lab), len(typ))); strings += lab + typ
        out += np.array(info, io_nes.INFO).tobytes() + np.array(parents, '<i4').tobytes() + struct.pack('<Q', len(strings)) + strings
    with open(path, 'wb') as f: f.write(bytes(out[:len(out) - cut]))
    return parents, seg_comp

class TestNesVersions(unittest.TestCase):
    def setUp(self): self.p = tempfile.mktemp()
    def tearDown(self):
        if os.path.exists(self.p): os.remove(self.p)
    def test_version1_types_labels_regions_parents(self):
        parents, seg_comp = write_nes_labelled(self.p)
        self.assertTrue(io_nes.is_nes_model(self.p)); m = io_nes.load(self.p); M = m.meta
        self.assertEqual((M['file_version'], M['geometry_mode'], M['receptors_grouped_when_saved']), (1, 'labelled', True))
        self.assertEqual(m.cell_type, ['pyramidal', 'pyramidal', 'interneuron']); self.assertIn('version 1', M['cell_type_source'])
        self.assertEqual(M['cell_labels'], ['L0', 'L1', 'L2']); self.assertEqual(M['nes_names'], ['PN-0', 'PN-1', 'IN-0'])
        self.assertEqual(M['cell_regions'], ['PN', 'PN', 'IN']); self.assertEqual([(r['label'], r['n_cells']) for r in M['regions']], [('PN', 2), ('IN', 1)])
        r, _ = stats.compute(m); self.assertAlmostEqual(r['length.axon.pyramidal']['mean'], 45); self.assertAlmostEqual(r['length.dendrite.pyramidal']['mean'], 20)
        # parents: back to segment indices of the model, -1 for a segment that starts at the soma
        pos = {c: i for i, c in enumerate(io_nes.np.concatenate([[seg_comp[j] for j, s in enumerate(SEGS) if s[0] == k and s[1] == kd] for k in range(3) for kd in (DEND, AXON)]))}
        want = [pos.get(parents[c], -1) for c in sorted(pos, key=pos.get)]
        self.assertEqual(list(m.seg_parent), want); self.assertEqual(int((m.seg_parent < 0).sum()), 6)   # one tree per kind per cell
    def test_paths_from_stored_parents(self):
        write_nes_labelled(self.p); m = io_nes.load(self.p); r, _ = stats.compute(m); x, _, notes = extra.compute(m, grids.build(m, voxel=10.0)[0])
        # the same measures from the same cells as a Netmorph folder
        d = tempfile.mkdtemp(); write_netmorph(d); n = io_netmorph.load(d); y, _, _ = extra.compute(n, grids.build(n, voxel=10.0)[0])
        ks = [k for k in y if k.startswith(('tip_path.', 'tortuosity.'))]; self.assertEqual(len(ks), 8)
        for k in ks:
            for q in ('n', 'mean', 'min', 'max'): self.assertAlmostEqual(x[k][q], y[k][q], places=4, msg=k)
        self.assertFalse([s for s in notes if 'neurite trees' in s]); self.assertIn('syn_path_from_soma.pyramidal.to.interneuron', r)
        self.assertIn('unknown for 0 of %d contacts' % len(SYN), m.meta['syn_path_note'])
    def test_contact_path_from_the_middle_of_the_synapse(self):
        # cell 0: a dendrite of two segments along x (10 and 20 um), then a side branch; contacts are stored 1 um beside the dendrite
        p0 = np.array([[5, 0, 0], [15, 0, 0], [15, 0, 0]], float); p1 = np.array([[15, 0, 0], [35, 0, 0], [15, 5, 0]], float); xyz = [[8, 0, 1], [20, 0, 1], [40, 0, 1], [15, 3, 1], [0, 0, 5]]
        m = Model(['a'], [[0, 0, 0]], [5], [0] * 3, [DEND] * 3, p0, p1, None, [0] * 5, [0] * 5, xyz, [1] * 5)
        io_nes._add_paths(m, np.array([1, 2, 2, 3, 0]), np.array([0]), np.array([1, 2, 3]), np.array([-1, 0, 1, 1]), 4)
        np.testing.assert_allclose(m.syn_post_path, [3, 15, 30, 13, 0]); np.testing.assert_allclose(m.tips['path'], [30, 15]); np.testing.assert_allclose(m.tips['euclid'], [35, 250 ** 0.5])
    def test_no_paths_without_stored_parents(self):
        write_nes_labelled(self.p, parents_of=()); m = io_nes.load(self.p); r, _ = stats.compute(m)   # a hand-built model
        self.assertFalse(hasattr(m, 'tips')); self.assertFalse([k for k in r if k.startswith('syn_path_from_soma')]); self.assertIn('not computed', m.meta['syn_path_note'])
        _, _, notes = extra.compute(m, grids.build(m, voxel=10.0)[0]); self.assertTrue([s for s in notes if 'neurite trees' in s])
        write_nes_labelled(self.p, parents_of=(0, 2)); m = io_nes.load(self.p)   # cell 1 added by hand: left out
        self.assertEqual(set(m.tips['cell'].tolist()), {0, 2}); np.testing.assert_array_equal(np.isnan(m.syn_post_path), m.syn_post == 1)
    def test_long_tree_and_loop(self):
        n = 5000; np.testing.assert_allclose(io_nes.tree_paths(np.arange(n) - 1, np.arange(n) == 0, np.ones(n)), np.arange(n) + 1)
        with self.assertRaises(ValueError): io_nes.tree_paths(np.array([1, 0]), np.array([False, False]), np.ones(2))
    def test_version0_same_model_regions_but_no_types(self):
        write_nes_labelled(self.p, version=0); m = io_nes.load(self.p)
        self.assertEqual(m.meta['file_version'], 0); self.assertEqual(m.meta['cell_regions'], ['PN', 'PN', 'IN'])
        self.assertEqual(m.cell_type, ['excitatory', 'excitatory', 'inhibitory']); self.assertEqual(m.meta['cell_labels'], ['PN-0', 'PN-1', 'IN-0'])
        self.assertFalse(hasattr(m, 'seg_parent')); self.assertFalse(hasattr(m, 'tips'))
    def test_inhibitory_conductance_is_positive(self):
        for gaba in (2.0, -2.0):   # as LIFC and SC files store it
            write_nes_labelled(self.p, gaba=gaba); m = io_nes.load(self.p)
            self.assertEqual(set(m.syn_g.tolist()), {1.0}); self.assertEqual(set(m.syn_sign.tolist()), {1, -1})
    def test_newer_version_and_truncated_file_are_refused(self):
        write_nes_labelled(self.p, version=2)
        with self.assertRaises(ValueError): io_nes.load(self.p)
        write_nes_labelled(self.p, cut=3)
        with self.assertRaises(AssertionError): io_nes.load(self.p)

if __name__ == '__main__': unittest.main()
