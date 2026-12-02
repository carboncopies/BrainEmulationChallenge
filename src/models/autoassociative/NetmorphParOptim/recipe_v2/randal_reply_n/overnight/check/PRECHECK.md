# W3 arbor pre-check result (2026-11-26 23:40; prereg `PRECHECK_PREREG.md`)
Setup: 24 pyramidal + 20 interneurons, R200/T50, days 22, minsep 15, dm 1.0, W 0.1078 (report contrib.w = 0.11), s0009 axon tau 795,517 / E 0.5674, 3 random seeds per B_inf, tester `ca3_verified` definitions (as days_b). Caveat: 44 cells, not 363; Randal's `sample_growth.py` clone was not on disk, so the same days_b growth path was used.

| variant | seeds | mean interneuron axon length (per seed) | mean reach_max (per seed) | ball |
|---|---|---|---|---|
| B_inf 37.165 (s0009) | 2007400979, 599187291, 919030464 | **51,535** (51,986 / 51,539 / 51,080) | **386** (389 / 387 / 381) | 9.2 / 19.9 / 7.2 |
| B_inf 33.0 (G300-b) | 87296132, 38374357, 1032016927 | **43,124** (46,105 / 41,020 / 42,247) | **387** (385 / 383 / 394) | 9.5 / 10.6 / 19.2 |

Item 1 (length 21,000-59,000 and reach >= 380): **holds for both**, in all 6 seeds individually (largest length 51,986; smallest reach 381). Length > 59,000 is not likely at B 37.165 (worst seed 8,000 um below; seed spread under 1%). G300 as planned is fine; G300-b is a hedge, not needed. B_inf 33 costs about 8,400 um length and no measurable reach, unlike the -6,000 / -9 in the plan.
Unexpected: Pyr->Pyr p at the default D (0.0175) in these tiny nets is not informative (24 pyramidal cells, p 0.14-0.35). Ball in a 44-cell net is also not comparable.
Not tested: whether 363 cells (63 interneurons) shift the interneuron arbor; the e2e/days_b evidence says length is set by branching parameters, not cell count.
Instances `w3pre` (ports 9200/9210) are stopped. Cost: 6 growths, 21 min wall, 2 instances.
