"""Rank 6 v6: named-pair-first recovery.
Frame strip (critic attribution incl. 1-token + colon, قال frames),
then hearing-verb anchored parsing:
  subj zone = before the verb; teacher zone = after من/عن (or the
  verb's direct object for 'سمع X'). Multi-token side binds via the
  form index; single-token side binds via ism index filtered by
  graph edge to the other side, else era-unique. Host patterns
  (subject-less من, منه-hearer, أبيه-kin) retained from v5.
Pos requires a graph edge; neg the era rule. ALL proposals audited."""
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
    return {norm(' '.join(toks[:n])) for n in range(2, min(6, len(toks)) + 1)
            if len(' '.join(toks[:n])) >= 4}
form2uid = defaultdict(set)
ism2uid = defaultdict(set)
for i in range(len(rows)):
    for f in name_forms(i): form2uid[f].add(i)
    ism = fus._ism_of(i)
    if ism: ism2uid[norm(ism)].add(i)

NAME_STOP = set('قال قيل يقول سمعت سمعنا كان لم لا ما من عن هو هي ذلك هذا هذه انه ان انما روي يروي حدثنا اخبرنا شيئا قط ابدا فان وانما جاء قلت'.split())
VERBY = ('يسمع', 'سمع', 'روي', 'يروي', 'سمعت', 'يدرك', 'يلقي', 'يرسل', 'يكتب', 'يحدث')
def name_phrases(text):
    toks = text.split(); out = []; cur = []
    for t in toks + ['']:
        tt = t.rstrip(':')
        if tt and tt not in NAME_STOP and not any(v in tt for v in VERBY):
            cur.append(tt)
        else:
            if len(cur) >= 2: out.append(' '.join(cur))
            cur = []
    return out

def bind_form(ph):
    toks = norm(ph).split()
    for n in range(len(toks), 1, -1):
        hits = form2uid.get(' '.join(toks[:n]), set())
        if len(hits) == 1: return next(iter(hits))
        if len(hits) > 1 and n <= 3: return None
    return None

def bind_single_filtered(tok, other, neg):
    cands = list(ism2uid.get(norm(tok), set()))
    if not cands: return None
    edge = [c for c in cands if other in teachers_of.get(c, ()) or c in teachers_of.get(other, ())]
    if len(edge) == 1: return edge[0]
    do = med_death(rows[other])
    if do is not None:
        if neg:  # other is teacher (older) when binding student, or student when binding teacher
            era = [c for c in cands if med_death(rows[c]) is not None and abs(med_death(rows[c]) - do) <= 90]
        else:
            era = [c for c in cands if med_death(rows[c]) is not None and abs(med_death(rows[c]) - do) <= 90]
        if len(era) == 1: return era[0]
    return None

NEG_PATS = ('لم يسمع', 'لا يسمع', 'لم يدرك', 'لم يلق', 'يرسل', 'لم يكتب', 'ما سمع', 'ما رآه', 'لم يلقه', 'لم يره')
VERB_RE = re.compile(r'(لم يسمع|لا يسمع|لم يدرك|لم يلق|يرسل|سمعت|سمع|يسمع|روي|يروي|لم يكتب|ما سمع|ادركته ولم اسمع)')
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
    body = frag_full
    crit = norm(r.get('critic') or ''); ctoks = crit.split()
    crit_forms = {' '.join(ctoks[:n]) for n in (1, 2, 3) if len(ctoks) >= n}
    for cf in sorted(crit_forms, key=len, reverse=True):
        if body.startswith(cf): body = body[len(cf):].lstrip(' :'); break
    body = re.sub(r'^(وقال|قال)\s+', '', body)
    for cf in sorted(crit_forms, key=len, reverse=True):
        if body.startswith(cf): body = body[len(cf):].lstrip(' :'); break
    stu = tea = how = None
    vm = VERB_RE.search(body)
    if vm:
        pre, post = body[:vm.start()], body[vm.end():]
        # teacher zone
        mm = re.match(r'\s*(?:من|عن)\s+(.+)$', post)
        obj = None
        if mm: obj = mm.group(1)
        elif vm.group(1) in ('سمع', 'سمعت'): obj = post.strip()
        if obj and 'ابيه' not in obj and not obj.startswith(('منه', 'عنه')):
            # subject bind
            subj = None
            for ph in name_phrases(pre):
                if ph in crit_forms: continue
                s_ = bind_form(ph)
                if s_ is not None: subj = s_; break
            tuid = None
            for ph in name_phrases(obj):
                tuid = bind_form(ph)
                if tuid is not None: break
            if tuid is None and subj is not None:
                for t in obj.split():
                    if t in NAME_STOP: continue
                    tuid = bind_single_filtered(t, subj, neg)
                    if tuid is not None: break
            if subj is None and tuid is not None:
                for t in reversed(pre.split()):
                    if t in NAME_STOP or any(v in t for v in VERBY): continue
                    subj = bind_single_filtered(t, tuid, neg)
                    if subj is not None: break
            if subj is not None and tuid is not None and subj != tuid:
                stu, tea, how = subj, tuid, 'named_pair'
            elif tuid is not None and u is not None and subj is None:
                stu, tea, how = u, tuid, 'subjectless_min'
    if stu is None and u is not None and (('من ابيه' in body) or ('عن ابيه' in body)):
        f_ = fus.resolve_father(u)
        if f_ is not None: stu, tea, how = u, f_, 'kin_father'
    if stu is None and u is not None:
        mC = re.search(r'(?:سمع منه|روي عنه|حدث عنه|سمع منها)\s+(.+)$', body)
        if mC:
            for ph in name_phrases(mC.group(1)):
                z = bind_form(ph)
                if z is not None and z in students_of.get(u, ()):
                    stu, tea, how = z, u, 'named_hearer'; break
    if stu is None and u is not None:
        mE = re.search(r'(?:لم يسمع|لا يسمع|سمع) منه', body)
        if mE:
            pre = body[:mE.start()]
            for ph in name_phrases(pre):
                if ph in crit_forms: continue
                s_ = bind_form(ph)
                if s_ is not None and s_ != u: stu, tea, how = s_, u, 'named_subj_pronoun_teacher'; break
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
