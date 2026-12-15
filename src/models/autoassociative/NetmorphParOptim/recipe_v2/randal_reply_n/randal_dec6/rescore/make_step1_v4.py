#!/usr/bin/env python3
"""Builds STEP1_ASSUMPTIONS_v4.json from v3 (kept unchanged) plus Randal's Dec 15 reply (sections B and C)
and John's proposals from autoassoc_plan/AUTOASSOC_PLAN_2026-12-15.md (John approved the plan, option A, 2026-12-15).
Draft by John's AI; not sent. Every entry touched here carries an 'approval' field with one of two labels:
  'Randal provisional (2026-12-15)'  or  "John's proposal, not approved"
(mixed entries say which part is which)."""
import json, copy
D = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/randal_dec6/'
v3 = json.load(open(D + 'STEP1_ASSUMPTIONS_v3.json'))
d = copy.deepcopy(v3)
DEC15 = 'Randal email 2026-12-15 (randal_dec15/RANDAL_REPLY_2026-12-15.txt)'
PLAN = 'autoassoc_plan/AUTOASSOC_PLAN_2026-12-15.md'
RP = 'Randal provisional (2026-12-15)'
JP = "John's proposal, not approved"

# numbers (sources in PLAN; dscan = autoassoc_plan/dscan_H*.log, offline candidate scan, E)
G_CONTACT_W1 = 0.8          # 10 receptors x 80 pS x weight 1
DIP = 0.40; DIP_FALLBACK = 0.45
LIF_RATIO = 2.45            # LIFtest.py: 58.8 nS max AMPA / 24 nS GABA per pyramid (our reading)
EMAX_EST = 240              # 2.45 x ~97 nS (B-05 mean predicted for H' at D_IP 0.40)

d['version'] = 'v4'
d['date'] = '2026-12-15'
d['based_on'] = v3['based_on'] + '; ' + DEC15 + ' sections B and C; John\'s proposals in ' + PLAN
d['supersedes'] = 'STEP1_ASSUMPTIONS_v3.json (2026-12-11), kept unchanged'
d['status_values'] = v3['status_values'] + ['decided-by-Randal-provisional']
d['approval_values'] = [RP, JP]
d['note'] = ("Draft written by John's AI; not sent. v4 adds an 'approval' field to every entry it changes: '" + RP + "' or '" + JP +
             "'. Entries v4 does not touch keep their v3 status. A new version is written for any change; this file is never edited in place to make a result pass.")

E = {e['id']: e for e in d['entries']}

# ---------------- B-05 and B-09: approved provisional (Randal Dec 15, B.1) ----------------
b05 = E['B-05']
b05['status'] = 'decided-by-Randal-provisional'
b05['value_status'] = 'band 84-140 nS and the 112 nS reference approved, provisional (Dec 15)'
b05['approval'] = RP
b05['source']['ref'] += '; ' + DEC15 + ' B.1: "B-05 and B-09: approved, provisional"'
b05['source']['date'] = '2026-12-15'
b05['note'] = (b05['note'].split(' All fail until COMP-09')[0] +
               ' All current nets fail. COMP-09 (v4) reaches the band through structure: GABA weight 1 (0.8 nS per contact) and Int->Pyr D_synmax 0.40 '
               '(E, offline candidate scan on H1-H3: mean 95-100 nS, p10 34-42 nS). The weight must be set after conversion and the model saved, '
               'because the tester reads conductance x weight from the stored model (conversion writes weight 0.2).')
b09 = E['B-09']
b09['status'] = 'decided-by-Randal-provisional'
b09['approval'] = RP
b09['source']['ref'] += '; ' + DEC15 + ' B.1: "B-09\'s 0.8 nS fits the BrainGenix platform paper\'s Table 2 (GABA_A 0.2-2 nS per synapse)"'
b09['source']['date'] = '2026-12-15'
b09['value_status'] = '0.8 nS approved, provisional (Dec 15)'

# ---------------- GEN-04: minimum engram approved provisional ----------------
g4 = E['GEN-04']
g4['value_status'] = 'K/N minimum 0.10 (13 cells) approved by Randal, provisional (Dec 15); c_min and p OPEN'
g4['approval'] = RP + ' for the K/N >= 0.10 minimum; c_min and p still OPEN'
g4['source']['ref'] += '; ' + DEC15 + ' B.3: GEN-04\'s minimum engram of K/N >= 0.10 (13 of 128 cells) approved as provisional'
g4['source']['date'] = '2026-12-15'
# status stays OPEN because c_min and p are open

