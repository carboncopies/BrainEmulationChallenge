#!/usr/bin/env python3
"""Realism tester: compute Randal's realism checks for a grown model and compare them with a tissue profile.

usage: realism_tester.py --model <path-or-id> [--model ...] --profile ca3_verified --out report/ [--format auto|netmorph|nes] [--name LABEL ...]
                         [--region disc:cx,cy,cz,R,T | --region-from NETMORPH_DIR]
                         [--voxel 20] [--even-draws 10] [--cell-types FILE|NETMORPH_DIR] [--no-one-axon-rule] [--volume-um3 V] [--step1 STEP1_ASSUMPTIONS_vN.json]
                         [--recording FILE_OR_FOLDER ...] [--no-recordings]
  Cell types: --cell-types, then --types-from, then the cell_types NES stores with the input (metadata.json, NES 1.9.0+;
           --no-metadata ignores it), then the profile's type_source, then what the input file gives.
  --step1  (added 2026-12-07) also evaluate every model against a versioned step-1 file (targets read from the file, never set here);
           writes step1.txt and a 'step1' block per model in results.json, both naming the file version.
  --recording  (added 2026-12-31) spike data of the model, for the dynamic measures (formats: rt/recordings.py). Without it, a model in an NES storage is
           measured with the recordings whose metadata links them to it; --no-recordings turns that off. No spike data = no dynamic measures.
  --model  a Netmorph output folder (plain, or files compressed one by one to <name>.zst or .gz), a NES saved model file (plain, .zst or .gz), or an id resolved through roots.json (alias, Netmorph uuid or NES model name).
           With an alias that has both forms, --format picks one (auto = netmorph).
Outputs in --out: report.html (self-contained), results.json, summary.txt, grids/<name>/<grid>.npy + grids.json, radial.json.
Reads model files and recordings only (read-only); no NES API, no simulation."""
import argparse, json, os, sys, time, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rt import io_netmorph, io_nes, textio, extra as EX, stats, grids as GR, compare as CP, report as RP, step1 as S1, nes_metadata as NM, evenspread as ES, recordings as RC, dynamics as DY, delays as DL

def resolve(spec, fmt):
    if textio.existing(spec): return os.path.abspath(textio.existing(spec))
    roots = json.load(open(os.path.join(HERE, 'roots.json')))
    al = roots.get('aliases', {}).get(spec)
    if al:
        f = 'netmorph' if fmt in ('auto', 'netmorph') and 'netmorph' in al else 'nes'
        spec = al[f]; fmt = f
    for r in (roots.get('netmorph_roots', []) if fmt in ('auto', 'netmorph') else []) + (roots.get('nes_model_roots', []) if fmt in ('auto', 'nes') else []):
        p = textio.existing(os.path.join(r, spec))
        if p: return p
    raise SystemExit('model %r not found (not a path, alias or id under roots.json)' % spec)

def detect(path, fmt):
    if fmt == 'netmorph' or (fmt == 'auto' and io_netmorph.is_netmorph_dir(path)): return 'netmorph'
    if fmt == 'nes' or (fmt == 'auto' and io_nes.is_nes_model(path)): return 'nes'
    raise SystemExit('cannot detect the input format of %s (use --format)' % path)

def cell_types_from(spec, model_labels):
    if spec is None: return None
    if os.path.isdir(spec) or textio.strip(spec).endswith('.neurons'):
        f = spec if not os.path.isdir(spec) else textio.find(os.path.join(spec, '*_net.txt.neurons'))[0]
        lab = {}
        with textio.open_text(f) as fh: lines = list(fh)
        for l in lines:
            if l[0] != '#' and l.strip(): p = l.split(','); lab[p[1]] = p[2]
        return [lab[x] for x in model_labels]
    v = json.load(open(spec)); return [v[x] for x in model_labels] if isinstance(v, dict) else list(v)

def notes_for(m, metrics, prof):
    n = []
    if m.meta.get('duplicated_neurite_geometry'):
        r = m.meta.get('relabel') or {}
        n.append('NES model file stores every neurite cylinder twice (dendrite and axon compartment lists are identical copies holding both dendrites and axons); '
                 'the tester used one copy and inferred axon/dendrite per neurite tree from synapse roles (%d trees; %d set to dendrite by the one-axon-per-cell rule; %d trees with both pre- and postsynaptic sites; unclassified length %.1f%%).'
                 % (r.get('n_trees', 0), r.get('trees_set_to_dendrite_by_rule', 0), r.get('trees_with_both_pre_and_post_sites', 0), 100 * r.get('unclassified_length_frac', 0)))
    if m.meta.get('input_format') == 'netmorph': n.append('The tester does not read the fibre diameters in Netmorph node files: only length density is available (no volume fraction). The network viewer shows the diameters.')
    for k, v in metrics.items():
        if k.startswith('ball_index.') and v.get('mean') and v['mean'] > 2: n.append('%s = %.1f: the neurite is %.1fx denser near the centre than near the rim (axon/dendrite ball).' % (k, v['mean'], v['mean']))
    return n

