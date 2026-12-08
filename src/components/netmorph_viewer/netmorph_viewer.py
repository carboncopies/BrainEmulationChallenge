#!/usr/bin/env python3
# netmorph_viewer.py
# Build a 3D viewer for networks grown by Netmorph: one data file per network,
# for the page in site/. Works on any Netmorph model: cell groups and pathways
# come from the output files, not from a fixed list.
#
# Networks can be read directly from disk (on the VM) or fetched through the
# NES API (e.g. from a laptop), and chosen by output ID, by output directory,
# or by sample number in an ExpsDB file written by a batch script.
#
# Examples:
#   # On the VM, samples 0-3 of a batch, read from disk:
#   ./netmorph_viewer.py -ExpsDB ExpsDB_phase0_nm2026.11.0.json -samples 0 1 2 3 -out ~/viewer_phase0
#   # From a laptop, through the API:
#   ./netmorph_viewer.py -api -Host <api host> -Port <port> -UseHTTPS \
#       -ExpsDB ExpsDB_phase0_nm2026.11.0.json -samples 0 1 -out ./viewer_phase0
#   # Any output directories or output IDs:
#   ./netmorph_viewer.py -outputs 496a3363-6945-4e17-b232-8ff602aed3ac /path/to/NetmorphOutput/<id>/ -out ./viewer
#   # List the output IDs available (disk or -api):
#   ./netmorph_viewer.py -list
#   # View a viewer folder made earlier:
#   ./netmorph_viewer.py -out ./viewer_phase0 -serve
#
# Output: a viewer folder <out> with the page (index.html, vendor/three.js) and
# data/<OutputID>.json per network plus data/index.json. Running again with the
# same -out adds networks. Browsers don't let a page opened from disk read its
# data files, so view the folder over HTTP: -serve does that on localhost, or
# upload the folder to any static web host.
# Netmorph files are read as they are, plain or zstd-compressed (<name>.zst).

import argparse
import base64
import io
import json
import os
import shutil
import subprocess
import sys
import time

import numpy as np
import pandas as pds

DEFAULT_BASE = '/var/lib/BrainGenix/NES'  # NES Output_BasePath: <base>/<user>/NetmorphOutput/<OutputID>
NODE_FILES = ['rootnodes', 'bifurcationnodes', 'continuationnodes', 'growthcones']
NEEDED = ['neurons', 'synapses'] + NODE_FILES
OPTIONAL = ['obliquenodes', 'tuftnodes']
CONTACT_RECEPTORS = ('AMPAR', 'GABAR')  # one contact per AMPAR or GABAR line; NMDAR lines repeat an AMPAR contact
VIEWER_DATA_VERSION = 1


def get_Args():
    P = argparse.ArgumentParser(description='Build 3D viewer data for Netmorph-grown networks')
    P.add_argument('-outputs', nargs='+', default=[], help='Output IDs (UUIDs) or output directory paths')
    P.add_argument('-ExpsDB', default=None, help='ExpsDB JSON written by a batch script; use with -samples')
    P.add_argument('-samples', nargs='+', type=int, default=[], help='Sample numbers (spreadsheet rows) in the ExpsDB')
    P.add_argument('-list', action='store_true', help='List the available output IDs and exit')
    P.add_argument('-out', default=None, help='Viewer folder to write data/ into')
    P.add_argument('-owner', default='', help='Whose outputs -list shows (def: through the API your own, on disk everyone\'s). '
                   'Outputs made with the old shared login belong to Admonishing')
    P.add_argument('-base', default=DEFAULT_BASE, help='NES storage folder when reading from disk (def: %s)' % DEFAULT_BASE)
    P.add_argument('-root', default=None, help='Read from this one NetmorphOutput directory instead of the NES storage folder')
    P.add_argument('-api', action='store_true', help='Fetch files through the NES API instead of reading from disk')
    P.add_argument('-Host', default='localhost', help='API host (def: localhost)')
    P.add_argument('-Port', default=8000, type=int, help='API port (def: 8000)')
    P.add_argument('-UseHTTPS', action='store_true', help='Use HTTPS for the API')
    P.add_argument('-cache', default=os.path.expanduser('~/.cache/netmorph_viewer'), help='Where -api keeps fetched files')
    P.add_argument('-keepevery', default=6, type=int, help='Keep every n-th node along unbranched fibre in the drawing (stats use all; def: 6)')
    P.add_argument('-maxsynpoints', default=20000, type=int, help='Most synapse points drawn per pathway (def: 20000)')
    P.add_argument('-serve', action='store_true', help='Then serve the viewer folder on localhost and open it in a browser')
    P.add_argument('-serveport', default=8765, type=int, help='Port for -serve (def: 8765)')
    return P.parse_args()


