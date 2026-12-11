"""Open text files that may be compressed: <name>, <name>.zst or <name>.gz (the plain file wins if both exist).
Since Dec 5 2026 the VM compresses the large files of a Netmorph output folder one by one to <name>.zst.
.zst is read with the python 'zstandard' module if installed, otherwise by streaming through the 'zstd' command."""
import glob, gzip, io, os, shutil, subprocess

SUFFIXES = ('', '.zst', '.gz')

def strip(path):
    for s in SUFFIXES[1:]:
        if path.endswith(s): return path[:-len(s)]
    return path

def find(pattern):
    """Glob that also matches compressed copies; returns sorted actual paths, one per logical file (plain preferred)."""
    out = {}
    for s in SUFFIXES:
        for p in glob.glob(pattern + s):
            k = strip(p)
            if k not in out or SUFFIXES.index(s) < SUFFIXES.index(out[k][1]): out[k] = (p, s)
    return [out[k][0] for k in sorted(out)]

class _Proc(io.TextIOWrapper):
    def __init__(self, path):
        self._p = subprocess.Popen(['zstd', '-dcq', '--', path], stdout=subprocess.PIPE)
        super().__init__(self._p.stdout, encoding='utf-8', errors='replace')
    def close(self):
        super().close()
        if self._p.wait() != 0: raise IOError('zstd failed on %s' % self._p.args[-1])

def open_text(path):
    if path.endswith('.gz'): return gzip.open(path, 'rt', encoding='utf-8', errors='replace')
    if path.endswith('.zst'):
        try:
            import zstandard
            return io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(open(path, 'rb'), closefd=True), encoding='utf-8', errors='replace')
        except ImportError:
            if not shutil.which('zstd'): raise SystemExit('%s is zstd-compressed: install the python zstandard module or the zstd command' % path)
            return _Proc(path)
    return open(path, encoding='utf-8', errors='replace')

def is_compressed(path): return path.endswith(('.zst', '.gz'))

def existing(path):
    """path itself if it exists, else path.zst or path.gz if one of those exists, else None."""
    for s in SUFFIXES:
        if os.path.exists(path + s): return path + s
    return None

def read_head(path, n):
    """First n bytes of the (decompressed) file."""
    if path.endswith('.gz'):
        with gzip.open(path, 'rb') as f: return f.read(n)
    if path.endswith('.zst'):
        try:
            import zstandard
            with open(path, 'rb') as fh: return zstandard.ZstdDecompressor().stream_reader(fh).read(n)
        except ImportError:
            p = subprocess.Popen(['zstd', '-dcq', '--', path], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            b = p.stdout.read(n); p.stdout.close(); p.kill(); p.wait(); return b
    with open(path, 'rb') as f: return f.read(n)

def read_bytes(path):
    """Whole (decompressed) file as bytes; used for compressed NES model files, which cannot be memory-mapped."""
    if path.endswith('.gz'):
        with gzip.open(path, 'rb') as f: return f.read()
    if path.endswith('.zst'):
        try:
            import zstandard
            with open(path, 'rb') as fh: return zstandard.ZstdDecompressor().stream_reader(fh).read()
        except ImportError:
            if not shutil.which('zstd'): raise SystemExit('%s is zstd-compressed: install the python zstandard module or the zstd command' % path)
            return subprocess.run(['zstd', '-dcq', '--', path], stdout=subprocess.PIPE, check=True).stdout
    with open(path, 'rb') as f: return f.read()
