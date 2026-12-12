import json, re, sys
src = open(sys.argv[1], encoding='utf-8').read()
i = src.index('const circuits')
s = src[i:]
NAMES = ['circuits','nextThreads','extensionPaths','proposedRoadmap','circuitResearch','structureGaps','circuitDossiers','dossierHandoff','groups']

def grab(name):
    m = re.search(r'\bconst\s+%s\s*=\s*' % name, s)
    p = m.end(); start = p
    depth = 0; q = None; esc = False
    while True:
        c = s[p]
        if q:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == q: q = None
        else:
            if c in '"\'`': q = c
            elif c in '[{': depth += 1
            elif c in ']}':
                depth -= 1
                if depth == 0: return s[start:p+1]
        p += 1

def js2json(t):
    out = []; p = 0; n = len(t)
    while p < n:
        c = t[p]
        if c in '"\'`':
            q = c; p += 1; buf = []
            while t[p] != q:
                if t[p] == '\\':
                    nx = t[p+1]
                    if nx == q or nx == '\\': buf.append(nx); p += 2; continue
                    buf.append(t[p:p+2]); p += 2; continue
                if q == '`' and t[p:p+2] == '${': raise ValueError('template expr at %d' % p)
                buf.append(t[p]); p += 1
            p += 1
            raw = ''.join(buf)
            try: val = json.loads('"' + raw.replace('"', '\\"').replace('\\\\"','\\"') + '"')
            except Exception: val = raw
            out.append(json.dumps(val, ensure_ascii=False)); continue
        m = re.match(r'[A-Za-z_$][\w$]*', t[p:])
        if m:
            w = m.group(0); p += len(w)
            if w in ('true','false','null'): out.append(w)
            elif re.match(r'\s*:', t[p:]): out.append(json.dumps(w))
            else: raise ValueError('identifier %r at %d' % (w, p))
            continue
        out.append(c); p += 1
    j = ''.join(out)
    j = re.sub(r',(\s*[\]}])', r'\1', j)
    return json.loads(j)

data = {}
for nm in NAMES:
    t = grab(nm)
    try: data[nm] = json.loads(t)
    except Exception: data[nm] = js2json(t)
    v = data[nm]
    print(nm, type(v).__name__, len(v), file=sys.stderr)
json.dump(data, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
