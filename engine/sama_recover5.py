"""Rank 6 v3 (precision-tightened after a failed spot-check of v2):
- host by whole-book fragment location (unique host row required;
  multi-host fragments disambiguated by the record's critic name in
  the window, else abstain);
- the other side must be NAMED in the fragment itself, or be the
  patronymic father (kin), or be the UNIQUE graph-list candidate in
  the 200-char window with no competing name in the fragment;
- neg records may bind a full-header name from the fragment/nearest
  clause under the era rule (Gemini's irsal allowance);
- first-person critic kin (سمع منه أبي = the quoting critic's father)
  abstains; pos requires a graph edge."""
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
starts = sorted(pos_of.values()); keys = sorted(pos_of, key=lambda k: pos_of[k])
def owner(pos):
    j = bisect.bisect_right(starts, pos) - 1
    return keys[j] if j >= 0 else None
old2cur = {int(k): v for k, v in json.load(open('sama_old2cur_v34_v49e4.json', encoding='utf-8')).items()}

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
    toks = fus.cores[uid].split()
    forms = set()
    if len(toks) >= 3: forms.add(norm(' '.join(toks[:3])))
    if len(toks) >= 2: forms.add(norm(' '.join(toks[:2])))
    return {f for f in forms if len(f) >= 4}

# global name-form index for fragment/neg full-header binds
form2uid = defaultdict(set)
for i in range(len(rows)):
    for f in name_forms(i): form2uid[f].add(i)

NEG_PATS = ('لم يسمع', 'لا يسمع', 'لم يدرك', 'لم يلق', 'يرسل')
recs = [json.loads(l) for l in open('sama_uid.jsonl', encoding='utf-8')]
unbound = [r for r in recs if not r.get('teacher_name')]
out, stats = [], defaultdict(int)
for r in unbound:
    frag_full = norm(r.get('raw') or '')
    frag = frag_full[:40]
    if len(frag) < 8:
        stats['frag_too_short'] += 1; continue
    occ = []
    i = book.find(frag)
    while i >= 0 and len(occ) <= 12:
        occ.append(i); i = book.find(frag, i + 1)
    if not occ or len(occ) > 12:
        stats['frag_absent_or_too_common'] += 1; continue
    host_opts = {}
    for p in occ:
        h = old2cur.get(owner(p))
        if h is not None: host_opts.setdefault(h, []).append(p)
    if len(host_opts) != 1:
        # critic-name disambiguation
        crit = norm(r.get('critic') or '')
        crit_toks = [t for t in crit.split() if len(t) >= 4][:3]
        scored = []
        for h, ps in host_opts.items():
            w = book[max(0, ps[0] - 200):ps[0] + len(frag) + 60]
            scored.append((sum(1 for t in crit_toks if t in w), h, ps[0]))
        scored.sort(reverse=True)
        if scored and scored[0][0] > 0 and (len(scored) == 1 or scored[0][0] > scored[1][0]):
            u, at = scored[0][1], scored[0][2]
        else:
            stats['host_ambiguous'] += 1; continue
    else:
        u, at = next(iter(host_opts.items()))[0], host_opts[next(iter(host_opts))][0]
    back = book[max(0, at - 200):at]
    zone = back + ' ' + frag_full
    neg = any(p in frag_full for p in NEG_PATS)
    if re.search(r'سمع منه ابي\b', frag_full) or re.search(r'روي عنه ابي\b', frag_full):
        stats['critic_first_person_kin'] += 1; continue
    stu = tea = how = None
    # names in the FRAGMENT (full-header scan, any row)
    frag_names = set()
    for f, uids in form2uid.items():
        if f in frag_full: frag_names |= uids
    frag_names.discard(u)
    kin = ('من ابيه' in frag_full) or ('عن ابيه' in frag_full)
    if kin:
        f_ = fus.resolve_father(u)
        if f_ is not None: stu, tea, how = u, f_, 'kin_father'
    if stu is None and frag_names:
        # direction: named man as hearer (سمع منه X / فان X لم يسمع) -> X student
        named = None
        if len(frag_names) == 1: named = next(iter(frag_names))
        if named is not None:
            if named in students_of.get(u, ()):
                stu, tea, how = named, u, 'frag_named_student'
            elif named in teachers_of.get(u, ()):
                stu, tea, how = u, named, 'frag_named_teacher'
            elif neg:
                # irsal-style: host heard-not from named, or named from host;
                # default host-as-student (entry subject premise)
                stu, tea, how = u, named, 'frag_named_neg'
    if stu is None:
        cand = []
        for t in teachers_of.get(u, ()):
            for fm in name_forms(t):
                if fm in zone: cand.append((t, 'u->t')); break
        for s_ in students_of.get(u, ()):
            for fm in name_forms(s_):
                if fm in zone: cand.append((s_, 's->u')); break
        dirs = {d for _, d in cand}
        if len(cand) == 1 and len(dirs) == 1:
            uid_, d = cand[0]
            if d == 'u->t': stu, tea, how = u, uid_, 'unique_window_antecedent'
            else: stu, tea, how = uid_, u, 'unique_window_antecedent'
        elif cand:
            stats['window_not_unique'] += 1; continue
    if stu is None:
        stats['no_antecedent'] += 1; continue
    if tea in teachers_of.get(stu, ()):
        pass
    elif not neg:
        stats['pos_not_graph_edge'] += 1; continue
    else:
        ds, dt = med_death(rows[stu]), med_death(rows[tea])
        if ds is None or dt is None or dt > ds + 5:
            stats['neg_era_fail'] += 1; continue
    out.append({'entry': r.get('entry'), 'critic': r.get('critic'),
                'teacher_name': fus.cores[tea], 'raw': r.get('raw'),
                'source': 'rank6', 'teacher_id': None, 'bind': 'RECOVERED_' + how,
                'student_uid': stu, 'teacher_uid': tea, 'context': zone[-260:]})
    stats['recovered'] += 1

e4 = [json.loads(l) for l in open('sama_e4.jsonl', encoding='utf-8')]
with open('sama_e5.jsonl', 'w', encoding='utf-8') as f:
    for r in e4 + out: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('recovered:', len(out), '| sama_e5 total:', len(e4) + len(out))
print('stats:', dict(stats))
json.dump(out, open('sama_rank6_recovered.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
