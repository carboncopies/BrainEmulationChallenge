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

A looser, more general label (pattern_count, VERSION 0.2.0), for requirements
such as "K patterns, each recalled from half of its cues":
- A pattern has min_size to max_size cells.
- A cue is any cue_size of its cells. The cue recalls the pattern when the
  cascade (as above, within the pattern) activates recall_size or more of its
  cells, cue included (default: min_size, so a larger pattern counts as
  recalled once that many of its cells fire).
- The pattern counts if at least cue_fraction of its cues recall it.
- Every pattern keeps at least min_size cells that belong to no other pattern;
  only its cells beyond those may be shared. Two patterns of min_size cells are
  disjoint; a pattern of 11 cells may share 3 with others. So there are at most
  N / min_size patterns, as with disjoint ones. Sparsity between overlapping
  patterns can be enforced later by setting weights to 0. (Allowing any two
  patterns to share max(|P|, |Q|) - min_size cells instead lets patterns be made
  mostly of shared cells: 38 patterns of up to 12 cells in a network of 72.)
The strict label above is the case min_size = max_size, cue_fraction = 1.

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

VERSION = '0.2.0'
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


def recall_fraction(S: np.ndarray, cue_size: int, recall_size: int) -> float:
    """Fraction of the cues of cue_size cells (of the m cells of S) from which the
    cascade within S activates recall_size or more cells, cue included."""
    m = len(S)
    if m <= cue_size or m < recall_size:
        return 0.0
    Si = S.astype(np.int16)
    np.fill_diagonal(Si, 0)
    act = _cues(m, cue_size).copy()
    while True:
        new = act | ((act.astype(np.int16) @ Si) >= cue_size)
        if np.array_equal(new, act):
            return float((act.sum(axis=1) >= recall_size).mean())
        act = new


def _own_counts(member_of, npat):
    """Per pattern: how many of its cells belong to no other pattern."""
    own = [0] * npat
    for m in member_of:
        if len(m) == 1:
            own[m[0]] += 1
    return own


def _grow_seq(A, start, max_size, min_own, rng, member_of, own):
    """Greedy order of up to max_size cells from start: next is the cell with the
    most usable connections to and from those chosen so far (ties at random),
    among cells that leave every existing pattern min_own cells of its own."""
    n = len(A)
    chosen = np.zeros(n, bool)
    chosen[start] = True
    seq = [start]
    taken = Counter(member_of[start][0] for _ in [0] if len(member_of[start]) == 1)
    score = A[start, :].astype(np.int32) + A[:, start]
    while len(seq) < max_size:
        ok = ~chosen
        for v in np.flatnonzero(ok):
            m = member_of[v]
            if len(m) == 1 and own[m[0]] - taken[m[0]] - 1 < min_own:
                ok[v] = False
        if not ok.any():
            break
        v = int(np.where(ok, score + rng.random(n), -1.0).argmax())
        chosen[v] = True
        seq.append(v)
        if len(member_of[v]) == 1:
            taken[member_of[v][0]] += 1
        score += A[v, :].astype(np.int32) + A[:, v]
    return seq


def find_patterns(A: np.ndarray, min_size: int = 8, max_size: int = 12, cue_size: int = 4,
                  cue_fraction: float = 0.5, recall_size: int = None, seed: int = 1,
                  tries: int = DEFAULT_TRIES) -> list:
    """One seeded greedy search for patterns by the general definition (module
    docstring). Each try grows a greedy sequence from a cell in no pattern yet and
    takes its shortest prefix (min_size .. max_size cells) that has min_size cells
    of its own and meets the recall rule. Returns a list of patterns (sorted cell
    indices)."""
    A = np.asarray(A, bool).copy()
    np.fill_diagonal(A, False)
    n = len(A)
    recall_size = min_size if recall_size is None else recall_size
    rng = np.random.default_rng(seed)
    patterns = []
    member_of = [[] for _ in range(n)]
    while True:
        free = np.flatnonzero([not m for m in member_of])
        if len(free) < min_size:
            break
        own = _own_counts(member_of, len(patterns))
        found = None
        for _ in range(tries):
            seq = _grow_seq(A, int(rng.choice(free)), max_size, min_size, rng, member_of, own)
            for size in range(min_size, len(seq) + 1):
                Q = seq[:size]
                if sum(1 for v in Q if not member_of[v]) < min_size:
                    continue
                if recall_fraction(A[np.ix_(Q, Q)], cue_size, recall_size) >= cue_fraction:
                    found = Q
                    break
            if found is not None:
                break
        if found is None:
            break
        for v in found:
            member_of[v].append(len(patterns))
        patterns.append(sorted(found))
    return patterns


def pattern_count(A: np.ndarray, min_size: int = 8, max_size: int = 12, cue_size: int = 4,
                  cue_fraction: float = 0.5, recall_size: int = None,
                  seeds=DEFAULT_SEARCH_SEEDS, tries: int = DEFAULT_TRIES) -> dict:
    """The general label: best count over the search seeds, the count per seed, and
    the patterns of the best search."""
    per_seed, best = [], []
    for s in seeds:
        P = find_patterns(A, min_size, max_size, cue_size, cue_fraction, recall_size, seed=s, tries=tries)
        per_seed.append(len(P))
        if len(P) > len(best):
            best = P
    return {'count': len(best), 'per_seed': per_seed, 'patterns': best}


def general_definition(min_size: int = 8, max_size: int = 12, cue_size: int = 4, cue_fraction: float = 0.5,
                       recall_size: int = None, seeds=DEFAULT_SEARCH_SEEDS, tries: int = DEFAULT_TRIES) -> dict:
    """What to record with the general label, so it can be reproduced."""
    return {'pattern_capacity_version': VERSION, 'min_size': min_size, 'max_size': max_size,
            'cue_size': cue_size, 'cue_fraction': cue_fraction,
            'recall_size': min_size if recall_size is None else recall_size,
            'overlap': 'every pattern keeps min_size cells that are in no other pattern',
            'search_seeds': list(seeds), 'tries': tries}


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
