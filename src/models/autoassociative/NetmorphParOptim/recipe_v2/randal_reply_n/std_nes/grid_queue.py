#!/usr/bin/env python3
"""Grid queue (PREREGISTRATION_std.md test 3): 27 sims = {BASE, CASC, E20} x U {0.2,0.4,0.6} x tau_rec {200,500,800}, s66666.
At most 3 running sims per instance (k0 8400, k1 8410). Before starting a sim on an instance whose NES RSS > 10 GB, waits until that instance
is idle and restarts it. Skips jobs whose output exists. Log: queue.log."""
import os, subprocess, time, itertools
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/std_nes/'; PY = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
PORTS = {0: 8400, 1: 8410}; MAXPER = 3
JOBS = [(d, U, T) for U, T in itertools.product((0.2, 0.4, 0.6), (200, 500, 800)) for d in ('E20', 'BASE', 'CASC')]
def log(m): open(HERE + 'queue.log', 'a').write('%s %s\n' % (time.strftime('%F %T'), m))
def rss(k):
    try: return int([l.split()[1] for l in open('/proc/%s/status' % open(HERE + 'instances/k%d/nes.pid' % k).read().strip()) if l.startswith('VmRSS')][0])
    except Exception: return -1
def external(k):   # sims started outside this queue on instance k (e.g. the BASE OFF replay), by port in the command line
    out = subprocess.run(['ps', '-eo', 'args'], capture_output=True, text=True).stdout.splitlines()
    return sum(1 for a in out if 'std_run.py' in a and a.endswith(' %d' % PORTS[k]) and 'queue' not in a)
running = {0: [], 1: []}
for d, U, T in JOBS:
    tag = '%s_U%g_T%g' % (d, U, T)
    if os.path.exists(HERE + 'runs/p2_%s/rawP2_P2_%s_s66666.json' % (tag, d)): log('skip %s (exists)' % tag); continue
    while True:
        for k in running: running[k] = [p for p in running[k] if p.poll() is None]
        cand = sorted(running, key=lambda k: external(k))
        k = next((k for k in cand if external(k) < MAXPER), None)
        if k is not None and rss(k) > 10 * 1048576:
            if external(k) == 0:
                log('k%d RSS %d kB > 10 GB, idle: restart' % (k, rss(k)))
                subprocess.run([HERE + 'inst.sh', 'stop', str(k)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(5)
                subprocess.run([HERE + 'inst.sh', 'start', str(k)], stdout=open(HERE + 'logs/restart_k%d.log' % k, 'a'), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL); time.sleep(5)
                log('k%d restarted, nes pid %s' % (k, open(HERE + 'instances/k%d/nes.pid' % k).read().strip()))
            else: k = None
        if k is not None: break
        time.sleep(30)
    p = subprocess.Popen([PY, HERE + 'std_run.py', 'p2', d, '%g' % U, '%g' % T, str(PORTS[k])], stdout=open(HERE + 'logs/p2_%s.log' % tag, 'w'), stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, env=dict(os.environ, OMP_NUM_THREADS='1'), cwd=HERE)
    running[k].append(p); log('start %s on k%d pid %d (k%d rss %d kB)' % (tag, k, p.pid, k, rss(k))); time.sleep(25)
for k in running:
    for p in running[k]: p.wait()
log('ALLDONE rss k0 %d k1 %d' % (rss(0), rss(1)))