# ---------------------------------------------------------------- sources

def decompress(name: str, data: bytes) -> bytes:
    if not name.endswith('.zst'):
        return data
    try:
        import zstandard
        return zstandard.ZstdDecompressor().stream_reader(io.BytesIO(data)).read()
    except ImportError:
        return subprocess.run(['zstd', '-dcq'], input=data, check=True, stdout=subprocess.PIPE).stdout


class LocalSource:
    """Netmorph output directories on this machine: one NetmorphOutput directory (-root),
    or those of every user (or of -owner) in the NES storage folder."""
    def __init__(self, Args):
        if Args.root:
            self.roots = {'': Args.root}
        else:
            owners = [Args.owner] if Args.owner else sorted(os.listdir(Args.base)) if os.path.isdir(Args.base) else []
            self.roots = {o: os.path.join(Args.base, o, 'NetmorphOutput') for o in owners
                          if os.path.isdir(os.path.join(Args.base, o, 'NetmorphOutput'))}
        self.all = Args.base  # an output ID is looked up under any owner, as NES does

    def dir_of(self, outid: str) -> str:
        if os.path.isdir(outid):
            return outid
        for root in list(self.roots.values()) + [os.path.join(self.all, o, 'NetmorphOutput') for o in
                                                 (sorted(os.listdir(self.all)) if os.path.isdir(self.all) else [])]:
            if os.path.isdir(os.path.join(root, outid)):
                return os.path.join(root, outid)
        sys.exit('No output %s on this machine (looked under %s)' % (outid, ', '.join(self.roots.values()) or self.all))

    def list_outputs(self) -> list:
        res = []
        for owner, root in self.roots.items():
            for d in sorted(os.listdir(root)):
                p = os.path.join(root, d)
                if os.path.isdir(p):
                    files = [os.path.join(p, f) for f in os.listdir(p)]
                    res.append({'OutputID': d, 'Owner': owner, 'ModifiedUnix': int(max([os.path.getmtime(f) for f in files], default=0)),
                                'Bytes': sum(os.path.getsize(f) for f in files), 'NumFiles': len(files)})
        return sorted(res, key=lambda e: e['ModifiedUnix'])

    def list_files(self, outid: str) -> dict:
        d = self.dir_of(outid)
        return {f: os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)}

    def read(self, outid: str, name: str) -> bytes:
        with open(os.path.join(self.dir_of(outid), name), 'rb') as f:
            return f.read()


class APISource:
    """Netmorph output fetched through the NES API (needs NES with Netmorph/ListOutputs etc.).
    Fetched files are cached by output ID, since a finished output doesn't change
    (except by compression, which changes the file name)."""
    def __init__(self, Args):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'PythonClient'))
        from BrainGenix.Tools.BatchRun.BatchRun import ConnectClient
        self.client = ConnectClient(Args.Host, Args.Port, Args.UseHTTPS)
        if not hasattr(self.client, 'Netmorph_GetOutputFile'):
            sys.exit('This PythonClient has no Netmorph_GetOutputFile: update the PythonClient submodule.')
        self.cache = Args.cache

    def list_outputs(self, owner: str = '') -> list:
        # Netmorph/ListOutputs takes an Owner (data is readable by everyone); PythonClient 1.1.0's
        # Netmorph_ListOutputs() doesn't pass one yet, so ask the route directly.
        r = self.client._NetmorphOutputQuery('Netmorph/ListOutputs', {'Owner': owner} if owner else {})
        self.owner = r.get('Owner', owner)
        return [dict(o, Owner=self.owner) for o in r['Outputs']]

    def list_files(self, outid: str) -> dict:
        return {f['Name']: f['Bytes'] for f in self.client.Netmorph_ListOutputFiles(outid)}

    def read(self, outid: str, name: str) -> bytes:
        path = os.path.join(self.cache, outid, name)
        if not os.path.exists(path):
            t = time.time()
            data = self.client.Netmorph_GetOutputFile(outid, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path+'.part', 'wb') as f:
                f.write(data)
            os.replace(path+'.part', path)
            print('    fetched %s (%.1f MB, %.0f s)' % (name, len(data)/1e6, time.time()-t))
        with open(path, 'rb') as f:
            return f.read()


