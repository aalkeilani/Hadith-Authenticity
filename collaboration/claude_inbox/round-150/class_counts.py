"""The defect classes of ruling 148, counted on the same text for e19 and e20 (decision 135). Run in a work directory with both binders:
  python class_counts.py BOOK[,BOOK...]      BOOK one of the Six Books or ahmad; what e20 still misses goes to class_BOOK.jsonl
The comma class looks only before the last man of a chain, so that lists in the hadith's own words do not count. A class counts units whose text names a man, by a pattern of its own, and whose e19 chains do not hold him; «read» are those whose e20 chains do.
For «blocked» classes (a man told of through «بلغني», or who asks the Prophet) it counts the units where e20 took him, which must be 0."""
import sys, re, json, importlib.util as iu
from collections import Counter, defaultdict
sys.path.insert(0, '.'); BOOKS = sys.argv[1].split(','); sys.argv = ['x']
import fusion_v49e19 as A, fusion_v49e20 as B
DROP = {'بن', 'ابن', 'هو', 'وهو', 'يعني', 'بنت', 'ابنه'}
def key(w):
    w = {'ابي': 'اب', 'ابا': 'اب', 'ابو': 'اب'}.get(w, w)
    return w[:-1] if len(w) > 3 and w.endswith('ا') else w
BAD = ('رسول', 'النبي', 'باب', 'كتاب', 'صلي الله عليه وسلم', 'نبي الله')
WHOLE = re.compile(r'(?:^|\s)(?:رسول|النبي|باب|كتاب)(?:\s|$)|صلي الله عليه وسلم|نبي الله')
HON = r'(?:[\ufd40-\ufd4f\ufdfa\ufdfb]|رضي الله عن(?:ه|ها|هما|هم))'
COMMA = re.compile(r'(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|سمعت|عن)\s+([^،.؛:\n]{2,40})،\s+(و(?!حدث|اخبر|انبا|سمع|عن|قال|كان|هو|هي|لا|لم|ما|ان|في|من|علي|الي|قد|ليس|لكن)[^،.؛:\n]{2,40})،?\s*(?:قالا|قالوا|جميعا|كلاهما|كلهم)?[:\s،]*(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|عن)\s')
TOLD = re.compile(r'(?:^|[\s،؛:.])ان\s+([^،.؛:]{2,45}?)\s+(حدثاه|اخبراه|حدثه|اخبره|حدثهم|اخبرهم|حدثته|اخبرته)(?=[\s،.:؛]|$)')
AN = re.compile(r'(?:^|[\s،؛:.])ان\s+')
SAID = re.compile(r'^(?P<subj>(?:[\u0621-\u064a]+\s+){1,6}?)(?:[،:]\s*)?(?P<pred>قالت|قال|يقول|تقول|كان يقول|كانت تقول|كان يحدث|كانت تحدث|سئل|سئلت)\b(?P<after>.*)', re.S)
ANON = set('رجلا رجل امراه اعرابيا اعرابي يهوديا يهودي نصرانيا غلاما غلام عبدا شيخا جاريه صبيا فتاه قوما قوم ناسا ناس رهطا وفدا نفرا مكاتبا سائلا مسكينا مخنثا نسوه الناس قريشا يهود اليهود النصاري الانصار المهاجرين العرب اناسا فتي جبريل الله ربك ربنا رسول النبي نبي محمد'.split())
KINW = set('اباه ابيه ابي ابوه اباهم اباها ابوها ابيها امه امي امها جده جدي جدته عمه عمي عمته خاله خالي خالته اخاه اخيه اخوه اخي اخته زوجها امراته ابنه ابنته مولاه صاحبه'.split())
NOT = set('قال قالت ان انه انها عن حدثني اخبرني سمعت الذي التي لما اذا اذ ما لا لم كان كانت هذا هذه ذلك كل من بعض احد اهل بني'.split())
def words(n): return [key(w) for w in re.findall(r'[^\W\d_]+', n) if w not in DROP]
def holds(chains, n):
    w = words(n)[:2]
    return any(all(x in v or 'و' + x in v for x in w) for c in chains for m in c for v in [words(m)])
def units(b):
    if b != 'ahmad':
        yield from A.load_units(b); return
    src = open('musnad_fusion15.py', encoding='utf-8').read(); M = {}; i = src.index('RE_QATII'); exec('import re\n' + src[i:src.index('KIN = ')], M)
    for u in map(json.loads, open('musnad_units.jsonl', encoding='utf-8')):
        if not u.get('continuation'): yield u['num'], M['normalize_unit'](u['body'][:3000])[0]
