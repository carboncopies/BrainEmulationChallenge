#!/usr/bin/env python3
# logs one line per growth start/finish to PROGRESS.log; scores finished growths via score.py
import glob, json, os, re, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import score as S
seen_start, seen_fin = set(), set()
def log(m):
    open(os.path.join(H, 'PROGRESS.log'), 'a').write(time.strftime('%F %T ') + m + '\n')
while True:
    runs = S.find_runs('/home/johnjose/cos/netmorph_work/nesfarm_state/daysb/jobs/*/job.log')
    for s, r in runs.items():
        if s not in seen_start:
            seen_start.add(s); log('growth %s started (%s, runID %d)' % (s, r['job'], r['runID']))
    new = [s for s, r in runs.items() if s not in seen_fin and S.is_finished(r)]
    if new:
        for s in new: seen_fin.add(s); log('growth %s finished' % s)
        p = subprocess.run([sys.executable, os.path.join(H, 'score.py'), '--workers', '3'], capture_output=True, text=True)
        for l in p.stdout.splitlines():
            if l.startswith('scored'): log(l)
    if os.path.exists(os.path.join(H, 'STOP_WATCH')): break
    time.sleep(60)
