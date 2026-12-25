"""Item E, round E2: Companion-flag (is_sahabi) audit — Claude Code, for review by Antigravity.

Role: analysis only, NO mutation.

Why: Stage-1 (extract13.py) sets is_sahabi = SAHABI_RE found anywhere in the FIRST 2,000
characters of the entry. That window covers the teacher list, so «روى عن: رجل من أصحاب
النبي» or «… وله صحبة» said of a TEACHER flags the narrator himself (e.g. 'Abd al-Malik ibn
'Umayr, Mansur ibn al-Mu'tamir). The finalizer also sets it from Taqrib tabaqa 1, which a
misjoin can import or lose (Ibn 'Umar, row 3482, is NOT flagged). The flag gives a
narrator the Companion prior in Pass-1 (fit_pass1_ent19: mu_s/sd_s) and skips the
footprint fidelity default in the binder (fusion_v49e11.footprint_eta).

Rule v2 (Tahdhib text only; Taqrib is not an input):
 (a) a Companion formula in the entry's OWN OPENING — the body before the first
     «روى عن / روي عن / روت عن» — matched on word boundaries: «له/لها صحبة», «صحابي(ة)»,
     «أدرك النبي», «شهد بدرا», «من أصحاب النبي/رسول الله», «له/لها رؤية», «عداده / معدود في
     الصحابة», «من (مشاهير) الصحابة», «مختلف في صحبته», «أسلم» / «هاجر» / «بايع» only as
     verbs (followed by a time, manner or object word — never the names «زيد بن أسلم»,
     «عميرة بن هاجر»), «خادم / صاحب رسول الله», «وفد على النبي»;
     «مولى النبي», «زوج النبي», «أم المؤمنين» are NOT used: al-Mizzi applies them to
     descendants (الحسن بن أسامة … مولى رسول الله) and to relatives (ابن أخت أم حبيبة زوج
     النبي);
 (b) or the entry's teacher list OPENS with the Prophet («روى عن: النبي ﷺ», «عن: النبي ﷺ»)
     and «مرسل» does not follow within 40 characters;
 and no negative frame in the opening («ليست / ليس له صحبة», «لا صحبة له», «ولا يصح»,
 «أرسل عن النبي», «مرسل», «لم يدرك»).
v2b (ruling 119, Antigravity; still Tahdhib text only): a formula is vetoed when its own
clause names another person (وجده، وأبوه، وكان أبوه، وعمه، وخاله، وأخوه، وأمه، وجدته، رأى،
مولى لـ، رجل من، نفر من); bare «أدرك النبي» dropped (Mukhadram); NEG adds «لم يره»,
«لم يلقه», «لم تصح صحبته», «تابعي», and «لم يدرك» only when no «إلا» follows; the opening
also stops at «عن:» and «•»; «•» index chunks are skipped; a TOC chunk under 200 characters
with no «روى/روت» falls back to the assembly; «عن: (النبي» and «له ولأبيه صحبة» accepted.
Review E2 (Antigravity) fixes: a «•» index/glossary chunk now emits new = False (formula
BULLET_CHUNK) instead of being skipped, so a stale flag cannot survive (7634, 7835); the
opening also stops at «روى له» (a list-less entry otherwise read into the next note: 3259);
the Prophet must be the FIRST teacher marker, «عن:» included (7280).
The Taqrib tabaqa of AGREE joins (itemE2_taqrib_audit verdict AGREE) is used only to
MEASURE the rule (tabaqa 1 = Companion), never as an input; disagreements are read by hand.

Entry text: extract13.load_book_hybrid chunks (toc no, title, body, notes, flag), looked up
by the row's entry number OR the printed number at the head of the body («٣٤٤١ - ع: …»; the
TOC numbering repeats), confirmed by the header prefix.

Inputs (cwd): tahdhib_merged_v49ksb.jsonl, tahdhib_pages.jsonl, tahdhib_toc.jsonl,
extract13.py, itemE2_taqrib_audit.jsonl.
Output: itemE2_sahabi_audit.jsonl (row, old flag, new flag, matched formula, opening
excerpt) and a summary. stdlib only.
"""
import json, re, collections, importlib.util

