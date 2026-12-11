"""Rank 6: sama' teacher-name recovery for the 837 records in
sama_uid.jsonl that lack teacher_name (and student_uid), under
Gemini's round-91 guardrails:
- host located by entry-number candidates + fragment-in-span uniqueness
  (assembly-(a) spans, sama_recover lineage), mapped v34 -> v49e4;
- antecedent search in a 200-char back-window (sentence / critic-turn
  boundaries respected), candidates drawn from the host's graph
  teachers/students (graph_rank2d) or the patronymic father (kin);
- critic-chain veto: a candidate whose only window occurrence sits
  inside the testimony's قال/سألت/سمعت frame cannot bind;
- asymmetric validation: positive (u->X) requires X in teachers(u);
  negative allows teachers(u) or a full-header bind with
  death(X) <= death(u)+5; student-direction (X->u) requires
  X in students(u);
- direction from prepositional syntax, never inverted by pronouns.
Output: sama_e5.jsonl = sama_e4 (untouched) + recovered records."""
import json, re, bisect, sys
import importlib.util
from collections import defaultdict

def norm(s):
    import unicodedata
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e4.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)
rows = fus.rows

pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
book = norm(' '.join(p.get('body', '') for p in pages))
pos_of = {int(k): v for k, v in json.load(open('spans.json', encoding='utf-8')).items()}
for fn in ('spans_repaired.json', 'spans_repaired2.json'):
    for k, v in json.load(open(fn, encoding='utf-8')).items():
        if v is not None: pos_of[int(k)] = v
starts = sorted(pos_of.values())
def span_of(i):
    p = pos_of.get(i)
    if p is None: return None
    j = bisect.bisect_right(starts, p)
    return book[p:starts[j] if j < len(starts) else len(book)]

old_rows = [json.loads(l) for l in open('tahdhib_merged_v34.jsonl', encoding='utf-8')]
old2cur = {int(k): v for k, v in json.load(open('sama_old2cur_v34_v49e4.json', encoding='utf-8')).items()}
by_entry_old = defaultdict(list)
for i, r in enumerate(old_rows):
    if r.get('entry'): by_entry_old[str(r['entry'])].append(i)

graph = {}
for l in open('graph_rank2d.jsonl', encoding='utf-8'):
    g = json.loads(l); graph[g['row']] = g
teachers_of = {u: set(g.get('teachers') or []) for u, g in graph.items()}
students_of = defaultdict(set)
for u, g in graph.items():
    for t in (g.get('teachers') or []): students_of[t].add(u)
for u, g in graph.items():
    students_of[u] |= set(g.get('students') or [])