def find_file(files: dict, kind: str):
    # One file per kind, named <timestamp>_net.txt.<kind>, plain or .zst
    found = [f for f in files if f.endswith('_net.txt.'+kind) or f.endswith('_net.txt.'+kind+'.zst')]
    if len(found) > 1:
        raise RuntimeError('More than one %s file: %s' % (kind, found))
    return found[0] if found else None


def read_csv(source, outid, name, **kw) -> pds.DataFrame:
    data = decompress(name, source.read(outid, name))
    return pds.read_csv(io.BytesIO(data), comment='#', header=None, **kw)


# ---------------------------------------------------------------- network

def load_network(source, outid: str) -> dict:
    files = source.list_files(outid)
    names = {k: find_file(files, k) for k in NEEDED + OPTIONAL}
    missing = [k for k in NEEDED if names[k] is None]
    if missing:
        raise RuntimeError('Output %s lacks %s (not finished?)' % (outid, missing))

    neu = read_csv(source, outid, names['neurons'])
    neu = neu.iloc[:, :8]
    neu.columns = ['n', 'label', 'ntype', 'region', 'x', 'y', 'z', 'r']

    parts = []
    for kind in NODE_FILES:
        d = read_csv(source, outid, names[kind])
        if kind == 'rootnodes':
            d = d.iloc[:, [0, 1, 2, 3, 4, 5, 6]]
            d.columns = ['i', 'piece', 'fibre', 'x', 'y', 'z', 'soma']
            d['p'] = -1
        else:
            d = d.iloc[:, [0, 1, 2, 3, 4, 5, 6, 7]]
            d.columns = ['i', 'piece', 'fibre', 'x', 'y', 'z', 'soma', 'p']
        d['kind'] = kind
        parts.append(d)
    nodes = pds.concat(parts).sort_values('i').reset_index(drop=True)
    if not (nodes.i.values == np.arange(len(nodes))).all():
        raise RuntimeError('Node indices are not contiguous from 0')
    nonroot = nodes.p.values >= 0
    if not (nodes.p.values[nonroot] < nodes.i.values[nonroot]).all():
        raise RuntimeError('A parent does not precede its child')

    marked = {}
    for k in OPTIONAL:
        marked[k] = set(read_csv(source, outid, names[k]).iloc[:, 0].values) if names[k] else set()

    syn = read_csv(source, outid, names['synapses'], usecols=[1, 5, 6, 7, 10, 11])
    syn.columns = ['rec', 'x', 'y', 'z', 'pre', 'post']
    return {'neurons': neu, 'nodes': nodes, 'synapses': syn, 'marked': marked, 'files': files}


def group_names(neu: pds.DataFrame) -> pds.Series:
    # Name cell groups by region when each region holds one cell type (e.g. PN,
    # KC, MBON), by type when there is one region (e.g. pyramidal, interneuron),
    # and by "region type" otherwise.
    types_per_region = neu.groupby('region').ntype.nunique()
    if (types_per_region == 1).all():
        return neu.region.astype(str)
    if len(types_per_region) == 1:
        return neu.ntype.astype(str)
    return neu.region.astype(str) + ' ' + neu.ntype.astype(str)


