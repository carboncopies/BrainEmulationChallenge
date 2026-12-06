#!../../../venv/bin/python
# netmorph_inspect.py
# Extract the 3D structure of a Netmorph output directory for viewing, and
# compute structural statistics: where each population's axons and
# dendrites lie, how much PN axon overlaps KC dendrite, how synapses are
# spread over cell pairs, and how tightly axons coil.
#
# E.g.: ./netmorph_inspect.py -samples 212 613 546 10 -out /path/to/viewer/data
#
# Output: one <sample>.json per sample, read by the 3D viewer page.

import argparse
import base64
import glob
import io
import json
import os
import subprocess

import numpy as np
import pandas as pds

REGIONS = ['PN', 'KC', 'MBON', 'APL']
FIBRES = ['axon', 'dendrite']
CATS = [r+' '+f for r in REGIONS for f in FIBRES]
PATHWAYS = [('PN', 'KC'), ('KC', 'MBON'), ('PN', 'APL'), ('APL', 'KC')]


def get_Args():
    P = argparse.ArgumentParser(description='Netmorph 3D structure and statistics for the mushroom body samples')
    P.add_argument('-samples', nargs='+', type=int, required=True, help='Sample (spreadsheet row) numbers')
    P.add_argument('-ExpsDB', default='./ExpsDB_nm2026.11.0.json', help='ExpsDB with NetmorphOutputDirectory per sample')
    P.add_argument('-excel', default='NetmorphParOptim/MushroomBody_ParSpace_700_samples_nm2026.11.0-labeled-RS20240628.xlsx')
    P.add_argument('-out', required=True, help='Directory to write <sample>.json files to')
    P.add_argument('-keepevery', default=6, type=int, help='Keep every n-th continuation node in the drawn tree (stats use all)')
    P.add_argument('-voxel', default=20.0, type=float, help='Voxel size in um for overlap and density (def: 20)')
    return P.parse_args()


def netmorph_files(outdir: str) -> dict:
    # Each file may be plain or zstd-compressed (<name>.zst).
    files = {}
    for k in ['rootnodes', 'bifurcationnodes', 'continuationnodes', 'growthcones', 'neurons', 'synapses']:
        found = glob.glob(os.path.join(outdir, '*_net.txt.'+k)) + glob.glob(os.path.join(outdir, '*_net.txt.'+k+'.zst'))
        if len(found) != 1:
            raise RuntimeError('Expected one %s file (plain or .zst) in %s, found %d' % (k, outdir, len(found)))
        files[k] = found[0]
    return files


def read_table(path: str, **kw) -> pds.DataFrame:
    # Decompress .zst files with the zstd command, so no extra Python package is needed.
    if path.endswith('.zst'):
        data = subprocess.run(['zstd', '-dcq', path], check=True, stdout=subprocess.PIPE).stdout
        return pds.read_csv(io.BytesIO(data), comment='#', header=None, **kw)
    return pds.read_csv(path, comment='#', header=None, **kw)


def load_nodes(files: dict) -> pds.DataFrame:
    parts = []
    for kind in ['rootnodes', 'bifurcationnodes', 'continuationnodes', 'growthcones']:
        d = read_table(files[kind])
        if kind == 'rootnodes':
            d = d.iloc[:, [0, 2, 3, 4, 5, 6]]
            d.columns = ['i', 't', 'x', 'y', 'z', 'soma']
            d['p'] = -1
        else:
            d = d.iloc[:, [0, 2, 3, 4, 5, 6, 7]]
            d.columns = ['i', 't', 'x', 'y', 'z', 'soma', 'p']
        d['kind'] = kind
        parts.append(d)
    N = pds.concat(parts).sort_values('i').reset_index(drop=True)
    if not (N.i.values == np.arange(len(N))).all():
        raise RuntimeError('Node indices are not contiguous from 0')
    nonroot = N.p.values >= 0
    if not (N.p.values[nonroot] < N.i.values[nonroot]).all():
        raise RuntimeError('A parent does not precede its child')
    return N


def b64_int16(a: np.ndarray) -> str:
    return base64.b64encode(np.ascontiguousarray(a, dtype='<i2').tobytes()).decode('ascii')


