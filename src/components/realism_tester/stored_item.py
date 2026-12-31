#!/usr/bin/env python3
"""Test one item in an NES server's storage, named by kind, owner and ID, and send the report to stdout.

This is what braingenix-realism-test runs on the NES server (server/InstallOnServer.sh installs it), for BrainGenix-Manager over SSH and for
people. It only reads the storage; the outputs are made in a temporary folder that is removed again.

usage: stored_item.py --base /var/lib/BrainGenix/NES --kind NetmorphOutput|Model --owner OWNER --profile PROFILE ID > report.tar.gz
       stored_item.py --profiles         the profiles there are, as JSON
       stored_item.py --version

The .tar.gz holds report.html, summary.txt, results.json and run.json (what was tested, with which command and tester version).
The tester's own text goes to stderr, and its last line says what went wrong when the exit status isn't 0.

A NES model file doesn't tell the region it was grown in. When the model's metadata links to a Netmorph output that is still stored, that
output's region is used (--region-from), so the densities of a model and of its Netmorph output compare. Recordings of spikes that link to the
item are measured too (rt/recordings.py); run.json names them."""
import argparse, contextlib, io, json, os, re, sys, tarfile, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rt import compare as CP, nes_metadata as NM, textio

FOLDERS = {'NetmorphOutput': 'NetmorphOutput', 'Model': 'Models'}
FILES = ('report.html', 'summary.txt', 'results.json')
PROFILE_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]*$')

def version():
    try:
        with open(os.path.join(HERE, 'VERSION')) as f: return f.read().strip()   # written by InstallOnServer.sh
    except OSError: return 'unreleased'

def profiles():
    """The profiles in the profiles folder. One with a <name>_verified copy is left out: that copy replaces it."""
    folder = os.path.join(HERE, 'profiles'); names = sorted(f[:-5] for f in os.listdir(folder) if f.endswith('.json')); out = []
    for n in names:
        if n + '_verified' in names or not PROFILE_RE.match(n): continue
        p = CP.load_profile(n); c = CP.verification_counts(p)
        out.append(dict(id=n, species=p.get('species'), tissue=p.get('tissue'), types=sorted(set(p.get('type_map', {}))),
                        verification=CP.verification_text(p), counts=c))
    return out

def one_name(value, what):
    """value must be the name of one folder or file: no path, nothing hidden."""
    if not value or value.startswith('.') or '/' in value or '\0' in value: raise SystemExit('Not %s: %r' % (what, value))
    return value

def item_path(base, kind, owner, item):
    path = os.path.join(base, one_name(owner, "an owner's name"), FOLDERS[kind], one_name(item, "an item's ID"))
    found = textio.existing(path)
    if not found: raise SystemExit("%s has no stored %s '%s'" % (owner, 'model' if kind == 'Model' else 'Netmorph output', item))
    if os.path.isdir(found) != (kind == 'NetmorphOutput'): raise SystemExit("'%s' is not a stored %s" % (item, kind))
    return found

def tester_arguments(path, kind, item, profile, out):
    a = ['--model', path, '--name', re.sub(r'[^A-Za-z0-9_.-]', '_', item), '--profile', profile, '--out', out,
         '--format', 'nes' if kind == 'Model' else 'netmorph']
    linked = NM.linked_netmorph_output(path, NM.read_metadata(path) or {}) if kind == 'Model' else None
    if linked and textio.find(os.path.join(linked, '*.nibr.clp')): a += ['--region-from', linked]
    return a

def main(argv=None, stdout=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base', default='/var/lib/BrainGenix/NES', help="NES's Output_BasePath"); ap.add_argument('--kind', choices=sorted(FOLDERS))
    ap.add_argument('--owner'); ap.add_argument('--profile'); ap.add_argument('--profiles', action='store_true'); ap.add_argument('--version', action='store_true')
    ap.add_argument('id', nargs='?')
    args = ap.parse_args(argv); stdout = stdout or sys.stdout.buffer
    if args.version: stdout.write((version() + '\n').encode()); return
    if args.profiles: stdout.write((json.dumps(dict(version=version(), profiles=profiles())) + '\n').encode()); return
    if not (args.kind and args.owner and args.profile and args.id): ap.error('--kind, --owner, --profile and the ID of the item are needed')
    if args.profile not in [p['id'] for p in profiles()]: raise SystemExit('No profile %r; there are: %s' % (args.profile, ', '.join(p['id'] for p in profiles())))
    if getattr(stdout, 'isatty', lambda: False)(): raise SystemExit('The report goes to stdout as a .tar.gz: add  > report.tar.gz')
    path = item_path(args.base, args.kind, args.owner, args.id)
    import realism_tester as RT   # numpy is only needed from here on
    with tempfile.TemporaryDirectory(prefix='realism-test-') as tmp:
        a = tester_arguments(path, args.kind, args.id, args.profile, tmp)
        with contextlib.redirect_stdout(sys.stderr): RT.main(a)
        with open(os.path.join(tmp, 'results.json')) as f: recs = sorted({r['source'] for r in json.load(f)['models'][0]['dynamics']['recordings']})
        with open(os.path.join(tmp, 'run.json'), 'w') as f:
            json.dump(dict(kind=args.kind, owner=args.owner, id=args.id, profile=args.profile, tester_version=version(), path=path,
                           region_from=a[a.index('--region-from') + 1] if '--region-from' in a else None, recordings=recs,
                           finished=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())), f, indent=1)
        with tarfile.open(fileobj=stdout, mode='w|gz') as t:
            for name in FILES + ('run.json',): t.add(os.path.join(tmp, name), arcname=name)
    stdout.flush()

if __name__ == '__main__':
    try: main()
    except (AssertionError, OSError, ValueError, KeyError, IndexError) as e:   # what a damaged or unfinished item gives
        import traceback; traceback.print_exc(); raise SystemExit('The realism tester could not read this item: %s: %s' % (type(e).__name__, e))
