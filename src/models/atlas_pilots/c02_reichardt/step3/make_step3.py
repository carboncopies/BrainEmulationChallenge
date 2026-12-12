"""Writes STEP1_ASSUMPTIONS_c02_v1.{json,md} and profile_c02.json (PROTOCOL step 3).
Written after the runs (PREREG referenced the file; its content was in PREREG.md,
PREREG_design.md and DEVIATIONS.md before any sim; nothing here is new)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
P = "provisional-assumed-by-us"
def E(id, title, v, role, src, reason, tester=None, note=None, status=P):
    return dict(id=id, title=title, value_or_rule=v, role=role, status=status,
                source=src, reason=reason, tester=tester, note=note)
FS = "c00_shared/fscore_curve.py + c02_reichardt/criteria.json"
entries = [
 E("RD-GEN-01", "model class", "LIFC point neurons (NES master dee7ee406, ExpEulerCm, ResetMethod Onset, refractory 2 ms, AHP/ADP off); per-pair onset delay; threshold coincidence node",
   "declaration", "Atlas id 2 scoring model class 'Point with per-edge delay and multiplicative node'; NES source", "Stamp build; the node is a threshold unit, not a multiplier (see RD-F-02 caveat)."),
 E("RD-GEN-02", "build mode", "stamp: OnsetDelay_ms per (arm, detector) pair via SetLIFCAbstractedFunctional; builds R, L, S, N, N2, R12 side by side in one network per seed",
   "declaration", "Atlas id 2 build.modeKind stamp; PROTOCOL step 4", "Structure is not under test."),
 E("RD-GEN-03", "detector cell", "Vrest -70, Vth -50, Vreset -55 mV, R 25 MOhm, C 100 pF (tau_m 2.5 ms)",
   "declaration", "PREREG_design.md; DEVIATIONS D1 (PREREG listed R 100 MOhm)", "tau_m sets the coincidence window; 10 ms made it a knife edge in G."),
 E("RD-GEN-04", "receptor", "AMPA E 0 mV, rise 0.5 ms, decay 3 ms; arm G 13.75 nS per pair (R, L, S, R12); G_N 28 nS (N, N2); noise 4 x 100 Hz Poisson x 2 nS, 3 ms dead time, per detector cell",
   "declaration", "PREREG_design.md (stand-in scans)", "G just above the two-EPSP firing edge (13.25 nS) and well below one-arm firing (27 nS)."),
 E("RD-GEN-05", "fatigue", "FatigueThreshold 0 (off)", "declaration", "PREREG.md; LEARNINGS Dec 8 (300-spike cap)",
   "1,350 trials per run would hit the cap."),
 E("RD-GEN-06", "NES receptor merge", "receptors merged per (source, target) pair; median OnsetDelay per pair; summed g capped at g_peak per pair",
   "declaration", "NES Neuron.cpp:84-104, 150-157 (read 2026-12-12)", "Each arm must be its own source neuron to keep its own delay."),
 E("RD-S-01", "delay asymmetry stamped", "R: A 9 ms, B 1 ms (d = 8); R12: A 13 ms (d = 12, held out); L mirror; S both 1 ms",
   "gate", "Atlas id 2 build.pathwayTarget 'delay difference must land in coincidence window'", "The pathway target is a delay, not a synapse count.",
   tester={"metric": "NES GetConnectome / run_meta.json receptors", "check": "per-pair delay equals stamped value"},
   note="Checked from run_meta.json (stamped list) and from the smoke sim first-spike times (NES vs stand-in within 0.1 ms). Not a realism-tester metric."),
 E("RD-F-01", "C1 signed-delay tuning", "R peak in [6,10]; null side (dt<=0) < 10 % of peak; null <= max single arm + 2 SE; peak >= 0.5; (a),(b) on each seed",
   "gate", "Atlas id 2 success criteria; PREREG C1", "Atlas: tuning only alive on one side of 0.", tester={"scorer": FS, "criteria": ["C1a_peak", "C1b_null_lt10pc", "C1c_null_le_single", "C1d_responsive"]}),
 E("RD-F-02", "C2 non-additivity (declared margin)", "X(peak) >= 0.5 and r(peak) >= 2 P(peak); X(dt) <= 0.10 for dt <= -2; P = rA + rB - r0",
   "gate", "Atlas proposal (excess over linear summation); PREREG C2", "Count-based; trivially met when single arms are silent (stated).",
   tester={"scorer": FS, "criteria": ["C2a_pref_excess", "C2b_null_no_excess"]}, note="Multiplicative fit reported, not gated: analysis/mult_fit.json."),
 E("RD-F-03", "C3(b) held-out delay", "R12 peak in [10,14], null < 10 %, C2a", "gate", "Atlas proposal; PREREG C3", "d = 12 never used in design.",
   tester={"scorer": FS, "criteria": ["C3b_a_peak", "C3b_b_null_lt10pc", "C3b_excess"]}),
 E("RD-F-04", "C3(c-e) spatial separation, reverse-phi, filter ablation", "NOT TESTED", "report", "PREREG C3", "Not applicable at rung 1 (no positions, no ON/OFF, no filter stage).", status="OPEN"),
 E("RD-F-05", "C4(a) symmetric falsifier S", "S responds on both sides (R_S(+-2) >= 0.5 peak) and fails C1b", "gate", "Atlas falsifier 'symmetric coincidence'; PREREG C4a", "",
   tester={"scorer": FS, "criteria": ["C4a_S_both_sides", "C4a_S_fails_C1b"]}),
 E("RD-F-06", "C4(b) linear-sum falsifier N (as preregistered)", "one LIFC cell, each arm suprathreshold; |X_N| <= 0.25 for |dt| >= 4 and N fails C2a", "gate", "Atlas falsifier 'simple sum'; PREREG C4b",
   "Kept and scored literally although the stand-in showed it is not linear (DEVIATIONS D2).", tester={"scorer": FS, "criteria": ["C4b_N_linear_holds", "C4b_N_fails_C2a"]}),
 E("RD-F-07", "D2 linear-sum falsifier N2 (deviation)", "two independent cells, one per arm, summed; |X| <= 0.25 all dt; fails C2a", "gate", "DEVIATIONS D2 (before any sim)", "A sum of two channels is linear by construction.",
   tester={"scorer": FS, "criteria": ["D2_N2_linear_holds", "D2_N2_fails_C2a"]}),
 E("RD-F-08", "C5 mirror + opponent (optional)", "L peak in [-10,-6], dt >= 0 < 10 %; DSI(+8) >= 0.8, DSI(-8) <= -0.8", "report", "Atlas item 5; PREREG C5", "Optional.",
   tester={"scorer": FS, "criteria": ["C5_L_peak", "C5_L_null_lt10pc", "C5_DSI_plus8", "C5_DSI_minus8"]}),
 E("RD-P-01", "trial protocol", "dt -20..+20 ms x 30 reps, 30 A-only, 30 B-only, 60 blank per seed; 120 ms spacing; jitter sd 1 ms; window [15,105] ms; 3 seeds; dt 0.1 ms", "declaration",
   "PREREG.md; DEVIATIONS D3", "Same window for paired, single and blank so the count-sum prediction is valid."),
 E("RD-P-02", "baseline activity", "PREREG asked for a small nonzero blank rate; design gives 0 / 180 blank trials", "report", "PREREG.md protocol; PREREG_design Q4",
   "Noise kept weak because it broadens tuning; consequence: C2 is a weak test (RESULT.md).", status="OPEN"),
]
A = dict(name="STEP1_ASSUMPTIONS_c02", version="v1", date="2026-12-12", circuit="Atlas #02 Reichardt detector (stamp)",
         status_values=["decided-by-reviewer", P, "OPEN"], role_values=["gate", "report", "declaration", "compensation"],
         note="Draft by the c02 worker; no reviewer has seen it, so every entry is provisional or open. Values were fixed in PREREG.md / PREREG_design.md / DEVIATIONS.md before the first sim; this file collects them.",
         changelog=["v1 2026-12-12: first version, written after the runs from the pre-sim files; no value changed."],
         entries=entries)
json.dump(A, open(f"{H}/STEP1_ASSUMPTIONS_c02_v1.json", "w"), indent=1)
md = ["# STEP1_ASSUMPTIONS_c02 v1 (Atlas #02 Reichardt)", "", A["note"], "",
      "| id | title | value or rule | role | status | source |", "|---|---|---|---|---|---|"]
for e in entries:
    md.append("| %s | %s | %s | %s | %s | %s |" % (e["id"], e["title"], e["value_or_rule"], e["role"], e["status"], e["source"]))
md += ["", "Changelog: " + A["changelog"][0], ""]
open(f"{H}/STEP1_ASSUMPTIONS_c02_v1.md", "w").write("\n".join(md))

prof = dict(
 name="reichardt",
 description="Atlas #02 Reichardt detector (stamp build). No tissue statistics are gated: the circuit is a designed rung-1 abstraction, so the literature list carries the Atlas papers as analogy sources only and the tester has nothing structural to check. Functional gates are in STEP1_ASSUMPTIONS_c02_v1.json, scored by c00_shared/fscore_curve.py (on fscore.py) with c02_reichardt/criteria.json.",
 species="n/a (designed circuit; analogy: Drosophila T4/T5)", tissue="n/a",
 type_map={"excitatory": "detector", "input": "arm", "noise": "noise_source"},
 defaults={"tolerance_rel": 0.5, "sd_k": 2.0},
 comments={"regions": "per seed: 2 arm inputs, 7 detector cells (R, L, S, N, N2a, N2b, R12), 28 noise sources = 37 neurons, 40 receptors"},
 literature=[
  {"ref": "Haag, Arenz, Serbe, Gabbiani, Borst 2016 eLife 5:e17421 doi:10.7554/eLife.17421",
   "used_for": "falsifier framing: preferred enhancement / null suppression relative to linear prediction",
   "values": "model step 10 ms; high-pass 250 ms + 10 % DC; delayed-arm low-pass 250 ms; gains 5, 5, 10",
   "verified": False, "how": "copied from Atlas circuits.json id 2 paper card; paper not opened; no value used in any gate"},
  {"ref": "Wienecke, Leong, Clandinin 2018 Neuron 99:680 doi:10.1016/j.neuron.2018.07.005",
   "used_for": "linear-summation alternative (the N/N2 falsifier)",
   "values": "DSI; linear-prediction mismatch; imaging ~15 Hz",
   "verified": False, "how": "copied from Atlas paper card; paper not opened; no value used in any gate"}],
 parameters=[
  {"name": "LIFC update and reset", "value": "ExpEulerCm; ResetMethod Onset; refractory 2 ms; FatigueThreshold set 0", "source": "NES master dee7ee406 LIFCNeuron.cpp", "verified": True, "how": "read in source 2026-12-12; NES vs stand-in counts agree 98.5-98.7 % per seed"},
  {"name": "receptor merge and delay", "value": "merge per (src,dst) pair; median OnsetDelay; g = min(g_peak, w g_peak sum kernel)", "source": "NES Neuron.cpp:84-104, 150-157; Receptor.cpp", "verified": True, "how": "read in source; first-spike times NES vs stand-in within 0.1 ms"},
  {"name": "AMPA kinetics", "value": "rise 0.5 ms, decay 3 ms, E 0 mV", "source": "pong_handwired.py / NES LIFCReceptorPars", "verified": True, "how": "read in source"},
  {"name": "detector cell R/C", "value": "R 25 MOhm, C 100 pF", "source": "design value (DEVIATIONS D1)", "verified": True, "how": "set by us; checked in run_meta.json"},
  {"name": "stamped delays", "value": "R 9/1, L 1/9, S 1/1, N 9/1, R12 13/1 ms", "source": "design (SPEC_02, d = 8; held-out d = 12)", "verified": True, "how": "run_meta.json receptors list; arm input times exact in smoke sim"},
  {"name": "fly T4/T5 delay and time constants", "value": "not used", "source": "Atlas paper cards", "verified": False, "how": "rung 1 does not map ms values to the fly; stated"}])
json.dump(prof, open(f"{H}/profile_c02.json", "w"), indent=1)
print("ok", len(entries))
