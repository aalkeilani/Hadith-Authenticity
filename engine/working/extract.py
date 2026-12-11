#!/usr/bin/env python3
"""Tahdhib al-Kamal entry extractor — v0.2 (deterministic stage).

Round-5 upgrades over v0.1:
- targeted duplicate-token guard: collapses بن/ابن duplication ONLY
  (arbitrary duplicates are meaningful in quotes: «وهيب وهيب كأنه يوثقه»)
- stateful anaphora register: وقال أيضا / عنه أيضا inherit the last
  (critic, via) instead of creating a phantom critic named أيضا
- relator-disambiguated critic table: (relator, bare name) -> canonical critic
  (الدوري عن يحيى = ابن معين; ابن المديني عن يحيى = يحيى بن سعيد القطان;
   عبد الرحمن بن أبي حاتم عن أبيه = أبو حاتم الرازي)
- teacher alias binding: verdicts cite shuhrah (الزهري) while lists give the
  full lineage (محمد بن مسلم بن شهاب الزهري) -> alias tokens per teacher
  (kunya pair, first name, nisba/last token); global shuhrah index built
  from all Tahdhib headers for fallback / stage-2 routing
- COMPARATIVE_RANK extraction (Bradley-Terry input), kept distinct from
  scoped verdicts: أثبت في T من X, أيهما أحب إليك Q&A segments
Still stage 1 only: failures are reported, not hidden.
"""
import json, re, sys
from collections import defaultdict

DIAC = re.compile(r'[ً-ٰٟـ]')
FOOT = re.compile(r'\([٠-٩0-9]+\)')

def norm(t):
    t = re.sub(r'<[^>]+>', '', t or '')
    t = FOOT.sub('', t)
    t = DIAC.sub('', t)
    # targeted guard: حماد بن بن سلمة -> حماد بن سلمة (name particles only)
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
def entry_key(s):
    return s.translate(AR2EN)

def find_entry(bodies, entry_no_ar):
    pat = re.compile(re.escape(entry_no_ar) + r'\s*-')
    nxt = re.compile(r'\n\s*[٠-٩0-9]{3,4}\s*-\s')
    for i, b in enumerate(bodies):
        m = pat.search(b)
        if m:
            text = b[m.start():]
            j = i + 1
            while j < len(bodies):
                m2 = nxt.search(bodies[j])
                if m2:
                    return text + bodies[j][:m2.start()]
                text += bodies[j]
                j += 1
            return text
    return None

def build_shuhrah_index(bodies):
    """token (kunya pair / nisba) -> set of entry numbers, from all headers."""
    idx = defaultdict(set)
    hdr = re.compile(r'([٠-٩0-9]{3,4})\s*-\s*[^:\n]{0,12}:\s*([^\n]{0,140})')
    for b in bodies:
        for m in hdr.finditer(b):
            no, name = entry_key(m.group(1)), m.group(2)
            for tok in re.findall(r'أبو\s+\S+|أم\s+\S+', name):
                idx[tok.strip()].add(no)
            for tok in re.findall(r'ال\w+ي\b', name):
                idx[tok].add(no)
    return {k: sorted(v) for k, v in idx.items()}

def split_list(chunk):
    chunk = re.sub(r'\s+', ' ', chunk)
    parts = re.split(r'،|,\s', chunk)
    out = []
    for p in parts:
        p = re.sub(r'\([^)]*\)', '', p).strip(' .،')
        if len(p) >= 4:
            out.append(p)
    return out

def split_sections(text):
    t = re.sub(r'\s+', ' ', text)
    m_teach = re.search(r'روى عن[:\s]', t)
    m_stud = re.search(r'روى عنه[:\s]', t)
    if not (m_teach and m_stud):
        return {'header': t, 'teachers': [], 'students': [], 'rest': ''}
    header = t[:m_teach.start()]
    teachers = split_list(t[m_teach.end():m_stud.start()])
    after = t[m_stud.end():]
    m_v = re.search(r'(وقال|قال|وقيل|وقالوا)\s', after)
    if m_v:
        students = split_list(after[:m_v.start()])
        rest = after[m_v.start():]
    else:
        students, rest = split_list(after), ''
    return {'header': header, 'teachers': teachers, 'students': students, 'rest': rest}