def type_names(m, tmap):
    """What the report calls each cell type, and what the model does: the network viewer names groups by region or by the model's own type."""
    ct = np.array(m.cell_type); cr = m.meta.get('cell_regions'); cr = np.array(cr) if cr and len(cr) == m.n_cells and all(cr) else None
    out = []
    for t in m.types:
        rg = sorted(set(cr[ct == t].tolist())) if cr is not None else []
        out.append(dict(name=tmap[t], model_type=t, n=int((ct == t).sum()), regions=[r for r in rg if r != 'universal']))
    return out

def dynamics_for(m, path, args, tmap):
    """(added 2026-12-31) The dynamic measures, from the spike data that is found. Nothing is measured and nothing fails when there is none."""
    if args.no_recordings: return dict(status='turned off (--no-recordings)', recordings=[], notes=[])
    given = args.recording or []; found, notes = ([(p, None) for p in given], []) if given else RC.in_storage(path); out = []
    for p, why in found:
        rs, n = RC.read(p); notes += n
        if not rs: notes.append('No spike data in a format the tester knows in %s.' % p)
        for r in rs:
            if why: r.notes.append(why)
            try: out.append(dict(DY.measure(r, [tmap[t] for t in m.cell_type]), source=p))
            except (KeyError, TypeError, ValueError, IndexError, AttributeError) as e: notes.append('Recording %s could not be measured: %s: %s' % (r.name, type(e).__name__, e))   # the structure report must not suffer
    return dict(status='%d recording%s' % (len(out), '' if len(out) == 1 else 's') if out else 'n/a: no spike data found', recordings=out, notes=notes)

