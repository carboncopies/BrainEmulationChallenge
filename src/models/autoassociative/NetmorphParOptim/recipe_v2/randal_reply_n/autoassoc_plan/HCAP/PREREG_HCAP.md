# PREREG HCAP: distinct-pattern O-2 capacity, and H-cap on the ND networks

Written 2026-12-30, before the main run. PROTOCOL v2: this file and the code are frozen before the run (`FROZEN_HCAP.sha256`). Labels: M = measured, E = estimated, offline or exploratory. **Everything in this stage is offline (E).** No growth and no NES instance.

**Status:**
- John approved option (a) on 2026-12-30: fix the capacity rule to count distinct patterns only, then test H-cap on the ND networks.
- The rule threshold (pairwise stored-pattern Jaccard < 0.5, as in ND-1) comes from John's brief.
- The rest is **John's proposal, not approved**: the cap arms and values, rule D2, the verdict rules and the predictions. Randal has approved none of it.

## 1. Questions
1. **Regression:** with the fixed rule, do the old O-2 results (G_needed rerun set) and the ND results give capacity 1, as the post-hoc check in ND-1 suggested?
2. **Key question:** on the ND networks (seeds 63121–63123, chosen arm IP 0.2 / PP 0.03, grown), can **P ≥ 2 distinct patterns** fit under an H-cap, at G_needed 13.72 nS, checked at 14.7 nS?

## 2. Capacity rules (`hcaplib.py`)
The frozen O-2 method has two stages: every candidate seed is recruited and evaluated alone, then memories are added greedily. `o2/o2lib.py` and `engram_j/elib.py` are not edited. `hcaplib.singles` is o2lib's first stage, line for line: o2lib.candidates, elib.recruit, evaluate (R 400), checks with K_min 13, and the same sort.