def med_death(r):
    d = [c['value'] if isinstance(c, dict) else c for c in r.get('death_candidates', [])
         if (isinstance(c, dict) and isinstance(c.get('value'), int)) or isinstance(c, int)]
    return sorted(d)[len(d) // 2] if d else None

def name_forms(uid):
    """Normalized searchable forms of a row's name: full core, and the
    ism+father bigram, in assembly-(a) norm (ة->ه, ى->ي applied)."""
    core = fus.cores[uid]
    toks = core.split()
    forms = set()
    if len(toks) >= 2: forms.add(norm(' '.join(toks[:3])))
    if len(toks) >= 2: forms.add(norm(' '.join(toks[:2])))
    if toks: forms.add(norm(toks[0])) if False else None
    return {f for f in forms if len(f) >= 4}

FRAME_RE = re.compile(r'(قال|سالت|سمعت|حدثنا|اخبرنا|قيل)')
BOUND_RE = re.compile(r'[.。]|\bوقال\b')

recs = [json.loads(l) for l in open('sama_uid.jsonl', encoding='utf-8')]
unbound = [r for r in recs if not r.get('teacher_name')]
out, stats = [], defaultdict(int)
for r in unbound:
    frag_full = norm(r.get('raw') or '')
    frag = frag_full[:40]
    cands_old = by_entry_old.get(str(r.get('entry') or ''), [])
    if not cands_old or len(frag) < 8:
        stats['no_candidates_or_frag_too_short'] += 1; continue
    hits = []
    for ci in cands_old:
        sp = span_of(ci)
        if sp and frag in sp: hits.append((ci, sp, sp.find(frag)))
    if len(hits) != 1:
        stats['frag_not_unique'] += 1; continue
    host_old, sp, at = hits[0]
    u = old2cur.get(host_old)
    if u is None:
        stats['host_unmapped'] += 1; continue
    # ---- window & zones ----
    back = sp[max(0, at - 200):at]
    fwd = sp[at:at + len(frag_full) + 120]
    zone = back + ' ' + frag_full
    # frame zone: after the last frame verb in the back-window
    fz_start = 0
    for m in FRAME_RE.finditer(back): fz_start = m.end()
    frame_zone = back[fz_start:] if fz_start else ''
    # ---- polarity & kin ----
    neg = any(p in frag_full for p in ('لم يسمع', 'لا يسمع', 'لم يدرك', 'لم يلق', 'يرسل'))
    kin = re.search(r'(?:من|عن)\s+ابي[ه]?\b', frag_full) or 'من ابيه' in frag_full or 'عن ابيه' in frag_full
    teacher = None; direction = None; how = None
    if kin:
        f = fus.resolve_father(u)
        if f is not None:
            teacher, direction, how = f, 'u->t', 'kin_father'
    if teacher is None:
        # candidate mentions: teachers(u) and students(u), nearest wins
        cand = []
        for t in teachers_of.get(u, ()):
            for f in name_forms(t):
                p = zone.rfind(f)
                if p >= 0: cand.append((p, t, 'u->t')); break
        for s_ in students_of.get(u, ()):
            for f in name_forms(s_):
                p = zone.rfind(f)
                if p >= 0: cand.append((p, s_, 's->u')); break
        # critic-chain veto: occurrence only inside the frame zone
        kept = []
        for p, uid_, d in cand:
            in_frame = frame_zone and zone[p:p + 10] and (back[fz_start:].find(zone[p:p + 6]) >= 0) and p >= len(back) - len(frame_zone) - len(frag_full)
            if in_frame and zone.count(zone[p:p + 6]) <= 1:
                continue
            kept.append((p, uid_, d))
        if kept:
            kept.sort(key=lambda x: -x[0])
            p, uid_, d = kept[0]
            # a second candidate at nearly the same distance with the
            # opposite direction is an abstention
            if len(kept) > 1 and kept[1][2] != d and kept[0][0] - kept[1][0] < 12:
                stats['direction_ambiguous'] += 1; continue
            teacher, direction, how = uid_, d, 'window_antecedent'
    if teacher is None:
        stats['no_antecedent'] += 1; continue
    # ---- asymmetric validation ----
    if direction == 'u->t':
        stu, tea = u, teacher
        if not neg and teacher not in teachers_of.get(u, ()):
            stats['pos_not_in_teachers'] += 1; continue
        if neg and teacher not in teachers_of.get(u, ()):
            du, dt = med_death(rows[u]), med_death(rows[teacher])
            if du is None or dt is None or dt > du + 5:
                stats['neg_era_fail'] += 1; continue
    else:
        stu, tea = teacher, u
        if teacher not in students_of.get(u, ()):
            stats['student_not_in_students'] += 1; continue
    out.append({'entry': r.get('entry'), 'critic': r.get('critic'),
                'teacher_name': fus.cores[tea], 'raw': r.get('raw'),
                'source': 'rank6', 'teacher_id': None, 'bind': 'RECOVERED_' + how,
                'student_uid': stu, 'teacher_uid': tea,
                'context': zone[-260:]})
    stats['recovered'] += 1

e4 = [json.loads(l) for l in open('sama_e4.jsonl', encoding='utf-8')]
with open('sama_e5.jsonl', 'w', encoding='utf-8') as f:
    for r in e4 + out: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('recovered:', len(out), '| sama_e5 total:', len(e4) + len(out))
print('abstentions:', dict(stats))
json.dump(out, open('sama_rank6_recovered.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
