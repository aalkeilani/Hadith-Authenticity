"""Rank 6 v4: fragment-argument recovery. The pair is recovered from
the fragment's OWN named arguments (the host entry is only the quote's
location and is often discussing a third party):
  A) 'X (لم|لا) يسمع من Y' / 'سمع X من Y'  -> (X, Y, neg/pos)
  B) '(لم) يسمع من Y' subject-less          -> (host, Y)
  C) 'سمع منه Z' / 'روى عنه Z'              -> (Z, host), Z in students(host)
  D) '(من|عن) أبيه'                          -> (host, resolve_father(host))
Names bind via the 2-3 token form index; single-token teacher names
in neg patterns bind only when exactly one same-ism row passes the
era rule against the student. Pos requires a graph edge; neg the era
rule. Every output is audited manually before adoption."""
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
    forms = set()
    for n in ntok:
        if len(toks) >= n: forms.add(norm(' '.join(toks[:n])))
    return {f for f in forms if len(f) >= 4}
form2uid = defaultdict(set)
ism2uid = defaultdict(set)
for i in range(len(rows)):
    for f in name_forms(i): form2uid[f].add(i)
    ism = fus._ism_of(i)
    if ism: ism2uid[norm(ism)].add(i)

NAME_STOP = set('قال قيل يقول سمعت سمعنا كان لم لا ما من عن هو هي ذلك هذا هذه انه ان انما روي يروي حدثنا اخبرنا شيئا قط ابدا'.split())
def name_phrases(text):
    """Maximal runs of name-ish tokens (2+ tokens), longest first."""
    toks = text.split()
    out = []
    cur = []
    for t in toks + ['']:
        if t and t not in NAME_STOP and not any(v in t for v in ('يسمع', 'سمع', 'روي', 'يروي', 'سمعت')):
            cur.append(t)
        else:
            if len(cur) >= 2: out.append(' '.join(cur))
            cur = []
    return out

def bind_phrase(ph, single_ok_era=None):
    hits = form2uid.get(norm(ph), set())
    if len(hits) == 1: return next(iter(hits))
    if len(hits) > 1: return None
    # try the phrase's first 2 tokens, then single-token era-filtered
    toks = ph.split()
    if len(toks) > 2:
        hits = form2uid.get(norm(' '.join(toks[:2])), set())
        if len(hits) == 1: return next(iter(hits))
    if single_ok_era is not None and toks:
        cands = [c for c in ism2uid.get(norm(toks[0]), set())]
        ok = []
        for c in cands:
            dt = med_death(rows[c])
            if dt is not None and dt <= single_ok_era + 5: ok.append(c)
        if len(ok) == 1: return ok[0]
    return None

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
    stu = tea = how = None
    m_min = re.search(r'(?:من|عن)\s+(.+)$', frag_full)
    if u is not None and (('من ابيه' in frag_full) or ('عن ابيه' in frag_full)):
        f_ = fus.resolve_father(u)
        if f_ is not None: stu, tea, how = u, f_, 'kin_father'
    if stu is None:
        phr = name_phrases(frag_full)
        # pattern C: named hearer after منه/عنه
        mC = re.search(r'(?:سمع منه|روي عنه|حدث عنه)\s+(.+)$', frag_full)
        if mC and u is not None:
            for ph in name_phrases(mC.group(1)):
                z = bind_phrase(ph)
                if z is not None and z in students_of.get(u, ()):
                    stu, tea, how = z, u, 'named_hearer'; break
        # pattern A/B: teacher phrase after من/عن (not منه)
        if stu is None and m_min and 'ابيه' not in frag_full:
            tphrase = m_min.group(1)
            tuid = None
            for ph in name_phrases(tphrase):
                era_ref = med_death(rows[u]) if (neg and u is not None) else None
                tuid = bind_phrase(ph, single_ok_era=era_ref)
                if tuid is not None: break
            if tuid is not None:
                # subject: named before the hearing verb?
                subj = None
                pre = frag_full[:m_min.start()]
                for ph in name_phrases(pre):
                    s_ = bind_phrase(ph)
                    if s_ is not None and s_ != tuid: subj = s_; break
                if subj is not None: stu, tea, how = subj, tuid, 'named_pair'
                elif u is not None: stu, tea, how = u, tuid, 'subjectless_min'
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
                'student_uid': stu, 'teacher_uid': tea,
                'host_uid': u, 'neg': neg})
    stats['proposed'] += 1
print('proposed:', len(out))
print('stats:', dict(stats))
json.dump(out, open('sama_rank6_proposed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
