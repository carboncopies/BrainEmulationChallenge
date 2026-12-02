#!/usr/bin/env python3
"""Stage 3: score every finished e2e growth with (1) the realism tester (ca3_verified) and (2) the placement contact counter
(A_template/contacts.py rule at E4 D_synmax), and check the interneuron direction weight in the NetMorph report.
Reads NETMORPH_OUT lines from nesfarm job logs (farm/e2e/jobs/*/job.log) -> runs.json; writes scores/<id>/ and scores.json.
Idempotent: skips growths already scored. usage: score.py [--jobs-glob GLOB] [--workers 4]"""
import glob, json, os, re, subprocess, sys, time
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__))
RR = os.path.abspath(os.path.join(H, '..'))
PY = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
sys.path.insert(0, os.path.join(RR, 'realism_tester'))
sys.path.insert(0, os.path.join(RR, 'faster_path', 'A_template'))
D_E4 = dict(pp=0.0175, pi=0.03, ip=0.03, ii=0.03)


def find_runs(globpat):
    runs = {}
    for lg in sorted(glob.glob(globpat)):
        job = os.path.basename(os.path.dirname(lg))
        for line in open(lg, errors='replace'):
            m = re.search(r'NETMORPH_OUT runID=(\d+) arm=(\S+) seed=(\d+) dir=(\S+)', line)
            if m:
                runs[m.group(2) if job.startswith('grow_') else job] = dict(job=job, runID=int(m.group(1)), seed=int(m.group(3)), dir=m.group(4).rstrip('/'), log=lg)
    return runs


def report_weights(d):
    rep = glob.glob(os.path.join(d, '*_report'))
    if not rep:
        return None
    out, reg, flag = {}, None, None
    for line in open(rep[0], errors='replace'):
        m = re.match(r"Region '(.+)':", line)
        if m:
            reg = m.group(1)
        m = re.search(r"Subset '(all_axons|all_interneuron_axons|all_pyramidal_axons)\.' direction model", line)
        if m:
            flag = m.group(1)
        m = re.search(r'contrib\.w=([0-9.]+)', line)
        if m and flag:
            out['%s/%s' % (reg, flag)] = float(m.group(1)); flag = None
    return out


def counter(d):
    import numpy as np
    from rt import io_netmorph
    import contacts as CT
    m = io_netmorph.load(d)
    ct = np.array(m.cell_type)
    pre, post, _xyz = CT.model_contacts2(m.seg_cell, m.seg_kind, m.p0, m.p1, ct)
    mine = CT.pathway_table(pre, post, ct)
    real = CT.pathway_table(m.syn_pre, m.syn_post, ct)
    return dict(mine=mine, real=real, n_seg=int(len(m.seg_cell)))


def job(item):
    sid, r = item
    od = os.path.join(H, 'scores', sid)
    os.makedirs(od, exist_ok=True)
    res = dict(id=sid, **r)
    t = time.time()
    if not os.path.exists(os.path.join(od, 'tester', 'results.json')):
        p = subprocess.run([PY, os.path.join(RR, 'realism_tester', 'realism_tester.py'), '--model', r['dir'], '--profile', 'ca3_verified',
                            '--out', os.path.join(od, 'tester')], capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        res['tester_rc'] = p.returncode
        if p.returncode:
            res['tester_err'] = p.stderr[-400:]
    res['tester_s'] = round(time.time() - t, 1)
    try:
        res['metrics'] = json.load(open(os.path.join(od, 'tester', 'results.json')))['models'][0]['metrics']
    except Exception as e:
        res['metrics'] = None; res['metrics_err'] = str(e)
    t = time.time()
    cf = os.path.join(od, 'counter.json')
    if not os.path.exists(cf):
        try:
            json.dump(counter(r['dir']), open(cf, 'w'))
        except Exception as e:
            json.dump({'error': str(e)}, open(cf, 'w'))
    res['counter'] = json.load(open(cf)); res['counter_s'] = round(time.time() - t, 1)
    res['dir_weights'] = report_weights(r['dir'])
    json.dump(res, open(os.path.join(od, 'score.json'), 'w'), indent=1, default=str)
    return sid


def is_finished(r):
    d = r['dir']
    if not os.path.isdir(d):
        return False
    fs = os.listdir(d)
    return any('synapses' in f for f in fs) and any(f.endswith('.neurons') for f in fs)


if __name__ == '__main__':
    gp = '/home/johnjose/cos/netmorph_work/nesfarm_state/daysb/jobs/*/job.log'
    workers = 4
    for i, a in enumerate(sys.argv):
        if a == '--jobs-glob':
            gp = sys.argv[i + 1]
        if a == '--workers':
            workers = int(sys.argv[i + 1])
    runs = find_runs(gp)
    json.dump(runs, open(os.path.join(H, 'runs.json'), 'w'), indent=1)
    todo = [(s, r) for s, r in sorted(runs.items()) if is_finished(r) and not os.path.exists(os.path.join(H, 'scores', s, 'score.json'))]
    print('%d runs found, %d finished and unscored' % (len(runs), len(todo)), flush=True)
    with Pool(workers) as p:
        for s in p.imap_unordered(job, todo):
            print('scored', s, flush=True)
    allsc = {}
    for f in sorted(glob.glob(os.path.join(H, 'scores', '*', 'score.json'))):
        sc = json.load(open(f)); allsc[sc['id']] = sc
    json.dump(allsc, open(os.path.join(H, 'scores.json'), 'w'), default=str)
    print('scores.json: %d growths' % len(allsc))
