#!/usr/bin/env python3
"""Item 5 Step 5B: residue pointer audit.
Every (student, teacher) pair co-transmitted >= 10 times in the bound
Seven-Books chains but ABSENT from graph_v49g is classified by where the
attestation was lost — co-occurrence is a diagnostic pointer only; nothing
is injected into the graph from this audit.
Classes:
  A_name_in_student_list_unbound : teacher's name IS in the student's
      extracted روى عن list but the binder did not bind it (binder gap)
  B_name_only_in_teacher_students : name absent from student's list but
      the student IS named in the teacher's روى عنه list (one-sided list)
  C_absent_from_both_lists : Tahdhib's lists do not attest the hop
      (route known from other books / list incompleteness) — residual
  D_student_spanless : student row has no extracted span in the rebuild
      (legacy carry territory)
  E_teacher_spanless : teacher row has no extracted span
"""
import json, re, unicodedata, collections

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v49js.jsonl', encoding='utf-8')]
cores = [core(r.get('header') or '') for r in rows]
core_toks = [set(c.split()) - {'بن', 'ابن', 'ابو', 'ام', 'ال'} for c in cores]
edges_g = set()
for l in open('graph_v49g_edges.jsonl', encoding='utf-8'):
    e = json.loads(l); edges_g.add((e['student'], e['teacher']))
edges_f = set()
for l in open('graph_v49f.jsonl', encoding='utf-8'):
    o = json.loads(l)
    for t in o.get('teachers', []): edges_f.add((o['row'], t))
    for s in o.get('students', []): edges_f.add((s, o['row']))
raw = {int(k): v for k, v in json.load(open('graph_g7_raw_lists.json', encoding='utf-8')).items()}

f60 = json.load(open('six_books_fused_v60.json', encoding='utf-8'))
fA = json.load(open('musnad_ahmad_scored_v3.json', encoding='utf-8'))
hopcount = collections.Counter()
def eat(chains):
    for ch in chains:
        bb = [x for x in ch if x is not None]
        for k in range(len(bb) - 1): hopcount[(bb[k], bb[k + 1])] += 1
for book, units in f60['units'].items():
    for u in units: eat(u.get('bound_chains') or [])
for u in fA['units']['ahmad']: eat(u.get('bound_chains') or [])

def name_matches(item, target):
    toks = set(norm(item).split()) - {'بن', 'ابن', 'ابو', 'ام', 'ال'}
    if not toks: return False
    ct = core_toks[target]
    inter = len(toks & ct)
    return inter >= min(2, len(toks)) and inter >= 2 or (len(toks) == 1 and toks <= ct)

work = [(c, s, t) for (s, t), c in hopcount.items() if c >= 10 and (s, t) not in edges_g]
work.sort(reverse=True)
print(f'>=10 residue pairs: {len(work)} (total hops {sum(c for c, _, _ in work)})')
classes = collections.Counter()
out = []
for c, s, t in work:
    if s not in raw:
        cls = 'D_student_spanless'
    elif t not in raw:
        cls = 'E_teacher_spanless'
    elif any(name_matches(x, t) for x in raw[s]['t']):
        cls = 'A_name_in_student_list_unbound'
    elif any(name_matches(x, s) for x in raw[t]['s']):
        cls = 'B_name_only_in_teacher_students'
    else:
        cls = 'C_absent_from_both_lists'
    classes[cls] += 1
    out.append({'student': s, 'teacher': t, 'hops': c, 'class': cls,
                'in_legacy_graph': (s, t) in edges_f,
                'student_core': cores[s][:50], 'teacher_core': cores[t][:50]})
print('classes:', dict(classes))
print('of these, present in legacy graph_v49f union:', sum(1 for o in out if o['in_legacy_graph']))
with open('item5_pointer_audit_ge10.jsonl', 'w', encoding='utf-8') as f:
    for o in out: f.write(json.dumps(o, ensure_ascii=False) + '\n')
for o in out[:15]:
    print(f"  {o['hops']:4d}x  {o['student_core']}  ->  {o['teacher_core']}  [{o['class']}] legacy={o['in_legacy_graph']}")
json.dump({'pairs_ge10': len(work), 'classes': dict(classes),
           'in_legacy': sum(1 for o in out if o['in_legacy_graph'])},
          open('item5_pointer_audit_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
