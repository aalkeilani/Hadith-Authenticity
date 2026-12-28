"""Item E, round E2: Taqrib-join audit — Claude Code, for review by Antigravity.

Role: analysis only, NO mutation. Checks every row's Taqrib join against the row's own
Tahdhib header by nasab, and matches the Taqrib-derived synthesis rows (uid > 9830, the
"taqrib_crossbook_recovery" rows) to the backbone rows they duplicate.

Why: round 114 logged row 3482 (Ibn 'Umar) with death 224 and tabaqa 9. The cause is a
SWAPPED join — 3482 holds Taqrib #3495 (عبد الله بن عمر النميري) while row 3003 (that
Numayri) holds #3490 (Ibn 'Umar). The Taqrib join feeds tabaqa (binder era transitions,
death windows), death backfill, and the held-out Taqrib labels of the Spearman benchmark.
The earlier duplicate audit (dup_audit2) matched cores by prefix and missed pairs whose
Taqrib name carries an orthographic gloss inside the nasab («نفيع ابن الحارث ابن كلدة
بفتحتين ابن عمرو»), so Abu Bakra 10905 / 5914, Tawus 10226 / 9054 … came out NONE.

Matching (normalized for MATCHING only; stored text is never touched):
 - harakat/tatweel stripped, أإآ->ا, ة->ه, ى->ي, «وو»->«و» (طاووس / طاوس, داوود / داود);
 - Taqrib glosses removed: from a gloss token (بفتح…, بضم…, بكسر…, بالتصغير, مصغر, مهملة,
   معجمة, …) up to the next nasab connector (ابن / بن / ابو / ابي) or the end;
 - nasab = [ism, father, grandfather, …] with «ابو/ابي/ام/عبد X» as one unit.
Verdicts for a joined row (header nasab H, Taqrib nasab T):
 AGREE     H and T agree on every shared position and share >= 2 positions;
 SHORT     they agree but share only the ism (too little to confirm);
 CONFLICT  they differ on some shared position (ism, father or grandfather).
Synthesis -> backbone candidates: a backbone row whose header nasab agrees with the
synthesis row's Taqrib nasab on >= 3 positions (or >= 2 positions plus a shared nisba
token), with the uniqueness test: no second backbone row passes.

Ruling 119 (Antigravity) fixes: leading «ابنة/بنت X» kept as the ism; nisbas exclude the
nasab's own words; «بغير/بلا إضافة» glosses; standalone «عبد» not glued onto a nisba;
Taqrib «[correction]» brackets; header lead-ins («ومن الأوهام:», «وأما:», «وممن …:»), glued
«تمييز»/«بن», 3-4 letter sigla blocks, 2-letter isms; a cross-referenced header whose own
entry follows the reference (XREF_AGREE; a SHORT tail counts when it shares two true nisbas); Taqrib Mubhamat never twin (SYN_MUBHAM); mubhamat
index chunks out of the (ism, father) index; swaps need cross fits >= 2.5 and strict
uniqueness in the bucket.

Inputs (cwd): tahdhib_merged_v49ksb.jsonl, graph_v49g3_edges.jsonl.
Outputs: itemE2_taqrib_audit.jsonl (one record per row with a Taqrib join or synthesis
match) and a summary on stdout. stdlib only.
"""
import json, re, collections

