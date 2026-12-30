"""Growth order on one NES instance: SEQUENTIAL by default (standard from 2026-12-30, John's option (c)).

Why: R1A4 (autoassoc_plan/R1A4/R1A4_RESULTS.md s3) grew the same 3 compat recipes on stack a4 four times on a fresh NES each time.
  - 3 growths at once on one NES (concurrent): the networks differ between two rounds on 3/3 seeds
    (pairs Hp1 4764 vs 4896, Hp2 4800 vs 4706, Hp3 4835 vs 4500).
  - one growth at a time (sequential): byte-identical on 3/3 seeds (pointer-valued labels masked), pairs 4769 / 4921 / 4832.
So same seed + same recipe + one growth at a time = same network. Concurrent growth is still allowed, but only when asked for.

Rules
  - Default: sequential. Each growth starts only after the previous one on the same NES port has finished. A lock file per port
    (locks/nes-<port>.lock, fcntl) also serialises growths started by different processes on the same instance.
  - Opt in to concurrent growth with the command-line flag --concurrent-growth, or BGX_GROWTH_ORDER=concurrent. Every concurrent run
    logs a NONDETERMINISTIC warning on stderr, and the metadata of what it grows/saves gets tag 'nondeterministic' and
    parameters.growth_order='concurrent' (bgx_meta.py reads BGX_GROWTH_ORDER).
  - BGX_GROWTH_ORDER=sequential (or unset) is the standard; anything else is an error.

Use (python launcher growing several networks on one NES):
    import growth_order as GO
    order = GO.choose(sys.argv)            # removes --concurrent-growth from argv; sets BGX_GROWTH_ORDER for bgx_meta
    GO.run(items, start, poll, port, order, log=log)
        start(item) -> True if Netmorph_Start succeeded        (called once per item)
        poll(item)  -> None while growing, else the final status string ('Done', or an error status)
Single-growth scripts (Netmorph_RunAndWait) need only:  with GO.nes_lock(port): sim.Netmorph_RunAndWait(...)
Offline self-check (no NES): python growth_order.py. Repeatability check on a live NES: autoassoc_plan/SEQ/seq_repeat.sh."""
import os, sys, time, fcntl, contextlib

FLAG = '--concurrent-growth'
ENV = 'BGX_GROWTH_ORDER'
CHOICES = ('sequential', 'concurrent')
LOCK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'locks')
WARNING = ('WARNING growth_order=concurrent: several Netmorph growths at once on one NES are NONDETERMINISTIC on stack a4 '
           '(R1A4: 0/3 seeds repeat; sequential 3/3 identical). Networks from this run cannot be regrown from their seeds.')


def choose(argv=None, default='sequential'):
    """'sequential' unless --concurrent-growth is in argv (removed from it) or BGX_GROWTH_ORDER=concurrent. Sets BGX_GROWTH_ORDER."""
    order = os.environ.get(ENV) or default
    if argv is not None and FLAG in argv:
        while FLAG in argv:
            argv.remove(FLAG)
        order = 'concurrent'
    if order not in CHOICES:
        raise ValueError('%s must be one of %s, not %r' % (ENV, CHOICES, order))
    os.environ[ENV] = order
    if order == 'concurrent':
        print(time.strftime('%H:%M:%S'), WARNING, file=sys.stderr, flush=True)
    return order


def current():
    o = os.environ.get(ENV) or 'sequential'
    if o not in CHOICES:
        raise ValueError('%s must be one of %s, not %r' % (ENV, CHOICES, o))
    return o


@contextlib.contextmanager
def nes_lock(port, log=None):
    """Hold the per-port growth lock (blocks while another process grows on the same NES). No-op for concurrent order."""
    if current() == 'concurrent':
        yield
        return
    os.makedirs(LOCK_DIR, exist_ok=True)
    f = open(os.path.join(LOCK_DIR, 'nes-%d.lock' % int(port)), 'a+')
    try:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            (log or (lambda *a: print(*a, file=sys.stderr, flush=True)))('growth lock nes-%d busy: waiting for the other growth' % int(port))
            fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0); f.truncate(); f.write('%d %s\n' % (os.getpid(), time.strftime('%Y-%m-%dT%H:%M:%S'))); f.flush()
        yield
    finally:
        fcntl.flock(f, fcntl.LOCK_UN); f.close()


def run(items, start, poll, port, order=None, interval=20, log=print):
    """Grow every item; return {item: final status}. Sequential: start, wait, next (under the per-port lock). Concurrent: all at once."""
    order = order or current()
    items = list(items); out = {}
    if order == 'sequential':
        for it in items:
            with nes_lock(port, log):
                if not start(it):
                    out[it] = 'start_failed'; continue
                while True:
                    st = poll(it)
                    if st is not None:
                        out[it] = st; break
                    time.sleep(interval)
            log('growth_order sequential: %s %s' % (it, out[it]))
        return out
    assert order == 'concurrent', order
    log(WARNING)
    pending = []
    for it in items:
        if start(it):
            pending.append(it)
        else:
            out[it] = 'start_failed'
    while pending:
        time.sleep(interval)
        for it in list(pending):
            st = poll(it)
            if st is not None:
                out[it] = st; pending.remove(it)
    return out


def finished(status):
    """Shared end test for Netmorph_GetStatus()'s status: 'Done', or any error/failure text."""
    return status == 'Done' or (isinstance(status, str) and ('Error' in status or 'Fail' in status))


if __name__ == '__main__':      # offline self-check (no NES): order choice, lock, sequential vs concurrent start pattern
    import threading
    os.environ.pop(ENV, None)
    a = ['x', '1']; assert choose(a) == 'sequential' and a == ['x', '1']
    a = ['x', FLAG, '1']; assert choose(a) == 'concurrent' and a == ['x', '1'] and os.environ[ENV] == 'concurrent'
    os.environ[ENV] = 'bogus'
    try:
        choose([]); raise SystemExit('bogus order must fail')
    except ValueError:
        pass
    for order, want_max in (('sequential', 1), ('concurrent', 3)):
        os.environ[ENV] = order; live = set(); peak = [0]; ticks = {}
        def st(i): live.add(i); peak[0] = max(peak[0], len(live)); ticks[i] = 0; return True
        def po(i):
            ticks[i] += 1
            if ticks[i] >= 2: live.discard(i); return 'Done'
            return None
        r = run(['a', 'b', 'c'], st, po, 59999, interval=0, log=lambda *x: None)
        assert r == {'a': 'Done', 'b': 'Done', 'c': 'Done'} and peak[0] == want_max, (order, r, peak)
    os.environ[ENV] = 'sequential'; seen = []
    def holder():
        with nes_lock(59999): seen.append('t-in'); time.sleep(0.3); seen.append('t-out')
    t = threading.Thread(target=holder); t.start(); time.sleep(0.1)
    import subprocess
    p = subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, %r); import growth_order as G\nwith G.nes_lock(59999): print("in")'
                        % os.path.dirname(os.path.abspath(__file__))], capture_output=True, text=True, timeout=10)
    t.join(); assert seen == ['t-in', 't-out'] and p.stdout.strip() == 'in' and 'busy' in p.stderr, (seen, p.stdout, p.stderr)
    os.remove(os.path.join(LOCK_DIR, 'nes-59999.lock'))
    print('ok')