# ---------------- COMP-09 rewritten (Randal's form) ----------------
comp09 = {
    'id': 'COMP-09',
    'title': 'inhibition per pyramidal cell reached through structure first (replaces the v3 per-contact scaling)',
    'value_or_rule': (
        'PeakConductance is set at conversion from the grown synapses (receptor count x conductance per receptor) and is not changed afterwards. '
        'After conversion, function is adjusted only through weights (0-1; 1 = maximum after early LTP; CAP-02 holds). The B-05 gate is reached in this order: '
        '(1) GABA weights set to 1 on all Int->Pyr and Int->Int receptor groups after conversion: %g nS per contact (10 x 80 pS x 1) = the B-09 reference, '
        'inside the platform paper\'s 0.2-2 nS; '
        '(2) more Int->Pyr contacts through growth: Int->Pyr D_synmax raised so that the mean contacts per connected Int->Pyr pair stays inside A-09\'s 2-12; '
        'recipe value D_IP %.2f (fallback %.2f); '
        '(3) only if (1) and (2) cannot reach the needed function: a declared profile change with its reason (a new B-09 range for the per-contact GABA conductance, '
        'reason: 18 interneurons in a 146-cell patch give fewer converging interneurons per pyramid than tissue), then the conductance set inside that range as a '
        'declared compensation. A structure-derived value changed in a model-file copy without this declaration is not allowed. '
        'Withdrawn: the v3 rule (PeakConductance x15.4 in a model-file copy, 2.47 nS per contact at weight 0.2).' % (G_CONTACT_W1, DIP, DIP_FALLBACK)),
    'group': 'B', 'role': 'compensation', 'species': 'n/a', 'fallback': False,
    'source': {'type': 'Randal decision (rule) + our proposal (D_IP value, implementation)',
               'ref': DEC15 + ' B.2 ("through structure first, and through a declared profile change if structure can\'t get there") and B.3 (COMP-09 in the new form approved, provisional); '
                      'D_IP value: ' + PLAN + ' section 1.2 and autoassoc_plan/dscan_H*.log',
               'date': '2026-12-15'},
    'reason': ('Keeps morphology and function tied: researchers given the data can estimate model parameters from EM images and recordings (Randal, Dec 15). '
               'Weight 1 alone gives 35-37 nS per pyramid on the H recipe (45.4 contacts x 0.8 nS), so more contacts are needed.'),
    'status': 'decided-by-Randal-provisional',
    'approval': RP + ' for the rule (structure first, declared profile change second); ' + JP + ' for D_IP 0.40 / 0.45, for reading A-09 as permission to exceed the old 0.15 team maximum, and for the implementation',
    'value_status': 'D_IP %.2f proposed by us (E); not yet grown' % DIP,
    'scaling_table': [
        {'D_IP': 0.15, 'contacts_mean': '47 / 47 / 44', 'b05_mean_nS': '35-37', 'b05_p10_nS': '13-14', 'ip_p': '0.79', 'spp_mean': '3.1-3.3', 'pairs_gt12': '0-1 %', 'note': 'as grown (M; reproduces the tester\'s 46.3 / 46.3 / 43.7)'},
        {'D_IP': 0.30, 'contacts_mean': '93 / 92 / 89', 'b05_mean_nS': '71-75', 'b05_p10_nS': '25-30', 'ip_p': '0.90-0.91', 'spp_mean': '5.5-5.7', 'pairs_gt12': '7-9 %', 'note': 'E'},
        {'D_IP': 0.35, 'contacts_mean': '109 / 108 / 104', 'b05_mean_nS': '83-87', 'b05_p10_nS': '32-36', 'ip_p': '0.92-0.93', 'spp_mean': '6.3-6.6', 'pairs_gt12': '11-12 %', 'note': 'E; H3 below 84'},
        {'D_IP': 0.40, 'contacts_mean': '125 / 123 / 118', 'b05_mean_nS': '95-100', 'b05_p10_nS': '34-42', 'ip_p': '0.94', 'spp_mean': '7.0-7.4', 'pairs_gt12': '15-17 %', 'note': 'E; proposed'},
        {'D_IP': 0.45, 'contacts_mean': '141 / 140 / 133', 'b05_mean_nS': '107-112', 'b05_p10_nS': '40-46', 'ip_p': '0.94-0.95', 'spp_mean': '7.8-8.3', 'pairs_gt12': '19-21 %', 'note': 'E; fallback'},
    ],
    'note': ('(a) The scan counts synapse candidates of the grown geometry at a larger D_synmax (E); lowering D_synmax was predictable to about 2 %, raising it is an '
             'extrapolation; growth R1 checks it. (b) D_IP 0.40 is above the 0.15 team maximum respected until Dec 8 (inhib_count): to be confirmed by Randal. '
             '(c) At weight 1 NES caps each receptor group at its peak (Neuron.cpp:155, g = min(g_peak_sum, w g_peak_sum sum-of-kernels)), so overlapping GABA '
             'events no longer add up within a pair; R2 measures whether the event still stops. (d) Implementation: weight set through the API on the loaded model, '
             'read back, then the model saved, so the tester scores the stored weight 1 (route to be confirmed on the new NES master, R0).'),
    'tester_note': 'scored through B-05 (g_in.pyramidal.from.interneuron on the saved weight-1 model) and A-09 (report, with the share of pairs > 12)',
}

