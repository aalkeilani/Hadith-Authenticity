#!/usr/bin/env python3
"""Tahdhib al-Kamal extractor v0.3 — fixes the polarity-inversion bug.

Round-6 changes over v0.2:
- CLAUSE-LEVEL scope: quotes are split on commas/contrastive markers and
  each clause gets its own scope. Exclusion operators (في غير X / سوى X /
  ما عدا X) produce GLOBAL_EXCEPT_PAIR — the clause's praise applies to the
  global record EXCLUDING the pair, never to the pair itself. (v0.2 bound
  Ibn 'Adi's «في غير الزهري صالح الحديث» to the pair as PAIR_POS,
  inverting a defect report into an endorsement.)
- «إلا في X» inside a clause emits (GLOBAL, phrases) + a PAIR exception
  record — the exception itself is the pair signal.
- Shudhudh phrases (خالف الناس) typed: PAIR + shudhudh -> feeds=SHUDHUDH.
- Sama' circumstance clauses (إنما سمع منه بالموسم) -> SAMA_NOTE records
  bound to the quote's last pair teacher; they are link data, not verdicts.
- SUPERLATIVE_RANK separated from pairwise COMPARATIVE_RANK. Superlatives
  (أثبت الناس في X) expand at BT-solver time into synthetic wins vs the
  hub's pairwise students (w_sup configurable). PEER_RANK-flagged verdict
  tuples are routed to the BT/peer machinery and EXCLUDED from the GRM.
- Kunya resolution via relator context (أبو عبد الله + مسائل relators ->
  Ahmad; + الترمذي -> al-Bukhari). قال لي X -> critic = X.
- Batch mode (--all): ONE book only (Tahdhib al-Kamal). Other rijal books
  are entity-linking tasks against this backbone, not parser targets.
"""
import json, re, sys
from collections import defaultdict

DIAC = re.compile(r'[ً-ٰٟـ]')
FOOT = re.compile(r'\([٠-٩0-9]+\)')

def norm(t):
    t = re.sub(r'<[^>]+>', '', t or '')
    t = FOOT.sub('', t)
    t = DIAC.sub('', t)
    prev = None
    while prev != t:
        prev = t
        t = re.sub(r'\b(بن|ابن)(\s+)\1\b', r'\1', t)
    return t.replace('\r', '\n')

def load_pages(path):
    pages = []
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if line:
            pages.append(json.loads(line))
    pages.sort(key=lambda p: p.get('sequence_num', 0))
    return [norm(p.get('body', '')) for p in pages]

AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

def split_list(chunk):
    chunk = re.sub(r'\s+', ' ', chunk)
    out = []
    for p in re.split(r'،|,\s', chunk):
        p = re.sub(r'\([^)]*\)', '', p).strip(' .،')
        p = re.sub(r'^و(?=[اإأآبتثجحخدذرزسشصضطظعغفقكلمنهوي])', '', p)
        if len(p) >= 4:
            out.append(p)
    return out

def split_sections(text):
    t = re.sub(r'\s+', ' ', text)
    m_teach = re.search(r'روى عن[:\s]', t)
    m_stud = re.search(r'روى عنه[:\s]', t)
    if not (m_teach and m_stud):
        return {'header': t[:240], 'teachers': [], 'students': [], 'rest': '',
                'has_sections': False}
    header = t[:m_teach.start()]
    teachers = split_list(t[m_teach.end():m_stud.start()])
    after = t[m_stud.end():]
    m_v = re.search(r'(وقال|قال|وقيل|وقالوا)\s', after)
    if m_v:
        students = split_list(after[:m_v.start()])
        rest = after[m_v.start():]
    else:
        students, rest = split_list(after), ''
    return {'header': header, 'teachers': teachers, 'students': students,
            'rest': rest, 'has_sections': True}

STOP = {'بن', 'ابن', 'بنت', 'أبي', 'أبو', 'أم', 'ال', 'بنو'}
def teacher_aliases(name):
    toks = [w for w in re.split(r'\s+', name) if w]
    alias = {}
    if toks:
        alias[toks[0]] = 'first'
        alias[toks[-1]] = 'nisba' if toks[-1].startswith('ال') else 'last'
    for i, w in enumerate(toks):
        if w in ('أبو', 'أم') and i + 1 < len(toks):
            alias[w + ' ' + toks[i + 1]] = 'kunya'
        if w.startswith('ال') and len(w) > 4:
            alias[w] = 'nisba'
    return {a: k for a, k in alias.items() if a not in STOP and len(a) >= 3}

NARR_CTX = ['في ', 'عن ', 'حديث', 'أصحاب', 'روى', 'روايته', 'يروي']

