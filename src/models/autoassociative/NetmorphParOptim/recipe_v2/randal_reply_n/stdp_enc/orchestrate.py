#!/usr/bin/env python3
"""stdp_enc orchestrator: runs the 14 preregistered sims, RAM check (MemAvailable >= 25 GB) before each launch, <= 8 sims at once."""
import subprocess, time, os, sys, json
H = '/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/stdp_enc/'; V = '/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python'; os.chdir(H)
def avail_gb():
    for l in open('/proc/meminfo'):
        if l.startswith('MemAvailable'): return int(l.split()[1]) / 1048576
raw = lambda net, n: 'runs/%s_%s/raw_%s_%s.json' % (net, n, net, n)
JOBS = []   # (id, argv, deps, port)
def tr(net, name, dose, proto, port): JOBS.append((net + '_' + name, ['train', net, str(port), name, str(dose), proto], [], port))
def te(net, name, g, port): JOBS.append((net + '_' + name + '_G' + g, ['test', net, str(port), name, raw(net, name), g], [net + '_' + name], port))
tr('V2T140', 'trP', 180, 'R1', 8200); tr('V2T140', 'trS', 360, 'R1', 8200); tr('V2T140', 'trC', 180, 'SIM', 8200); tr('G300W', 'trP', 190, 'R1', 8205); tr('G300W', 'trS', 380, 'R1', 8210)
te('V2T140', 'trP', 'on', 8200); te('V2T140', 'trP', 'off', 8200); te('V2T140', 'trS', 'on', 8205); te('V2T140', 'trS', 'off', 8205); te('V2T140', 'trC', 'on', 8210)
te('G300W', 'trP', 'on', 8200); te('G300W', 'trP', 'off', 8200); te('G300W', 'trS', 'on', 8210); te('G300W', 'trS', 'off', 8205)
done = set(); running = {}; failed = []; pending = list(JOBS); os.makedirs('logs', exist_ok=True)
while pending or running:
    for jid, p in list(running.items()):
        if p.poll() is not None:
            (done if p.returncode == 0 else failed.append(jid) or done).add(jid) if False else None
            if p.returncode == 0: done.add(jid)
            else: failed.append(jid)
            print(time.strftime('%H:%M:%S'), 'finished', jid, 'rc', p.returncode, flush=True); del running[jid]
    for job in list(pending):
        jid, argv, deps, port = job
        if any(d in failed for d in deps): pending.remove(job); failed.append(jid); print('skipped (dep failed)', jid, flush=True); continue
        if all(d in done for d in deps) and len(running) < 8:
            a = avail_gb()
            if a < 25: print(time.strftime('%H:%M:%S'), 'waiting RAM', round(a), 'GB', flush=True); break
            running[jid] = subprocess.Popen([V, 'enc_run.py'] + argv, stdout=open('logs/%s.log' % jid, 'w'), stderr=subprocess.STDOUT); pending.remove(job)
            print(time.strftime('%H:%M:%S'), 'launched', jid, 'pid', running[jid].pid, 'avail GB', round(a), flush=True); time.sleep(20)
    time.sleep(30)
print('ALL DONE failed=', failed, flush=True)
