"""b0_flag_diag.py: diagnostic only. Re-scores the round-128 tau sample on the pairs where neither unit's
body carries a b0_merge_rate.py marker, by marker set. The markers were found while reading this same
sample, so this read is optimistic: a rule built from it must be judged on a fresh sample (new seed).

Run from the staged e16 folder (as b0_merge_rate.py), with b0_tau2_sample.jsonl, b0_tau2_verdicts.txt,
b0_tau2_adjudication.txt and b0_pairs2_counts.json copied in.
"""
import json, re
from collections import defaultdict
import cluster_stem11 as c
from b0_merge_rate import VOLUME, NUMBERED, GAP, PARA

SIX = ['bukhari', 'muslim', 'abudawud', 'nasai', 'ibnmajah', 'tirmidhi']
bodies = {}
# Six Books keyed by the fused unit's position, as b0_sigs.py builds them: a printed number can repeat
# (Muslim restarts its numbering per book), so (book, num) would join the wrong body (review 128 nit).
f6 = json.load(open('six_books_fused_v66.json', encoding='utf-8'))
for b in SIX:
    for pos, body in enumerate(c.six_bodies(b, f6['units'][b])):
        bodies[(b, pos)] = body
seen = {}
for l in open('musnad_units.jsonl', encoding='utf-8'):
    u = json.loads(l); n = str(u['num']); seen[n] = seen.get(n, 0) + 1
    bodies[('ahmad', n if seen[n] == 1 else f'{n}#{seen[n]}')] = u['body']
for b in ['darimi', 'ibn_khuzayma', 'ibn_hibban', 'muwatta']:
    for l in open(f'item6_units_{b}_prod.jsonl', encoding='utf-8'):
        u = json.loads(l); bodies[(b, str(u['seq']))] = u['body']


def marks(key):
    body = bodies.get(key)
    if body is None:
        return None
    return {k for k, rx, t in (('volume', VOLUME, body), ('numbered', NUMBERED, body),
                               ('gap', GAP, body.strip()), ('paragraph', PARA, body)) if rx.search(t)}


LINE = re.compile(r'^(\d+)\s+(Y|N|\?)((?:\s+(?:PARSE|TERM|DUP))*)')
ver = {}
for f in ('b0_tau2_verdicts.txt', 'b0_tau2_adjudication.txt'):
    for l in open(f, encoding='utf-8'):
        m = LINE.match(l.strip())
        if m:
            ver[int(m.group(1))] = (m.group(2), set(m.group(3).split()))
counts = json.load(open('b0_pairs2_counts.json', encoding='utf-8'))
binsz = {float(re.match(r'\[(\d\.\d)', k).group(1)): v['pairs'] for k, v in counts['bins'].items()}
samp = [json.loads(l) for l in open('b0_tau2_sample.jsonl', encoding='utf-8')]
missing = 0
rows = []
for s in samp:
    ks = []
    for side in ('A', 'B'):
        d = s[side] if isinstance(s[side], dict) else eval(s[side])
        ks.append(marks((d['book'], d['pos']) if d['book'] in SIX else (d['book'], str(d['num']))))
    if None in ks:
        missing += 1
    rows.append((s, ks))
print('pairs whose unit body was not found:', missing)
for name, drop in [('no marker dropped', set()), ('drop volume + numbered', {'volume', 'numbered'}),
                   ('drop volume + numbered + paragraph', {'volume', 'numbered', 'paragraph'}),
                   ('drop all four', {'volume', 'numbered', 'paragraph', 'gap'})]:
    per = defaultdict(lambda: defaultdict(int))
    for s, ks in rows:
        if any(k and (k & drop) for k in ks):
            continue
        v, fl = ver[s['id']]; b = per[s['bin']]
        b['n'] += 1; b['Y'] += v == 'Y'; b['Yx'] += v == 'Y' and 'TERM' not in fl; b['PARSE'] += 'PARSE' in fl
    taus = sorted(per)
    line = []
    for k, t in enumerate(taus):
        sel = [x for x in taus[k:] if per[x]['n']]
        w = sum(binsz[x] for x in sel)
        p = sum(binsz[x] * per[x]['Y'] / per[x]['n'] for x in sel) / w
        q = sum(binsz[x] * per[x]['Yx'] / per[x]['n'] for x in sel) / w
        line.append(f"tau {t:.1f}: n {sum(per[x]['n'] for x in sel):3d} PARSE {sum(per[x]['PARSE'] for x in sel):2d} matcher {p:.3f} cross {q:.3f}")
    print(f'== {name}: kept {sum(b["n"] for b in per.values())} / {len(rows)} pairs')
    print('   ' + '\n   '.join(line))
