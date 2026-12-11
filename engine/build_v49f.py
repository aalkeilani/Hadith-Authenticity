#!/usr/bin/env python3
"""Phase 3 Item 1 Step 1B: build v49f = v49e4s + host evictions + recoveries.
Host eviction is SUBTRACTIVE at the dataset level (Rank-2 precedent): a host
group is dropped only when its (critic, scope_kind, scope_teacher) matches a
slice group AND its phrase set equals the slice group's; partial overlaps are
logged as mixed and left. Slice-only death-candidate values are removed when
no other member row carries them. teachers_n/students_n are max-based counts
and are left (noted in audit). New rows appended: R2 (9), R1 (35), class-b
(1,172) -> uids 9831..11046. _teachers/_students go to a sidecar for the
graph build."""
import json, sys, collections
sys.path.insert(0, '.')

rows = [json.loads(l) for l in open('tahdhib_merged_v49e4s.jsonl', encoding='utf-8')]
v34 = [json.loads(l) for l in open('tahdhib_merged_v34.jsonl', encoding='utf-8')]
new44 = json.load(open('recovery_new_rows.json', encoding='utf-8'))
host_updates = json.load(open('recovery_host_updates.json', encoding='utf-8'))
audit_r = json.load(open('recovery_audit.json', encoding='utf-8'))
classb = json.load(open('classb_new_rows.json', encoding='utf-8'))

r1_by_num = {r['entry']: r for r in new44 if r['recovery_source'] == 'phase3_r1_slice'}
chunk2num = {a['host_chunk']: a['num'] for a in audit_r
             if a['class'] == 'R1' and a.get('host_chunk') is not None}
evict_log = []
for drow_s, chunks_d in host_updates.items():
    drow = int(drow_s)
    host = rows[drow]
    for chunk_s in chunks_d:
        chunk = int(chunk_s)
        num = chunk2num.get(chunk)
        if num is None:
            evict_log.append({'row': drow, 'chunk': chunk, 'note': 'no R1 num mapped'})
            continue
        slice_groups = r1_by_num[num]['groups']
        kept = []
        for hg in host.get('groups') or []:
            key = (hg.get('critic'), hg.get('scope_kind'), hg.get('scope_teacher'))
            dropped = False
            for sg in slice_groups:
                if (sg.get('critic'), sg.get('scope_kind'), sg.get('scope_teacher')) != key:
                    continue
                if set(hg.get('phrases') or []) == set(sg.get('phrases') or []):
                    dropped = True
                    evict_log.append({'row': drow, 'chunk': chunk, 'num': num,
                                      'dropped_group': hg.get('critic'),
                                      'phrases': hg.get('phrases')})
                elif set(hg.get('phrases') or []) & set(sg.get('phrases') or []):
                    evict_log.append({'row': drow, 'chunk': chunk, 'num': num,
                                      'mixed_left': hg.get('critic'),
                                      'host_phrases': hg.get('phrases'),
                                      'slice_phrases': sg.get('phrases')})
                break
            if not dropped:
                kept.append(hg)
        host['groups'] = kept
        # death candidates: remove slice-only values
        slice_vals = {c['value'] for c in r1_by_num[num].get('death_candidates') or []
                      if isinstance(c, dict) and isinstance(c.get('value'), int)}
        if slice_vals:
            other_vals = set()
            for m in host.get('member_rows') or []:
                if isinstance(m, int) and m != chunk and m < len(v34):
                    for c in v34[m].get('death_candidates') or []:
                        if isinstance(c, dict) and isinstance(c.get('value'), int):
                            other_vals.add(c['value'])
            before = len(host.get('death_candidates') or [])
            host['death_candidates'] = [c for c in host.get('death_candidates') or []
                                        if not (isinstance(c, dict) and c.get('value') in slice_vals
                                                and c.get('value') not in other_vals)]
            if len(host['death_candidates']) != before:
                evict_log.append({'row': drow, 'chunk': chunk, 'num': num,
                                  'death_cands_removed': before - len(host['death_candidates'])})

r2 = sorted([r for r in new44 if r['recovery_source'] == 'phase3_r2_stage1'], key=lambda r: r['entry'])
r1 = sorted([r for r in new44 if r['recovery_source'] == 'phase3_r1_slice'], key=lambda r: r['entry'])
append_order = r2 + r1 + classb
uid_map, sidecar = {}, {}
out = list(rows)
for r in append_order:
    uid = len(out)
    rr = dict(r)
    sidecar[str(uid)] = {'teachers': rr.pop('_teachers', []), 'students': rr.pop('_students', [])}
    out.append(rr)
    uid_map[str(uid)] = {'source': rr.get('recovery_source'), 'entry': rr.get('entry'),
                         'taqrib_no': (rr.get('taqrib') or {}).get('no'),
                         'header': (rr.get('header') or '')[:50]}
with open('tahdhib_merged_v49f_raw.jsonl', 'w', encoding='utf-8') as fh:
    for r in out:
        fh.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump(sidecar, open('new_row_lists.json', 'w'), ensure_ascii=False)
json.dump({'uid_map': uid_map, 'evictions': evict_log},
          open('v49f_build_audit.json', 'w'), ensure_ascii=False, indent=1)
dropped = sum(1 for e in evict_log if 'dropped_group' in e)
mixed = sum(1 for e in evict_log if 'mixed_left' in e)
print('v49f rows:', len(out), '| appended:', len(append_order),
      '| host groups dropped:', dropped, '| mixed left:', mixed,
      '| host rows touched:', len(host_updates))