# ---------------- CAP-03: value proposed (LIFtest balance) ----------------
cap03 = E['CAP-03']
cap03['value_or_rule'] = (
    'Per pyramidal cell, the summed excitatory AMPA conductance it could receive at weight 1 (sum of g_peak_sum over all its excitatory input pairs; NMDA reported, '
    'as in CAP-01) must not exceed E_max. Proposed value: E_max = %.2f x the recipe\'s B-05 mean (one network-wide value, fixed from the recipe before any encoding); '
    'for H\' (D_IP 0.40, B-05 mean about 97 nS, E) E_max is about %d nS. The per-cell ratio E_i / I_i is reported. Cells above E_max are brought under it by the '
    'balancing step CAP-03b. Second check, in simulation: with GABA on the event stops and blank / unrelated-cue trials show no runaway. '
    'Replaces the provisional 49.5 nS.' % (LIF_RATIO, EMAX_EST))
cap03['source'] = {'type': 'Randal decision (limit kept; derive the value with B-05) + our proposal (value)',
                   'ref': 'RANDAL_DOC_2026-12-06.md Q5; ' + DEC15 + ' B.2 ("treat B-05 and CAP-03 together") and B.5; value: ' + PLAN + ' section 1.4; '
                          'ratio from LIFtest.py (Randal, 2025-07-24), our reading: 3 interneurons x 10 x 80 pS x 20 supersynapses x weight 0.5 = 24 nS GABA; '
                          '7 inputs x 60 x 20 pS x 7 supersynapses = 58.8 nS max AMPA; 58.8 / 24 = 2.45',
                   'date': '2026-12-15'}
cap03['reason'] = ('The inhibition needed depends on the excitatory conductance on the pyramidal cells (Randal, Dec 15). LIFtest.py is the team\'s own hand-made balance '
                   'that recalls and stops, so its E/I ratio is a declared anchor rather than a tissue value.')
cap03['status'] = 'decided-by-Randal'
cap03['value_status'] = 'E_max = 2.45 x B-05 mean (about 240 nS for H\') proposed by us; not approved'
cap03['approval'] = 'Randal (Dec 6) for keeping a per-cell limit; ' + JP + ' for the value and the measure'
cap03['note'] = ('Grown H1-H3 at weight 1 (M, engram_j matrices, 0.98 nS per synapse): median 4-9 nS per pyramid, max 277-436 nS; above 49.5 nS: 18 / 23 / 19 cells '
                 'holding 41-51 % of all grown excitatory conductance; above 240 nS: 2 / 4 / 1 cells (1-10 %). The provisional 49.5 nS would remove about half of the '
                 'recurrent excitation. Alternative kept as a report column: a per-cell cap 2.45 x I_i (would cap low-inhibition cells near 86 nS).')
cap03['tester_note'] = ('not evaluated by the tester yet: g_exc.pyramidal on BEC main reads conductance x stored weight (0.2 after conversion), not the weight-1 '
                        'capacity; evaluated by our O-1 script from the NES model until the tester has a weight-1 option (tester MR candidate)')