PHRASES = [
    'أثبت الناس', 'أوثق الناس', 'ليس من كبار أصحاب', 'من كبار أصحاب',
    'ثقة ثبت', 'ثقة حافظ', 'ثقة متقن', 'ثقة', 'صدوق يخطئ', 'صدوق',
    'ليس به بأس', 'لا بأس به', 'ليس بذاك', 'ليس بالقوي', 'صالح الحديث',
    'لين الحديث', 'ضعيف', 'متروك', 'كذاب', 'مضطرب', 'يخطئ كثيرا',
    'يخطئ', 'سيئ الحفظ', 'تغير حفظه', 'اختلط', 'خالف الناس', 'لا يدفع', 'حجة',
]
WEAKENING = {'ليس بذاك', 'ليس بالقوي', 'لين الحديث', 'ضعيف', 'متروك', 'كذاب',
             'مضطرب', 'يخطئ كثيرا', 'سيئ الحفظ'}
SHUDHUDH = {'خالف الناس'}
PEER_RANK = {'أثبت الناس', 'أوثق الناس', 'من كبار أصحاب', 'ليس من كبار أصحاب'}

RELATOR_TABLE = [
    ('الدوري', 'يحيى', 'يحيى بن معين'),
    ('إسحاق بن منصور', 'يحيى', 'يحيى بن معين'),
    ('أبي خيثمة', 'يحيى', 'يحيى بن معين'),
    ('الطيالسي', 'يحيى', 'يحيى بن معين'),
    ('الميموني', 'يحيى', 'يحيى بن معين'),
    ('ابن المديني', 'يحيى', 'يحيى بن سعيد القطان'),
    (None, 'أبيه', 'أبو حاتم الرازي'),
]
AHMAD_RELATORS = ['المروذي', 'الأثرم', 'صالح', 'عبد الله', 'حنبل', 'أبو طالب',
                  'الميموني', 'مهنا', 'الخلال', 'ابن هانئ']
ANAPHORA = {'أيضا', 'عنه أيضا', 'أيضا عنه'}

def canonical_critic(critic, via, seg_ctx):
    if via:
        for vsub, bare, canon in RELATOR_TABLE:
            if bare == critic and (vsub is None or vsub in via):
                return canon
    if critic == 'أبو عبد الله':
        ctx = (via or '') + ' ' + seg_ctx
        if 'الترمذي' in ctx:
            return 'محمد بن إسماعيل البخاري'
        if any(r in ctx for r in AHMAD_RELATORS):
            return 'أحمد بن حنبل'
    return critic

SEG_SPLIT = re.compile(r'(?=(?:^|\s)(?:وقال|قال|وقيل)\s)')
ATTR = re.compile(r'^(?:وقال|قال|وقيل)\s+(.+?)(?:\s*،?\s*عن\s+(.+?))?\s*[:：]\s*(.*)$', re.S)
ATTR_LI = re.compile(r'^(?:وقال|قال)\s+لي\s+(.+?)\s*[:：]\s*(.*)$', re.S)
CLAUSE_SPLIT = re.compile(r'،\s+|؛\s*|\.\s+')

def find_alias(clause, alias_map):
    for teacher, aliases in alias_map.items():
        for a, kind in aliases.items():
            if a not in clause:
                continue
            if not re.search(re.escape(a) + r'(?=[\s،.]|$)', clause):
                continue
            if kind == 'first' and not any(c in clause for c in NARR_CTX):
                continue  # bare first names bind only in narration contexts
            return teacher, a
    return None, None

GOVERN = [r'في غير\s+', r'إلا في\s+', r'حديثه عن\s+', r'أصحاب\s+',
          r'روايته عن\s+', r'في\s+', r'عن\s+']

def governed_alias(clause, alias_map):
    """A teacher binds a clause's scope only when a governing particle
    (في / عن / حديثه عن / أصحاب ...) directly governs the alias.
    Mere co-occurrence in an anecdote clause is not scope."""
    hits = [(t, a) for t, als in alias_map.items() for a in als if a in clause]
    for teacher, a in hits:
        ea = re.escape(a)
        for g in GOVERN:
            if re.search(g + ea + r'(?=[\s،.]|$)', clause):
                return teacher, a
    return None, None

def clause_records(clause, alias_map, last_teacher):
    """Return list of (scope_kind, teacher, phrases, kind) for one clause.
    kind in {VERDICT, SAMA_NOTE}."""
    phrases = [p for p in PHRASES if p in clause]
    any_teacher, _ = find_alias(clause, alias_map)
    # sama' circumstance: link data, not a verdict (loose binding is fine)
    if re.search(r'(سمع منه|سمعت منه|لم يسمع|إنما سمع)', clause):
        return [('SAMA', any_teacher or last_teacher, [], 'SAMA_NOTE')]
    teacher, alias = governed_alias(clause, alias_map)
    if teacher:
        ea = re.escape(alias)
        if re.search(r'(في غير|سوى|ما عدا|ما خلا)\s+' + ea, clause):
            return [('GLOBAL_EXCEPT_PAIR', teacher, phrases, 'VERDICT')]
        if re.search(r'إلا في\s+' + ea, clause):
            return [('GLOBAL', None, phrases, 'VERDICT'),
                    ('PAIR', teacher, [], 'EXCEPTION')]
        return [('PAIR', teacher, phrases, 'VERDICT')]
    if 'اختلط' in clause or 'تغير حفظه' in clause or 'بأخرة' in clause:
        return [('TIME', None, phrases, 'VERDICT')]
    return [('GLOBAL', None, phrases, 'VERDICT')]