def run_one(path, fmt, name, prof, args, outdir):
    t0 = time.time(); kind = detect(path, fmt)
    if kind == 'netmorph': m = io_netmorph.load(path)
    else: m = io_nes.load(path, one_axon_per_cell=not args.no_one_axon_rule)
    if args.region:
        sh, v = args.region.split(':', 1); cx, cy, cz, r, t = [float(x) for x in v.split(',')]; assert sh == 'disc', 'only disc regions are supported'
        m.region = dict(name='cli', shape='disc', center=[cx, cy, cz], radius=r, thickness=t, volume_um3=float(np.pi * r * r * t), source='--region')
    elif args.region_from:
        m.region = io_netmorph.read_region(args.region_from); m.region['source'] = '--region-from ' + m.region.get('source', '')
    ct = cell_types_from(args.cell_types, m.meta.get('cell_labels', []))
    mt, mwhy = (None, None) if (ct is not None or args.types_from or args.no_metadata) else NM.cell_types(path, m.meta.get('cell_labels', []), m.meta.get('cell_regions'))
    if ct is not None: m.cell_type = list(ct); m.meta['cell_type_source'] = 'supplied: %s' % args.cell_types
    elif mt is not None: m.cell_type = list(mt); m.meta['cell_type_source'] = mwhy   # (added 2026-12-16) the experimenter's types stored with the data
    elif (args.types_from or prof.get('type_source')) == 'region':   # (added 2026-12-11) e.g. mushroom body: PN, KC, MBON, APL are region names
        cr = m.meta.get('cell_regions')
        if cr and all(cr): m.cell_type = list(cr); m.meta['cell_type_source'] = 'region label of each cell in the input (%s)' % ('--types-from region' if args.types_from else 'profile type_source')
        else: print('warning: types from regions asked for, but the input has no region label per cell; types left as given', flush=True)
    raw = {}; metrics, info = stats.compute(m, args.volume_um3, raw=raw)
    G, gmeta, prof_r = GR.build(m, voxel=args.voxel)
    for k, v in prof_r['ball_index'].items():
        if v is None: continue
        note = 'slab density r<R/3 over 2R/3<=r<R (R=%.0f um, %s)' % (prof_r['R_um'], prof_r['centre_source'])
        if v == float('inf'): v, note = 1e9, note + '; rim is empty, index infinite (shown as 1e9)'
        metrics['ball_index.%s' % k] = stats.single(v, note)
    X, tables, xnotes = EX.compute(m, G, (prof.get('pathways') or {}).get('expected'), tmap={t: prof['type_map'].get(t, t) for t in m.types}, raw=raw)
    metrics.update(X)
    E, enotes = ES.compute(m, metrics, voxel=args.voxel, draws=args.even_draws); metrics.update(E); xnotes = xnotes + enotes   # (added 2026-12-31)
    DM, tables['delays'], dnotes = DL.compute(m, {t: prof['type_map'].get(t, t) for t in m.types}, prof.get('delays'), raw=raw); metrics.update(DM); xnotes = xnotes + dnotes   # (added 2026-12-31)
    pm, tmap = CP.rename_types(metrics, prof['type_map'], m.types)
    rows = CP.compare(pm, prof)
    s1 = None
    if getattr(args, 'step1_doc', None) is not None:
        praw, _ = CP.rename_types(raw, prof['type_map'], m.types); s1 = S1.evaluate(args.step1_doc, pm, praw)
    def ren(k):   # rename type tokens in grid / radial keys
        return '.'.join(tmap.get(p, p) for p in k.split('.'))
    G = {ren(k): v for k, v in G.items()}; gmeta['units'] = {ren(k): v for k, v in gmeta['units'].items()}
    prof_r['series'] = {ren(k): v for k, v in prof_r['series'].items()}; prof_r['ball_index'] = {ren(k): (1e9 if v == float('inf') else v) for k, v in prof_r['ball_index'].items()}
    gd = os.path.join(outdir, 'grids', name); os.makedirs(gd, exist_ok=True)
    for k, g in G.items(): np.save(os.path.join(gd, k + '.npy'), g)
    json.dump(gmeta, open(os.path.join(gd, 'grids.json'), 'w'), indent=1)
    emb = {k: dict(RP.quantise(g), unit=gmeta['units'][k]) for k, g in G.items() if '_volfrac.' not in k and not (k.startswith('soma.') and not k.endswith('.all'))}
    comments = dict(prof.get('comments', {}))
    notes = notes_for(m, pm, prof) + xnotes
    dyn = dynamics_for(m, path, args, tmap)
    meta = dict(m.meta); meta['seconds'] = round(time.time() - t0, 1)
    print('%s: %s, %d cells, %d segments, %d contacts, %.0fs' % (name, kind, m.n_cells, len(m.seg_cell), len(m.syn_pre), time.time() - t0), flush=True)
    return dict(name=name, meta=meta, info=info, region=m.region, type_map=tmap, type_names=type_names(m, tmap), metrics=pm, comparisons=rows, comments=comments, notes=notes, step1=s1, tables=tables, dynamics=dyn,
                defaults=dict(dict(tolerance_rel=0.5, sd_k=2.0), **prof['defaults']), grid=gmeta, grids=emb, radial=prof_r)