def fibre_classes(nodes: pds.DataFrame, marked: dict) -> np.ndarray:
    # Fibre type per node (axon, dendrite, apical dendrite), with dendrite
    # branches that Netmorph marks as oblique or tuft (by fibre piece label)
    # and everything grown from them shown separately.
    fib = nodes.fibre.astype(str).values.astype(object)
    if not marked['obliquenodes'] and not marked['tuftnodes']:
        return fib
    piece, p = nodes.piece.values, nodes.p.values
    tag = np.zeros(len(nodes), dtype=np.int8)  # 0 none, 1 oblique, 2 tuft
    tag[np.isin(piece, list(marked['obliquenodes']))] = 1
    tag[np.isin(piece, list(marked['tuftnodes']))] = 2
    for i in np.where(p >= 0)[0]:  # parents precede children
        if tag[i] == 0:
            tag[i] = tag[p[i]]
    fib = fib.copy()
    fib[tag == 1] = [f+' (oblique)' for f in fib[tag == 1]]
    fib[tag == 2] = [f+' (tuft)' for f in fib[tag == 2]]
    return fib


def simplified_segments(nodes: pds.DataFrame, keepevery: int) -> np.ndarray:
    # Keep roots, bifurcations, growth cones and every n-th continuation node.
    # Each kept node connects to its nearest kept ancestor.
    p = nodes.p.values
    iscont = (nodes.kind.values == 'continuationnodes')
    run = np.zeros(len(nodes), dtype=np.int32)
    keep = ~iscont
    anc = np.arange(len(nodes))
    for i in range(len(nodes)):
        if iscont[i]:
            run[i] = run[p[i]] + 1
            if run[i] % keepevery == 0:
                keep[i] = True
                run[i] = 0
        if not keep[i]:
            anc[i] = anc[p[i]]
    kids = np.where(keep & (p >= 0))[0]
    return np.stack([kids, anc[p[kids]]], axis=1)


def b64_int16(a) -> str:
    return base64.b64encode(np.ascontiguousarray(np.round(a), dtype='<i2').tobytes()).decode('ascii')


def stat(v) -> dict:
    v = np.asarray(v, dtype=float)
    if not len(v):
        return {'n': 0}
    return {'n': int(len(v)), 'mean': round(float(v.mean()), 3), 'median': round(float(np.median(v)), 3),
            'p10': round(float(np.percentile(v, 10)), 3), 'p90': round(float(np.percentile(v, 90)), 3),
            'min': round(float(v.min()), 3), 'max': round(float(v.max()), 3)}


