# Spike analysis (first versions, Dec 6 2026)

The realism tester measures structure only. These two scripts measure recall dynamics from
the spike data in John's recall files (`raw_<net>_<training>_Gon.json` / `_Goff.json`) and
training files (`raw_<net>_<training>.json`), as found under `stdp_enc/runs/`. Both are
report-only: no targets are applied.

Definitions, decisions and first results are in the working doc "Realism tester: checking it on
the autoassociative example, then generalizing it" (https://claude.ai/artifact/TnhbUfL2cV2U8EgGLjFr8Z),
sections "Dynamic measures" and "Decisions log" (membership by outcome).

## engram_check.py

Engram membership by outcome. Arguments come in pairs: recall file, then its training file.

    python3 engram_check.py raw_G300W_trS_Gon.json raw_G300W_trS.json [more pairs ...]

- E: pyramidal cells that spiked during encoding (forced members plus any recruited cells).
- A member is retrieved in an event if it fires within 50 ms of cue onset (cue cells excluded).
- Retrieval probability per member: events where it was uncued and fired / events where it was uncued.
- Core at a cue size: members with retrieval probability >= 0.8.
- Non-member pyramidal spikes during recall, split into inside E and outside E (only outside E is spurious).

## dyn_measures.py

The dynamic measures, per cue kind (full, p75, p50, p25, p1, unrel, blank). Arguments: recall files.

    python3 dyn_measures.py raw_G300W_trS_Gon.json raw_G300W_trS_Goff.json

Reports: recall fraction per event; first-spike latency median and SD of retrieved members;
spikes per firing member and burst fraction (two spikes < 6 ms apart); event duration (cue onset
to last pyramidal spike within 500 ms, cue cells included); time from the first retrieved spike
to the next interneuron spike; pyramidal spikes 100-2500 ms after onset (late spikes); spikes
caused per cue spike for unrelated cues; background pyramidal rate outside the 500 ms windows.

Not yet implemented from the definitions: spontaneous retrieval counts (needs runs with
background input) and the side-by-side GABA-on/off comparison table (run both files and compare).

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

Not yet wired into `realism_tester.py --step1`. A step-1 entry could point to a criterion id and read its verdict from a `score.json`; that is a separate change, if wanted.
