# Spike analysis

The dynamic measures are part of the tester since Dec 31 2026: `rt/recordings.py` finds and reads spike data, `rt/dynamics.py` measures it, and the
report shows it in the tab Dynamics (see "Dynamic measures" in the tester's README). This folder holds what works without a model:

- `measure_recording.py`: the same measures as text, for a file or folder: `python3 measure_recording.py <folder with raw_*_Gon.json and its training file>`
- `fscore.py`: the scorer for stimulation trials, below. The tester runs it when it finds trials, spikes and criteria together.

`measure_recording.py` replaces `engram_check.py` and `dyn_measures.py` (Dec 6 2026). On John's nine recall runs (G300W and V2T140, GABA on and off) it gives
the same numbers. One definition is now as decided on Dec 6: the members of a memory are the principal cells that spiked in encoding, and the cells chosen
beforehand only when the training file is missing. In those nine runs the two are the same cells.

Definitions, decisions and first results are in the working doc "Realism tester: checking it on the autoassociative example, then generalizing it"
(https://claude.ai/artifact/TnhbUfL2cV2U8EgGLjFr8Z), sections "Dynamic measures" and "Decisions log".

## fscore.py (added 2026-12-15): generic functional scorer

Moved here from the Atlas pilots (`atlas_pilots/c00_shared/fscore.py`), byte-identical: sha256 prefix `1bf7afe93f4b`, the version the c01, c03 and c04 preregistrations pin. Do not edit it in place. To extend it, write a module that imports it unchanged; the Atlas extensions (`fscore_curve.py`, `fscore_pop.py`, ...) already do that. `tests/test_fscore.py` checks the hash.

It scores any circuit from three JSON files, so it needs no simulator state and knows nothing about the circuit:

- `trials.json`: `{"trials": [{"id", "t_on_ms", "arm", "condition", "expected" (1 respond, 0 silent, null report only), "readout": [cell ids], "meta"}]}`. Record trial onsets here when the stimulus is applied.
- `spikes.json`: `{"<cell id>": [t_ms, ...]}`, as NES `GetSpikeTimes` returns it, flattened, one file per simulation.
- `criteria.json`: `{"window_ms": [lo, hi], "respond_min_spikes": k, "criteria": [{"id", "arm", "conditions", "stat", "min"/"max", "role": "gate"|"report"}]}`.

A trial "responds" when its readout cells fire at least `respond_min_spikes` spikes in `[t_on + lo, t_on + hi)`. Per arm and condition it reports:
- n, responses, rate with Wilson 95 % CI;
- fraction correct with CI;
- false positives and false negatives;
- mean spike count and median first-spike latency.

Criterion stats:

| stat | passes when |
|---|---|
| `frac_correct` | each listed condition (`each: true`) or the pooled conditions ≥ `min` |
| `rate_min` / `rate_max` | pooled response rate ≥ `min` / ≤ `max` |
| `any_condition_below` | some condition has frac_correct < `max` (a falsifier that must fail somewhere) |
| `rate_diff` | rate(`a`) − rate(`b`) ≥ `min` |
| `count_ratio` | mean count(`a`) / mean count(`b`) ≥ `min` |

    python3 fscore.py trials.json spikes.json criteria.json OUTDIR      # one simulation
    python3 fscore.py pairs.json - criteria.json OUTDIR                 # several: pairs.json = [{"trials": path, "spikes": path}, ...]

It writes `OUTDIR/score.json` (table, criteria with PASS/FAIL, every trial row, and the scorer's own sha256) and `OUTDIR/score.md`. The exit code is 0 even when a criterion fails: read the verdicts from the files.

The tester's report shows the verdicts (since Dec 31 2026), one simulation at a time; to pool several simulations, use the pairs form above. Not yet wired into `realism_tester.py --step1`. A step-1 entry could point to a criterion id and read its verdict from a `score.json`; that is a separate change, if wanted.