def build(net: dict, Args) -> dict:
    neu, nodes, syn = net['neurons'], net['nodes'], net['synapses']
    neu['group'] = group_names(neu)
    groups = sorted(neu.group.unique())
    gi = {g: i for i, g in enumerate(groups)}
    group_of = dict(zip(neu.label, neu.group))
    nodes['group'] = nodes.soma.map(group_of)
    nodes['fclass'] = fibre_classes(nodes, net['marked'])
    nodes['cat'] = nodes.group + '|' + nodes.fclass

    X = nodes[['x', 'y', 'z']].values
    ch = np.where(nodes.p.values >= 0)[0]
    par = nodes.p.values[ch]
    seglen = np.sqrt(((X[ch] - X[par])**2).sum(axis=1))
    mid = 0.5*(X[ch] + X[par])
    segcat = nodes.cat.values[ch]
    segsoma = nodes.soma.values[ch]
    segkind = np.where(nodes.fibre.values[ch] == 'axon', 'axon', 'dendrite')  # apical dendrite counts as dendrite
    cats = sorted(set(segcat))

    # Depth profile of fibre length per category
    zmin, zmax = float(X[:, 2].min()), float(X[:, 2].max())
    zstep = 10.0 if zmax - zmin < 600 else 20.0
    zedges = np.arange(np.floor(zmin/zstep)*zstep, np.ceil(zmax/zstep)*zstep + zstep, zstep)
    length_by_depth = {c: np.histogram(mid[segcat == c, 2], bins=zedges, weights=seglen[segcat == c])[0].round(1).tolist() for c in cats}

    # Per-cell metrics, named as in the realism tester where the quantity is the same
    metrics = {}
    cell = pds.DataFrame({'soma': segsoma, 'kind': segkind, 'L': seglen}).groupby(['soma', 'kind']).L.sum()
    for g in groups:
        labels = neu.label[neu.group == g]
        for kind in ['axon', 'dendrite']:
            v = [cell.get((lab, kind), 0.0) for lab in labels]
            metrics['length.%s.%s' % (kind, g)] = stat(v)
        metrics['proportion.%s' % g] = round(len(labels)/len(neu), 4)

    # Synapses: contacts per pathway (pre group -> post group)
    con = syn[syn.rec.isin(CONTACT_RECEPTORS)].copy()
    con['preG'] = con.pre.map(group_of)
    con['postG'] = con.post.map(group_of)
    receptors = syn.rec.value_counts().to_dict()
    pathways = []
    rng = np.random.default_rng(1)
    for (pg, qg), ss in con.groupby(['preG', 'postG']):
        npre, npost = int((neu.group == pg).sum()), int((neu.group == qg).sum())
        auto = ss.pre == ss.post
        ss = ss[~auto]
        if not len(ss):
            continue
        possible = npre*npost - (npre if pg == qg else 0)
        perpair = ss.groupby(['pre', 'post']).size().sort_values(ascending=False)
        top = max(1, int(round(0.1*len(perpair))))
        key = '%s.to.%s' % (pg, qg)
        metrics['conn_prob.'+key] = round(len(perpair)/possible, 4)
        metrics['syn_per_pair.'+key] = stat(perpair.values)
        metrics['targets.'+key] = stat(ss.groupby('pre').post.nunique().reindex(neu.label[neu.group == pg], fill_value=0).values)
        metrics['sources.%s.from.%s' % (qg, pg)] = stat(ss.groupby('post').pre.nunique().reindex(neu.label[neu.group == qg], fill_value=0).values)
        pts = ss[['x', 'y', 'z']].values
        if len(pts) > Args.maxsynpoints:
            pts = pts[rng.choice(len(pts), Args.maxsynpoints, replace=False)]
        pathways.append({
            'pre': pg, 'post': qg, 'receptor': ss.rec.mode().iloc[0], 'contacts': int(len(ss)), 'autapses': int(auto.sum()),
            'pairs_connected': int(len(perpair)), 'pairs_possible': int(possible), 'max_per_pair': int(perpair.iloc[0]),
            'share_in_top10pct_pairs': round(float(perpair.iloc[:top].sum()/len(ss)), 4),
            'per_pair_hist': np.bincount(np.minimum(perpair.values, 200)).tolist(),
            'zhist': np.histogram(ss.z, bins=zedges)[0].tolist(),
            'points': b64_int16(pts.ravel()), 'npoints': int(len(pts)),
        })
    pathways.sort(key=lambda p: -p['contacts'])

    # Density maps per pathway: presynaptic axon against postsynaptic dendrite,
    # seen from the side (x, z) and from above (x, y) within the depth band of
    # the postsynaptic somas.
    g = 20.0 if max(np.abs(X[:, 0]).max(), np.abs(X[:, 1]).max()) < 600 else 40.0
    lim = float(np.ceil(max(np.abs(X[:, 0]).max(), np.abs(X[:, 1]).max())/g)*g)
    xe = np.arange(-lim, lim + g, g)
    ze = np.arange(np.floor(zmin/g)*g, np.ceil(zmax/g)*g + g, g)
    density = {'grid': g, 'xedges': xe.tolist(), 'zedges': ze.tolist(), 'maps': {}}
    segaxon = segkind == 'axon'
    seggroup = nodes.group.values[ch]
    for pw in pathways:
        post = neu[neu.group == pw['post']]
        band = [round(float(post.z.min() - post.r.max() - 50), 1), round(float(post.z.max() + post.r.max() + 50), 1)]
        m = {}
        for name, sel in [('pre_axon', segaxon & (seggroup == pw['pre'])), ('post_dendrite', ~segaxon & (seggroup == pw['post']))]:
            side = np.histogram2d(mid[sel, 0], mid[sel, 2], bins=[xe, ze], weights=seglen[sel])[0]
            inb = sel & (mid[:, 2] >= band[0]) & (mid[:, 2] <= band[1])
            top = np.histogram2d(mid[inb, 0], mid[inb, 1], bins=[xe, xe], weights=seglen[inb])[0]
            m[name] = {'side': side.round(0).astype(int).tolist(), 'top': top.round(0).astype(int).tolist()}
        m['band'] = band
        density['maps'][pw['pre']+'.to.'+pw['post']] = m

    # Simplified trees for drawing
    sg = simplified_segments(nodes, Args.keepevery)
    draw = {}
    cats_child = nodes.cat.values[sg[:, 0]]
    for c in cats:
        sel = cats_child == c
        if sel.any():
            a = np.concatenate([X[sg[sel, 0]], X[sg[sel, 1]]], axis=1)
            draw[c] = {'n': int(sel.sum()), 'xyz': b64_int16(a.ravel())}

    somas = [[round(float(r.x), 1), round(float(r.y), 1), round(float(r.z), 1), gi[r.group], round(float(r.r), 1)] for r in neu.itertuples()]
    return {
        'groups': groups, 'categories': cats, 'somas': somas, 'segments': draw, 'keepevery': Args.keepevery,
        'nodes': int(len(nodes)), 'neurons': int(len(neu)), 'synapse_lines': {k: int(v) for k, v in receptors.items()},
        'contact_rule': 'one contact per %s line (NMDAR lines repeat an AMPAR contact); autapses excluded' % ' or '.join(CONTACT_RECEPTORS),
        'pathways': pathways, 'metrics': metrics, 'zedges': zedges.tolist(), 'length_by_depth': length_by_depth,
        'length_total_um': {c: round(float(seglen[segcat == c].sum()), 1) for c in cats},
        'density': density,
        'bounds': {'min': X.min(axis=0).round(1).tolist(), 'max': X.max(axis=0).round(1).tolist()},
    }