cap03b = {
    'id': 'CAP-03b',
    'title': 'balancing step for excess excitatory input (declared stop-gap)',
    'value_or_rule': (
        'Applies to every pyramid whose weight-1 excitatory input exceeds E_max (CAP-03), after conversion and before any encoding, decided from structure alone '
        '(never from memories, cues or activity). Unit: whole pre->post pairs (NES merges receptors per pair). Selection: the cell\'s excitatory input pairs in a '
        'seeded random order (seed recorded), removed until the remaining input is <= E_max ("never over"). Removal: pruned through the API if the current NES '
        'offers a route, else pruned from a model-file copy, declared; weight 0 is not enough on its own because STDP is additive and clamped to [0, 1] '
        '(Neuron.cpp:188) and would raise it again, so weight 0 needs STDP blocked on that pair. The list (pre, post, synapses, nS removed) is saved with the model '
        'and named in the results note; the tester scores the network as grown and after balancing (B-02 p and A-08 reported both ways).'),
    'group': 'n/a', 'role': 'compensation', 'species': 'n/a', 'fallback': False,
    'source': {'type': 'Randal decision (principle) + our proposal (rule)',
               'ref': DEC15 + ' B.5 ("set some to weight 0 and keep STDP from strengthening them, or prune them explicitly through the API ... a declared balancing step '
                      'without an explicit mechanism, like the hand-made balance in LIFtest.py"); rule: ' + PLAN + ' section 2',
               'date': '2026-12-15'},
    'reason': ('Random selection is blind to function. Rejected: largest pairs first (removes the multi-synapse pairs that carry memories); most distal first '
               '(no axial coupling in NES, and NES merges per pair); memory-aware choice (a hidden COMP-01 search); uniform down-scaling (STDP undoes it).'),
    'status': 'provisional-assumed-by-us',
    'approval': 'Randal (Dec 15) for the principle; ' + JP + ' for the selection rule, the unit and the implementation',
    'note': 'Sensitivity: 3 random draws per network, spread reported (O-2). The step postpones neuron-class changes (Randal, Dec 15).',
    'tester_note': 'process step; its effect is visible in the as-grown vs balanced tester runs',
}

# ---------------- DYN-03 / DYN-04: guard that must never act ----------------
dyn03 = E['DYN-03']
dyn03['title'] = 'spiking-fatigue guard (LIFC FatigueThreshold): a safety guard that must never act in a valid run'
dyn03['value_or_rule'] = (
    'FatigueThreshold = 300, FatigueRecoveryTime_ms = 1000 in every pyramidal cell and interneuron (NES Netmorph-build defaults). Basis: model protection parameter. '
    'The mechanism has a rationale in the BrainGenix platform paper (sodium-channel availability, saturated Ca-activated K+ channels, pump depletion); the values 300 '
    'and 1 s have no measured basis, and we know of no CA3 data showing fatigue that ends reverberation. Role: safety guard against runaway activity; it must never act '
    'in a valid run (checked by DYN-04). Code rule (unchanged from v3): +1 per spike, falls linearly by 1 per 1000 ms, floor 0; above the threshold the cell cannot fire '
    'from synaptic input; forced spikes still fire and still count; 0 switches it off.')
dyn03['role'] = 'declaration'
dyn03['source']['ref'] += '; ' + DEC15 + ' B.4 ("declare it as a safety guard that must never act in a valid run, checked by the DYN-04 replay ... cite sources, or state that it\'s a model protection parameter")'
dyn03['source']['date'] = '2026-12-15'
dyn03['status'] = 'decided-by-Randal-provisional'
dyn03['approval'] = RP + ' for the role (guard that must never act) and the "model protection parameter" basis; ' + JP + ' for keeping the value 300 / 1000 ms'
dyn03['reason'] = ('Randal: an effect after about 75 s (300 spikes at 4 Hz) is too slow to matter, and "scaled-down model" is not a reason for a dynamics value. '
                   'Keeping the NES default as a guard that never acts leaves every valid run identical to one with the guard off (calib_g/plateau: spike-for-spike equal below the cap).')
dyn03['open_parts'] = ['Risk (Randal): theta-paced blocks add 30-50 counts per second per member (8 Hz x 4-6 spikes), reaching 300 in 6-10 s; a blocked cell stays blocked for '
                       'seconds and misses the next theta cycle. Options for Randal: (a) spaced volleys, not theta-paced (our default until he answers); (b) a protocol-specific '
                       'threshold set out of reach, declared as a model protection parameter; (c) guard off during encoding plus a separate offline runaway check. '
                       'Depends on his pending theta/ACh answer.']

dyn04 = E['DYN-04']
dyn04['title'] = 'proof that the fatigue guard never acted (replay) and trial spacing'
dyn04['value_or_rule'] = (
    'Every NES run, encoding included, gets an offline replay of the fatigue counter from the recorded spikes (interneurons and forced cue spikes included). '
    'Validity: no cell\'s replayed counter reaches the threshold at any of its spikes (replaces v3\'s "<= 200 at every trial onset", which let a cell reach the cap within '
    'a trial block). Planning margin: protocols are designed so the replayed maximum stays <= 150 (half the threshold). Spacing: inter-trial interval >= max(3 s, s_max x 1 s), '
    's_max measured in a pilot trial. If a protocol is split into several simulations (restarts), the replay follows the whole protocol, not each simulation (the counter '
    'resets at reload).')