HARAKAT = re.compile(r'[ؐ-ًؚ-ٰٟۖ-ۭـ]')
def norm(s):
    s = HARAKAT.sub('', s or '')
    s = re.sub('[أإآٱ]', 'ا', s).replace('ة', 'ه').replace('ى', 'ي')
    return re.sub(r'\s+', ' ', s).strip()

POS = re.compile(r'(?<!\w)(له صحبه|لها صحبه|له،? ولابيه صحبه|صحابي|صحابيه|شهد بدرا|من اصحاب النبي'
                 r'|من اصحاب رسول الله|له رؤيه|لها رؤيه|عداده في الصحابه|عدادها في الصحابه'
                 r'|معدود في الصحابه|من الصحابه|في الصحابه|مشاهير الصحابه|مختلف في صحبته'
                 r'|اسلم (?:يوم|قبل|بعد|عام|مع|في|زمن|حين|قديما|وهاجر|وحسن)|هاجر (?:الي|مع|قبل|بعد|الهجرتين)'
                 r'|بايع (?:النبي|رسول الله|تحت)|بايعت (?:النبي|رسول الله)|خادم رسول الله|خادم النبي'
                 r'|خدم النبي|خدم رسول الله|صاحب رسول الله|صاحب النبي'
                 r'|وفد علي النبي|وفد علي رسول الله)(?!\w)')
NEG = re.compile(r'(?<!\w)(ليست له صحبه|لا صحبه له|ليس له صحبه|لا تصح له صحبه|لم تصح صحبته|ولا يصح|ارسل عن النبي|مرسل'
                 r'|و?لم يدرك(?![^.،]{0,30}الا)|و?لم يره|و?لم يلقه|تابعي(?!\w))')   # «مرسلا» still counts
# v2b (i): a Companion formula said of an ancestor / relative / patron / someone seen, in the same clause
VETO = re.compile(r'(?<!\w)(?:وجده|وابوه|وكان ابوه|وعمه|وعماه|وخاله|واخوه|وامه|وجدته|راي|رجل من|نفر من)(?!\w)|مولي ل|مولاه ل')
TEACH = re.compile(r'روي عن|روى عن|روت عن')

CUT = re.compile(r'روي عن|روى عن|روت عن|(?<!\w)عن\s*:|•')
RAWA_LAHU = re.compile(r'روي له|روى له')
def opening(body):
    b = norm(body)
    m = CUT.search(b, 1)
    if m:
        return b[:m.start()]
    w = b[:400]                     # list-less entry: the 400-character fallback window,
    m = RAWA_LAHU.search(w, 1)      # shortened (never lengthened) at «روى له» (3259; review E2)
    return w[:m.start()] if m else w

def pos_hit(op):
    """First Companion formula whose own clause carries no ancestor/relative/other-person word."""
    for m in POS.finditer(op):
        k = max(op.rfind(d, 0, m.start()) for d in ('،', '.', ':', '؛', '('))
        if not VETO.search(op[k + 1:m.start()]):
            return m
    return None

FROM_PROPHET = re.compile(r'(?:روي عن|روى عن|روت عن|(?<!\w)عن)\s*:\s*\(?\s*(?:النبي|رسول الله)')
def from_prophet(body):
    b = norm(body).split('•')[0]
    m = FROM_PROPHET.search(b[:3000])
    if not m:
        return False
    first = re.search(r'روي عن|روى عن|روت عن|(?<!\w)عن\s*:', b)   # any teacher marker, «عن:» included (row 7280)
    if first and m.start() > first.start() + 5:
        return False            # the Prophet is not the FIRST teacher
    return 'مرسل' not in b[m.end():m.end() + 40]

NUM_AR = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
def printed_no(s):
    """The printed entry number at the start of a header/body («٣٤٤١ - ع: …» -> '3441')."""
    m = re.match(r'\s*([\d٠-٩]+)\s*[-–]', s or '')
    return m.group(1).translate(NUM_AR) if m else None

