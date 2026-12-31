"""Cell types from NES stored-item metadata (added 2026-12-16).

NES 1.9.0 writes metadata beside every stored item (NES Docs/Metadata.md):
metadata.json in a Netmorph output folder, <file>.metadata.json beside a saved
model. Its user section may hold the experimenter's cell types,
    "cell_types": {"by": "region" | "neuron", "map": {name: type}}
keyed by Netmorph region name or by Netmorph neuron label. Netmorph runs started
with CellTypesFromRegions fill it from the region names, and models inherit it.

With types by region, each cell's region comes from the input itself (Netmorph
output, or the region records of a NES model). Only a NES model without them
takes the regions from the Netmorph output it was converted from
(links.netmorph_output), in the same NES storage (<base>/<owner>/NetmorphOutput/<id>/)."""
import glob, json, os
from . import textio


def metadata_path(path):
    """Where NES keeps the metadata of the stored item at path (folder or file, plain or compressed)."""
    if os.path.isdir(path): return os.path.join(path, 'metadata.json')
    return textio.strip(path) + '.metadata.json'


def read_metadata(path):
    p = metadata_path(path)
    if not os.path.isfile(p) or os.path.islink(p): return None
    try:
        with open(p) as f: doc = json.load(f)
    except (OSError, ValueError):
        return None
    return doc if isinstance(doc, dict) else None


def neuron_rows(folder):
    """{label: (type, region)} from the Netmorph neuron file of an output folder."""
    files = textio.find(os.path.join(folder, '*_net.txt.neurons'))
    if not files: return {}
    rows = {}
    with textio.open_text(files[0]) as fh:
        for l in fh:
            if l[0] == '#' or not l.strip(): continue
            p = [x.strip() for x in l.split(',')]
            if len(p) > 3: rows[p[1]] = (p[2], p[3])
    return rows


def linked_netmorph_output(path, doc):
    """The folder of the Netmorph output this item links to, in the same NES storage, or None."""
    out = (doc.get('links') or {}).get('netmorph_output')
    if not isinstance(out, str) or not out or '/' in out or out.startswith('.'): return None
    # <base>/<owner>/<KindFolder>/<item>: the storage base is three levels up from the item
    base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(textio.strip(path)))))
    hits = [d for d in glob.glob(os.path.join(base, '*', 'NetmorphOutput', out)) if os.path.isdir(d)]
    return hits[0] if hits else None


def cell_types(path, labels, regions=None):
    """(types, source) from the item's metadata, or (None, why-not) when it gives none for every cell.

    labels: Netmorph label of each cell (model.meta['cell_labels']);
    regions: region of each cell when the input knows it (model.meta['cell_regions'])."""
    doc = read_metadata(path)
    if doc is None: return None, 'no NES metadata beside the input'
    ct = (doc.get('user') or {}).get('cell_types')
    if not isinstance(ct, dict) or ct.get('by') not in ('region', 'neuron') or not isinstance(ct.get('map'), dict):
        return None, 'the NES metadata sets no cell_types'
    by, mp = ct['by'], ct['map']
    src = 'NES metadata user.cell_types (by %s, %d names) in %s' % (by, len(mp), metadata_path(path))
    if by == 'neuron':
        keys = list(labels)
    else:
        keys = list(regions) if regions and all(regions) else None
        if keys is None:
            folder = linked_netmorph_output(path, doc)
            if folder is None: return None, 'cell_types are by region, but the input has no region per cell and its linked Netmorph output was not found'
            rows = neuron_rows(folder)
            keys = [rows.get(str(l), (None, None))[1] for l in labels]
            src += '; regions of the cells from the linked Netmorph output %s' % folder
    types = [mp.get(k) if k is not None else None for k in keys]
    missing = sorted({str(k) for k, t in zip(keys, types) if t is None})
    if missing:
        return None, 'the NES metadata cell_types have no type for %d of %d cells (%s)' % (sum(t is None for t in types), len(types), ', '.join(missing[:5]))
    return types, src