SUPER_PATTERNS = [
    re.compile(r'(أثبت الناس|أوثق الناس|أعلم الناس)\s+(?:في|ب)\s*(\S+(?:\s+\S+)?)'),
]
PAIR_PATTERNS = [
    re.compile(r'أثبت في\s+(\S+)\s+من\s+(\S+(?:\s+بن\s+\S+)?)'),
    re.compile(r'فضل\s+(?:ابن\s+)?(\S+)\s+على\s+(?:ابن\s+)?(\S+)'),
]

def feeds_of(scope, phrases):
    if any(p in PEER_RANK for p in phrases):
        return 'PEER_RANK'
    if scope == 'PAIR' and any(p in SHUDHUDH for p in phrases):
        return 'SHUDHUDH'
    if scope == 'PAIR' and any(p in WEAKENING for p in phrases):
        return 'DELTA_PAIR'
    return 'GLOBAL_VERDICT'

def extract_entry(text):
    sec = split_sections(text)
    alias_map = {t: teacher_aliases(t) for t in sec['teachers']}
    segs = [s.strip() for s in SEG_SPLIT.split(sec['rest']) if s and s.strip()]
    tuples, comparatives, sama_notes, failures = [], [], [], []
    state = {'critic': None, 'via': None}
    seg_id = 0
    for s in segs:
        if not re.match(r'^(وقال|قال|وقيل)\s', s):
            continue
        m_li = ATTR_LI.match(s)
        if m_li:
            via, critic, quote = None, m_li.group(1).strip(), m_li.group(2).strip()
        else:
            m = ATTR.match(s)
            if not m:
                failures.append({'seg': s[:100], 'why': 'attribution regex failed'})
                continue
            first, second, quote = m.group(1).strip(), m.group(2), (m.group(3) or '').strip()
            if second:
                via, critic = first, second.strip()
            else:
                via, critic = None, first
        if critic in ANAPHORA or critic.startswith('أيضا'):
            critic, via = state['critic'], state['via']
            if critic is None:
                failures.append({'seg': s[:100], 'why': 'anaphora, empty register'})
                continue
        else:
            state = {'critic': critic, 'via': via}
        critic = canonical_critic(critic, via, s[:90])
        # comparatives: superlative BEFORE pairwise
        is_comp = False
        for sp in SUPER_PATTERNS:
            cm = sp.search(quote)
            if cm:
                comparatives.append({'type': 'SUPERLATIVE_RANK', 'critic': critic,
                                     'via': via, 'hub_raw': cm.group(2),
                                     'raw': quote[:150],
                                     'bt_expansion': 'synthetic wins vs hub pairwise students, w_sup=1.0'})
                is_comp = True
                break
        if not is_comp:
            for cp in PAIR_PATTERNS:
                cm = cp.search(quote)
                if cm:
                    comparatives.append({'type': 'COMPARATIVE_RANK', 'critic': critic,
                                         'via': via, 'raw': quote[:150],
                                         'match': cm.group(0)})
                    is_comp = True
                    break
        if 'أيهما' in s:
            comparatives.append({'type': 'COMPARATIVE_RANK_QA', 'critic': critic,
                                 'via': via, 'raw': s[:150]})
            is_comp = True
        # clause-level verdict records
        seg_id += 1
        seg_phrases = []
        last_teacher = None
        for clause in CLAUSE_SPLIT.split(quote):
            clause = clause.strip()
            if len(clause) < 3:
                continue
            for scope, teacher, phrases, kind in clause_records(clause, alias_map, last_teacher):
                if teacher:
                    last_teacher = teacher
                seg_phrases.extend(phrases)
                if kind == 'SAMA_NOTE':
                    sama_notes.append({'critic': critic, 'teacher': teacher,
                                       'raw': clause[:120]})
                    continue
                if not phrases and kind != 'EXCEPTION':
                    continue  # teacher mentioned with no verdict phrase: not a verdict
                tuples.append({'critic': critic, 'via': via, 'seg': seg_id,
                               'scope_kind': scope, 'scope_teacher': teacher,
                               'phrases': phrases, 'clause': clause[:130],
                               'feeds': feeds_of(scope, phrases)})
        if not seg_phrases and not is_comp:
            failures.append({'seg': s[:100], 'why': 'no lexicon phrase in any clause',
                             'critic': critic})
    return sec, tuples, comparatives, sama_notes, failures