dyn04['source']['ref'] += '; ' + DEC15 + ' B.4; rule: ' + PLAN + ' section 3'
dyn04['source']['date'] = '2026-12-15'
dyn04['status'] = 'provisional-assumed-by-us'
dyn04['approval'] = 'Randal (Dec 15) for "checked by the DYN-04 replay"; ' + JP + ' for the validity rule, the 150 margin and the spacing rule'
dyn04['note'] = ('The Dec 4-5 STDP encoding runs (180-380 volleys) may have crossed 300: replay them before any reuse. calib_g/plateau has the replay code.')

# ---------------- assemble ----------------
out = []
for e in d['entries']:
    if e['id'] == 'COMP-09': out.append(comp09); continue
    out.append(e)
    if e['id'] == 'CAP-03': out.append(cap03b)
d['entries'] = out

d['provisional_earlier_work'] = v3['provisional_earlier_work'] + [
    {'work': 'Dec 11 engram_j feasibility and the Dec 15 O-2 preview (autoassoc_plan/o2)',
     'rests_on': 'G_needed 19 nS measured at build-strength GABA (13.8 nS per pyramid on V2T140), not at COMP-09 strength (about 97 nS)',
     'status': 'preview; redo after R2 re-measures G_needed'},
    {'work': 'COMP-09 D_IP 0.40 table (autoassoc_plan/dscan_H*.log)',
     'rests_on': 'candidate-synapse count at a larger D_synmax on the grown H geometry (extrapolation)',
     'status': 'estimate; replaced by the R1 growths'},
]

ch = [
    {'id': 'B-05', 'change': 'band 84-140 nS (reference 112 nS) approved by Randal, provisional (Dec 15); note updated for the v4 COMP-09 route', 'approval': RP},
    {'id': 'B-09', 'change': '0.8 nS per contact approved by Randal, provisional (Dec 15)', 'approval': RP},
    {'id': 'GEN-04', 'change': 'K/N >= 0.10 (13 of 128) approved by Randal, provisional (Dec 15); c_min and p still OPEN', 'approval': RP},
    {'id': 'COMP-09', 'change': 'rewritten in Randal\'s form: GABA weight 1, then more Int->Pyr contacts through growth (D_IP 0.40, fallback 0.45), then a declared profile change only if needed; v3 PeakConductance scaling withdrawn',
     'approval': RP + ' (rule); ' + JP + ' (D_IP value, implementation)'},
    {'id': 'CAP-03', 'change': 'value proposed: E_max = 2.45 x B-05 mean (LIFtest.py balance), about 240 nS for H\'; measure defined (AMPA at weight 1); 49.5 nS retired', 'approval': JP + ' (value, measure)'},
    {'id': 'CAP-03b', 'change': 'new entry: declared balancing step, whole pairs in seeded random order, before encoding, pruning preferred', 'approval': 'Randal principle (Dec 15); ' + JP + ' (rule)'},
    {'id': 'DYN-03', 'change': 'restated as a safety guard that must never act; basis "model protection parameter"; theta risk and options a/b/c recorded', 'approval': RP + ' (role, basis); ' + JP + ' (value kept)'},
    {'id': 'DYN-04', 'change': 'validity rule now "never reaches the threshold at any spike" (was "<= 200 at trial onset"); planning margin 150; replay across restarts', 'approval': JP},
    {'id': 'status_values', 'change': 'new status decided-by-Randal-provisional; new field approval on every entry v4 changes', 'approval': 'n/a'},
    {'id': 'provisional_earlier_work', 'change': 'two rows added: engram_j / O-2 rest on build-strength G_needed; the D_IP table is an estimate', 'approval': 'n/a'},
]
d['changelog'] = {'from_version': 'v3', 'to_version': 'v4', 'changes': ch,
                  'not_in_v4': ('c_min and p (GEN-04) are still OPEN; the fatigue option for theta-paced protocols waits for Randal\'s theta/ACh answer; '
                                'the per-pathway delay report (Randal B.7) is not an entry yet (the tester will get it).'),
                  'v3_changelog': v3['changelog']}
json.dump(d, open(D + 'STEP1_ASSUMPTIONS_v4.json', 'w'), indent=1, ensure_ascii=False)
print('entries', len(d['entries']))
