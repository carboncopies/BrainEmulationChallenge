#!/usr/bin/env python3
"""Renders STEP1_ASSUMPTIONS_v4.md from STEP1_ASSUMPTIONS_v4.json (the JSON is the source of truth)."""
import json
D = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/randal_dec6/'
d = json.load(open(D + 'STEP1_ASSUMPTIONS_v4.json'))
L = ['# Step 1: assumptions and targets, %s (%s)' % (d['version'], d['date']), '',
     'Draft written by John\'s AI, not sent. Human-readable copy of `STEP1_ASSUMPTIONS_v4.json`; if the two differ, the JSON wins. Rendered by `rescore/render_step1_v4.py`. v1, v2 and v3 are kept unchanged; the v3 → v4 changelog is at the end.',
     'Source of Randal\'s decisions: `%s`. This file replaces the Q1–Q5 answers we assumed on Nov 26.' % d['based_on'], '',
     '**Status:**',
     '- **decided-by-Randal**: decided by Randal; the date (Dec 6, Dec 7 or Dec 11) is in the source column.', '- **decided-by-Randal-provisional**: approved by Randal as provisional (Dec 15).',
     '- **provisional-assumed-by-us**: our own choice, to be confirmed.',
     '- **OPEN**: not decided. Nothing may be built on it without labelling the result provisional.', '',
     '**Role:**',
     '- **gate**: scored once in step 4 and must pass.',
     '- **report**: shown, not gated.',
     '- **declaration**: a design choice.',
     '- **compensation**: a declared scaling compensation.',
     '- **process**: how we work.', '',
     '"Value OPEN" means the rule is decided but its number is not.', '', '**Approval (v4):** every entry changed in v4 carries an approval label at the end of its status column: **Randal provisional (2026-12-15)** or **John\'s proposal, not approved**; mixed entries say which part is which.', '',
     '**Tester:** entries with a tester measure are evaluated by `realism_tester.py --step1 STEP1_ASSUMPTIONS_v4.json`. The tester takes every band, threshold, tolerance and statistic from this file and sets none itself. A gate gives PASS/FAIL; a report entry gives values only. A gate the tester cannot evaluate is listed with the reason.', '']
import collections
c = collections.Counter(e['status'] for e in d['entries'])
L.append('**%d entries.** %d decided by Randal, %d approved by Randal as provisional, %d ours (provisional), %d OPEN.' % (len(d['entries']), c['decided-by-Randal'], c['decided-by-Randal-provisional'], c['provisional-assumed-by-us'], c['OPEN']))
L.append('')
SECT = [('GEN', 'General declarations'), ('A-', 'Group A: scale-invariant'), ('B-', 'Group B: function-preserving'), ('C-', 'Group C: geometry-limited'),
        ('CAP', 'Structural limits'), ('RUN', 'Runaway activity'), ('REC', 'Recall reporting and engram'), ('DYN', 'Dynamics'), ('COMP', 'Declared compensations'), ('PROC', 'Process'), ('Q-', 'Questions still open to Randal')]
