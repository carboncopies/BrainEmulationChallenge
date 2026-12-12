"""Writes STEP1_ASSUMPTIONS_c03_v1.{json,md} and profile_c03.json (PROTOCOL step 3).
Written after the runs from PREREG.md, PREREG_design.md, design.json and DEVIATIONS.md,
all fixed before the first sim (15:36:42Z). Nothing here is new."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
P = "provisional-assumed-by-us"
def E(id, title, v, role, src, reason, tester=None, note=None, status=P):
    return dict(id=id, title=title, value_or_rule=v, role=role, status=status,
                source=src, reason=reason, tester=tester, note=note)
FS = "c00_shared/fscore_curve.py (131b086d6bc8) + c03_barlow_levick/criteria.json (cdcbb109353c)"
entries = [
 E("BL-GEN-01", "model class", "LIFC point neurons (NES master dee7ee406, ExpEulerCm, ResetMethod Onset, refractory 2 ms, AHP/ADP off); stamped per-pair onset delays; NO cable",
   "declaration", "Atlas id 3 build.mode 'stamp only - same as #2'; Atlas scoring.falsifier; John 2026-12-12 decision",
   "This is the surrogate the Atlas names as the falsifier ('point neuron with inhibitory synapse + delay (hard coded)'). The strict modelClass 'Passive multicompartmental cable' is not available in NES."),
 E("BL-GEN-02", "build mode", "stamp; builds V, V12, Vh, E0, ARR (U1+U2), Vc, V12c, ARRc side by side in one network per seed; shared arms A, B, C and interneurons IN_B, IN_C",
   "declaration", "PREREG.md builds; DEVIATIONS D1", "Same inputs for every build (c02 F12)."),
 E("BL-GEN-03", "output and interneuron cell", "Vrest -70, Vth -50, Vreset -55 mV, R 25 MOhm, C 100 pF (tau_m 2.5 ms)",
   "declaration", "inherited from c02 (D1 there); design.json", "Unchanged from #02 so the only new element is the inhibitory arm."),
 E("BL-GEN-04", "AMPA receptor", "rise 0.5 ms, decay 3 ms, E 0 mV; G_E (A -> output) 28 nS; G_IN (arm -> IN) 30 nS; onset delays dE = dIN = 1 ms",
   "declaration", "design.json; offline/scan1.py, scan3.py", "G_E fires the output on ~1.9 spikes/flash; G_IN fires IN once per flash (51/51 smoke, 1320/1320 full)."),
 E("BL-GEN-05", "GABA_A receptor", "rise 0.5 ms, decay 10 ms, E_GABA -75 mV; G_I 40 nS (V, V12, Vc, V12c, U1, U2); G_MOD 15 nS (Vh)",
   "declaration", "design.json; offline/scan2.py (G_I x E_GABA grid); PREREG 'E_GABA in [-80,-70]'", "Smallest G_I with a full veto at the band centre; G_MOD by the PREREG rule (null-band rate ~0.5)."),
 E("BL-GEN-06", "stamped inhibitory delays", "IN -> output GABA onset: dI8 6 ms (V, Vh, ARR), dI12 10 ms (V12), dIc 3 ms (Vc, ARRc), dI12c 7 ms (V12c); D_eff = IN latency 2.96 + dI - 1",
   "declaration", "design.json; DEVIATIONS D1 (dIc rule)", "The delay is an edge parameter: exactly what the strict Atlas build forbids."),
 E("BL-GEN-07", "Dale's law", "B and C are excitatory; inhibition reaches the output only through interneurons IN_B, IN_C", "declaration", "PREREG.md", "No cell releases both transmitters."),
 E("BL-GEN-08", "NES receptor merge", "merge per (source, target, neurotransmitter); median OnsetDelay per group; g = min(g_peak sum, w g_peak sum g_norm); per-receptor reversal potential",
   "declaration", "NES LIFCNeuron.cpp:396-403, Neuron.cpp:58 (read 2026-12-12)", "One source per stamped delay."),
 E("BL-GEN-09", "fatigue", "FatigueThreshold 0 (off)", "declaration", "c02; LEARNINGS Dec 8", "1,500 trials per seed."),
 E("BL-F-01", "C1 directional veto (V)", "(a) R_pref >= 0.5 and mean pref >= 0.8 rA; (b) r <= 0.10 R_pref on [-10,-7]; (c) rate <= 0.10 on [-10,-7]; (d) DSI(+-8) >= 0.8; (e) rB, blank <= 0.05; (f) b-d per seed",
   "gate", "Atlas id 3 build.pathwayTarget 'veto not just modulate'; PREREG C1", "",
   tester={"scorer": FS, "criteria": ["C1a_pref_responsive", "C1a_pref_unvetoed", "C1b_veto_band", "C1c_veto_not_modulate", "C1d_dsi8", "C1e_B_silent"]}),
 E("BL-F-02", "C2 speed regimes", "veto set, fast/slow edges, high- and low-speed failure", "report", "Atlas proposal 'low/high-speed failure regimes'; PREREG C2", "",
   tester={"script": "analysis/speed.py", "output": "runs/speed.json"}),
 E("BL-F-03", "C3 held-out delay (V12)", "r <= 0.10 R_pref and rate <= 0.10 on [-14,-11]; r(-8) >= 0.5 R_pref", "gate", "PREREG C3", "dI12 never used in design.",
   tester={"scorer": FS, "criteria": ["C3_V12_veto_band", "C3_V12_not_modulate", "C3_V12_moved"]}),
 E("BL-F-04", "C4 interrupted null motion (ARR)", "(a) arr_null <= 0.10 arr_pref; (b) arr_null_int >= 0.8 ARR(A)", "gate", "Atlas proposal 'null-motion interruptions'; Barlow & Levick 1965 sequential stimulation; PREREG C4", "",
   tester={"scorer": FS, "criteria": ["C4a_arr_null_vetoed", "C4b_arr_veto_local"]}),
 E("BL-F-05", "C5 controls must fail", "E0 fails C1b; Vh fails C1c; scorer discriminates", "gate", "PREREG C5", "",
   tester={"scorer": FS, "criteria": ["C5a_E0_fails_C1b", "C5a_E0_null_ge_08rA", "C5b_Vh_fails_C1c"]}),
 E("BL-F-06", "D1 veto-centred builds", "C1, C3, C4 scored on Vc, V12c, ARRc", "gate", "DEVIATIONS D1 (before any sim)", "Preregistered band edge predicted to leak; builds V/V12/ARR kept and scored literally.",
   tester={"scorer": FS, "criteria": ["D1_*"]}),
 E("BL-F-07", "C6 Vm point-neuron signature", "IPSP latency shifts by the stamped delay; rise and amplitude unchanged (0.1 ms, 5 %)", "report", "Atlas scoring.expected 'dendritic low pass'; PREREG C6", "Documents that the build is the falsifier.",
   tester={"script": "analysis/vm_nes.py", "output": "analysis/vm_nes.json"}),
 E("BL-F-08", "Criterion 2 (cable, strict)", "7 items: latency vs distance, attenuation vs distance, branch low-pass, length/diameter interventions, joint Rm/Ri/Cm fit with no free delay, shunt location, multi-site dendritic Vm",
   "report", "Atlas id 3 identifying_data, falsifier, optimizer_plan; PREREG Criterion 2", "NES LIFC is single-compartment.", status="OPEN"),
 E("BL-P-01", "trial protocol", "dt -20..+20 x 30; 30 A, B, C-only; 60 blank; 4 array conditions x 30; 120 ms trials; jitter sd 1 ms; window [15,105] ms; 3 seeds; dt 0.1 ms",
   "declaration", "PREREG.md; protocol.py (607cabc9c523)", ""),
 E("BL-P-02", "background noise", "4 x 100 Hz Poisson x 2 nS AMPA, 3 ms dead time, per output cell; none on interneurons; off in the Vm sim", "declaration", "PREREG.md; c02", "Blank rate is 0/180 (as c02; weak noise).", status="OPEN"),
]
A = dict(name="STEP1_ASSUMPTIONS_c03", version="v1", date="2026-12-12", circuit="Atlas #03 Barlow-Levick detector, point-neuron surrogate (stamp)",
         status_values=["decided-by-reviewer", P, "OPEN"], role_values=["gate", "report", "declaration", "compensation"],
         note="Draft by the c03 worker; no reviewer has seen it, so every entry is provisional or open. Values were fixed in PREREG.md / PREREG_design.md / design.json / DEVIATIONS.md before the first sim; this file collects them.",
         changelog=["v1 2026-12-12: first version, written after the runs from the pre-sim files; no value changed."],
         entries=entries)
json.dump(A, open(f"{H}/STEP1_ASSUMPTIONS_c03_v1.json", "w"), indent=1)
md = ["# STEP1_ASSUMPTIONS_c03 v1 (Atlas #03 Barlow-Levick, point-neuron surrogate)", "", A["note"], "",
      "| id | title | value or rule | role | status | source |", "|---|---|---|---|---|---|"]
for e in entries:
    md.append("| %s | %s | %s | %s | %s | %s |" % (e["id"], e["title"], e["value_or_rule"], e["role"], e["status"], e["source"]))
md += ["", "Changelog: " + A["changelog"][0], ""]
open(f"{H}/STEP1_ASSUMPTIONS_c03_v1.md", "w").write("\n".join(md))

prof = dict(
 name="barlow_levick_surrogate",
 description="Atlas #03 Barlow-Levick detector, point-neuron surrogate (stamp build, no cable). Functional profile only: no tissue statistics are gated and the Atlas structural metric (branch Vm, latency/attenuation vs distance) cannot be computed on single-compartment cells. Functional gates are in STEP1_ASSUMPTIONS_c03_v1.json, scored by c00_shared/fscore_curve.py (on fscore.py) with c03_barlow_levick/criteria.json.",
 species="n/a (designed circuit; analogy: rabbit retina DS ganglion cell)", tissue="n/a",
 type_map={"excitatory": "output", "inhibitory": "interneuron", "input": "arm", "noise": "noise_source"},
 defaults={"tolerance_rel": 0.5, "sd_k": 2.0},
 comments={"regions": "per seed: 3 arms, 2 interneurons, 10 output cells (V, V12, Vh, E0, ARR U1/U2, Vc, V12c, ARRc U1/U2), 40 noise sources = 55 neurons, 61 receptors",
           "atlas_metricType": "Structural (Vm, EM released) - not computable here; see RESULT.md cable-only list"},
 literature=[
  {"ref": "Barlow & Levick 1965 J Physiol 178:477 doi:10.1113/jphysiol.1965.sp007638",
   "used_for": "null-direction veto mechanism; interrupted/sequential stimulation design of C4",
   "values": "slit separation 6-24 arcmin; ~5 deg/s vs 0.7 deg/s",
   "verified": False, "how": "copied from Atlas circuits.json id 3 paper card; paper not opened; no value used in any gate (ms values not mapped to retina)"}],
 parameters=[
  {"name": "LIFC update and reset", "value": "ExpEulerCm; ResetMethod Onset; refractory 2 ms; FatigueThreshold 0", "source": "NES master dee7ee406 LIFCNeuron.cpp", "verified": True, "how": "read in source; NES vs stand-in counts agree 98.2-98.3 % per seed (12,000 cells each)"},
  {"name": "receptor merge, delay and reversal", "value": "merge per (src,dst,transmitter); median OnsetDelay; own E per receptor", "source": "NES LIFCNeuron.cpp:396-403, Neuron.cpp:58", "verified": True, "how": "read in source; Vm sim IPSP latency shift exactly 4.00 ms; first-spike times NES vs stand-in within 0.1 ms"},
  {"name": "AMPA kinetics", "value": "rise 0.5 ms, decay 3 ms, E 0 mV", "source": "NES LIFCReceptorPars / c02", "verified": True, "how": "read in source"},
  {"name": "GABA_A kinetics and E", "value": "rise 0.5 ms, decay 10 ms, E -75 mV", "source": "design.json (Netmorph default kinetics; E design value)", "verified": True, "how": "set by us; NES Vm IPSP -2.236 mV, rise 2.1 ms equals stand-in prediction"},
  {"name": "cell R/C", "value": "R 25 MOhm, C 100 pF", "source": "design value (c02 D1)", "verified": True, "how": "set by us; run_meta.json"},
  {"name": "stamped delays", "value": "dE 1, dIN 1, dI 6/10/3/7 ms", "source": "design.json", "verified": True, "how": "run_meta.json receptors list; Vm latency 9.36/13.36/6.36/10.36 ms"},
  {"name": "retinal Rm, Ri, Cm, branch geometry, E_GABA", "value": "not used", "source": "none", "verified": False, "how": "needed only for the strict cable build (RESULT.md cable-only list)"}])
json.dump(prof, open(f"{H}/profile_c03.json", "w"), indent=1)
print("ok", len(entries))
