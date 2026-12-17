"""Resolution diff between two rank8 outputs (A -> B), per (student, axis), with scope strings."""
import json, collections, sys
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\ent21'
rows = [json.loads(l) for l in open(S + r'\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
h = lambda u: ' '.join((rows[u].get('header') or '').split())[:46]
def ld(f):
    n = collections.defaultdict(set)
    for d in map(json.loads, open(f, encoding='utf-8')):
        n[(d['student_uid'], d['axis'])].add(d['teacher_uid'])
    return n
A, B = ld(sys.argv[1]), ld(sys.argv[2])
ks = sorted(k for k in set(A) | set(B) if A.get(k, set()) != B.get(k, set()))
seen = set()
print('changed', len(ks))
for s, x in ks:
    ot, nt = sorted(A.get((s, x), set()) - B.get((s, x), set())), sorted(B.get((s, x), set()) - A.get((s, x), set()))
    key = (s, tuple(ot), tuple(nt))
    if key in seen: continue
    seen.add(key)
    sc = sorted({str(g.get('scope_teacher')) for g in rows[s]['groups'] if g.get('scope_kind') == 'PAIR' and g.get('grm_eligible')})
    print(f'{s} {h(s)[:24]} [{x}] {sc}')
    for t in ot: print(f'    - {t} {h(t)}')
    for t in nt: print(f'    + {t} {h(t)}')