# ---------------------------------------------------------------- selection

def flat_scalars(d: dict) -> dict:
    return {k: v for k, v in d.items() if isinstance(v, (int, float, str, bool))}


def networks_from_ExpsDB(path: str, samples: list) -> list:
    db = json.load(open(path))
    entries = db['reservoir'] if isinstance(db, dict) else db
    bysample = {int(e['IN']['sample']): e for e in entries if 'sample' in e.get('IN', {})}
    res = []
    for s in samples:
        if s not in bysample:
            sys.exit('Sample %d is not in %s' % (s, path))
        IN, OUT = bysample[s]['IN'], bysample[s]['OUT']
        outdir = OUT.get('NetmorphOutputDirectory')
        if not outdir:
            sys.exit('Sample %d in %s has no NetmorphOutputDirectory' % (s, path))
        pars = IN.get('pars') or IN.get('directives') or {}
        scores = {k: v for k, v in OUT.items() if isinstance(v, (int, float)) and not isinstance(v, bool)}
        res.append({'outid': os.path.basename(outdir.rstrip('/')), 'label': 'sample %d' % s, 'sample': s,
                    'params': flat_scalars(pars) if isinstance(pars, dict) else {}, 'scores': scores,
                    'versions': {k: IN.get(k) for k in ['nes_commit', 'netmorph_version', 'scriptversion'] if IN.get(k)},
                    'expsdb': os.path.basename(path)})
    return res


def install_site(out: str):
    site = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site')
    os.makedirs(out, exist_ok=True)
    shutil.copy2(os.path.join(site, 'index.html'), os.path.join(out, 'index.html'))
    shutil.copytree(os.path.join(site, 'vendor'), os.path.join(out, 'vendor'), dirs_exist_ok=True)


