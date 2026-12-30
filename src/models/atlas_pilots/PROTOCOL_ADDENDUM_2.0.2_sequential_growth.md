# PROTOCOL addendum 2.0.2 (2026-12-30): one Netmorph growth at a time per NES instance

**Status:** standard from 2026-12-30 (John approved option (c)). This addendum changes step 6 only, and PROTOCOL.md links to it. It is not v2.1: v2.1 is kept for the c01 feedback.

## Rule

- **Sequential growth is the default.** On any one NES instance, start a Netmorph growth only after the previous one has finished. Different instances, each on its own ports and cores, may still run in parallel (nesfarm, one growth per instance).
- **Concurrent growth is opt-in only.** It needs `--concurrent-growth` on the launcher, or `BGX_GROWTH_ORDER=concurrent`. Such a run logs a NONDETERMINISTIC warning. What it grows and saves carries the metadata tag `nondeterministic` and `parameters.growth_order = 'concurrent'`. Its networks can't be regrown from their seeds, so they are used only as saved model files.
- **Regrows that must repeat a network** (baselines, determinism checks) use sequential growth and a fresh or idle NES. Run the repeatability check (below) after any stack change.

## Evidence (R1A4, stack a4: NES eef6f1819, Netmorph 2bba628, `netmorph_compat=2026.11`)

Pointer-valued Netmorph labels were masked (`\b1\d{14}\b`) before comparing.

| test | Hp1 pairs | Hp2 pairs | Hp3 pairs | identical |
|---|---|---|---|---|
| concurrent: 3 growths at once on one NES, two rounds (r1, r2) | 4764 / 4896 | 4800 / 4706 | 4835 / 4500 | 0 / 3 |
| sequential: one growth at a time, two rounds (s1, s2) | 4769 / 4769 | 4921 / 4921 | 4832 / 4832 | 3 / 3 |
| repeatability check, SEQ (2026-12-30): Hp1 grown twice in a row on one NES, compared with R1A4 s1 | 4769 / 4769 / 4769 | – | – | 2 / 2 comparisons |

"Identical" means the comparer found all of these the same: the Netmorph output files, the grown pair table, the receptor digest, and the cylinder positions and radii.

Sources: `AP/R1A4/R1A4_RESULTS.md` §3; `AP/R1A4/det_r1_r2.json`, `det_s1_s2.json`; `AP/SEQ/runs/seq_Hp1_20261230-071914_compare.json`.

## Tools (`D15/` = `randal_dec15/`, `AP/` = `recipe_v2/randal_reply_n/autoassoc_plan/`)

- **`D15/a4_stack/growth_order.py`**
  - `choose(argv)` gives `sequential` unless the opt-in is present.
  - `run(items, start, poll, port)` grows items one after another while holding a lock per port (`a4_stack/locks/nes-<port>.lock`), so separate processes on the same NES are also serialised.
  - `nes_lock(port)` wraps single `Netmorph_RunAndWait` calls.
  - `python growth_order.py` runs an offline self-check.
- **`D15/a4_stack/bgx_meta.py`** records `parameters.growth_order` (and the `nondeterministic` tag) for launchers that use `growth_order.choose()`. Older launchers send the same metadata as before.
- **Launchers moved to the default:** `AP/R1/r1.py` (it grew 3 at once; now sequential, with `--concurrent-growth` as the opt-in), `AP/R0/r0.py`, `D15/a4_stack/smoke/grow.py` and `smoke/default_check.py`. The last three each make one growth; they now take the per-port lock.
- **Not changed, because they are frozen by sha:** `AP/R1R/r1r.py`, `AP/R1A4/r1a4.py` (it already requires an explicit `concurrent|sequential` argument) and `AP/ND/nd_grow.py` (ND, closed). Don't copy their start-all-then-wait loop into new launchers; use `growth_order.run`.
- **Repeatability check:** `AP/SEQ/run_seq.sh [recipe] [n]`.
  - It starts its own instance (ports and cores from `AP/R1A4/ports.env`), grows the recipe n times (default 2) one after another, and saves each copy.
  - It stops the instance, then runs `seq_compare.py`, which reuses the R1A4 comparer's helpers unchanged.
  - With no arguments it grows R1's Hp1 (compat) and also compares with R1A4 s1.
  - Exit codes: 0 if everything is identical, 6 if not. The compare step is skipped cleanly if no run file was written.
  - Cost: about 20 min wall and about 0.7 NES core-h for 2 copies of the 146-cell Hp1 on 8 cores.
