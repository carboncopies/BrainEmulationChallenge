import json, re, sys
d = json.load(open(sys.argv[1])); out = sys.argv[2]
byid = lambda L, i: next((x for x in L if x['id'] == i), None)
pr = d['proposedRoadmap']
circ = []
for c in d['circuits']:
    i = c['id']; r = byid(d['circuitResearch'], i); g = byid(d['structureGaps'], i); ds = byid(d['circuitDossiers'], i)
    axes = []
    for a in c['axes']:
        m = re.match(r'(.*?) · r(\d+)$', a)
        axes.append({'axis': m.group(1), 'rung': int(m.group(2))} if m else {'axis': a, 'rung': None})
    key = 'c%d' % i
    hand = [{'path': p['title'], 'node': n['key'], 'title': n['title'], 'adds': n.get('adds'), 'test': n.get('test'), 'exports': n.get('exports')}
            for p in d['extensionPaths'] for n in p['nodes'] if key in n.get('parents', [])]
    blocks = [{'block': b['id'], 'title': b['title'], 'incomingState': b['protagonist']['incomingState'], 'outgoingState': b['protagonist']['outgoingState']}
              for b in pr['blocks'] if any(re.search(r'\bc%d\b' % i, x) for x in b.get('inherits', []))]
    circ.append({
        'id': i, 'name': c['name'], 'family': c['family'], 'axes': axes,
        'axis': axes[0]['axis'], 'rung': axes[0]['rung'],
        'parents': c['parents'], 'children': [x['id'] for x in d['circuits'] if i in x['parents']],
        'description': {'neural': c.get('neural'), 'circuit': c.get('circuit'), 'novel': c.get('novel'),
                        'research_summary': r and r.get('summary')},
        'success_criteria': {
            'identifying_feature': g and g.get('feature'), 'identifying_data': g and g.get('data'),
            'why_structure_is_not_enough': g and g.get('why'), 'falsifier': g and g.get('falsifier'), 'lesson': g and g.get('lesson'),
            'scoring': ds and ds.get('scoring'), 'proposed_evaluation': r and r.get('proposedEvaluation'),
            'optimizer_plan': r and r.get('optimizerPlan')},
        'build': ds and ds.get('build'), 'qa_notes': ds and ds.get('qaNotes'), 'baseline_notes': ds and ds.get('baselineNotes'),
        'readiness_note': r and r.get('readiness'),
        'papers': [{k: p.get(k) for k in ('title', 'authors', 'year', 'doi', 'url', 'evidenceType', 'parameters', 'evaluation', 'limitations', 'codeUrl', 'accessedOn')} for p in (r or {}).get('papers', [])],
        'state_handed_on': {'extension_path_nodes': hand, 'roadmap_blocks_inheriting': blocks},
    })
res = {
    'source': 'Circuit Atlas, https://carboncopies.org/Atlas/, local copy atlas_2026-12-11.html (embedded JS data; extracted without running the page)',
    'extracted': '2026-12-11',
    'families': d['groups'],
    'circuits': circ,
    'proposed_circuits': {
        'note': 'The page tab "Proposed circuits 9" = proposedRoadmap: 3 acts, 9 paths (capability map), 60 blocks, 64 edges. Each edge label is the state handed to the next block.',
        'disclaimer': pr['disclaimer'], 'acts': pr['acts'], 'paths': pr['paths'], 'blocks': pr['blocks'], 'edges': pr['edges']},
    'proposed_directions_v1': {'note': 'Older 9 "next threads" with node-level adds/test/exports (extensionPaths); same 9 titles as nextThreads.',
                               'paths': d['extensionPaths'], 'next_threads': d['nextThreads']},
    'dossier_handoff_checklist': d['dossierHandoff'],
}
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
print(len(circ), sum(len(c['state_handed_on']['extension_path_nodes']) + len(c['state_handed_on']['roadmap_blocks_inheriting']) for c in circ))
