"""b0_v2_left: the round-128 N PARSE pairs that still form a pair on b0_units_v2.jsonl, with the v1 and v2
containment and the round-128 note. Diagnostic only; reuses b0_v2_diag.py's loading code."""
import json, re, sys
sys.argv = sys.argv[:1]
exec(open('b0_v2_diag.py', encoding='utf-8').read().split("tab = defaultdict(Counter)")[0])
notes = {}
for l in open('b0_tau2_verdicts.txt', encoding='utf-8'):
    m = VER.match(l)
    if m:
        notes[int(m.group(1))] = l.split('|', 1)[1].strip() if '|' in l else ''
for l in open('b0_tau2_sample.jsonl', encoding='utf-8'):
    rec = json.loads(l)
    k = cls(ver[rec['id']])
    st, c = status(rec)
    if k == 'N PARSE' and c is not None:
        a, b = rec['A'], rec['B']
        print(f"#{rec['id']} v1 {rec['containment']} v2 {c:.2f} | {a['book']} {a['num']} vs {b['book']} {b['num']} | {notes[rec['id']][:150]}")