HARAKAT = re.compile(r'[ؐ-ًؚ-ٰٟۖ-ۭـ]')
def norm(s):
    s = HARAKAT.sub('', s or '')
    s = re.sub('[أإآٱ]', 'ا', s).replace('ة', 'ه').replace('ى', 'ي').replace('ؤ', 'و').replace('ئ', 'ي')
    s = s.replace('وو', 'و')
    s = re.sub(r'[^ء-ي\s]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

CONN = {'ابن', 'بن', 'بنت', 'ابنه'}
GLOSS = re.compile(r'^(?:و?ب(?:فتح|ضم|كسر|سكون|التصغير|التشديد|تشديد|الفتح|الضم|الكسر|المهمل|المعجم|مهمل|معجم|نون|التحتاني|تحتاني|الموحد|موحد|المثلث|مثلث|المثنا|مثنا|الفاء|القاف|الزاي|الراء|الياء|اليا|الواو|التخفيف|تخفيف|الجيم|الحاء|الخاء|العين|الغين|الصاد|الضاد|الطاء|الظاء|اللام|الميم|الهاء|التاء|الثاء|الكاف|الشين|السين|الذال|الدال)\S*|مصغر\S*|مفتوح\S*|مكسور\S*|مضموم\S*|مهمل\S*|معجم\S*|بغير|بلا)$')
KUN = {'ابو', 'ابي', 'ام', 'عبد'}

def strip_gloss(toks):
    out, skip = [], False
    for t in toks:
        if GLOSS.match(t):
            skip = True; continue
        if skip and (t in CONN or t in ('ابو', 'ابي')):
            skip = False
        if not skip:
            out.append(t)
    return out

DIVINE_I = {'الاعلي', 'العلي', 'الغني', 'الباقي', 'الهادي', 'الولي', 'القوي', 'الباري', 'المعطي'}
def _glue(t, nxt):
    """May «t nxt» form one name unit? «عبد» is not glued onto a gloss («عبد بغير إضافة») or an
    «ال…ي» nisba («عمران بن عبد المعافري»), except the divine names in -ي (عبد العلي, عبد الغني)."""
    if t != 'عبد':
        return True
    if nxt in ('بغير', 'بلا', 'ابو', 'ابي', 'ام'):
        return False
    return not (nxt.startswith('ال') and nxt.endswith('ي') and nxt not in DIVINE_I)
def nasab(toks):
    out, i, expect = [], 0, True
    if len(toks) >= 2 and toks[0] in ('ابنه', 'بنت'):     # «ابنة زيد بن ثابت»: the daughter, not Zayd
        out.append(toks[0] + ' ' + toks[1]); i, expect = 2, False
    while i < len(toks):
        t = toks[i]
        if t in CONN:
            expect = True; i += 1; continue
        if not expect:
            break
        if ((t in KUN or (t == 'عبيد' and i + 1 < len(toks) and toks[i + 1] == 'الله'))
                and i + 1 < len(toks) and toks[i + 1] not in CONN and _glue(t, toks[i + 1])):
            out.append(('ابي ' if t in ('ابو', 'ابي') else t + ' ') + toks[i + 1]); i += 2
        else:
            out.append(t); i += 1
        expect = False
    return out

# sigla tokens: 1-2 letters, or up to 4 glued letters when a colon follows («دعس:», «دسي:»);
# never «أم» (a kunya, «أم عيسى»).
SIGLA_TOK = (r'(?:(?!أم(?=[\s:：)]|$))(?:[خمدتسقعهأبجرلصكنفيزي٤]{1,4}(?=\s*[:：])'
             r'|[خمدتسقعهأبجرلصكنفيزي٤]{3,4}(?=\s+[خمدتسقعهأبجرلصكنفيزي٤]{1,4}\s*[:：])'
             r'|[خمدتسقعهأبجرلصكنفيز٤]{1,2})'
             r'|تمييز)')
SIGLA_BLOCK = re.compile(r'^\s*\(?\s*(?:' + SIGLA_TOK + r'(?=[\s:：)]|$)\s*[:：)]?\s*)+')
def header_toks(h):
    """Name tokens of a Tahdhib header. Strips, in order: a section heading («من اسمه أصبغ -»,
    «من اسمه جعفر وجعيل»), the printed entry number («٣٤٤١ -»), the sigla block («ع:»,
    «(تمييز)», «خ م د س:» — tokens of 1-2 letters only, so no name is eaten), and a
    «… يقال له:» lead-in; cuts at «روى/روي/روت/يروي عن», «عن:», and the first comma, period
    or bracket."""
    h = h or ''
    m = re.match(r'^\s*وممن يسمى\s+([^:：]{3,40})[:：]\s*[\d٠-٩]*\s*[-–]?\s*$', h)
    if m:                                         # «وممن يسمى هارون بن سعد: ٦٥١٣ -» — the name is in the lead-in
        h = m.group(1)
    h = re.sub(LEADIN, '', h)
    h = re.sub(r'^\s*باب [^\d٠-٩]{0,40}?(?=من اسمه|[\d٠-٩])', '', h)   # «باب الهاء من اسمه هارون ٦٥٠٥ - س:», «باب السين ٧٨٥٤ - د:»
    h = re.sub(r'^\s*من اسمه[^\d٠-٩•:]*?(?=[\d٠-٩•]|\s[-–]\s)\s*[-–•]?\s*', '', h)
    h = re.sub(r'^\s*روى له[^-–]{0,40}[-–]\s*', '', h)        # «روى له الجماعة. - بخ: أيوب …»
    h = re.sub(r'^\s*[•\-–]\s*', '', h)
    h = re.sub(r'^\s*[\d٠-٩]+\s*[-–]?\s*', '', h)
    h = re.sub(r'^(\s*\(?)تمييز(?=[^\s:：)])', r'\1تمييز ', h)      # glued «تمييزحفص»
    h = SIGLA_BLOCK.sub('', h, count=1)
    h = re.sub(LEADIN, '', h)                     # «٤١٧٣ - تمييز وأما: عمار …»
    h = re.sub(r'^\s*[•\-–]\s*', '', h)
    m = re.search(r'يقال له\s*:', h[:60])
    if m and not re.search(r'(?<!\w)(?:بن|ابن)(?!\w)', h[:m.start()]):   # a lead-in, not an alias
        h = h[m.end():]
    h = re.split(r'روي عن|روى عن|روت عن|يروي عن|(?<!\w)عن\s*:', h)[0]
    h = re.split(r'[،,(\[.]', h)[0]
    hn = re.sub(r'(?<=[ء-ي]{3})بن(?=\s)', ' بن', norm(h))   # glued «عثمانبن»
    toks = hn.split()
    while toks and ((len(toks[0]) <= 2 and toks[0] not in ('ام',)
                     and not (len(toks) > 1 and toks[1] in CONN))      # «حر بن مالك», «ذر بن عبد الله»
                    or toks[0] == 'تمييز'):
        toks = toks[1:]
    return toks

XREF = re.compile(r'(?:يأتي|ياتي|سيأتي|تقدم|تقدمت)[^.]{0,40}\.\s*(?=[\d٠-٩]*\s*[-–]?\s*(?:\(?\s*[^\s:：]{1,5}\s*\)?\s*){1,8}[:：])')
def header_tail_toks(h):
    """Name tokens of the entry that FOLLOWS a cross-reference prefix in the same header
    («إياس بن ثعلبة … يأتي في الكنى. - د س: إياس بن الحارث …»), or None."""
    m = XREF.search(h or '')
    if not m:
        return None
    t = header_toks(h[m.end():])
    return t or None

LEADIN = re.compile(r'^\s*(?:ومن الأوهام|ومن الاوهام|وأما|واما|وممن [^:：]{0,70}?)\s*[:：]\s*')

ALT = re.compile(r'(?<!\w)(?:ويقال|وقيل|يقال|وهو|هو)(?!\w)\s*:?\s*([^،.:]{3,60})')
def header_alternates(h, H):
    """Alternative names the header itself gives («قيس بن مروان، وهو قيس بن أبي قيس»,
    «سالم بن دينار، ويقال ابن راشد»): a list of nasab chains; an «ابن X» alternate keeps
    the header's ism."""
    out = []
    for m in ALT.finditer(norm(re.split(r'روي عن|روى عن|روت عن', h or '')[0])):
        toks = m.group(1).split()
        if not toks:
            continue
        if toks[0] in CONN and H:
            alt = [H[0]] + nasab(['_'] + toks)[1:]
        else:
            alt = nasab(toks)
        if alt:
            out.append(alt)
    return out

def taqrib_toks(name, bracket_replaces=False):
    """Taqrib name tokens, glosses removed. Editorial brackets normally INSERT text and are
    read as plain text; with bracket_replaces a one-word bracket replaces the word before it
    («عبيدة [عبيس]» -> عبيس), tried only when the plain reading conflicts."""
    name = name or ''
    if bracket_replaces:
        name = re.sub(r'\S+\s*\[([^\]\[\s]{2,20})\]', r'\1', name)
    return strip_gloss(norm(name).split())

def nisbas(toks):
    """True nisbas / laqabs: «ال…» tokens that are NOT words of the nasab chain itself
    («الحارث» in «نفيع بن الحارث», «الملك» in «عبد الملك» are names). Laqabs without -ي
    (التمار, الأزرق, البزاز) stay: they discriminate homonyms."""
    nw = {w for u in nasab(toks) for w in u.split()}
    # a token right after «عبد» is the theophoric half of a name («أبو عبد العزيز»), never a nisba
    # (review E2: row 7000 'shared' «العزيز» with Taqrib «أبو عبد العزيز»)
    return {t for k, t in enumerate(toks) if t.startswith('ال') and len(t) > 3 and t not in ('الله', 'الرحمن')
            and t not in nw and not (k and toks[k - 1] == 'عبد')}

MUBHAM_MARK = ('[]', 'حدثني فلان', 'عن امرا', 'عن رجل')
def taqrib_mubham(tq):
    """Taqrib Mubhamat entries (men 8503-8524, women >= 8787) name nobody: never a twin."""
    try:
        no = int(str(tq.get('no') or '').strip())
    except ValueError:
        no = None
    nm = norm(tq.get('name') or '')
    return (no is not None and (8503 <= no <= 8524 or no >= 8787)) or any(norm(m) in nm for m in MUBHAM_MARK if m != '[]') or '[]' in (tq.get('name') or '')

def _key(x):
    """Comparison key for one nasab unit: no article, no trailing hamza/alif, no kunya word."""
    x = re.sub(r'^(?:ابي|ام) ', '', x)
    x = re.sub(r'^ال', '', x)
    return re.sub(r'[ءا]+$', '', x)

def _edit1(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        d = [k for k in range(len(a)) if a[k] != b[k]]
        return len(d) <= 1 or (len(d) == 2 and d[1] == d[0] + 1 and a[d[0]] == b[d[1]] and a[d[1]] == b[d[0]])   # one substitution or one transposition (معسود / مسعود)
    if len(a) > len(b):
        a, b = b, a
    return any(a == b[:k] + b[k + 1:] for k in range(len(b)))

def compare(H, T):
    """AGREE / SHORT / VARIANT (one spelling-distance unit) / CONFLICT, with the position."""
    n = min(len(H), len(T))
    variant = None
    for k in range(n):
        a, b = _key(H[k]), _key(T[k])
        if a == b:
            continue
        if variant is None and len(a) >= 3 and _edit1(a, b):
            variant = k
            continue
        return 'CONFLICT', k
    if variant is not None:
        return 'VARIANT', variant
    return ('AGREE' if n >= 2 else 'SHORT'), n

if __name__ == '__main__':
    rows = [json.loads(l) for l in open('tahdhib_merged_v49ksb.jsonl', encoding='utf-8')]
    deg = collections.Counter()
    for l in open('graph_v49g3_edges.jsonl', encoding='utf-8'):
        o = json.loads(l); deg[o['student']] += 1; deg[o['teacher']] += 1
    BACKBONE = 9830
    htoks = [header_toks(r.get('header')) for r in rows]
    hnas = [nasab(t) for t in htoks]
    idx = collections.defaultdict(list)          # (ism, father) -> backbone rows
    def mubham_chunk(h):
        h = h or ''
        return h.lstrip().startswith('•') or (not re.match(r'\s*[\d٠-٩]', h) and re.search(r'(?<!\w)عن\s*[:：]', h[:80]))
    for i in range(BACKBONE + 1):
        if rows[i].get('merged_into') is None and len(hnas[i]) >= 2 and not mubham_chunk(rows[i].get('header')):
            idx[tuple(hnas[i][:2])].append(i)
    out, cnt = [], collections.Counter()
    for i, r in enumerate(rows):
        if r.get('merged_into') is not None:
            continue
        tq = r.get('taqrib')
        rec = {'row': i, 'degree': deg[i], 'header_nasab': hnas[i]}
        if tq and tq.get('name'):
            tt = taqrib_toks(tq['name']); T = nasab(tt)
            if i > BACKBONE and taqrib_mubham(tq):
                rec.update(kind='synthesis', taqrib_no=tq.get('no'), taqrib_nasab=T, candidates=[])
                v = 'SYN_MUBHAM'
            elif i > BACKBONE:
                # synthesis row: its header IS the Taqrib name; find the backbone twin
                cands = []
                for j in idx.get(tuple(T[:2]), []):
                    v, n = compare(hnas[j], T)
                    if v != 'AGREE':
                        continue
                    shared_nis = nisbas(htoks[j]) & nisbas(tt)
                    if n >= 3 or shared_nis:
                        cands.append({'row': j, 'shared': n, 'nisba': sorted(shared_nis),
                                      'backbone_taqrib': (rows[j].get('taqrib') or {}).get('no'),
                                      'backbone_degree': deg[j]})
                rec.update(kind='synthesis', taqrib_no=tq.get('no'), taqrib_nasab=T, candidates=cands)
                v = 'SYN_UNIQUE' if len(cands) == 1 else 'SYN_AMBIG' if cands else 'SYN_NONE'
            else:
                v, n = compare(hnas[i], T)
                if v == 'CONFLICT' and any(compare(alt, T) == ('AGREE', 2) or compare(alt, T)[0] == 'AGREE'
                                           for alt in header_alternates(r.get('header'), hnas[i])):
                    v = 'ALT_AGREE'      # the Taqrib uses a name the header itself gives as an alternate
                if v == 'CONFLICT' and '[' in tq['name']:
                    vb, nb = compare(hnas[i], nasab(taqrib_toks(tq['name'], True)))
                    if vb == 'AGREE':
                        v, n = 'AGREE', nb  # the editor's bracketed correction is the row's name
                if v == 'CONFLICT':
                    tail = header_tail_toks(r.get('header'))
                    cv = compare(nasab(tail), T)[0] if tail else None
                    if cv == 'AGREE' or (cv == 'SHORT' and len(nisbas(tail) & nisbas(tt)) >= 2):   # SHORT = ism only: needs 2 true nisbas (4618; not 6780)
                        v = 'XREF_AGREE'  # the row's own entry follows a cross-reference to someone else
                if v == 'CONFLICT':
                    v = 'CONFLICT_NAME' if n <= 1 else 'CONFLICT_DEEP'
                rec.update(kind='join', taqrib_no=tq.get('no'), taqrib_nasab=T, taqrib_tabaqa=tq.get('tabaqa'),
                           pos=n, join_method=tq.get('join_method'))
                if v == 'CONFLICT_NAME':
                    # where does this Taqrib entry belong? backbone rows agreeing on >= 2 positions
                    home = []
                    for j in idx.get(tuple(T[:2]), []):
                        if j == i:
                            continue
                        vj, nj = compare(hnas[j], T)
                        if vj == 'AGREE' and (nj >= 3 or nisbas(htoks[j]) & nisbas(tt)):
                            home.append({'row': j, 'shared': nj, 'its_taqrib': (rows[j].get('taqrib') or {}).get('no')})
                    rec['home_candidates'] = home
            rec['verdict'] = v
            cnt[v] += 1
            out.append(rec)
    # SWAP detector: two joined backbone rows i, j sharing (ism, father) whose Taqrib entries
    # each fit the OTHER row strictly better (agreeing positions + 0.5 for a shared nisba).
    def fit(i, tt):
        v, n = compare(hnas[i], nasab(tt))
        if v not in ('AGREE', 'SHORT'):
            return -1.0
        return n + (0.5 if nisbas(htoks[i]) & nisbas(tt) else 0.0)
    ttoks = {i: taqrib_toks(rows[i]['taqrib']['name']) for i in range(BACKBONE + 1)
             if rows[i].get('merged_into') is None and (rows[i].get('taqrib') or {}).get('name')}
    by_rec = {rec['row']: rec for rec in out}
    swaps = []
    for key, members in idx.items():
        js = [m for m in members if m in ttoks]
        for a_ in range(len(js)):
            for b_ in range(a_ + 1, len(js)):
                i, j = js[a_], js[b_]
                fij, fji = fit(i, ttoks[j]), fit(j, ttoks[i])
                if not (fij > fit(i, ttoks[i]) and fji > fit(j, ttoks[j])):
                    continue
                # ruling 119: both cross fits >= 2.5, and each entry fits its new row strictly
                # better than any other row of the bucket (no half-swaps inside cycles / chains)
                others = [m for m in members if m not in (i, j)]
                if (fij >= 2.5 and fji >= 2.5
                        and all(fij > fit(m, ttoks[j]) for m in others)
                        and all(fji > fit(m, ttoks[i]) for m in others)):
                    swaps.append((i, j))
    # a row in more than one candidate swap (8163 with 1426 and 8699) is ambiguous: no swap
    inv = collections.Counter(x for p in swaps for x in p)
    for i, j in swaps:
        ok = inv[i] == 1 and inv[j] == 1
        for x, y in ((i, j), (j, i)):
            by_rec[x].setdefault('swap_candidates', []).append(y)
            if ok:
                by_rec[x]['swap_with'] = y
                by_rec[x]['verdict'] = 'SWAP'
            elif by_rec[x]['verdict'] != 'SWAP':
                by_rec[x]['verdict'] = 'SWAP_AMBIG'
    cnt = collections.Counter(rec['verdict'] for rec in out)
    with open('itemE2_taqrib_audit.jsonl', 'w', encoding='utf-8', newline='\n') as f:
        for rec in out:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    print('verdicts', dict(cnt))