def serve(out: str, port: int):
    import functools
    import http.server
    import webbrowser
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=out)
    handler.log_message = lambda *a: None
    httpd = http.server.ThreadingHTTPServer(('127.0.0.1', port), handler)
    url = 'http://localhost:%d/' % port
    print('Serving %s at %s (Ctrl-C to stop).' % (out, url))
    print('On a remote machine, forward the port first, e.g.: ssh -L %d:localhost:%d <host>' % (port, port))
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


def main():
    Args = get_Args()
    if Args.serve and Args.out and not (Args.outputs or Args.samples or Args.list):
        install_site(Args.out)
        serve(Args.out, Args.serveport)
        return
    source = APISource(Args) if Args.api else LocalSource(Args)

    if Args.list:
        outputs = source.list_outputs(Args.owner) if Args.api else source.list_outputs()
        for o in outputs:
            print('%s  %-12s  %s  %8.1f MB  %3d files' % (o['OutputID'], o['Owner'], time.strftime('%Y-%m-%d %H:%M', time.localtime(o['ModifiedUnix'])),
                                                          o['Bytes']/1e6, o['NumFiles']))
        if not outputs:
            print('No outputs%s.' % (' of %s' % (Args.owner or source.owner) if Args.api else ''))
        if Args.api and not Args.owner:
            print('(These are your own. Outputs made with the old shared login: add -owner Admonishing.)')
        return

    nets = []
    if Args.ExpsDB:
        nets += networks_from_ExpsDB(Args.ExpsDB, Args.samples)
    elif Args.samples:
        sys.exit('-samples needs -ExpsDB')
    for o in Args.outputs:
        if Args.api and os.path.sep in o.rstrip('/'):
            o = os.path.basename(o.rstrip('/'))
        nets.append({'outid': o, 'label': os.path.basename(o.rstrip('/'))[:8], 'params': {}, 'scores': {}, 'versions': {}})
    if not nets:
        sys.exit('Nothing to do: give -outputs, or -ExpsDB with -samples, or -list')
    if not Args.out:
        sys.exit('Give -out <viewer folder>')

    install_site(Args.out)
    datadir = os.path.join(Args.out, 'data')
    os.makedirs(datadir, exist_ok=True)
    indexpath = os.path.join(datadir, 'index.json')
    index = {e['id']: e for e in json.load(open(indexpath))} if os.path.exists(indexpath) else {}
    for n in nets:
        t = time.time()
        outid = os.path.basename(n['outid'].rstrip('/'))
        print('%s (%s)' % (n['label'], outid))
        net = load_network(source, n['outid'])
        data = build(net, Args)
        data.update({'format': VIEWER_DATA_VERSION, 'id': outid, 'label': n['label'], 'sample': n.get('sample'),
                     'params': n['params'], 'scores': n['scores'], 'versions': n['versions'], 'expsdb': n.get('expsdb'),
                     'files': sorted(net['files']), 'built': time.strftime('%Y-%m-%d %H:%M')})
        path = os.path.join(datadir, outid+'.json')
        with open(path, 'w') as f:
            json.dump(data, f, separators=(',', ':'))
        index[outid] = {'id': outid, 'label': n['label'], 'sample': n.get('sample'), 'params': n['params'],
                        'scores': n['scores'], 'groups': data['groups'], 'neurons': data['neurons'], 'expsdb': n.get('expsdb'),
                        'conn_prob': {k[len('conn_prob.'):]: v for k, v in data['metrics'].items() if k.startswith('conn_prob.')}}
        print('  %d neurons in groups %s, %d nodes; pathways: %s' % (data['neurons'], data['groups'], data['nodes'],
              ', '.join('%s→%s %d' % (p['pre'], p['post'], p['contacts']) for p in data['pathways'])))
        print('  wrote %s (%.1f MB) in %.0f s' % (path, os.path.getsize(path)/1e6, time.time()-t))
    with open(indexpath, 'w') as f:
        json.dump(sorted(index.values(), key=lambda e: (e.get('expsdb') or '', e['sample'] is None, e['sample'] or 0, e['label'])), f, indent=1)
    print('Viewer folder: %s (%d networks)' % (Args.out, len(index)))
    if Args.serve:
        serve(Args.out, Args.serveport)


if __name__ == '__main__':
    main()