for pre, title in SECT:
    es = [e for e in d['entries'] if e['id'].startswith(pre)]
    L += ['## ' + title, '', '| id | item | value or rule | grp | role | species (fallback) | source | status |', '|---|---|---|---|---|---|---|---|']
    for e in es:
        st = e['status'] + ('; value OPEN' if e.get('value_status') == 'OPEN' else (('; ' + e['value_status']) if e.get('value_status') else ''))
        sp = e['species'] + (' (**fallback**)' if e['fallback'] else '')
        src = e['source'].get('type', '') + ': ' + (e['source'].get('ref') or '') + ((' (' + e['source']['date'] + ')') if e['source'].get('date') else '')
        if e.get('approval'): st += '. **Approval: ' + e['approval'] + '**'
        L.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (e['id'], e['title'], e['value_or_rule'].replace('|', '/'), e['group'], e['role'], sp, src.replace('|', '/'), st))
    def tdesc(e):
        out = []
        for t in e.get('tester') or []:
            b = ''
            if t['stat'] == 'frac_ge': b = '>= %g of items at >= %g' % (t['min_fraction'], t['threshold'])
            elif t.get('range') and t['range'][0] == t['range'][1] and t.get('tolerance_rel'): b = '%g ± %g %% (%g–%g)' % (t['range'][0], 100 * t['tolerance_rel'], t['range'][0] * (1 - t['tolerance_rel']), t['range'][0] * (1 + t['tolerance_rel']))
            elif t.get('range'): b = '%s–%s' % tuple(t['range']) + ((' ± %g %% tolerance' % (100 * t['tolerance_rel'])) if t.get('tolerance_rel') else '')
            rep = ', '.join(r if isinstance(r, str) else 'fraction >= %g' % r['frac_ge'] for r in t.get('report', []))
            out.append('`%s` %s %s%s%s' % (t['metric'], t['stat'], b, ('; ref ' + t['reference']) if t.get('reference') else '', ('; also reports ' + rep) if rep else ''))
        if e.get('tester_note'): out.append('not evaluated by the tester: ' + e['tester_note'])
        return ' | '.join(out)
    notes = [(e['id'], e.get('reason', ''), e.get('note', ''), e.get('working_assumption', ''), e.get('open_parts'), tdesc(e), e.get('stat'), e.get('tolerance')) for e in es]
    L.append('')
    for i, r, n, w, op, td, stt, tol in notes:
        if r or n or w or op or td:
            s = '- **%s.**' % i
            if stt: s += ' Statistic: ' + stt + '.'
            if tol: s += ' Tolerance: ' + tol + '.'
            if td: s += ' Tester: ' + td + '.'
            if r: s += ' Reason: ' + r
            if n: s += ' Note: ' + n
            if w: s += ' Working assumption: ' + w
            if op: s += ' Open parts: ' + '; '.join(op) + '.'
            L.append(s)
    for e in es:
        if e.get('scaling_table'):
            L += ['', '**%s: Int->Pyr D_synmax against B-05 at GABA weight 1 (H1 / H2 / H3; M for 0.15, E otherwise; autoassoc_plan/dscan_H*.log):**' % e['id'], '', '| D_IP | contacts per pyramid, mean | B-05 mean nS | B-05 p10 nS | Int->Pyr p | contacts per pair (A-09 2-12) | pairs > 12 | note |', '|---|---|---|---|---|---|---|---|']
            L += ['| %s | %s | %s | %s | %s | %s | %s | %s |' % (r['D_IP'], r['contacts_mean'], r['b05_mean_nS'], r['b05_p10_nS'], r['ip_p'], r['spp_mean'], r['pairs_gt12'], r['note']) for r in e['scaling_table']]
        if e.get('measurement_plan'):
            L += ['', '**Measurement plan for %s (not run; needs NES):**' % e['id']] + ['%d. %s' % (k + 1, x) for k, x in enumerate(e['measurement_plan'])]
    L.append('')
L += ['## Where earlier work mixed setting and evaluating (Randal\'s four items) and what we change', '', '| item | what we change |', '|---|---|']
L += ['| %s | %s |' % (m['item'], m['change']) for m in d['mixed_setting_and_evaluating']]
L += ['', '## Earlier work that rested on our own assumed answers: now provisional', '', '| work | rests on | status |', '|---|---|---|']
L += ['| %s | %s | %s |' % (p['work'], p['rests_on'], p['status']) for p in d['provisional_earlier_work']]
L.append('')
cl = d['changelog']
L += ['## Changelog v3 → v4 (2026-12-15)', '', 'Sources: Randal email 2026-12-15 (randal_dec15/RANDAL_REPLY_2026-12-15.txt, sections B and C) and autoassoc_plan/AUTOASSOC_PLAN_2026-12-15.md (approved by John, option A, 2026-12-15). Built by `rescore/make_step1_v4.py`.', '', '| id | change | approval |', '|---|---|---|']
L += ['| %s | %s | %s |' % (c['id'], c['change'], c['approval']) for c in cl['changes']]
L += ['', '**Not in v4 yet:** ' + cl['not_in_v4'], '', 'Earlier changelogs are kept in the JSON (changelog.v3_changelog) and in STEP1_ASSUMPTIONS_v3.md.', '']
open(D + 'STEP1_ASSUMPTIONS_v4.md', 'w').write('\n'.join(L))
print(len(L), 'lines')
