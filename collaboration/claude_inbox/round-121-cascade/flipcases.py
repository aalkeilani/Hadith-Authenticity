import json, sys
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
cat = {json.loads(l)['case']: json.loads(l) for l in open(S + r'\dq8canon\ilal_bound_ent3.jsonl', encoding='utf-8')}
rows = [json.loads(l) for l in open(S + r'\dq10casc\tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
Z = {x['case']: x for x in json.load(open(S + r'\dq8zero\modeA_frozen.json', encoding='utf-8'))['details']}
C = {x['case']: x for x in json.load(open(S + r'\dq8canon\modeA_frozen.json', encoding='utf-8'))['details']}
for k in map(int, sys.argv[1:]):
    c = cat[k]
    print('== case', k, c['category'], 'blamed', c['blamed_student_index'], '| top canon', C[k]['top_adj'], 'top Z', Z[k]['top_adj'])
    for j, (nm, ri) in enumerate(zip(c['chain_names'], c['bound_rows'])):
        h = (rows[ri]['header'] or '')[:46].strip() if ri is not None else None
        print(f'   {j} {nm[:26]:26} row {ri} | {h}')
