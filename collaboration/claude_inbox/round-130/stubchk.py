"""stubchk: print header, list sizes and keys of given rows; count pointer-stub rows
(header says «تقدم» and the row has no teacher/student list in graph_g12_raw_lists_fin.json)."""
import json, sys, re
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
raw = json.load(open('graph_g12_raw_lists_fin.json', encoding='utf-8'))
ids = [int(x) for x in sys.argv[1:]]
print('row keys:', sorted(rows[0].keys()))
for i in ids:
    r = rows[i]
    rl = raw.get(str(i)) or {}
    print(f"--- {i} uid={r.get('uid')} tn={r.get('teachers_n')} sn={r.get('students_n')} merged={r.get('merged_into')} lists t={len(rl.get('t', []))} s={len(rl.get('s', []))} d={r.get('death')} tab={r.get('tabaqa')}")
    print('   ', (r.get('header') or '')[:260].replace('\n', ' | '))
st = [i for i, r in enumerate(rows) if 'تقدم' in (r.get('header') or '')[:200] and not (raw.get(str(i)) or {}).get('t') and not (raw.get(str(i)) or {}).get('s')]
print('pointer stubs (تقدم in first 200 chars, no lists):', len(st))