STOP = {'بن', 'ابن', 'بنت', 'أبي', 'أبو', 'أم', 'ال', 'بنو'}
def teacher_aliases(name):
    toks = [w for w in re.split(r'\s+', name) if w]
    alias = set()
    if toks:
        alias.add(toks[0])
        alias.add(toks[-1])
    for i, w in enumerate(toks):
        if w in ('أبو', 'أم') and i + 1 < len(toks):
            alias.add(w + ' ' + toks[i + 1])
        if w.startswith('ال') and len(w) > 4:
            alias.add(w)
    return {a for a in alias if a not in STOP and len(a) >= 3}

PHRASES = [
    'أثبت الناس', 'أوثق الناس', 'ليس من كبار أصحاب', 'من كبار أصحاب',
    'ثقة ثبت', 'ثقة حافظ', 'ثقة متقن', 'ثقة', 'صدوق يخطئ', 'صدوق',
    'ليس به بأس', 'لا بأس به', 'ليس بذاك', 'ليس بالقوي', 'صالح الحديث',
    'لين الحديث', 'ضعيف', 'متروك', 'كذاب', 'مضطرب', 'يخطئ كثيرا',
    'يخطئ', 'سيئ الحفظ', 'تغير حفظه', 'اختلط', 'لا يدفع', 'حجة',
]
WEAKENING = {'ليس بذاك', 'ليس بالقوي', 'لين الحديث', 'ضعيف', 'متروك', 'كذاب',
             'مضطرب', 'يخطئ كثيرا', 'سيئ الحفظ'}
PEER_RANK = {'أثبت الناس', 'أوثق الناس', 'من كبار أصحاب', 'ليس من كبار أصحاب'}

# (via substring, bare critic first token) -> canonical critic
RELATOR_TABLE = [
    ('الدوري', 'يحيى', 'يحيى بن معين'),
    ('إسحاق بن منصور', 'يحيى', 'يحيى بن معين'),
    ('أبي خيثمة', 'يحيى', 'يحيى بن معين'),
    ('الطيالسي', 'يحيى', 'يحيى بن معين'),
    ('الميموني', 'يحيى', 'يحيى بن معين'),
    ('ابن المديني', 'يحيى', 'يحيى بن سعيد القطان'),
    ('أبي حاتم', 'أبيه', 'أبو حاتم الرازي'),
    (None, 'أبيه', 'أبو حاتم الرازي'),
]
ANAPHORA = {'أيضا', 'عنه أيضا', 'أيضا عنه'}

def canonical_critic(critic, via):
    if via:
        for vsub, bare, canon in RELATOR_TABLE:
            if bare == critic and (vsub is None or vsub in via):
                return canon
    if critic in ('يحيى',) and via is None:
        return critic  # unresolved bare name; state/pooling keeps it visible
    return critic

SEG_SPLIT = re.compile(r'(?=(?:^|\s)(?:وقال|قال|وقيل)\s)')
ATTR = re.compile(r'^(?:وقال|قال|وقيل)\s+(.+?)(?:\s*،?\s*عن\s+(.+?))?\s*[:：]\s*(.*)$', re.S)

def detect_scope(quote, teacher_alias_map):
    for teacher, aliases in teacher_alias_map.items():
        for a in aliases:
            ea = re.escape(a)
            if re.search(r'في غير\s+' + ea + r'\b', quote):
                return 'PAIR_POS', teacher
            if re.search(r'إلا في\s+' + ea + r'\b', quote):
                return 'PAIR_NEG', teacher
            if re.search(r'في حديثه عن\s+' + ea + r'\b', quote):
                return 'PAIR_NEG', teacher
            if re.search(r'أصحاب\s+' + ea + r'\b', quote):
                return 'PAIR', teacher
            if re.search(r'في\s+' + ea + r'[\s،.]', quote):
                return 'PAIR', teacher
    if 'اختلط' in quote or 'تغير حفظه' in quote or 'بأخرة' in quote:
        return 'TIME', None
    return 'GLOBAL', None

COMP_PATTERNS = [
    re.compile(r'أثبت في\s+(\S+)\s+من\s+(\S+(?:\s+بن\s+\S+)?)'),
    re.compile(r'أثبت الناس في\s+(\S+)'),
    re.compile(r'فضل\s+(?:ابن\s+)?(\S+)\s+على\s+(?:ابن\s+)?(\S+)'),
]

