# Weights-only recall test: results (preregistration: WEIGHTS_PREREG.md; code/raw in w1/; 22 sims, 1 own instance port 8800, <= 8 cores, sims deleted, instance stopped)
All measured (M) in NES sims, no growth.

## Main arm (as preregistered: every present member pair at 6.86 nS, member total input scaled to 49.5 nS including the 0.2 x g background)
**0 of 20 sets pass** (10 models x K 8/6 x 2 sets). Unrelated and blank cues were silent in all 20 x 8 events. 75% cues completed 0/4 everywhere except e4ctrl (1/4, 1/4, 2/4, 1/4); no 50% or 25% completion anywhere; no non-member recruitment.
| models | p | min in-degree d of sets | result |
|---|---|---|---|
| regrow x3 | 0.038-0.043 | 1 | 0/12 sets, no recruitment |
| c1f x3, final x3 | 0.105-0.135 | 2-3 | 0 of 24 sets pass, no recruitment |
| e4ctrl | 0.245 | 4-6 | 0/4 sets pass; hub background input alone is up to 116 nS (> 49.5), so the cap rule zeroed members 67 and 91 and cut others (deviation D1) |

## Deviation arm "prog-cap" (labelled deviation: 49.5 cap applied to the programmed in-pattern input only), e4ctrl only
| set | d | pairs | 75% cues | 50% cues | spurious non-member recruit (75%) | PASS |
|---|---|---|---|---|---|---|
| K8 set0 | 6 | 55/56 | 4/4 (ends <= 50 ms) | 4/4 | 4 of 4 events | **yes** |
| K8 set1 | 4 | 43/56 | 3/4 | 0/4 | 0 | **yes** (marginal) |
| K6 set0 | 5 | 30/30 | 4/4 | 3/4 | 1 | **yes** |
| K6 set1 | 4 | 26 | 1/4 | 0/4 | 0 | no |
Unrelated and blank silent in all four. Pyramidal cells in e4ctrl carry up to 116 nS of input in total, i.e. the 49.5 nS cell cap is exceeded by the grown background alone.

## Answers
- **Which sets complete:** only e4ctrl (p 0.245, hub-rich) sets, and only when the cap is applied to programmed input alone. Nothing at p 0.04-0.135 completes, including every d = 2-3 set at the full 6.86 nS pair cap.
- **Minimum member in-degree that works:** d = 4 for K=8 (43 of 56 pairs, 3/4, marginal), d = 5 for K=6 (d = 4 fails 1/4). In the main-arm sets with d <= 3 not even one non-cue member was recruited. Mechanism (consistent with the numbers): the firing threshold needs about 15-16 nS from cued inputs, i.e. 3 cued inputs at 6.86 nS; with 2 (K=8) or 1 (K=6) cues missing a cell needs d >= 5 or >= 4.
- **No tested p <= 0.135 graph has such sets:** best min in-degree there is 3 (p ~ 0.12) and 1 (p ~ 0.04). So the weights route does not rescue realistic p at 96 pyramidal cells; it needs d >= 4-5, which only the p 0.245 hub-rich net has.
- Limitation: no dm-high NES model at p <= 0.10 exists (only offline D-scans), so that case is untested.

## Prediction scorecard (WEIGHTS_PREREG.md)
regrow 0/12: HIT. c1f/final ~2 passes (0-5): MISS (0). e4ctrl K8 d6 pass 75%: MISS under the prereg rule (D1), HIT under prog-cap. Min d K8 = 4: HIT; K6 = 3: MISS (5). 50% completes only on e4ctrl d >= 5: HIT. Ignition failure 25%: spurious non-member recruitment seen in K8 set0 and K6 set0 (not blank/unrelated).
Infrastructure note: two sims running concurrently on one instance hung it (API 204 / RPC timeout); restarted and re-ran sequentially; no results were taken from the hung runs.
