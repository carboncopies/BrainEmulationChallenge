"""Pattern capacity of the pyramidal-to-pyramidal pathway of a grown network.

The label: how many disjoint patterns of `pattern_size` pyramidal cells the
network can recall from ANY `cue_size` of their cells.

- Usable connection: an ordered pair i->j whose summed AMPA peak conductance is
  at least the target (enough that `cue_size` inputs at full weight make j
  spike). In the autoassociative example that is 27.44 nS / 4 = 6.86 nS, which
  is 8 or more AMPA synapses from i onto j.
- Recall from a cue C (a subset of pattern P): the cells of C are active; any
  cell of P that receives usable connections from `cue_size` or more active
  cells becomes active; repeat. Cells activated later help activate the rest,
  so chains of connected cells can carry the recall. Only connections within P
  count: after training, those are the ones at full weight.
- P is robust if it is recalled from every cue of `cue_size` of its cells
  (70 cues for 8 cells and a cue of 4).
- The label is the number of disjoint robust patterns found by a seeded greedy
  search, the best over several search seeds. Finding the true maximum is a hard
  combinatorial problem, so the label is a lower bound; the counts per search
  seed are returned too, to show how far the search varies.

Used by gen_autonm_labels.py (from the NES connectome, while the model is on
the server) and by relabel_patterns.py (from stored Netmorph output files).
Needs only numpy.
"""

import glob
import itertools
import os
import subprocess
from collections import Counter

import numpy as np

VERSION = '0.1.0'
DEFAULT_SEARCH_SEEDS = tuple(range(1, 21))
DEFAULT_TRIES = 300  # failed growth attempts before the search gives up on another pattern

_cue_cache = {}


def _cues(m: int, c: int) -> np.ndarray:
    """Boolean matrix (number of cues x m): row k marks the cells of cue k."""
    if (m, c) not in _cue_cache:
        combos = list(itertools.combinations(range(m), c))
        act = np.zeros((len(combos), m), bool)
        for k, cue in enumerate(combos):
            act[k, list(cue)] = True
        _cue_cache[(m, c)] = act
    return _cue_cache[(m, c)]


def recalled_from_every_cue(S: np.ndarray, cue_size: int) -> bool:
    """S: boolean m x m usable-connection matrix within one pattern (S[i, j]: i->j).
    True if activity spreads to all m cells from every cue of cue_size cells."""
    m = len(S)
    if m <= cue_size:
        return False
    Si = S.astype(np.int16)
    np.fill_diagonal(Si, 0)
    act = _cues(m, cue_size).copy()
    while True:
        new = act | ((act.astype(np.int16) @ Si) >= cue_size)
        if np.array_equal(new, act):
            return bool(act.all())
        act = new


def _grow(A: np.ndarray, available: np.ndarray, start: int, m: int, rng: np.random.Generator):
    """Greedy: from start, add the available cell with the most usable connections
    to and from the cells chosen so far (ties broken at random)."""
    n = len(A)
    chosen = np.zeros(n, bool)
    chosen[start] = True
    members = [start]
    score = A[start, :].astype(np.int32) + A[:, start]
    for _ in range(m - 1):
        cand = available & ~chosen
        if not cand.any():
            return None
        s = np.where(cand, score + rng.random(n), -1.0)
        v = int(s.argmax())
        chosen[v] = True
        members.append(v)
        score += A[v, :].astype(np.int32) + A[:, v]
    return members


def find_disjoint_patterns(A: np.ndarray, pattern_size: int = 8, cue_size: int = 4,
                           seed: int = 1, tries: int = DEFAULT_TRIES) -> list:
    """One seeded greedy search for disjoint robust patterns in usable-connection
    matrix A (n x n bool, A[i, j]: i->j). Returns a list of patterns (cell indices)."""
    A = np.asarray(A, bool).copy()
    np.fill_diagonal(A, False)
    rng = np.random.default_rng(seed)
    available = np.ones(len(A), bool)
    patterns = []
    while available.sum() >= pattern_size:
        found = None
        idx = np.flatnonzero(available)
        for _ in range(tries):
            P = _grow(A, available, int(rng.choice(idx)), pattern_size, rng)
            if P is not None and recalled_from_every_cue(A[np.ix_(P, P)], cue_size):
                found = P
                break
        if found is None:
            break
        patterns.append(sorted(found))
        available[found] = False
    return patterns


