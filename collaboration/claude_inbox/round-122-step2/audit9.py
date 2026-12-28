"""rank9 audit: (1) the 19 review-121c misbindings, (2) every resolution that is not a direct g4-teacher
match (name_match, swapped, backbone_preferred), (3) records gained/lost vs rank8."""
import json, collections
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
R = [json.loads(l) for l in open(S + r'\rank9\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
res = [json.loads(l) for l in open(S + r'\rank9\pass2_rank9_resolutions.jsonl', encoding='utf-8')]
r8 = [json.loads(l) for l in open(S + r'\ent21\pass2_delta_pair_rank8.jsonl', encoding='utf-8')]
r9 = [json.loads(l) for l in open(S + r'\rank9\pass2_delta_pair_rank9.jsonl', encoding='utf-8')]
h = lambda u: (R[u].get('header') or '').strip()[:52] if u is not None else '-'
flag = {280: 'طاووس', 1485: 'غياث', 4301: 'الحجاج', 6048: 'عوف', 5613: 'بحير', 9645: 'اسحاق', 5010: 'صاحب مكحول',
        4196: 'سالم مولى', 672: 'فقال', 3491: 'البناني', 5183: 'صاحب ابن عمر', 5108: 'عبد الجبار', 6475: 'قمطة',
        9574: 'نجيح', 2962: 'الزهري', 4949: 'النصري', 760: '', 3300: '', 5055: ''}
print('== (1) review-flagged students')
seen = set()
for d in res:
    if d['student_uid'] in flag and (d['student_uid'], d['scope']) not in seen:
        seen.add((d['student_uid'], d['scope']))
        print(f"  {d['student_uid']:5d} {d['scope'][:40]:40} -> {d['teacher_uid']} {d['reason']} | {h(d['teacher_uid'])}")
print('== (2) non-g4 resolutions')
seen = set()
for d in res:
    if d['reason'] in ('name_match', 'synthesis_swapped_to_backbone_twin', 'backbone_preferred') and (d['student_uid'], d['scope']) not in seen:
        seen.add((d['student_uid'], d['scope']))
        print(f"  {d['reason'][:9]} {d['student_uid']:5d} {h(d['student_uid'])[:26]:26} | {d['scope'][:34]:34} -> {d['teacher_uid']} {h(d['teacher_uid'])}")
k8 = {(d['student_uid'], d['teacher_uid'], d['axis']) for d in r8}
k9 = {(d['student_uid'], d['teacher_uid'], d['axis']) for d in r9}
print('== (3) records rank8', len(r8), 'rank9', len(r9), '| kept', len(k8 & k9), '| only rank8', len(k8 - k9), '| only rank9', len(k9 - k8))
syn = [d for d in r9 if d['teacher_uid'] >= 9831]
print('records on synthesis rows:', [(d['student_uid'], d['teacher_uid'], d['axis'], h(d['teacher_uid'])[:30]) for d in syn])