def load_entry_text(rows):
    """row index -> Tahdhib body text, for backbone rows whose entry can be found."""
    spec = importlib.util.spec_from_file_location('ex', 'extract13.py')
    ex = importlib.util.module_from_spec(spec); spec.loader.exec_module(ex)
    chunks = list(ex.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl'))
    by_no = collections.defaultdict(list)       # TOC number AND printed number -> chunks
    for c in chunks:
        by_no[str(c[0])].append(c)
        pn = printed_no(c[2])
        if pn and pn != str(c[0]):
            by_no[pn].append(c)
    text = {}
    for i, r in enumerate(rows):
        if i > 9830 or r.get('merged_into') is not None:
            continue
        h = norm(re.sub(r'^[\s\d٠-٩\-–]+', '', r.get('header') or ''))[:30]
        if len(h) < 8:
            continue
        cand = by_no.get(str(r.get('entry') or '-'), []) + by_no.get(printed_no(r.get('header')) or '-', [])
        for c in cand:
            if h[:20] in norm(c[2])[:400]:
                nb = norm(c[2])
                if len(nb) < 200 and not re.search(r'روي|روى|روت', nb):
                    break           # v2b (iv): a truncated TOC chunk (Khabbab 1560): try the assembly
                text[i] = c[2]; break
    # Fallback: the TOC chunker drops some entries (Ibn 'Umar's own entry is not a chunk) and
    # the recovered 9xxx rows come from the assembled text, so search the assembly (c) — the
    # text graph_rebuild_g9 uses — for a UNIQUE occurrence of the header's first 35 normalized
    # characters, and take the text up to the next printed entry start.
    asm = norm(open('asm_c.txt', encoding='utf-8').read())
    NEXT = re.compile(r'\s[\d٠-٩]{1,5}\s*[-–]\s*[^\s]{1,12}\s*:')
    for i, r in enumerate(rows):
        if i in text or i > 9830 or r.get('merged_into') is not None:
            continue
        h = norm(re.sub(r'^[\s\d٠-٩\-–]+', '', r.get('header') or ''))
        key = h[:35]
        if len(key) < 25:
            continue
        p = asm.find(key)
        if p < 0 or asm.find(key, p + 1) >= 0:
            continue
        m = NEXT.search(asm, p + len(key), p + 6000)
        text[i] = asm[p:m.start() if m else p + 6000]
    return text

def flag(body):
    op = opening(body)
    m, neg = pos_hit(op), NEG.search(op)
    fp_ = from_prophet(body)
    new = (bool(m) or fp_) and not neg
    return new, (m.group(1) if m else ('FROM_PROPHET' if fp_ else None)), (neg.group(1) if neg else None), op

if __name__ == '__main__':
    rows = [json.loads(l) for l in open('tahdhib_merged_v49ksb.jsonl', encoding='utf-8')]
    text = load_entry_text(rows)
    audit = {}
    for l in open('itemE2_taqrib_audit.jsonl', encoding='utf-8'):
        o = json.loads(l); audit[o['row']] = o
    out, cnt, conf = [], collections.Counter(), collections.Counter()
    n_backbone = sum(1 for i, r in enumerate(rows) if i <= 9830 and r.get('merged_into') is None)
    for i, body in sorted(text.items()):
        r = rows[i]
        if body.lstrip().startswith('•'):   # v2b (iii): a «•» glossary/index chunk, not the man's entry:
            new, formula, neg, op = False, 'BULLET_CHUNK', None, norm(body)[:220]   # flag False (review E2, fix 4)
        else:
            new, formula, neg, op = flag(body)
        old = bool(r.get('is_sahabi'))
        a = audit.get(i)
        tab = a.get('taqrib_tabaqa') if a and a.get('verdict') == 'AGREE' else None
        cnt[(old, new)] += 1
        if tab is not None:
            conf[('old', old, tab == 1)] += 1
            conf[('new', new, tab == 1)] += 1
        out.append({'row': i, 'old': old, 'new': new, 'formula': formula, 'neg': neg,
                    'agree_tabaqa': tab, 'opening': op[:220]})
    with open('itemE2_sahabi_audit.jsonl', 'w', encoding='utf-8', newline='\n') as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
    print('backbone rows', n_backbone, '| with entry text', len(out))
    print('(old, new) ->', dict(cnt))
    for which in ('old', 'new'):
        tp, fp = conf[(which, True, True)], conf[(which, True, False)]
        fn, tn = conf[(which, False, True)], conf[(which, False, False)]
        print(f'{which}: vs Taqrib tabaqa-1 on AGREE joins  TP {tp} FP {fp} FN {fn} TN {tn}'
              f'  precision {tp / max(1, tp + fp):.3f} recall {tp / max(1, tp + fn):.3f}')
