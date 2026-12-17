# O-1 results: per-cell E/I table, CAP-03 at 2.45 × B-05 mean, CAP-03b removal lists (offline)

Plan §5 O-1. Source: R1 weight-1 models `Hp{1,2,3}_w1-20261215-161104` (R1 fixed run). Code `O1/o1.py`; full output `O1/o1_results.json`; per-cell tables `O1/ei_table_Hp{1,2,3}.csv`; removal lists `O1/cap03b/Hp{n}_draw{1,2,3}.json`; tester outputs `O1/tester/*/results.json`. Choices are logged in DEVIATIONS O1-1.

**Definitions.** For each pyramid: E = summed AMPA g_peak from pyramids at weight 1; E_nmda the same for NMDA; I = summed GABA G·W from interneurons. Emax = 2.45 × the network's B-05 mean (R1 score). CAP-03b removes whole Pyr→Pyr pairs (all their AMPA and NMDA receptors) at random from each over-cap cell until E ≤ Emax. Each draw is seeded by `RandomState(crc32('cap03b-<net>-draw<d>-cell<i>'))`.

## E/I table summary

| net | B-05 mean (nS) | Emax (nS) | max E (nS) | cells over Emax (E) | excess over Emax (share of total E) | E/I median / p90 / max | cells over a per-cell 2.45 × I cap |
|---|---|---|---|---|---|---|---|
| Hp1 | 99.2 | 243.2 | 360.6 | 56 (361 nS), 61 (256 nS) | 130 nS (4.0 %) | 0.058 / 0.462 / 1.54 | 0 |
| Hp2 | 98.2 | 240.6 | 449.8 | 56 (318), 107 (450), 121 (268), 127 (318) | 390 nS (9.8 %) | 0.061 / 0.637 / 2.16 | 0 |
| Hp3 | 99.4 | 243.7 | 551.7 | 101 (552), 105 (402) | 466 nS (13.5 %) | 0.070 / 0.449 / 3.16 | 1 |

Excitation is concentrated in a few hub cells. The per-cell rule (E_max,i = 2.45 × I_i, a report column only) would cap no cell on Hp1 or Hp2 and one cell on Hp3.

## CAP-03b removal lists (3 seeded draws per network)

| net | draw | pairs removed | AMPA synapses | AMPA removed (nS) | share of total E | max E after | Pyr→Pyr conn. prob. (B-02) | A-08 P→P synapses per pair | tester gate fails |
|---|---|---|---|---|---|---|---|---|---|
| Hp1 | grown | – | – | – | – | 360.6 | 0.1179 | 1.72 | none |
| Hp1 | 1 | 36 | 137 | 134.3 | 4.2 % | 241.1 | 0.1156 | 1.68 | none |
| Hp1 | 2 | 40 | 135 | 132.3 | 4.1 % | 243.0 | 0.1154 | 1.69 | none |
| Hp1 | 3 | 30 | 135 | 132.3 | 4.1 % | 243.0 | 0.1160 | 1.68 | none |
| Hp2 | grown | – | – | – | – | 449.8 | 0.1368 | 1.83 | none |
| Hp2 | 1 | 120 | 405 | 396.9 | 10.0 % | 240.1 | 0.1294 | 1.74 | none |
| Hp2 | 2 | 105 | 405 | 396.9 | 10.0 % | 240.1 | 0.1304 | 1.72 | none |
| Hp2 | 3 | 109 | 408 | 399.8 | 10.0 % | 240.1 | 0.1301 | 1.73 | none |
| Hp3 | grown | – | – | – | – | 551.7 | 0.1224 | 1.77 | none |
| Hp3 | 1 | 114 | 486 | 476.3 | 13.8 % | 240.1 | 0.1154 | 1.61 | none |
| Hp3 | 2 | 105 | 478 | 468.4 | 13.6 % | 243.0 | 0.1160 | 1.61 | none |
| Hp3 | 3 | 100 | 484 | 474.3 | 13.8 % | 241.1 | 0.1163 | 1.60 | none |

- The tester (main, `--format nes --cell-types`) scored both the grown and the balanced versions. No gate fails in any version, and CAP-03b leaves every A gate passing.
- **Tester copies** delete the removed receptors, because io_nes counts a W = 0 receptor as a contact.
- **NES copies** (`o1.nes_balanced_copy`) set W = 0 and STDP = 0 on the removed pairs' AMPA and NMDA receptors. Every other receptor is checked unchanged. R0 limits apply: there is no prune route, and a weight-0 pair revives under STDP. The patch must therefore be applied to a copy of the weight-1 model before every load.
