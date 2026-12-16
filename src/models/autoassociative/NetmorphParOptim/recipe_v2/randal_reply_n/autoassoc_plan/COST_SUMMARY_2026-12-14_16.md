# Cost log, Dec 14–16 2026: alignment, autoassociative prep, Atlas #08 and #12

**Summary.** From Dec 14 to Dec 16 we logged 19 jobs and tasks: 696 NES simulations, 6 NetMorph growths, about 47.6 h of compute wall time, about 200 core-h and about 3.1 h of agent time.
- **Two Atlas runs dominate:** 197 core-h and 46.7 h wall. #08 is 60.2 core-h, estimated from 2 busy NES cores. #12 is 137 core-h, counted as 8 reserved cores, not measured.
- **Everything else measured about 2.6 core-h and 0.9 h wall:** alignment steps A1 and A2, the rescoring of 137 growths, the literature search, the AMPA unitary check, R0, R1 and O-2. Six entries have no CPU record and are marked missing. O-2 is bounded at ≤ 3 core-h.
- **9 decisions were reached:** A1, A2, rescore, literature, AMPA, R0, O-2, #08 and #12. The plan and the email are proposals; R1 (D1) and the login switch are still open.
- **Cost per decision:** about 22 core-h and 5.3 h of compute wall on average. The split is very uneven.
  - The 2 Atlas verdicts cost about 99 core-h and 23 h wall each.
  - The 7 alignment and autoassociative decisions cost about 0.4 core-h and 0.2 h of agent time each. All non-Atlas entries together, the open ones included, took 2.6 core-h and 0.9 h wall.
- **The c12 lesson:** #12 spent 15.9 h of wall and about 127 reserved core-h confirming a FAIL that its hashed stand-in had already predicted before the first scored trial. #08 similarly spent 29.3 h confirming a PASS the stand-in matched to within 0.008 on every gate.
  - Proposed rule: stop when the hashed stand-in predicts FAIL, and score stamp-only feedforward circuits on a reduced NES subset (PROTOCOL_FEEDBACK_c12 item 2, c08 item 5).
  - The stop rule alone would have saved about 127 core-h, 64 % of this period's compute.

Rows: `COST_LOG_CONSOLIDATED_2026-12-14_16.csv` (PROTOCOL cost-log format, 18 fields). `missing` = not recorded; `n/a` = not applicable. Usage % columns are n/a, because workers can't see the 5-hour usage. Token columns are empty.

## Per item
| item | job | NES sims / growths | wall h | core h | agent h (ledger) | outcome |
|---|---|---|---|---|---|---|
| A1 tester on main | none (inline) | 0 / 0 | missing | missing | 0.14 | done: B-05 13.79 FAIL reproduced |
| A2 build (NES ba758ff6a, API 8c0cd092c) | jmxp2tdepp0 + untracked API rebuild | 0 / 0 | 0.098 | missing | 0.22 (build + smoke) | done |
| A2 smoke on new stack | none | 2 / 1 | 0.066 | missing | (above) | 1.1 ms delays confirmed |
| Rescore 137 growths (171 tester runs) | none | 0 / 0 | missing (≥ 0.12) | 0.95 (sum of per-run times) | 0.22 | 0 verdict flips |
| Literature (Dec 15 points) | none | 0 / 0 | n/a | 0 | 0.42 | done |
| Autoassoc plan | none | 0 / 0 | missing | missing | 0.15 | proposals |
| Reply text to Randal | none | 0 / 0 | n/a | 0 | 0.03 | drafted, not sent |
| AMPA unitary check | – | 1 / 0 | 0.002 | 0.01 | 0.13 (worker noted about 0.5 incl. prep) | PASS P1–P7 |
| O-2 offline estimate (600 jobs) | jmxp3ethgvr | 0 / 0 | 0.187 | missing (≤ 3.0) | 0.18 | P ≥ 3 not feasible |
| R0 smoke test | jmxp4fvei9n | 3 / 1 | 0.069 | 0.145 | 0.12 | 5/5 predictions hit |
| R1 grow H′ (3 seeds) | jmxpdk0fuuh | 3 / 3 | 0.370 | 1.43 | 0.08 | grown; readback bug fixed offline |
| R1 verify and score | jmxpt8dlqiv | 3 / 0 | 0.036 | 0.024 | 0.03 so far | **open**: D1 not reported yet |
| Login switch (smoke as johnjose) | none | 2 / 1 | 0.067 | missing | missing (open) | **open** |
| #08 G1 + probe + run | jmxnfh8ovni, jmxnfledt4j, jmxng0h37ru | 543 / 0 | 29.55 | 60.2 (E) | 0.33 | PASS |
| #12 G1 + probe + run | jmxo6e227sw, jmxo7lefvbg, jmxo9bv7gj8 | 139 / 0 (+430 stand-in) | 17.18 | 137.2 (reserved) | 1.0 + shared close-out | FAIL (seed 3 C1) |

Agent h is the elapsed time between the CoS ledger's "delegated" entry and the next "worker is free" or report entry. It includes thinking and tool time but not queue waits. It is not a token count.

## Sources
- `autoassoc_plan/COST_LOG.csv`: the AMPA and R0 rows (copied). Six rows were appended for this update: literature, plan, email, O-2, R1 grow and R1 finish.
- `atlas_circuits/c08_lateral_inhibition/COST_LOG.csv` and `c12_flipflop/COST_LOG.csv`. A correction row was appended to each: the Dec 15 close-out wall values were estimates, not timings.
- Job registry `~/.claude/channels/gchat/jobs.jsonl`: register and finish times. Ledger `ledger.json`: agent elapsed.
- Run logs:
  - `R1/logs/t_*` and NES/API `cpu_s` in `run_r1*.log`;
  - `o2/run_o2.log`;
  - `rescore_main/rescore*.log`;
  - `randal_dec15/a2_stack/logs/build*.log`, plus the `smoke/runs` file times.

## Not included
The other Dec 14 Atlas runs (#05–#07, #09–#11) are in their own folders' COST_LOG.csv. The tasks started on Dec 16 (E: NES fix branches; F: tester branches; H: reply revision) are still running and have no cost rows yet.
