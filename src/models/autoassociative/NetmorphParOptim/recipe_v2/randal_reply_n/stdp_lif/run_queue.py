#!/usr/bin/env python3
"""Queue for stdp_lif jobs: <= 3 concurrent jobs (1 sim each at a time) on my own instance (API 8600).
Before starting a job: if my NES RSS > 10 GB, wait until no job runs, then restart my instance (inst.sh stop/start).
Skips jobs whose raw file exists. Logs to queue.log."""
import subprocess, time, os, sys
HERE = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/stdp_lif/'
PY = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'
JOBS = [(k, n, p, pr) for k in ('s66666', 's77777') for (n, p, pr) in
        (('U', 'PA', 'S'), ('U', 'PR', 'S'), ('V', 'PA', 'S'), ('V', 'PR', 'S'), ('U', 'PA', 'D'), ('V', 'PA', 'D'))]
MAXJ = 3
def log(*a):
    with open(HERE + 'queue.log', 'a') as f: f.write(time.strftime('%H:%M:%S ') + ' '.join(map(str, a)) + '\n')
def rss_gb():
    pid = open(HERE + 'instance/nes.pid').read().strip()
    for l in open('/proc/%s/status' % pid):
        if l.startswith('VmRSS'): return int(l.split()[1]) / 1e6
    return 0.0
running = {}
todo = [j for j in JOBS if not os.path.exists(HERE + 'raw/raw_%s_%s_%s_%s.json' % j) and j not in [tuple(a.split()) for a in sys.argv[1:]]]
log('start, jobs', len(todo))
while todo or running:
    for j, p in list(running.items()):
        if p.poll() is not None: log('end', j, 'rc', p.returncode); del running[j]
    if todo and len(running) < MAXJ:
        r = rss_gb()
        if r > 10.0:
            if running: time.sleep(20); continue
            log('restart instance, rss GB', round(r, 2)); subprocess.run([HERE + 'inst.sh', 'stop']); time.sleep(10); subprocess.run([HERE + 'inst.sh', 'start'])
        j = todo.pop(0); tag = '%s_%s_%s_%s' % j
        running[j] = subprocess.Popen([PY, HERE + 'run_stdp.py', *j], stdout=open(HERE + 'logs/log_%s.txt' % tag, 'w'), stderr=subprocess.STDOUT, cwd=HERE)
        log('launch', j, 'rss GB', round(r, 2)); time.sleep(5)
    time.sleep(10)
log('queue done')
