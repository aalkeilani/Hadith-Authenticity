"""Rank 6 v5: fragment-argument recovery with critic-frame veto and
single-token fallbacks. Patterns:
  A) named subject + (من|عن) named teacher -> (subj, tea)
  B) subject-less (من|عن) named teacher    -> (host, tea)
  C) (سمع|روى) (منه|عنه) named hearer      -> (hearer, host), hearer in students(host)
  D) (من|عن) أبيه                            -> (host, resolve_father(host))
  E) named subject + (منه|عنه) pronoun       -> (subj, host)
Single-token names bind only via a unique graph/era filter. Pos
requires a graph edge; neg the era rule (death(tea) <= death(stu)+5).
All proposals are manually audited before adoption."""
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

def name_forms(uid, ntok=(3, 2)):
    toks = fus.cores[uid].split()
    return {norm(' '.join(toks[:n])) for n in ntok if len(toks) >= n and len(' '.join(toks[:n])) >= 4}
form2uid = defaultdict(set)
ism2uid = defaultdict(set)
for i in range(len(rows)):
    for f in name_forms(i): form2uid[f].add(i)
    ism = fus._ism_of(i)
    if ism: ism2uid[norm(ism)].add(i)

NAME_STOP = set('قال قيل يقول سمعت سمعنا كان لم لا ما من عن هو هي ذلك هذا هذه انه ان انما روي يروي حدثنا اخبرنا شيئا قط ابدا فان وانما'.split())
VERBY = ('يسمع', 'سمع', 'روي', 'يروي', 'سمعت', 'يدرك', 'يلقي', 'يرسل')
def name_phrases(text):
    toks = text.split(); out = []; cur = []
    for t in toks + ['']:
        if t and t not in NAME_STOP and not any(v in t for v in VERBY):
            cur.append(t)
        else:
            if len(cur) >= 2: out.append(' '.join(cur))
            cur = []
    return out

def bind_form(ph):
    hits = form2uid.get(norm(ph).rstrip(':'), set())
    if len(hits) == 1: return next(iter(hits))
    toks = ph.split()
    if len(toks) > 2:
        hits = form2uid.get(norm(' '.join(toks[:2])), set())
        if len(hits) == 1: return next(iter(hits))
    return None

def bind_single(tok, pool):
    hits = [c for c in ism2uid.get(norm(tok), set()) if c in pool]
    return hits[0] if len(hits) == 1 else None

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
    hosts = {old2cur.get(owner(p)) for p in occ}; hosts.discard(None)
    u = next(iter(hosts)) if len(hosts) == 1 else None
    neg = any(p in frag_full for p in NEG_PATS)
    if re.search(r'(سمع|روي) عنه? ابي\b', frag_full):
        stats['critic_first_person_kin'] += 1; continue
    # strip critic frame: leading '<critic name>:' or 'قال <critic>'
    crit_forms = set()
    crit = norm(r.get('critic') or '')
    ctoks = crit.split()
    for n in (3, 2):
        if len(ctoks) >= n: crit_forms.add(' '.join(ctoks[:n]))
    body_frag = frag_full
    for cf in crit_forms:
        if body_frag.startswith(cf): body_frag = body_frag[len(cf):].lstrip(' :')
    stu = tea = how = None
    if u is not None and (('من ابيه' in body_frag) or ('عن ابيه' in body_frag)):
        f_ = fus.resolve_father(u)
        if f_ is not None: stu, tea, how = u, f_, 'kin_father'
    mC = re.search(r'(?:سمع منه|روي عنه|حدث عنه|سمع منها)\s+(.+)$', body_frag)
    if stu is None and mC and u is not None:
        for ph in name_phrases(mC.group(1)):
            z = bind_form(ph)
            if z is not None and z in students_of.get(u, ()):
                stu, tea, how = z, u, 'named_hearer'; break
    m_min = re.search(r'(?:من|عن)\s+(.+)$', body_frag)
    if stu is None and m_min and 'ابيه' not in body_frag and 'منه' not in body_frag.split('من ')[-1][:3]:
        tail = m_min.group(1)
        pre = body_frag[:m_min.start()]
        subj = None
        for ph in name_phrases(pre):
            if ph.rstrip(':') in crit_forms: continue
            s_ = bind_form(ph)
            if s_ is not None: subj = s_; break
        if subj is None and u is not None:
            # single-token subject from pre, filtered by students/teachers of host
            for t in reversed(pre.split()):
                if t in NAME_STOP or any(v in t for v in VERBY): continue
                s_ = bind_single(t, students_of.get(u, set()) | teachers_of.get(u, set()) | {u})
                if s_ is not None: subj = s_; break
        tuid = None
        for ph in name_phrases(tail):
            tuid = bind_form(ph)
            if tuid is not None: break
        if tuid is None and neg:
            era_ref = med_death(rows[subj]) if subj is not None else (med_death(rows[u]) if u is not None else None)
            if era_ref is not None:
                for t in tail.split():
                    if t in NAME_STOP: continue
                    cands = [c for c in ism2uid.get(norm(t), set())
                             if med_death(rows[c]) is not None and med_death(rows[c]) <= era_ref + 5]
                    if len(cands) == 1: tuid = cands[0]; break
        if tuid is not None and tuid != subj:
            if subj is not None: stu, tea, how = subj, tuid, 'named_pair'
            elif u is not None: stu, tea, how = u, tuid, 'subjectless_min'
    if stu is None and u is not None:
        # pattern E: named subject + pronoun teacher (منه)
        mE = re.search(r'(?:لم يسمع|لا يسمع|سمع) منه', body_frag)
        if mE:
            pre = body_frag[:mE.start()]
            for ph in name_phrases(pre):
                if ph.rstrip(':') in crit_forms: continue
                s_ = bind_form(ph)
                if s_ is not None and s_ != u: stu, tea, how = s_, u, 'named_subj_pronoun_teacher'; break
            if stu is None:
                for t in reversed(pre.split()):
                    if t in NAME_STOP or any(v in t for v in VERBY): continue
                    s_ = bind_single(t, students_of.get(u, set()))
                    if s_ is not None: stu, tea, how = s_, u, 'named_subj_pronoun_teacher'; break
    if stu is None:
        stats['no_pattern'] += 1; continue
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
                'source': 'rank6', 'teacher_id': None, 'bind': 'PROP_' + how,
                'student_uid': stu, 'teacher_uid': tea, 'host_uid': u, 'neg': neg})
    stats['proposed'] += 1
print('proposed:', len(out))
print('stats:', dict(stats))
json.dump(out, open('sama_rank6_proposed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