def robust_pattern_count(A: np.ndarray, pattern_size: int = 8, cue_size: int = 4,
                         seeds=DEFAULT_SEARCH_SEEDS, tries: int = DEFAULT_TRIES) -> dict:
    """The label: best count over the search seeds, the count per seed, and the
    patterns of the best search."""
    per_seed, best = [], []
    for s in seeds:
        P = find_disjoint_patterns(A, pattern_size, cue_size, seed=s, tries=tries)
        per_seed.append(len(P))
        if len(P) > len(best):
            best = P
    return {'count': len(best), 'per_seed': per_seed, 'patterns': best}


def definition(pattern_size: int, cue_size: int, seeds=DEFAULT_SEARCH_SEEDS, tries: int = DEFAULT_TRIES) -> dict:
    """What to record with the label, so it can be reproduced."""
    return {'pattern_capacity_version': VERSION, 'pattern_size': pattern_size, 'cue_size': cue_size,
            'search_seeds': list(seeds), 'tries': tries, 'patterns': 'disjoint',
            'recall': 'from every cue of cue_size pattern cells'}


# --- Usable-connection matrices ---

def usable_from_gpeaksum(gpeaksummatrix: np.ndarray, pyramidal: list, target: float) -> np.ndarray:
    """From NES's connectome: summed AMPA peak conductance per pre-post pair
    (all neurons) and the pyramidal neuron indices. Returns the pyramidal x
    pyramidal usable-connection matrix."""
    G = np.asarray(gpeaksummatrix)[np.ix_(pyramidal, pyramidal)]
    U = G >= target
    np.fill_diagonal(U, False)
    return U


def _zstd_lines(path: str):
    if path.endswith('.zst'):
        text = subprocess.run(['zstd', '-dc', path], capture_output=True, text=True, check=True).stdout
    else:
        with open(path) as f:
            text = f.read()
    return (l for l in text.splitlines() if l and not l.startswith('#'))


def _one(outputdir: str, pattern: str) -> str:
    found = glob.glob(os.path.join(outputdir, pattern + '.zst')) + glob.glob(os.path.join(outputdir, pattern))
    if len(found) != 1:
        raise FileNotFoundError(f'expected one {pattern} file in {outputdir}, found {len(found)}')
    return found[0]


def ampa_synapse_counts(outputdir: str):
    """From a Netmorph output directory: pyramidal neuron labels (in file order) and
    a Counter of AMPA synapses per (pre index, post index) pair of pyramidal cells."""
    labels = []
    for l in _zstd_lines(_one(outputdir, '*_net.txt.neurons')):
        f = l.split(',')
        if f[2] == 'pyramidal':
            labels.append(f[1])
    index = {lab: i for i, lab in enumerate(labels)}
    counts = Counter()
    for l in _zstd_lines(_one(outputdir, '*_net.txt.synapses')):
        f = l.split(',')
        if f[1] == 'AMPAR':
            i, j = index.get(f[10]), index.get(f[11])
            if i is not None and j is not None and i != j:
                counts[(i, j)] += 1
    return labels, counts


def usable_from_netmorph(outputdir: str, min_ampa_synapses: int) -> np.ndarray:
    """Usable-connection matrix rebuilt from stored Netmorph output: i->j when cell i
    makes min_ampa_synapses or more AMPA synapses onto cell j. Every AMPA receptor
    gets the same peak conductance in NES, so this is the conductance threshold
    expressed as a synapse count (8 for 6.86 nS in the autoassociative example).
    Reproduces NES exactly: NES's usable_conns2 = these pairs + the usable
    pyramidal-to-interneuron pairs (checked on samples 1 and 450 of Phase 0)."""
    labels, counts = ampa_synapse_counts(outputdir)
    U = np.zeros((len(labels), len(labels)), bool)
    for (i, j), n in counts.items():
        if n >= min_ampa_synapses:
            U[i, j] = True
    return U