def extract(text, teacher_alias_map):
    sec = split_sections(text)
    rest = sec['rest']
    segs = [s.strip() for s in SEG_SPLIT.split(rest) if s and s.strip()]
    tuples, comparatives, failures = [], [], []
    state = {'critic': None, 'via': None}
    for s in segs:
        if not re.match(r'^(وقال|قال|وقيل)\s', s):
            continue
        m = ATTR.match(s)
        if not m:
            failures.append({'seg': s[:110], 'why': 'attribution regex failed'})
            continue
        first, second, quote = m.group(1).strip(), m.group(2), (m.group(3) or '').strip()
        if second:
            via, critic = first, second.strip()
        else:
            via, critic = None, first
        # stateful anaphora carry-forward
        if critic in ANAPHORA or critic.startswith('أيضا'):
            critic, via = state['critic'], state['via']
            if critic is None:
                failures.append({'seg': s[:110], 'why': 'anaphora with empty state register'})
                continue
        else:
            state = {'critic': critic, 'via': via}
        critic = canonical_critic(critic, via)
        phrases = [p for p in PHRASES if p in quote]
        kind, teacher = detect_scope(quote, teacher_alias_map)
        # comparative patterns inside the quote
        comp_hit = False
        for cp in COMP_PATTERNS:
            cm = cp.search(quote)
            if cm:
                comparatives.append({'type': 'COMPARATIVE_RANK', 'critic': critic,
                                     'via': via, 'raw': quote[:160],
                                     'match': cm.group(0)})
                comp_hit = True
                break
        if 'أيهما' in quote or 'أيهما' in s:
            comparatives.append({'type': 'COMPARATIVE_RANK_QA', 'critic': critic,
                                 'via': via, 'raw': s[:160]})
            comp_hit = True
        rec = {'critic': critic, 'via': via, 'quote': quote[:220],
               'phrases': phrases, 'scope_kind': kind, 'scope_teacher': teacher}
        if any(p in PEER_RANK for p in phrases):
            rec['feeds'] = 'PEER_RANK'
        elif teacher and any(p in WEAKENING for p in phrases):
            rec['feeds'] = 'DELTA_PAIR'
        else:
            rec['feeds'] = 'GLOBAL_VERDICT'
        tuples.append(rec)
        if not phrases and not comp_hit:
            failures.append({'seg': s[:110], 'why': 'no lexicon phrase matched',
                             'critic': critic})
    return sec, tuples, comparatives, failures

def pool(tuples):
    groups = {}
    for t in tuples:
        key = (t['critic'], t['scope_kind'], t['scope_teacher'])
        g = groups.setdefault(key, {'critic': t['critic'], 'scope_kind': t['scope_kind'],
                                    'scope_teacher': t['scope_teacher'], 'n_obs': 0,
                                    'phrases': [], 'vias': [], 'feeds': t['feeds']})
        g['n_obs'] += 1
        g['phrases'].extend(t['phrases'])
        if t['via']:
            g['vias'].append(t['via'])
    return list(groups.values())

NEG_LINK = re.compile(r'(لم يسمع من|لم يدرك|لم يلق|لم يصح له سماع من)\s+(.{0,40})')

def main():
    bodies = load_pages(sys.argv[1])
    if sys.argv[2] == '--index':
        idx = build_shuhrah_index(bodies)
        json.dump(idx, open('shuhrah_index.json', 'w', encoding='utf-8'),
                  ensure_ascii=False)
        print(f'shuhrah index: {len(idx)} alias tokens')
        return
    text = find_entry(bodies, sys.argv[2])
    if not text:
        print('ENTRY NOT FOUND'); return
    pre = split_sections(text)
    alias_map = {t: teacher_aliases(t) for t in pre['teachers']}
    sec, tuples, comps, failures = extract(text, alias_map)
    negs = [{'phrase': m.group(1), 'context': m.group(2)[:40]}
            for m in NEG_LINK.finditer(text)]
    out = {'entry': sys.argv[2], 'header': sec['header'][:240],
           'teachers_n': len(sec['teachers']), 'students_n': len(sec['students']),
           'explicit_negative_links': negs,
           'raw_tuples': len(tuples), 'pooled_groups': pool(tuples),
           'comparatives': comps, 'failures': failures}
    print(json.dumps(out, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
