import json, bisect, collections
asm = open('/tmp/asm.txt', encoding='utf-8').read()
sp = json.load(open('/tmp/spans.json'))['spans']
starts = [s[1] for s in sp]
def containing(pos):
    i = bisect.bisect_right(starts, pos) - 1
    return sp[i][0] if i >= 0 else None
rows = [json.loads(l) for l in open('tahdhib_merged_v49hs.jsonl', encoding='utf-8')]
res = collections.Counter(); mishomed = []
total_groups = 0
for i, r in enumerate(rows):
    e = str(r.get('entry'))
    for g in r.get('groups', []):
        total_groups += 1
        best = None
        for ph in (g.get('phrases') or []):
            if not isinstance(ph, str) or len(ph) < 14: continue
            occ = []
            j = asm.find(ph)
            while j != -1 and len(occ) < 4:
                occ.append(containing(j)); j = asm.find(ph, j + 1)
            if len(occ) == 1: best = occ[0]; break
            if len(occ) > 1 and e in occ: best = e; break
        if best is None: res['unjudgeable'] += 1; continue
        if best == e: res['MATCH'] += 1; continue
        try: d = int(best) - int(e)
        except: d = None
        if d == 1:
            res['OFF_+1'] += 1
            mishomed.append({'row': i, 'entry': e, 'span_entry': best, 'critic': g.get('critic'), 'phrases': g.get('phrases')})
        elif d == -1: res['OFF_-1'] += 1
        else: res['ELSEWHERE'] += 1
out = {'total_groups': total_groups, 'counts': dict(res), 'mishomed': len(mishomed)}
json.dump({**out, 'mishomed_list': mishomed}, open('homing_audit_result.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(out)
