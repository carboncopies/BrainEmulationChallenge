#!/usr/bin/env python3
"""Job c NES queue (PREREGISTRATION_cap.md): the 16 runs in jobs_nes.txt.
At most 3 running sims per instance (k0 8400, k1 8410). Before starting a sim on an instance whose NES RSS > 10 GB, waits until that instance
is idle and restarts it. Skips jobs whose output exists. Log: queue.log."""
import os, subprocess, time, itertools
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/std_nes/c_cap/'; PY = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
PORTS = {0: 8400, 1: 8410}; MAXPER = 3
JOBS = [l.split() for l in open(HERE + os.environ.get('C_JOBS', 'jobs_nes.txt')) if l.strip()]   # seed fam T4 c U tau scale
INST = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/std_nes/'   # instances k0, k1 of std_nes
def log(m): open(HERE + 'queue.log', 'a').write('%s %s\n' % (time.strftime('%F %T'), m))
def rss(k):
    try: return int([l.split()[1] for l in open('/proc/%s/status' % open(INST + 'instances/k%d/nes.pid' % k).read().strip()) if l.startswith('VmRSS')][0])
    except Exception: return -1
def external(k):   # sims started outside this queue on instance k (e.g. the BASE OFF replay), by port in the command line
    out = subprocess.run(['ps', '-eo', 'args'], capture_output=True, text=True).stdout.splitlines()
    return sum(1 for a in out if 'c_run.py' in a and a.endswith(' %d' % PORTS[k]) and 'queue' not in a)
running = {0: [], 1: []}
for seed, fam, T4, c, U, T, sc in JOBS:
    tag = '%s_T%g_c%s_U%g_T%g_x%g_s%s' % (fam, float(T4), c, float(U), float(T), float(sc), seed) + (('_m' + os.environ['C_NMOUT']) if os.environ.get('C_NMOUT') else '')
    if os.path.exists(HERE + 'runs/%s/rawC_%s.json' % (tag, tag)): log('skip %s (exists)' % tag); continue
    while True:
        for k in running: running[k] = [p for p in running[k] if p.poll() is None]
        cand = sorted(running, key=lambda k: external(k))
        k = next((k for k in cand if external(k) < MAXPER), None)
        if k is not None and rss(k) > 10 * 1048576:
            if external(k) == 0:
                log('k%d RSS %d kB > 10 GB, idle: restart' % (k, rss(k)))
                subprocess.run([INST + 'inst.sh', 'stop', str(k)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(5)
                subprocess.run([INST + 'inst.sh', 'start', str(k)], stdout=open(HERE + 'logs/restart_k%d.log' % k, 'a'), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL); time.sleep(5)
                log('k%d restarted, nes pid %s' % (k, open(INST + 'instances/k%d/nes.pid' % k).read().strip()))
            else: k = None
        if k is not None: break
        time.sleep(30)
    os.makedirs(HERE + 'logs', exist_ok=True)
    p = subprocess.Popen([PY, HERE + 'c_run.py', seed, fam, T4, c, U, T, sc, str(PORTS[k])], stdout=open(HERE + 'logs/p2_%s.log' % tag, 'w'), stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, env=dict(os.environ, OMP_NUM_THREADS='1'), cwd=HERE)
    running[k].append(p); log('start %s on k%d pid %d (k%d rss %d kB)' % (tag, k, p.pid, k, rss(k))); time.sleep(25)
for k in running:
    for p in running[k]: p.wait()
log('ALLDONE rss k0 %d k1 %d' % (rss(0), rss(1)))