`hcaplib.select` is o2lib's second stage with these changes:
- **Rule D (primary; the approved fix).** A memory is accepted only if its stored pattern E (after recruitment, with the earlier patterns' potentiation) has Jaccard < 0.5 with every stored pattern.
  - Candidates whose single-memory pattern already has J ≥ 0.5 with a stored pattern are skipped without a trial (`dup_skip`).
  - Trials that fail the rule after recruitment are rejected as `pattern_distinct`, at most 60 times.
  - These two do not count toward o2lib's max_rej 30, which still counts check and pair_distinct failures. Otherwise one attractor would use up the search.
  - Everything else is o2lib's: seed disjointness (`used & E0`), checks, pair_distinct, P_stop 6.
- **Rule D2 (secondary; my addition).** Rule D without o2lib's seed-disjointness rule.
  - Reason, found in the feasibility check (§6): on capped ND graphs, every passing seed of a second distinct attractor shared cells with the first memory's seed. Cluster seeds start from the most-linked cells.
  - Under D2, distinctness is enforced on stored patterns only; cues are drawn from the patterns as before.
  - It is reported next to D, but the key verdict uses D.
- **Same as o2lib:** cue 0.75, wf 0.1, mode cum, recruitment cap 64 (elib default). Network index k uses o2lib's name H<k+1> for the candidate and trim streams, as O-2 and ND did.
- **Unit tests** (`test_hcaplib.py`, which the run repeats): one 40-cell clique gives 1 with duplicates skipped; two disjoint cliques give 2; transforms remove what they report, are seeded, and respect their caps.

## 3. Runs (`run_hcap.py`, one job = one graph; rules D and D2 share the first stage)
- **reg_o2 (300 jobs):** the O-2 G_needed rerun set exactly. H1–H3 (`engram_j/G_H*.npy`, via `o2lib.base_graphs`) × bases grown, ×1.5, ×2, fair (b) D 0.03, D 0.05 × E_max none/240/150/100 (o2lib.trim; 3 draws when trimmed) × G 13.72 and 14.7.
- **reg_nd (180 jobs):** the ND set exactly. ND seeds 1–3 × grown, ×1.5, ×2 × the same E_max and draws × G 13.72 and 14.7.
- **hcap (252 jobs):** ND grown (G[pre, post] = Pyr→Pyr AMPAR contacts × 0.98 nS; `G_ND1–3.npy`, checked equal to the ND Netmorph output at run start) × H-cap arms × G 13.72 and 14.7. Arms (draws 0–2 where removal is random):

| arm | values | what it caps | draws |
|---|---|---|---|
| none | – | – | 1 |
| load (CAP-03b, o2lib.trim) | E_max 100, 60, 40, 30 nS | in-load per cell; whole input pairs removed in seeded random order | 3 |
| indeg | K 32, 24, 16, 12, 8 | presynaptic partners per cell | 3 |
| outdeg | K 24, 12 | postsynaptic partners per cell (axon-hub cap) | 3 |
| spp | s 2, 1 | contacts per pair (s 2 = the corrected A-08 bound) | 1 |
| spp2_indeg | spp 2, then K 16 | both | 3 |
| spp2_load | spp 2, then E_max 60 | both | 3 |

- ND in-load q10/50/90 is about 43/116–125/246–312 nS, and in-degree median is 49–62 (M). So the arms go from mild to severe.
- **Budget:** 732 jobs on cores 56–63 (8 workers, nice 10). Estimated 50–70 min (E: about 35 s per job in the smoke). Nothing else is run.

## 4. Measures per job
- Singles: n_single_pass, best single engram, n_single_attr (distinct single attractors, as nd_hub n_attr).
- Per rule: capacity, rejection reasons, union of patterns, maximum pairwise pattern Jaccard, the memories and the o2lib log.
- Graph: share of E removed, p, synapses per pair, in-load median and max, in-degree median.

## 5. Verdict rules
- **Holds P** (arm, rule, G): the median capacity over draws is ≥ P on at least 2 of 3 seeds (the O-2 rule).
- **Regression PASS:** under rule D, every one of the 480 reg jobs has capacity ≤ 1. Any job above 1 is reported with its patterns. That would mean the old results change, not that the rule is wrong. D2 is reported the same way.
- **Key question (rule D):**
  - **yes (E):** some H-cap arm (not `none`) holds P = 2 at 13.72 **and** at 14.7;
  - **conditional:** some arm holds P = 2 under D at only one G, or only under D2;
  - **no:** otherwise.
- For any arm that holds P = 2, report its E removed, synapses per pair, p, in-load and in-degree, and whether its synapses per pair are ≤ 2.5 (A-08 band) and ≤ 2.0 (literature).
- A cap is a graph edit. Turning it into a growth recipe is a separate, later step.

## 6. Feasibility, done before freezing (PROTOCOL v2 G1); these runs are disclosed
- Unit tests pass.
- ND graph stats as in §3.
- Six ND seed-1, G 13.72 jobs were run during development, so their results are known:

| job | rule | result |
|---|---|---|
| none | D | capacity 1; 305 single passes; 1 attractor |
| indeg 12 | D | capacity 1; 2 single attractors |
| load 40 | D | capacity 1; 3 single attractors |
| spp 2 | D and D2 | capacity 1 / 1; 3 single attractors |
| indeg 16 | D and D2 | **capacity 2 / 2**; 4 single attractors |
| reg_o2 H2 ×1.5 untrimmed | D and D2 | capacity 1 / 1 |

- The diagnosis behind D2 used indeg 12 and load 40: the second attractors' passing seeds all overlap the first memory's seed.
- The predictions below were written knowing these results. One seed proves nothing about "holds" (2 of 3 seeds).

## 7. Predictions (confidence)
1. Regression, rule D: all 480 reg jobs ≤ 1 (85 %).
2. Regression, rule D2: all 480 reg jobs ≤ 1 (65 %).
3. Rule D: some H-cap arm holds P = 2 at 13.72 (40 %).
4. Key question "yes" (D, both G) (30 %).
5. Rule D2: some H-cap arm holds P = 2 at 13.72 (50 %).
6. Some H-cap arm holds P = 3 under D or D2 at 13.72 (15 %).
7. spp 2 alone holds P = 2 under D or D2 at 13.72 (15 %).
8. indeg 16 holds P = 2 under D at 13.72 (40 %).
9. load 30 holds P = 1 under D at 13.72 (55 %).
10. `none` has D capacity 1 on at least 2 of 3 seeds at both G (85 %).
11. Run wall ≤ 75 min (55 %).

## 8. Limits
- Offline threshold model; no inhibition timing.
- G_needed is from center-line H′ networks.
- The ND networks fail A-08, both Pyr→Pyr and Pyr→Int.
- The caps act on the excitatory graph only, and random-order removal is not a growth rule.
- The recruitment cap of 64 and the 0.5 threshold are fixed, not scanned.
- One chosen ND arm.

## 9. Run and analysis
- **Command:** `run_hcap.sh`. It checks the hashes, runs the unit tests, then runs `run_hcap.py results_hcap.json`. It is registered as task distinct-capacity-hcap.
- **Analysis:** `analyze_hcap.py`, written after the run and limited to §5 and §7. Anything else is labelled POSTHOC.
- **Outputs:** `HCAP_RESULTS.md`; DEVIATIONS entries HCAP-n; one COST_LOG row; a local commit on autoassoc-prep-2026-12-15, with no push.
