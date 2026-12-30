"""ND (PREREG_ND.md §2): the whole run. Phase 1 (seed 63121): IP scan 0.1/0.15/0.2/0.3/0.4 at PP 1.0, PP 0.3 and 0.1 at IP 0.1, and a repeat of
(IP 0.1, PP 1.0). Score -> nd_select (at most one IP and one PP fallback growth) -> phase 2: (IP*, PP*) on 63122, 63123 (and 63121 if not grown).
Failed growths are regrown at most twice in all. Then the instance is stopped and nd_final runs offline. Usage: nd_pipeline.py"""
import os, sys, json, subprocess, time
H = os.path.dirname(os.path.abspath(__file__)); PY = os.environ.get('BGX_PY', '/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack/venv/bin/python')
PORT = 8770; INST = os.path.join(H, 'inst_nd.sh'); RUNS = os.path.join(H, 'runs'); os.makedirs(RUNS, exist_ok=True)
sys.path.insert(0, H); import nd_select
T = {}; rerun_budget = [2]
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def sh(cmd, **kw):
    log('$', ' '.join(cmd)); r = subprocess.run(cmd, **kw); log('rc', r.returncode); return r.returncode
def name(seed, ip, pp, tag=''): return 's%d-ip%g-pp%g%s' % (seed - 63120, ip, pp, tag)
def grow(label, specs):
    """specs: list of (name, seed, ip, pp). Returns list of score JSONs (one per round)."""
    out = []; todo = list(specs); rnd = 0
    while todo:
        g = os.path.join(RUNS, 'grow_%s%s.json' % (label, '' if rnd == 0 else '_rr%d' % rnd)); s = g.replace('grow_', 'score_')
        t = time.time(); sh([PY, '-I', os.path.join(H, 'nd_grow.py'), str(PORT), g] + ['%s:%d:%g:%g' % x for x in todo]); T['grow_%s_%d' % (label, rnd)] = time.time() - t
        t = time.time(); sh(['nice', '-n', '10', 'taskset', '-c', '56-63', PY, '-I', os.path.join(H, 'nd_score.py'), g, s]); T['score_%s_%d' % (label, rnd)] = time.time() - t
        out.append(s); S = json.load(open(s))['growths']
        bad = [x for x in todo if 'offline' not in S.get(x[0], {})]
        if bad and rerun_budget[0] > 0:
            k = min(len(bad), rerun_budget[0]); rerun_budget[0] -= k; todo = [(x[0] + '-rr', x[1], x[2], x[3]) for x in bad[:k]]; rnd += 1
            log('regrow', [x[0] for x in todo])
        else:
            if bad: log('FAILED growths, no rerun budget left:', [x[0] for x in bad])
            todo = []
    return out
if __name__ == '__main__':
    rc = sh(['bash', '-c', 'cd %s/../.. && sha256sum -c autoassoc_plan/ND/FROZEN_ND.sha256' % H])
    if rc: sys.exit(3)
    if not os.path.isdir(os.path.join(H, 'inst', 'nes')) and sh([INST, 'make']): sys.exit(2)
    if sh([INST, 'start']): sys.exit(2)
    try:
        P1 = [(name(63121, ip, 1.0), 63121, ip, 1.0) for ip in (0.1, 0.15, 0.2, 0.3, 0.4)]
        P1 += [(name(63121, 0.1, pp), 63121, 0.1, pp) for pp in (0.3, 0.1)] + [(name(63121, 0.1, 1.0, '-rep'), 63121, 0.1, 1.0)]
        scores = grow('p1', P1)
        D = nd_select.decide([json.load(open(s)) for s in scores]); log('decision 1', json.dumps(D))
        if D['fallback']:
            fb = [(name(63121, v, 1.0, '-fb'), 63121, v, 1.0) if k == 'ip' else (name(63121, 0.1, v, '-fb'), 63121, 0.1, v) for k, v in D['fallback']]
            scores += grow('fb', fb); D = nd_select.decide([json.load(open(s)) for s in scores]); log('decision 2', json.dumps(D))
        json.dump(D, open(os.path.join(RUNS, 'decision.json'), 'w'), indent=1)
        ip, pp = D['ip'], D['pp']
        have = {n: x for s in scores for n, x in json.load(open(s))['growths'].items() if 'offline' in x}
        s1 = [n for n, x in have.items() if x['seed'] == 63121 and x['ip'] == ip and x['pp'] == pp and '-rep' not in n]
        P2 = [(name(sd, ip, pp), sd, ip, pp) for sd in ((63122, 63123) if s1 else (63121, 63122, 63123))]
        scores += grow('p2', P2)
    finally:
        sh([INST, 'status']); sh([INST, 'stop'])
    have = {n: x for s in scores for n, x in json.load(open(s))['growths'].items() if 'offline' in x}
    final = {}
    for sd in (63121, 63122, 63123):
        c = sorted([n for n, x in have.items() if x['seed'] == sd and x['ip'] == ip and x['pp'] == pp], key=lambda n: ('-rep' in n, len(n)))
        if c: final[sd] = (c[0], have[c[0]]['netmorph_dir'])
    json.dump(dict(final=final, decision=D, scores=scores, timing=T), open(os.path.join(RUNS, 'pipeline.json'), 'w'), indent=1)
    if len(final) < 3: log('fewer than 3 seeds at the chosen arm:', final); sys.exit(4)
    t = time.time()
    rc = sh(['nice', '-n', '10', 'taskset', '-c', '56-63', PY, '-I', os.path.join(H, 'nd_final.py'), os.path.join(RUNS, 'final_nd.json')] + [final[s][1] for s in (63121, 63122, 63123)],
            env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', NWORK='8'))
    T['final'] = time.time() - t; json.dump(dict(final=final, decision=D, scores=scores, timing=T), open(os.path.join(RUNS, 'pipeline.json'), 'w'), indent=1)
    log('PIPELINE DONE rc', rc); sys.exit(rc)