def simplified_segments(N: pds.DataFrame, keepevery: int) -> np.ndarray:
    # Keep roots, bifurcations, growth cones and every n-th node along
    # continuation chains. Each kept node connects to its nearest kept ancestor.
    p = N.p.values
    iscont = (N.kind.values == 'continuationnodes')
    run = np.zeros(len(N), dtype=np.int32)
    keep = ~iscont
    anc = np.arange(len(N))
    for i in range(len(N)):  # parents precede children
        if iscont[i]:
            run[i] = run[p[i]] + 1
            if run[i] % keepevery == 0:
                keep[i] = True
                run[i] = 0
        if not keep[i]:
            anc[i] = anc[p[i]]
    kids = np.where(keep & (p >= 0))[0]
    return np.stack([kids, anc[p[kids]]], axis=1)


def hist_weighted(v, w, edges):
    h, _ = np.histogram(v, bins=edges, weights=w)
    return h


def main():
    Args = get_Args()
    os.makedirs(Args.out, exist_ok=True)
    db = {int(e['IN']['sample']): e for e in json.load(open(Args.ExpsDB))['reservoir']}
    sheet = pds.read_excel(Args.excel)
    index = []

    for s in Args.samples:
        e = db[s]
        files = netmorph_files(e['OUT']['NetmorphOutputDirectory'])
        neu = read_table(files['neurons'])
        neu.columns = ['n', 'label', 'ntype', 'region', 'x', 'y', 'z', 'r']
        region_of = dict(zip(neu.label, neu.region))
        N = load_nodes(files)
        N['region'] = N.soma.map(region_of)
        N['cat'] = N.region + ' ' + N.t
        print('sample %d: %d nodes, %d neurons' % (s, len(N), len(neu)))

        # Full-resolution segments, for lengths and densities
        ch = np.where(N.p.values >= 0)[0]
        par = N.p.values[ch]
        X = N[['x', 'y', 'z']].values
        d = X[ch] - X[par]
        seglen = np.sqrt((d**2).sum(axis=1))
        mid = 0.5*(X[ch] + X[par])
        segcat = N.cat.values[ch]
        segsoma = N.soma.values[ch]

        # Geometry frame from the config and data
        zmin, zmax = float(X[:, 2].min()), float(X[:, 2].max())
        rmax = float(np.sqrt(X[:, 0]**2 + X[:, 1]**2).max())
        zedges = np.arange(np.floor(zmin/20)*20, np.ceil(zmax/20)*20+20, 20)
        redges = np.arange(0, np.ceil(rmax/20)*20+20, 20)

        pars = {k: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v)
                for k, v in sheet.loc[s, ['days', 'KC.shape.radius', 'KC.shape.thickness', 'KC.minneuronseparation', 'dm.weight', 'KC.pyramidal']].items()}
        scores = {k: float(sheet.loc[s, k]) for k in ['usable_PNKC', 'drivable_PNKC', 'connected_PNKC', 'pairs_PNKC', 'maxg_PNKC',
                                                       'usable_KCMBON', 'drivable_KCMBON', 'connected_KCMBON', 'pairs_KCMBON', 'maxg_KCMBON', 'n_KC']}
        kcband = (-500 - pars['KC.shape.thickness']/2 - 50, -500 + pars['KC.shape.thickness']/2 + 50)

        stats = {'length_um': {}, 'zprofile': {}, 'radial_in_kc_band': {}, 'zedges': zedges.tolist(), 'redges': redges.tolist(),
                 'kc_band': kcband}
        for c in CATS:
            m = segcat == c
            if not m.any():
                continue
            stats['length_um'][c] = float(seglen[m].sum())
            stats['zprofile'][c] = hist_weighted(mid[m, 2], seglen[m], zedges).round(1).tolist()
            inband = m & (mid[:, 2] >= kcband[0]) & (mid[:, 2] <= kcband[1])
            rr = np.sqrt(mid[inband, 0]**2 + mid[inband, 1]**2)
            stats['radial_in_kc_band'][c] = hist_weighted(rr, seglen[inband], redges).round(1).tolist()
        for reg in REGIONS:
            sr = neu[neu.region == reg]
            stats.setdefault('soma_radial', {})[reg] = np.histogram(np.sqrt(sr.x**2+sr.y**2), bins=redges)[0].tolist()
            stats.setdefault('soma_z', {})[reg] = [float(sr.z.min()), float(sr.z.max())] if len(sr) else None

        # Fraction of PN axon length that reaches the KC band, and its radial spread there
        pa = segcat == 'PN axon'
        pa_band = pa & (mid[:, 2] >= kcband[0]) & (mid[:, 2] <= kcband[1])
        kcs = neu[neu.region == 'KC']
        pns = neu[neu.region == 'PN']
        r_pa = np.sqrt(mid[pa_band, 0]**2 + mid[pa_band, 1]**2)
        kd = segcat == 'KC dendrite'
        r_kd = np.sqrt(mid[kd, 0]**2 + mid[kd, 1]**2)
        stats['pn_axon'] = {
            'frac_length_in_kc_band': float(seglen[pa_band].sum()/max(seglen[pa].sum(), 1e-9)),
            'frac_length_below_kc_band': float(seglen[pa & (mid[:, 2] < kcband[0])].sum()/max(seglen[pa].sum(), 1e-9)),
            'median_radius_in_kc_band': float(np.median(r_pa)) if len(r_pa) else None,
            'p90_radius_in_kc_band': float(np.percentile(r_pa, 90)) if len(r_pa) else None,
            'median_pn_soma_radius': float(np.median(np.sqrt(pns.x**2+pns.y**2))),
            'median_kc_soma_radius': float(np.median(np.sqrt(kcs.x**2+kcs.y**2))),
            'median_kc_dendrite_radius': float(np.median(r_kd)) if len(r_kd) else None,
        }

        # 3D overlap of PN axon and KC dendrite length (each normalized to 1)
        v = Args.voxel
        def vox(m):
            k = np.floor(mid[m]/v).astype(np.int64)
            key = (k[:, 0]+5000)*100000000 + (k[:, 1]+5000)*10000 + (k[:, 2]+5000)
            return pds.Series(seglen[m]).groupby(key).sum()
        vp, vk = vox(pa), vox(kd)
        j = vp.index.intersection(vk.index)
        stats['overlap_pnaxon_kcdendrite'] = float(np.minimum(vp[j]/vp.sum(), vk[j]/vk.sum()).sum())
        stats['voxels_occupied'] = {'PN axon': int(len(vp)), 'KC dendrite': int(len(vk)), 'shared': int(len(j))}

        # Coiling: axon length per occupied 10 um voxel, per neuron (higher = more coiled/wrapped)
        coil = {}
        for reg in ['PN', 'KC']:
            m = segcat == reg+' axon'
            k = np.floor(mid[m]/10).astype(np.int64)
            key = (k[:, 0]+50000)*10000000000 + (k[:, 1]+50000)*100000 + (k[:, 2]+50000)
            df = pds.DataFrame({'soma': segsoma[m], 'key': key, 'L': seglen[m]})
            per = df.groupby('soma').agg(L=('L', 'sum'), nvox=('key', 'nunique'))
            coil[reg] = {'median_um_per_voxel': float((per.L/per.nvox).median()),
                         'median_axon_length_um': float(per.L.median())}
        stats['coiling'] = coil

        # Synapses per region pair: spread over pairs and location
        syn = read_table(files['synapses'], usecols=[1, 5, 6, 7, 10, 11])
        syn.columns = ['rec', 'x', 'y', 'z', 'pre', 'post']
        syn['preR'] = syn.pre.map(region_of)
        syn['postR'] = syn.post.map(region_of)
        synstats = {}
        for pre, post in PATHWAYS:
            m = (syn.preR == pre) & (syn.postR == post)
            ss = syn[m]
            if not len(ss):
                continue
            perpair = ss.groupby(['pre', 'post']).size().sort_values(ascending=False)
            npairs = (neu.region == pre).sum()*(neu.region == post).sum()
            top = max(1, int(round(0.1*len(perpair))))
            synstats[pre+'→'+post] = {
                'synapses': int(len(ss)), 'receptors': ss.rec.value_counts().to_dict(),
                'pairs_connected': int(len(perpair)), 'pairs_possible': int(npairs),
                'per_pair_quantiles': {q: float(perpair.quantile(q)) for q in [0.1, 0.5, 0.9, 0.99]},
                'max_per_pair': int(perpair.iloc[0]),
                'share_in_top10pct_pairs': float(perpair.iloc[:top].sum()/len(ss)),
                'zhist': np.histogram(ss.z, bins=zedges)[0].tolist(),
                'rhist': np.histogram(np.sqrt(ss.x**2+ss.y**2), bins=redges)[0].tolist(),
                'per_pair_hist': np.bincount(np.minimum(perpair.values, 200)).tolist(),
            }
        stats['synapses'] = synstats

        # Density projections for heatmaps: side view (x,z) and top view (x,y) in the KC band
        g = 40.0
        xe = np.arange(-np.ceil(rmax/g)*g, np.ceil(rmax/g)*g+g, g)
        ze = np.arange(np.floor(zmin/g)*g, np.ceil(zmax/g)*g+g, g)
        dens = {'grid': g, 'xedges': xe.tolist(), 'zedges': ze.tolist(), 'side': {}, 'top_kc_band': {}}
        for c in CATS:
            m = segcat == c
            if not m.any():
                continue
            h, _, _ = np.histogram2d(mid[m, 0], mid[m, 2], bins=[xe, ze], weights=seglen[m])
            dens['side'][c] = h.round(0).astype(int).tolist()
            mb = m & (mid[:, 2] >= kcband[0]) & (mid[:, 2] <= kcband[1])
            h2, _, _ = np.histogram2d(mid[mb, 0], mid[mb, 1], bins=[xe, xe], weights=seglen[mb])
            dens['top_kc_band'][c] = h2.round(0).astype(int).tolist()

        # Simplified tree for drawing
        sg = simplified_segments(N, Args.keepevery)
        draw = {}
        cats_child = N.cat.values[sg[:, 0]]
        for c in CATS:
            m = cats_child == c
            if not m.any():
                continue
            a = np.concatenate([X[sg[m, 0]], X[sg[m, 1]]], axis=1)
            draw[c] = {'n': int(m.sum()), 'xyz': b64_int16(np.round(a).astype(np.int16).ravel())}
        somas = [[round(float(r.x), 1), round(float(r.y), 1), round(float(r.z), 1), r.region, round(float(r.r), 1)] for r in neu.itertuples()]
        synsample = {}
        for pre, post in [('PN', 'KC'), ('KC', 'MBON')]:
            ss = syn[(syn.preR == pre) & (syn.postR == post)]
            ss = ss.sample(min(len(ss), 20000), random_state=1) if len(ss) else ss
            synsample[pre+'→'+post] = b64_int16(np.round(ss[['x', 'y', 'z']].values).astype(np.int16).ravel())

        out = {'sample': s, 'params': pars, 'scores': scores, 'netmorph_version': e['IN'].get('netmorph_version'),
               'contact': e['OUT'].get('synapse_contact_fraction'), 'nodes': int(len(N)),
               'keepevery': Args.keepevery, 'somas': somas, 'segments': draw, 'synapse_points': synsample,
               'stats': stats, 'density': dens}
        with open(os.path.join(Args.out, '%d.json' % s), 'w') as f:
            json.dump(out, f, separators=(',', ':'))
        index.append({'sample': s, 'params': pars})
        print('  drawn segments %d, wrote %s (%.1f MB)' % (len(sg), os.path.join(Args.out, '%d.json' % s),
                                                      os.path.getsize(os.path.join(Args.out, '%d.json' % s))/1e6))
        print('  ', json.dumps({k: stats[k] for k in ['pn_axon', 'overlap_pnaxon_kcdendrite', 'coiling']}))
        for k, v in synstats.items():
            print('   %s: %d syn, %d/%d pairs, median %.0f/pair, max %d, top10%% pairs hold %.0f%%' % (
                k, v['synapses'], v['pairs_connected'], v['pairs_possible'], v['per_pair_quantiles'][0.5], v['max_per_pair'], 100*v['share_in_top10pct_pairs']))

    with open(os.path.join(Args.out, 'index.json'), 'w') as f:
        json.dump(index, f)


if __name__ == '__main__':
    main()