def dropped(b):
    """Names CHAIN_RE finds in the isnad and e19's line 496 throws away."""
    b = A._HAWALA_PAREN.sub(' ح ', A._DOTS.sub(' ', b)); b = A._par_shaykh(A._THAT_COMMA.sub(A._that_comma, b)); b, _ = A._ALL_QALA.subn(lambda m: m.group('keep'), b)
    for seg in re.split(r'\sح\.?\s+(?=(?:و?قال[:\s]*)?و?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حثنا))', b):
        n, end = 0, 0
        for m in A.CHAIN_RE.finditer(seg[:1200]):
            x = re.sub(r'\s+', ' ', (m.group('n1') or m.group('n2') or m.group('n3') or '').strip(' ،'))
            if n and m.start() - end > A._GAP_CAP: break
            if re.fullmatch(r'[\u0621-\u064a]{2}', x) and x not in ('ان', 'من', 'ما', 'لا'): yield 'two letters', x
            elif len(x) >= 3 and any(w in x for w in BAD) and not WHOLE.search(x): yield 'word inside a name', x
            if len(x) >= 3 and not any(w in x for w in BAD): n += 1; end = m.end()
            if m.group('t1') is not None or m.group('t2') is not None or (m.group('n3') is not None and m.group('c3') is None):
                if n >= 2: break
                n = 0; continue
            if A._prophet_next(seg[:1200], m) or n >= 12: break
def tail(b, c):
    p = 0
    for n in c:
        k = b.find(A.norm(n), p)
        if k < 0: return None
        p = k + len(A.norm(n))
    return b[p:p + 350]
tot = defaultdict(Counter)
for bk in BOOKS:
    out = open(f'class_{bk}.jsonl', 'w', encoding='utf-8'); C = defaultdict(Counter)
    for n, t in units(bk):
        o, e, b = A.extract_all_chains(t), B.extract_all_chains(t), A.norm(t); H = []
        H += dropped(b)
        m = COMMA.search(b[:600]); z = max((x for c in o + e for x in [b.find(A.norm(c[-1]))]), default=0)
        if m and m.end() <= max(z, 60) + 12: H.append(('comma before «و»', m[1].strip()))
        T = tail(b, o[0]) if o else None
        if T:
            m = TOLD.search(T[:75])
            if m and not m.start() and not set(m[1].split()) & NOT and m[1].split()[0] not in KINW | ANON: H.append(('two told him' if m[2][-2:] == 'اه' else 'X told him', m[1]))
            a = AN.search(T[:65])
            if a:
                bet, rest = re.sub(HON, '', T[:a.start()]), re.sub(HON, ' ', T[a.end():]); m = SAID.match(rest)
                s = m['subj'].strip(' ،:') if m else ''
                if s and not set(s.split()) & NOT and s.split()[0] not in KINW | ANON:
                    f = (re.findall(r'[\u0621-\u064a]+', m['after'][:40]) + ['', ''])[:2]
                    if re.search(r'بلغ|يقال|زعموا|ذكروا|(?:حدثت|اخبرت)(?:\s|$)', bet): k = 'blocked: heard of'
                    elif f[0] == 'يا' and f[1] in ('رسول', 'نبي'): k = 'blocked: asks the Prophet'
                    elif f[0][:1] == 'ل' and f[0] not in ('لا', 'لم', 'لن', 'لو', 'لما', 'ليس', 'لولا', 'لقد', 'لئن', 'ليست'): k = 'speaks to someone (not asked for)'
                    elif bet.strip(' ،:؛.-') in ('', 'حدثه', 'اخبره', 'حدثهم', 'اخبرهم', 'حدثته', 'اخبرته', 'انه اخبره', 'انه حدثه'): k = '«أن X سئل»' if m['pred'][:3] == 'سئل' else '«أن X قال»'
                    else: k = ''
                    if k: H.append((k, s))
        for k, x in dict.fromkeys(H):
            if holds(o, x): continue
            y = holds(e, x); C[k]['e19 misses'] += 1; C[k]['e20 reads'] += y
            if y == k.startswith('blocked'): out.write(json.dumps({'k': k, 'b': bk, 'num': n, 'man': x, 'e19': o[:2], 'e20': e[:2], 'text': b[:330]}, ensure_ascii=False) + '\n')
    for k in C: tot[k] += C[k]
    print(bk, {k: (v['e19 misses'], v['e20 reads']) for k, v in C.items()}, flush=True)
json.dump({k: dict(v) for k, v in tot.items()}, open(f'class_total_{BOOKS[0]}.json', 'w', encoding='utf-8'), ensure_ascii=False)