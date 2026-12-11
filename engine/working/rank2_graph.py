"""Rank 2 graph: graph_e6 -> graph_rank2.jsonl.
- 6777 union: bleed edges dropped, references remapped to 3537.
- New hub entities (9823-9827): bind extracted teacher/student names with the
  order-aware head-match binder (graph_patch3.bind3 logic, rebuilt on v48e),
  reciprocals added.
- Sa'id ibn Abi Aruba (8861): rebind previously unbound extracted names."""
import json, re, sys, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()
rows = [json.loads(l) for l in open('tahdhib_merged_v48e_clean.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]'); NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def hcore(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'يروي عن|روي عن|روى عن|روي حديثه|روى حديثه', h)[0]
    return re.split(r'[،(]', h)[0].strip()
def hfull(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'يروي عن|روي عن|روى عن|روي حديثه|روى حديثه', h)[0]
cores = [hcore(r.get('header') or '') for r in rows]
fulls = [hfull(r.get('header') or '') for r in rows]
def tokset(x): return {t.strip('.,؛:') for t in x.split() if t.strip('.,؛:')}
def tokseq(x): return [t.strip('.,؛:') for t in x.split() if t.strip('.,؛:')]
core_toks = [tokset(c) for c in cores]
full_toks = [tokset(f) for f in fulls]
core_seqs = [tokseq(c) for c in cores]
tok2ent = defaultdict(set)
for i, ft in enumerate(full_toks):
    for t in ft: tok2ent[t].add(i)
def era_of(r):
    d = [c['value'] if isinstance(c, dict) else c for c in r.get('death_candidates', []) if isinstance(c, dict) and isinstance(c.get('value'), int) or isinstance(c, int)]
    if d: return sorted(d)[len(d) // 2]
    dd = r.get('death')
    if isinstance(dd, list) and dd: return dd[0]
    if isinstance(dd, int): return dd
    return None
ERAS = [era_of(r) for r in rows]
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال'}
CODE = re.compile(r'\([^)]*\)')
def clean_name(n):
    n = CODE.sub('', n or '').strip().lstrip(':').strip()
    return re.sub(r'\s+', ' ', n)
def seq_flags(mseq, ci):
    cs = [t for t in core_seqs[ci] if t not in STOP]
    if not mseq or len(mseq) > len(cs): return (False, False)
    contig = any(cs[k:k + len(mseq)] == mseq for k in range(len(cs) - len(mseq) + 1))
    return (contig, cs[:len(mseq)] == mseq)
def bind3(name, owner, role):
    mseq = [t for t in tokseq(norm(name)) if t not in STOP]
    toks = set(mseq)
    if not toks: return None, (False, False), 0.0
    cand = set()
    for t in toks: cand |= tok2ent.get(t, set())
    if len(toks) == 1:
        x = next(iter(toks))
        cand = {ci for ci in cand if not (lambda ct: len(ct) >= 2 and ct[0] in ('ابو', 'ام', 'ابن') and ct[1] == x)(cores[ci].split())}
    oe = ERAS[owner]; best = (0.6, None, (False, False))
    for ci in cand:
        if ci == owner: continue
        ft = full_toks[ci] - STOP
        inter = len(toks & ft)
        if inter < min(2, len(toks)): continue
        s = inter / max(len(toks), 1)
        if toks <= core_toks[ci] or (core_toks[ci] - STOP) <= toks: s += 0.5
        elif toks <= ft: s += 0.25
        contig, head = seq_flags(mseq, ci)
        s += (1.0 if contig else 0.0) + (0.7 if head else 0.0)
        if oe and ERAS[ci]:
            gap = (oe - ERAS[ci]) if role == 'teacher' else (ERAS[ci] - oe)
            if -25 <= gap <= 75: s += 0.4
            elif gap < -60 or gap > 110: s -= 0.8
        if s > best[0]: best = (s, ci, (contig, head))
    return best[1], best[2], best[0]

G = {}
for l in open('graph_e6.jsonl', encoding='utf-8'):
    g = json.loads(l); G[g['row']] = g
for i in range(len(rows)):
    if i not in G: G[i] = {'row': i, 'teachers': [], 'students': [], 'teacher_names': [], 'student_names': []}
report = {}

# --- 6777 union ---
dropped = {'teachers': len(G[6777]['teachers']), 'students': len(G[6777]['students'])}
G[6777]['teachers'], G[6777]['students'] = [], []
remapped = 0
for i, g in G.items():
    for key in ('teachers', 'students'):
        if 6777 in g[key]:
            g[key] = sorted({3537 if x == 6777 else x for x in g[key] if x != i})
            remapped += 1
report['union_6777'] = {'dropped_bleed_edges': dropped, 'records_with_remapped_refs': remapped}
rows[6777]['merged_into'] = 3537

# --- hub binding ---
def add_edge(hub, other, role):
    if role == 'teacher':
        if other not in G[hub]['teachers']: G[hub]['teachers'].append(other)
        if hub not in G[other]['students']: G[other]['students'].append(hub)
    else:
        if other not in G[hub]['students']: G[hub]['students'].append(other)
        if hub not in G[other]['teachers']: G[other]['teachers'].append(hub)

for hub in (9823, 9824, 9825, 9826, 9827):
    e = rows[hub]
    stats = {'t_bound': 0, 't_names': 0, 's_bound': 0, 's_names': 0}
    for role, names in (('teacher', e.get('_teachers', [])), ('student', e.get('_students', []))):
        for n in names:
            stats['t_names' if role == 'teacher' else 's_names'] += 1
            y, (contig, head), score = bind3(clean_name(n), hub, role)
            if y is not None and head:
                add_edge(hub, y, role)
                stats['t_bound' if role == 'teacher' else 's_bound'] += 1
    G[hub]['teacher_names'] = e.get('_teachers', [])
    G[hub]['student_names'] = e.get('_students', [])
    report[f'hub_{hub}'] = stats
    print('hub', hub, cores[hub][:40], stats)
# Musaffa teacher link: entity 6952 lists him among student_names
print('entity 6952:', cores[6952][:60])
add_edge(9827, 6952, 'teacher')
report['musaffa_teacher_link'] = 6952

# --- Sa'id ibn Abi Aruba rebind ---
sa = G[8861]
before = (len(sa['teachers']), len(sa['students']))
added = 0
for role, names_key, edges_key in (('teacher', 'teacher_names', 'teachers'), ('student', 'student_names', 'students')):
    for n in sa.get(names_key, []):
        y, (contig, head), score = bind3(clean_name(n), 8861, role)
        if y is not None and head and y not in sa[edges_key]:
            add_edge(8861, y, role); added += 1
report['said_8861'] = {'teachers_before': before[0], 'students_before': before[1],
                       'teachers_after': len(sa['teachers']), 'students_after': len(sa['students']),
                       'names_t': len(sa.get('teacher_names', [])), 'names_s': len(sa.get('student_names', [])),
                       'added': added}
print('said 8861:', report['said_8861'])

with open('graph_rank2.jsonl', 'w', encoding='utf-8') as f:
    for i in range(len(rows)):
        f.write(json.dumps(G[i], ensure_ascii=False) + '\n')
with open('tahdhib_merged_v48e_clean.jsonl', 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump(report, open('rank2_graph_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('graph_rank2 written:', len(rows), 'records')
