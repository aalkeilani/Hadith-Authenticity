"""E2 residual check: g2 edges incident to rows that ksc tombstones. Is each edge present in g4,
redirected to the tombstone's live target, or lost?"""
import json, collections
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
C = r'C:\Hadith-Authenticity\data\canonical'
ks = [json.loads(l) for l in open(C + r'\tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
ksc = [json.loads(l) for l in open(S + r'\g10D\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def g(p):
    T = {}
    for x in map(json.loads, open(p, encoding='utf-8')):
        T[x['row']] = set(x.get('teachers', []))
    E = {(s, t) for s, ts in T.items() for t in ts}
    return E
E2, E4 = g(C + r'\graph_v49g2.jsonl'), g(S + r'\g10D\graph_v49g4.jsonl')
def live(t):
    seen = set()
    while ksc[t].get('merged_into') is not None and t not in seen:
        seen.add(t); t = ksc[t]['merged_into']
    return t
newtomb = {i for i, r in enumerate(ksc) if r.get('merged_into') is not None and ks[i].get('merged_into') is None}
ptr = {i for i in newtomb if 'اسمه' in (ks[i].get('header') or '')}
c = collections.Counter(); lost = []
for (s, t) in E2:
    if s not in newtomb and t not in newtomb: continue
    s2, t2 = live(s), live(t)
    kind = 'ptr' if (s in ptr or t in ptr) else 'other'
    if (s, t) in E4: c[kind, 'kept_as_is'] += 1
    elif s2 == t2: c[kind, 'self_loop_after_merge'] += 1
    elif (s2, t2) in E4: c[kind, 'redirected'] += 1
    else:
        c[kind, 'LOST'] += 1; lost.append((s, t, s2, t2))
print('new tombstones in ksc:', len(newtomb), '| pointer-form:', len(ptr))
for k, n in sorted(c.items()): print(k, n)
for s, t, s2, t2 in lost[:15]:
    print('  lost', s, '->', t, '| live', s2, (ksc[s2].get('header') or '')[:40].strip(), '<-', t2, (ksc[t2].get('header') or '')[:40].strip())
