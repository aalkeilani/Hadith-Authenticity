"""Score the round-128 tau-grid reading (decision 125, Q9 two-part bar).

Inputs (cwd = this folder): b0_pairs2_counts.json (bin pair counts), b0_tau2_sample.jsonl (the 200 pairs),
b0_tau2_verdicts.txt (Claude's verdicts, one line per pair: `id verdict [PARSE] [TERM] [DUP] | note`),
optionally b0_tau2_adjudication.txt (same format; replaces a verdict line, used only for the second run) and
the review file holding Antigravity's blind lines (`#id verdict [flags] note`, path in argv[1]).

Output: per-bin precision (Wilson 95 % CI), the pair-count-weighted precision at each grid tau for the
matcher reading (Y) and the cross-Companion reading (Y without TERM), the two-part bar, the TERM rate among
Y, a PARSE diagnostic, and blind agreement (Cohen's kappa) on the 60 blind pairs. '?' and PARSE count N.
"""
import json, math, re, sys
from collections import defaultdict

counts = json.load(open('b0_pairs2_counts.json', encoding='utf-8'))
binsz = {float(re.match(r'\[(\d\.\d)', k).group(1)): v['pairs'] for k, v in counts['bins'].items()}
samp = {json.loads(l)['id']: json.loads(l) for l in open('b0_tau2_sample.jsonl', encoding='utf-8')}
LINE = re.compile(r'^#?(\d+)\s+(Y|N|\?)((?:\s+(?:PARSE|TERM|DUP))*)\s*(?:\||\s|$)')


def read_verdicts(path):
    out = {}
    for l in open(path, encoding='utf-8'):
        m = LINE.match(l.strip())
        if m:
            out[int(m.group(1))] = (m.group(2), set(m.group(3).split()))
    return out


def wilson(k, n, z=1.96):
    if not n:
        return (0, 0)
    ph = k / n; d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d; h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 3), round(c + h, 3))


def score(ver, title):
    assert set(ver) == set(samp), (len(ver), len(samp), sorted(set(samp) - set(ver))[:5])
    per = defaultdict(lambda: defaultdict(int))
    for i, s in samp.items():
        v, fl = ver[i]; b = per[s['bin']]
        b['n'] += 1; b[v] += 1
        for f in fl:
            b[f] += 1
        if v == 'Y' and 'TERM' not in fl:
            b['Yx'] += 1
        if v == 'Y' and 'TERM' in fl:
            b['YT'] += 1
    taus = sorted(per)
    print(f'== {title}')
    print('bin  pairs   n  Y  N  ?  PARSE TERM(Y) DUP  matcher prec (95% CI)   cross prec (95% CI)    prec w/o PARSE')
    for t in taus:
        b = per[t]
        print(f"{t:.1f} {binsz[t]:6d} {b['n']:3d} {b['Y']:2d} {b['N']:2d} {b['?']:2d} {b['PARSE']:5d} {b['YT']:7d} {b['DUP']:3d}  "
              f"{b['Y'] / b['n']:.3f} {wilson(b['Y'], b['n'])}   {b['Yx'] / b['n']:.3f} {wilson(b['Yx'], b['n'])}   "
              f"{b['Y'] / (b['n'] - b['PARSE']):.3f}")
    print('weighted over the bins >= tau (pair counts from b0_pairs2_counts.json):')
    star = None
    for k, t in enumerate(taus):
        sel = taus[k:]
        w = sum(binsz[x] for x in sel)
        p = sum(binsz[x] * per[x]['Y'] / per[x]['n'] for x in sel) / w
        q = sum(binsz[x] * per[x]['Yx'] / per[x]['n'] for x in sel) / w
        r = sum(binsz[x] * per[x]['PARSE'] / per[x]['n'] for x in sel) / w
        tr = sum(binsz[x] * per[x]['YT'] / per[x]['n'] for x in sel) / max(1e-9, sum(binsz[x] * per[x]['Y'] / per[x]['n'] for x in sel))
        print(f'  tau {t:.1f}: pairs {w:6d} | matcher {p:.3f} | cross-Companion {q:.3f} | PARSE share {r:.3f} | TERM among Y {tr:.3f}')
        if star is None and p >= 0.90:
            star = (t, p, q)
    if star is None:
        print('two-part bar: no grid tau reaches matcher precision 0.90 -> B0 pauses')
    else:
        t, p, q = star
        print(f'two-part bar: tau* = {t:.1f} (matcher {p:.3f}); cross-Companion {q:.3f} '
              f"{'>= 0.80: pass' if q >= 0.80 else '< 0.80: B0 pauses'}")
    print()
    return per


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pa = sum(a) / n; pb = sum(b) / n; pe = pa * pb + (1 - pa) * (1 - pb)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


mine = read_verdicts('b0_tau2_verdicts.txt')
score(mine, "Claude's verdicts as recorded")
try:
    adj = read_verdicts('b0_tau2_adjudication.txt')
except FileNotFoundError:
    adj = {}
if adj:
    both = dict(mine); both.update(adj)
    score(both, f'after adjudicating {len(adj)} blind splits (b0_tau2_adjudication.txt)')
if len(sys.argv) > 1:
    ag = {}
    txt = open(sys.argv[1], encoding='utf-8').read()
    blk = txt.split('```text', 1)[1].split('```', 1)[0]
    for l in blk.splitlines():
        m = LINE.match(l.strip())
        if m:
            ag[int(m.group(1))] = (m.group(2), set(m.group(3).split()))
    ids = sorted(ag)
    print(f'== blind agreement on {len(ids)} pairs (Antigravity vs Claude as recorded)')
    for name, f in [('matcher (Y vs not)', lambda v: v[0] == 'Y'),
                    ('cross-Companion (Y without TERM vs not)', lambda v: v[0] == 'Y' and 'TERM' not in v[1]),
                    ('PARSE flag', lambda v: 'PARSE' in v[1])]:
        a = [f(mine[i]) for i in ids]; b = [f(ag[i]) for i in ids]
        po, k = kappa(a, b)
        print(f'  {name}: {round(po * len(ids))} / {len(ids)} agree, kappa {k:.3f}')
    print('  matcher splits (id: Claude | Antigravity):')
    for i in ids:
        if (mine[i][0] == 'Y') != (ag[i][0] == 'Y'):
            print(f"    {i}: {mine[i][0]} {' '.join(sorted(mine[i][1]))} | {ag[i][0]} {' '.join(sorted(ag[i][1]))}")
    print('  cross-Companion-only splits:')
    for i in ids:
        if (mine[i][0] == 'Y') == (ag[i][0] == 'Y') and (('TERM' in mine[i][1]) != ('TERM' in ag[i][1])) and mine[i][0] == 'Y':
            print(f"    {i}: {mine[i][0]} {' '.join(sorted(mine[i][1]))} | {ag[i][0]} {' '.join(sorted(ag[i][1]))}")
