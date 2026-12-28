"""Audit: every (student, axis) whose resolved teacher set differs between rank5b (canonical) and rank8.
Prints the PAIR scope strings and the old / new teacher headers for hand-judging."""
import json, collections, sys
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\ent21'
rows = [json.loads(l) for l in open(S + r'\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
h = lambda u: ' '.join((rows[u].get('header') or '').split())[:44]
fa = sys.argv[1] if len(sys.argv) > 1 else S + r'\pass2_delta_pair_rank8.jsonl'
a = {(d['student_uid'], d['teacher_uid'], d['axis']): d for d in map(json.loads, open(fa, encoding='utf-8'))}
b = {(d['student_uid'], d['teacher_uid'], d['axis']): d for d in map(json.loads, open(r'C:\Hadith-Authenticity\data\canonical\pass2_delta_pair_rank5b.jsonl', encoding='utf-8'))}
na, nb = collections.defaultdict(set), collections.defaultdict(set)
for s, t, x in a: na[(s, x)].add(t)
for s, t, x in b: nb[(s, x)].add(t)
ch = [(k, sorted(nb.get(k, set()) - na.get(k, set())), sorted(na.get(k, set()) - nb.get(k, set()))) for k in sorted(set(na) | set(nb))]
ch = [c for c in ch if c[1] or c[2]]
print('changed (student, axis):', len(ch))
for (s, x), ot, nt in ch:
    sc = sorted({str(g.get('scope_teacher')) for g in rows[s]['groups'] if g.get('scope_kind') == 'PAIR' and g.get('grm_eligible')})
    print(f'{s} {h(s)[:26]} [{x}] scopes={sc}')
    for t in ot: print(f'     OLD {t} {h(t)}')
    for t in nt: print(f'     NEW {t} {h(t)}')