def pool(tuples):
    groups = {}
    for t in tuples:
        key = (t['critic'], t['scope_kind'], t['scope_teacher'], t['feeds'])
        g = groups.setdefault(key, {'critic': t['critic'], 'scope_kind': t['scope_kind'],
                                    'scope_teacher': t['scope_teacher'],
                                    'feeds': t['feeds'], 'n_obs': 0,
                                    'phrases': [], 'vias': []})
        g.setdefault('_segs', set()).add(t.get('seg'))
        g['phrases'].extend(t['phrases'])
        if t['via']:
            g['vias'].append(t['via'])
    out = []
    for g in groups.values():
        g['n_obs'] = len(g.pop('_segs'))
        out.append(g)
    return out

NEG_LINK = re.compile(r'(لم يسمع من|لم يدرك|لم يلق|لم يصح له سماع من)\s+(.{0,40})')
def load_book(pages_path, toc_path):
    """TOC-authoritative segmentation: each toc title's page_id maps to a
    pages.jsonl row; an entry spans from its title page to the next title."""
    raw = []
    for line in open(pages_path, encoding='utf-8'):
        line = line.strip()
        if line:
            raw.append(json.loads(line))
    raw.sort(key=lambda p: p.get('sequence_num', 0))
    seq_of_page = {p['page_id']: i for i, p in enumerate(raw)}
    bodies = [norm(p.get('body', '')) for p in raw]
    toc = [json.loads(l) for l in open(toc_path, encoding='utf-8') if l.strip()]
    marks = []
    for t in toc:
        i = seq_of_page.get(t['page_id'])
        if i is not None:
            marks.append((i, t['title_text']))
    marks.sort()
    entries = []
    for k, (i, title) in enumerate(marks):
        end = marks[k + 1][0] if k + 1 < len(marks) else len(bodies)
        entries.append((title, '\n'.join(bodies[i:end])))
    return entries

def main():
    entries = load_book(sys.argv[1], sys.argv[2])
    if sys.argv[3] == '--all':
        stats = {'entries': 0, 'with_sections': 0, 'tuples': 0, 'groups': 0,
                 'comparatives': 0, 'superlatives': 0, 'sama_notes': 0,
                 'failures': 0, 'feeds': defaultdict(int), 'scopes': defaultdict(int)}
        garbage = defaultdict(int)
        with open('tahdhib_stage1.jsonl', 'w', encoding='utf-8') as fh:
            for no, text in entries:
                sec, tuples, comps, sama, failures = extract_entry(text)
                groups = pool(tuples)
                stats['entries'] += 1
                stats['with_sections'] += 1 if sec['has_sections'] else 0
                stats['tuples'] += len(tuples)
                stats['groups'] += len(groups)
                stats['comparatives'] += sum(1 for c in comps if c['type'] != 'SUPERLATIVE_RANK')
                stats['superlatives'] += sum(1 for c in comps if c['type'] == 'SUPERLATIVE_RANK')
                stats['sama_notes'] += len(sama)
                stats['failures'] += len(failures)
                for g in groups:
                    stats['feeds'][g['feeds']] += 1
                    stats['scopes'][g['scope_kind']] += 1
                for f in failures:
                    if f.get('critic'):
                        garbage[f['critic']] += 1
                fh.write(json.dumps({'entry': no, 'header': sec['header'][:120],
                                     'teachers_n': len(sec['teachers']),
                                     'students_n': len(sec['students']),
                                     'groups': groups, 'comparatives': comps,
                                     'sama_notes': sama,
                                     'failures_n': len(failures)},
                                    ensure_ascii=False) + '\n')
        stats['feeds'] = dict(stats['feeds']); stats['scopes'] = dict(stats['scopes'])
        stats['top_failure_critics'] = sorted(garbage.items(), key=lambda x: -x[1])[:12]
        print(json.dumps(stats, ensure_ascii=False, indent=1))
        return
    for no, text in entries:
        if sys.argv[3] in no:
            sec, tuples, comps, sama, failures = extract_entry(text)
            negs = [{'phrase': m.group(1), 'context': m.group(2)[:40]}
                    for m in NEG_LINK.finditer(text)]
            print(json.dumps({'entry': no, 'header': sec['header'][:240],
                              'teachers_n': len(sec['teachers']),
                              'students_n': len(sec['students']),
                              'explicit_negative_links': negs,
                              'raw_tuples': len(tuples), 'pooled_groups': pool(tuples),
                              'comparatives': comps, 'sama_notes': sama,
                              'failures': failures}, ensure_ascii=False, indent=1))
            return
    print('ENTRY NOT FOUND')

if __name__ == '__main__':
    main()