def summary_text(models, prof):
    out = ['Realism tester summary (profile %s; %s)' % (prof['name'], CP.verification_text(prof))]
    for M in models:
        out += ['', '== %s (%s) %s' % (M['name'], M['meta']['input_format'], M['meta']['path']), 'cells %s; volume %s um^3 (%s); contacts %d' % (M['info']['types'], M['info']['volume_um3'], M['info']['volume_source'], M['info']['n_contacts'])]
        for n in M['notes']: out.append('NOTE ' + n)
        out.append('%-46s %10s %10s  %-22s %-8s %s' % ('metric', 'mean', 'median', 'literature', 'status', 'evidence'))
        for r in M['comparisons']:
            litv = ('%s-%s' % tuple(r['range'])) if r.get('range') else (('%s+/-%s' % (r['value'], r['sd'])) if r.get('sd') else str(r.get('value')))
            f = lambda x: '-' if x is None else ('%.4g' % x)
            out.append('%-46s %10s %10s  %-22s %-8s %s%s' % (r['metric'], f(r['model_mean']), f(r['model_median']), litv[:22], r['status'], 'verified' if r.get('verified') else 'unverified', ', derived estimate' if r.get('derived_estimate') else ''))
        pw = (M.get('tables') or {}).get('pathways') or []
        if pw:
            out += ['', 'pathways (contacts by presynaptic -> postsynaptic type; expected = listed in the profile)', '%-40s %9s %7s %9s %9s %s' % ('pathway', 'contacts', 'share', 'conn_prob', 'syn/pair', 'expected')]
            for r in pw:
                out.append('%-40s %9d %7.3f %9.3f %9s %s' % ('%s -> %s' % (r['pre'], r['post']), r['contacts'], r['share'], r['conn_prob'], '-' if r['syn_per_pair_median'] is None else '%g' % r['syn_per_pair_median'], {True: 'yes', False: 'NO', None: '-'}[r['expected']]))
        dl = (M.get('tables') or {}).get('delays') or []
        if dl:
            out += ['', 'onset delays, ms (speed = conduction velocity they imply; same = one value for all contacts)', '%-40s %9s %8s %8s %8s %9s %s' % ('pathway', 'contacts', 'median', 'min', 'max', 'distinct', 'speed m/s')]
            for r in dl:
                out.append('%-40s %9d %8.4g %8.4g %8.4g %9d %s%s' % ('%s -> %s' % (r['pre'], r['post']), r['contacts'], r['median'], r['min'], r['max'], r['distinct'], 'same' if r['distinct'] == 1 else '-' if r['speed_mps'] is None else '%.3g' % r['speed_mps'],
                                                                     '' if not r['no_reason'] else '   NO REASON for %d contacts' % r['no_reason']))
        dy = M['dynamics']; out += ['', 'dynamic measures (report only, no targets): ' + dy['status']] + ['NOTE ' + n for n in dy['notes']]
        for r in dy['recordings']: out += DY.text(r)
    return '\n'.join(out) + '\n'

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--model', action='append', required=True); ap.add_argument('--name', action='append'); ap.add_argument('--profile', default='ca3_verified', help='profile name or path (default ca3_verified; the old ca3 profile is entirely unverified)')
    ap.add_argument('--out', required=True); ap.add_argument('--format', default='auto', choices=['auto', 'netmorph', 'nes']); ap.add_argument('--voxel', type=float, default=20.0)
    ap.add_argument('--even-draws', type=int, default=ES.DRAWS, help='draws for the even-spread reference of the pile-up measures (default %d; 0 turns it off)' % ES.DRAWS)
    ap.add_argument('--cell-types'); ap.add_argument('--types-from', choices=['netmorph', 'region'], help='where cell types come from in Netmorph input: the type column (default) or the region label (default taken from the profile\'s type_source)'); ap.add_argument('--region', help='disc:cx,cy,cz,radius,thickness (um)'); ap.add_argument('--region-from', help='NetMorph output folder whose .nibr.clp region to use'); ap.add_argument('--no-one-axon-rule', action='store_true'); ap.add_argument('--volume-um3', type=float)
    ap.add_argument('--no-metadata', action='store_true', help='ignore cell_types in the NES metadata stored with the input (NES 1.9.0+)')
    ap.add_argument('--step1', help='versioned STEP1_ASSUMPTIONS_vN.json to evaluate against (targets read from the file)')
    ap.add_argument('--recording', action='append', help='spike data of the model: a file, or a folder (looked through 3 levels deep). Repeat for several; only with one --model')
    ap.add_argument('--no-recordings', action='store_true', help='do not look for recordings of the model in the NES storage')
    args = ap.parse_args(argv)
    if args.recording and len(args.model) > 1: ap.error('--recording goes with one --model')
    for p in args.recording or []:
        if not os.path.exists(p): ap.error('no such recording: %s' % p)
    args.step1_doc = S1.load(args.step1) if args.step1 else None
    if args.step1_doc: print('step-1 file: %s' % S1.header(args.step1_doc))
    prof = CP.load_profile(args.profile); print('profile %s: %s (%s)' % (prof['name'], CP.verification_text(prof), prof['_path'])); os.makedirs(args.out, exist_ok=True); models = []
    for i, spec in enumerate(args.model):
        path = resolve(spec, args.format); name = (args.name[i] if args.name and i < len(args.name) else re.sub(r'[^A-Za-z0-9_.-]', '_', spec if not os.path.exists(spec) else os.path.basename(os.path.normpath(spec))))
        models.append(run_one(path, args.format, name, prof, args, args.out))
    gen = time.strftime('%Y-%m-%d %H:%M')
    RP.write(os.path.join(args.out, 'report.html'), models, prof, gen)
    res = [{k: v for k, v in M.items() if k not in ('grids', 'radial')} for M in models]
    if args.step1_doc:
        open(os.path.join(args.out, 'step1.txt'), 'w').write(''.join(S1.text(M['name'], args.step1_doc, M['step1']) + '\n' for M in models))
    json.dump(dict(generated=gen, step1_file=S1.header(args.step1_doc) if args.step1_doc else None, profile=prof['name'], profile_path=prof['_path'], profile_verification=CP.verification_counts(prof), models=res), open(os.path.join(args.out, 'results.json'), 'w'), indent=1, default=lambda o: None)
    json.dump({M['name']: M['radial'] for M in models}, open(os.path.join(args.out, 'radial.json'), 'w'), indent=1)
    open(os.path.join(args.out, 'summary.txt'), 'w').write(summary_text(models, prof))
    print('wrote', os.path.join(args.out, 'report.html'))

if __name__ == '__main__': main()
