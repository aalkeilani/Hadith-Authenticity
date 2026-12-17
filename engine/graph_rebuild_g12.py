#!/usr/bin/env python3
"""Decision 128 (Claude Code, for review by Antigravity): graph_v49g6 rebuild (the "g5" of decision 127 F2;
the file name graph_v49g5 is taken by graph_rebuild_g11.py, which was not adopted).
= graph_rebuild_g10.py (graph_v49g4) with list-parsing and matching rules, each switchable for ablation
through G12_RULES (comma list; 'none' reproduces g4 byte for byte; default below). Spans are unchanged.
  T  E3-t (graph_rebuild_g11.py): a tombstoned row scores on its own core and emits its live row.
  C  core cleanup: g10's core() kept sigla blocks it did not know («بخ م ٤:», «(س) :», «[خ] :»,
     «د س: - عبد الله …»), so about 1,000 live rows had a core that opened with sigla or «-» (Ibn Masʿūd
     9114: «- عبد الله بن مسعود», never a head match), and 8 had an empty core (never a candidate). C
     strips them and a trailing «.», and cuts at a «:» before «صاحب» / «له صحبه» / «صحابي» («ابو ذر
     الغفاري: صاحب رسول الله»: the token was «الغفاري:», and «ابي ذر الغفاري» found no row).
  Z  «تمييز» rows (336): C's cleanup also for a core that opens with «تمييز», «(تمييز) :», and the
     name after «تمييز … يقال له:». Separate from C because these namesakes then compete with the men
     they are listed to be told apart from.
  J  list split at «) و» / «) . و»: the OCR often drops the «،» between list items («(د) والحسن …
     (خ) وحفص …»); g10 split on «،» only, so 2,695 joins in 1,313 lists ran several names into one item.
  E  list end at «) .»: a list's last item followed by «. قال …» was dropped by the «قال» filter
     (328 lists; al-Aʿmash's «وأبو معاوية الضرير (ع) . قال البخاري»).
  L  kin words: KIN_RE matched with zero spaces («جد» opened «جدعان», «ابي» opened «ابيض») and did not
     take «ابيه: X» (a colon after the kin word). L requires a space, a colon or the end after the word,
     and strips a leading relational label that KIN_RE does not cover («ابناه:», «اخوه», «ابنته» …)
     before the item is resolved as a name.
  K  kunya: an item's leading «ابي» is the genitive of «ابو» in a list after «عن» (9,017 teacher items
     open with it). g10 read it as kin («ابي عبد الله الجدلي» bound Abū Isḥāq 9225 to «عبد الله» 2573)
     and as a name token. K drops «ابي» from KIN_RE and reads a leading «ابي» as «ابو» (a STOP word).
     «ابي» inside a name («سعيد بن ابي سعيد») stays a token: as a STOP word it emptied such names (a
     trial build lost Saʿīd al-Maqburī → Abū Hurayra, 488 chain hops). For «ابو X <ism> بن …» (14,620
     items) the head and prefix bonuses compare the name after the kunya («ابو سفيان طلحه بن نافع»:
     «طلحه»), and every token still matches (a trial that dropped the kunya lost Abū Kurayb 5133, whose
     «كريب» is the telling token). A bare kunya item («ابي هريره») matches the rows of that kunya: g10's
     single-token filter removed exactly those rows.
  A  article-insensitive matching: tokens compare without a leading «ال» («الليث بن سعد» vs the header
     «ليث بن سعد»).
  M  mawlā: «مولاه X» / «مولاته X» resolve X; «X مولاه» and «X مولى Y» (1,639 items) resolve X among
     candidates whose header says «مولى» + the master (the entry's own man, or Y) within 4 tokens;
     no such candidate → as g10.
  S  header aliases, from the header clause after the core (cut where it turns to kin, a master or a
     companion): its «ال» words (laqab, nisba; not one right after بن/ابن/عبد/ابو…) count as the row's
     tokens once an item names the man by a core token or by his kunya; its kunya noun («ابو محمد» ->
     محمد) counts only for an item that opens with that kunya («ابو معاويه» -> 9362).
     «سليمان الاعمش» (422 list items) found no row: al-Aʿmash 2282's core is «سليمان بن مهران الاسدي
     الكاهلي», and the stub «سليمان الاعمش. هو ابن مهران. تقدم» has no lists.
  W  twin margin: in Tier B, a name twin of the top candidate (a synthesis row > 9830 and a base row
     whose cores open with the same three name words, بن/ابن skipped and «عبد X» one word, eras within
     20 years) is not the runner-up. C's clean
     cores made twins tie («ابو بكر بن عياش»: 6632 2.66, 11002 2.64), and a tie binds neither.
Outputs: graph_v49g6.jsonl, graph_v49g6_edges.jsonl, graph_v49g6_diagnostics.json,
graph_g12_raw_lists.json (suffix _<G12_TAG> when G12_TAG is set). Inputs as g10.

g10 docstring (round E2: graph_v49g4) follows.
Item E (round E2, Claude Code, for review by Antigravity): graph_v49g4 rebuild.
= graph_rebuild_g9.py (graph_v49g3) with ONE rule change, E2-g (span alignment), and the
E2 table as input:
  E2-g  g8/g9 assigned 0/11,047 rows in their two-pointer alignment (the 16-span window never
        left spans_c's front matter) and then placed every row at the FIRST occurrence of its
        name core in the assembly — often a mention inside another entry's teacher/student list
        (Ibn 'Umar's span was his son Bilal's entry; Tawus's was a list line), and each span ran
        60,000 characters, reading the lists of the entries that follow. In the g3 audit 1,084
        span starts sat inside a list and 1,559 elsewhere off an entry head. g10 pins a span to an
        ENTRY HEAD of the assembly («3441 - ع: …», «3232 - …», «4192 - د ق - …», «- ي 4: …»,
        «• خ م: …», «31 ت س: …»), matched by the row's own name (number/sigla stripped) and the
        printed entry number when the header has one; unique claims first, then text order
        between anchored rows; a row with no matching head gets no span (legacy carry) instead
        of a wrong one. A span ends at the next head that carries a number or was assigned to a
        row. Measured against chain co-transmission (six books + Musnad Ahmad bound hops):
        g3 88,080 edges / 10,101 chain-attested / hop coverage 0.435 / 2,638 of 5,875 frequent
        hops; g4 (E2 table) 69,030 / 11,363 / 0.454 / 2,836; reciprocal edges 10,589 -> 17,261.
  E1-bind  every verdict-BIND pair of itemE_bind_v2.jsonl (round E1, ruled by Antigravity) that the
        lists do not already give is added with provenance 'identity_bound_e1' (g4: 1 pair, 9696 -> 4727;
        the other 5 now come from the correctly placed lists).
  input tahdhib_merged_v49ksc.jsonl (itemE2_apply.py, decisions 119-120) and itemE_bind_v2.jsonl.
Outputs: graph_v49g4.jsonl, graph_v49g4_edges.jsonl, graph_v49g4_diagnostics.json,
graph_g10_raw_lists.json. Other inputs as g9.

g9 docstring (round E1: graph_v49g3) follows.
= graph_rebuild_g8.py (graph_v49g2) with three rule changes, nothing else:
  E1-a  input tahdhib_merged_v49ksb.jsonl = v49ks with births sanitized by
        itemE_birth_sanitize.py (10 «U عشرة ومئة» births 1001-1009 -> 111-119;
        9 births at/after death or > 400 -> None);
  E1-b  era_strict rule 3 (long-lived student, birth known) gets rule 2's bounds:
        -5 <= ds - dt and bs + 4 <= dt. Unbounded it admitted 331 role-reversed edges in g2
        (student dying decades before his teacher), and with corrected births it admitted
        teachers who died before the student's birth (found in review E1);
  E1-c  deterministic token-pool order in candidates() (ties in pool size broken by the
        token). g8 output depended on PYTHONHASHSEED through the iteration order of a set of
        strings (~90 edges churn between runs). Equal candidate scores keep the int-set order,
        which does not depend on the hash seed (sorting those by row id instead moved ~1,400
        edges for no principled gain; measured and rejected).
Outputs: graph_v49g3.jsonl, graph_v49g3_edges.jsonl, graph_v49g3_diagnostics.json,
graph_g9_raw_lists.json. Other inputs as g8 (asm_c.txt, spans_c.json, graph_v49f.jsonl,
item5_pointer_audit_ge10.jsonl, six_books_fused_v60.json, musnad_ahmad_scored_v3.json).

g8 docstring (Item 5 Step 5A v5: graph_v49g rebuild) follows.
Span architecture (each piece verified separately):
- assembly (c) raw text; spans_c's 8,180 shape-A starts are the boundary set
  (high precision, census-verified);
- spans_c starts are assigned to rows by two-pointer order alignment with
  NORMALIZED core prefix matching (snippets are ~55-char truncations of the
  header, so prefix — not equality — in a single normalized space);
- rows still span-less (B/C/D headers) get a normalized-core window search
  in (c) between their assigned neighbours' starts; accepted finds join the
  boundary set;
- zones extracted on raw spans with dual-form markers; parse_list strips
  parenthetical book codes; binding tail from g4.
"""
import json, re, os, unicodedata, bisect, collections
import numpy as np

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

_RULES_DEFAULT = 'T,C,J,E,L,K,A,M,S,W'    # Z off (decision 128)
_r = os.environ.get('G12_RULES', _RULES_DEFAULT)
RULES = set() if _r.strip().lower() == 'none' else {x.strip() for x in _r.split(',') if x.strip()}
TAG = os.environ.get('G12_TAG', '')
OUT = 'graph_v49g6' + ('_' + TAG if TAG else '')
print('G12 rules:', ','.join(sorted(RULES)) or 'none', '| outputs:', OUT, flush=True)

CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def core_g10(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'[،(]', h)[0].strip()
    return h.split(' ايضا')[0].strip()

# C: a header opens with a number, dashes, sigla blocks in any of their printed forms, and «تمييز»;
# the name follows. Sigla tokens are 1-4 characters of the sigla alphabet (and the digit 4).
SIGTOK = r'[خمدتسقعبكنرفصليهزج٤4]{1,4}'
LEAD_C = re.compile(r'^(?:[0-9٠-٩]{1,5}\s*)?(?:[-–•]\s*)+'
                    r'|^\[[^\]]{0,30}\]\s*[:：]?\s*'
                    r'|^\((?:' + SIGTOK + r'|تمييز)(?:\s+' + SIGTOK + r'){0,8}\)\s*[:：]?\s*'
                    r'|^' + SIGTOK + r'(?:\s+' + SIGTOK + r'){0,8}\s*[:：]\s*'
                    r'|^تمييز\s*[:：]?\s*'
                    r'|^[0-9٠-٩]{1,5}\s*')
def core_c_raw(h):
    x = norm(h)
    tam = False
    for _ in range(8):
        m = LEAD_C.match(x)
        if not m or m.end() == 0: break
        if 'تمييز' in m.group(0):
            if 'Z' not in RULES:                 # without Z a «تمييز» row keeps g10's core
                return core_g10(h), False
            tam = True
        x = x[m.end():].lstrip()
    if tam:                                      # Z: «تمييز: وللبغداديين شيخ آخر يقال له: أحمد بن الخليل»
        m = re.search(r'يقال له\s*[:：]?\s*', x[:80])
        if m: x = x[m.end():]
    # g10's cut points; a trailing «.» goes. A cut at an inner «.» was tried and dropped: it gave
    # cross-reference stubs («سليمان الاعمش. هو ابن مهران. تقدم», «ليث بن سعد. حدثني …») clean cores,
    # and they outscored the men they point to.
    x = re.split(r'[،(]', x)[0].strip()
    # a «:» that opens the Companion description («ابو ذر الغفاري: صاحب رسول الله ﷺ»): without the cut
    # the token is «الغفاري:» and «ابي ذر الغفاري» finds no row. Only before «صاحب» / «له صحبه» /
    # «صحابي»: a cut at any «:» after two words broke merged section heads («اسمه رشدين ١٩١١ - ت ق:»)
    m = re.search(r'\s*[:：]\s*(?:صاحب|له صحبه|صحابي)', x)
    if m and len(x[:m.start()].split()) >= 2:
        x = x[:m.start()]
    return x.split(' ايضا')[0].strip().rstrip(' .').strip(), tam

rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
N = len(rows)
if 'C' in RULES:
    _cc = [core_c_raw(r.get('header') or '') for r in rows]
    _isms = collections.Counter(c.split()[0] for c, _t in _cc if c)
    def _fix_waw(c, tam):
        # after «تمييز» a conjunction «و» may open the name («تمييز: وحمزه بن المغيره»): drop it when
        # the word without it opens other cores and the word with it opens none
        t = c.split()
        if tam and t and t[0].startswith('و') and _isms.get(t[0][1:], 0) >= 3 and _isms.get(t[0], 0) <= 1:
            return ' '.join([t[0][1:]] + t[1:])
        return c
    cores = [_fix_waw(c, tam) for c, tam in _cc]
else:
    cores = [core_g10(r.get('header') or '') for r in rows]
core = core_g10           # spans and every other use keep g10's core; only the matching cores above change
MERGED = {i: r['merged_into'] for i, r in enumerate(rows) if r.get('merged_into') is not None}
def unmerge(i):
    seen = set()
    while i in MERGED and i not in seen:      # follow tombstone chains to the live row
        seen.add(i); i = MERGED[i]
    return i
ALIASES = collections.defaultdict(list)       # T (E3-t): live row -> itself + the tombstones that resolve to it
for _i in range(N):
    ALIASES[unmerge(_i)].append(_i)
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def era_of(r):
    if r.get('med_death'): return r['med_death']
    t = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
    return ERA_MU.get(t)
ERAS = [era_of(r) for r in rows]
def med(r): return r.get('med_death')
def birth(r):
    b = r.get('birth')
    return b if isinstance(b, (int, float)) and b else None

asm = open('asm_c.txt', encoding='utf-8').read()
asm_n = norm(asm)
print('assembly (c):', len(asm), '| normalized:', len(asm_n), flush=True)
spans_c = json.load(open('spans_c.json', encoding='utf-8'))['spans']
span_pts = sorted((int(st), core(snip)) for _, st, snip in spans_c)
print('spans_c boundaries:', len(span_pts), flush=True)

# ---------- E2-g: span alignment on ENTRY HEADS (replaces g8/g9's alignment) ----------
# g8/g9 assigned 0/11,047 rows in the two-pointer pass (its 16-span window never got past
# the front-matter spans of spans_c), then mapped every row with a global/neighbour-bounded
# find() of its core, which lands on the FIRST occurrence — often a mention inside another
# entry's list (Ibn 'Umar's span was his son Bilal's entry; Tawus's was a teacher list).
# Here a row's span can only start at an entry head of the assembly text:
#   «<printed number> - <sigla>: <name>» (or «<number> - تمييز <name>»),
# matched by the row's normalized core; the printed number in the row's header, when present,
# must equal the head's number; base rows (uid <= 9830, not recovered) are assigned in text
# order (the smallest matching head after the previous one); out-of-order rows (recovered /
# synthesis) need a unique, unused matching head. A row with no matching head gets no span
# (no lists) instead of a wrong one. A span ends at the next entry head.
NUM_AR = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
# Entry heads take four printed forms (normalized text):
#   «3441 - ع: عبد الله بن عمر» · «3232 - عبد الله بن حماد» · «4192 - د ق - عماره بن عمرو»
#   · «- ي 4: اسماعيل بن عياش» (number lost in the print/OCR).
# A head carries a sigla block closed by a colon (form A, anywhere), or is a bare «number -» after
# a sentence end (form B); a form-B head can offer two name starts (after the dash, after a
# «- sigla -» block) and the row's own name decides. Spans end at the next head.
SIGT = r'\(?[^\s:：()\-–،.]{1,5}\)?'
SIGB = r'(?:' + SIGT + r'\s+){0,8}?' + SIGT
HEAD = re.compile(
    # A: sigla block closed by a colon (or «تمييز»), after «number -», «number», «-» or «•»
    r'(?:(?<=\s)|^)(?:([0-9٠-٩]{1,5})\s*[-–]?\s*|[-–•]\s*)(' + SIGB + r'\s*[:：]\s*|\(?تمييز\)?\s*[:：]?\s*)'
    # B: «number -» after a sentence end or a colon; an optional sigla block closed by a dash or colon
    r'|(?:(?<=[.)\]؟:：\n])|(?<=[.)\]؟:：\n]\s)|^)\s*([0-9٠-٩]{1,5})\s*[-–]\s*((?:' + SIGB + r')\s*[-–:：]\s*|\(?تمييز\)?\s*[:：]?\s*)?', re.M)
heads = []                                    # (match_start, (name starts), number or None)
for m in HEAD.finditer(asm_n):
    if m.group(2) is not None:                    # form A: the name follows the sigla block
        num, starts = m.group(1), (m.end(),)
    else:                                         # form B: after the dash, or after a «- sigla -» block
        num = m.group(3)
        starts = (m.start(4), m.end()) if m.group(4) else (m.end(),)
    heads.append((m.start(), tuple(x for x in starts if x < len(asm_n)), num.translate(NUM_AR) if num else None))
head_starts = [h[0] for h in heads]
by_prefix = collections.defaultdict(list)     # first 3 chars of a name start -> (head index, start)
for k, (_, starts, _) in enumerate(heads):
    for st in starts:
        by_prefix[asm_n[st:st + 3]].append((k, st))
print(f'entry heads in assembly (c): {len(heads)}', flush=True)

def header_no(h):
    m = re.match(r'\s*([0-9٠-٩]{1,5})\s*[-–]', h or '')
    return m.group(1).translate(NUM_AR) if m else None

SIG = r'(?:\(?(?:[^\s:()]{1,4}|تمييز)\)?)'
def match_name(h):
    """The row's own name as it opens its entry: number, sigla block and «تمييز» removed;
    cut at the first comma, period, bracket or colon (normalized, matching only)."""
    x = norm(h)
    x = re.sub(r'^\s*[0-9٠-٩]{1,5}\s*[-–]?\s*', '', x)
    m = re.match(r'^\s*(?:' + SIG + r'\s+){0,8}' + SIG + r'\s*[:：]\s*', x)
    if m and m.end() <= 30:
        x = x[m.end():]
    x = re.sub(r'^\s*\(?تمييز\)?\s*[:：]?\s*', '', x)
    return re.split(r'[،,.(:：]', x)[0].strip()

NAME_START = {}
def head_candidates(i):
    name = match_name(rows[i].get('header') or '')
    pn = header_no(rows[i].get('header'))
    if len(name) < 3 or (len(name) < 10 and not pn):
        return []
    L = min(len(name), 40)
    out = []
    for k, h in by_prefix.get(name[:3], []):
        if asm_n[h:h + L] == name[:L] and (L == 40 or not asm_n[h + L:h + L + 1].strip(' ،.:(')):
            out.append(k)
            NAME_START[(i, k)] = h
    if pn:
        same = [k for k in out if heads[k][2] == pn]
        out = same if same else ([] if len(name) < 10 else out)
    return sorted(set(out))

row_head = {}
cands = {i: head_candidates(i) for i in range(N) if i not in MERGED}
# pass 1 — anchors: a row with exactly one matching head (name prefix + printed number)
claim = collections.defaultdict(list)
for i, ks in cands.items():
    if len(ks) == 1:
        claim[ks[0]].append(i)
for k, rs_ in claim.items():
    if len(rs_) > 1:
        # several rows claim one head (an «ومن الأوهام» note row, a cross-reference stub, a
        # synthesis twin): the row whose printed number IS the head's number wins; else none
        rs_ = [i for i in rs_ if header_no(rows[i].get('header')) == heads[k][2]]
    if len(rs_) == 1:
        row_head[rs_[0]] = k
used = set(row_head.values())
# pass 2 — base rows (text order) with several candidates: the unused candidate lying
# between the heads of the nearest anchored base rows before and after it
base_anchor = sorted((i, k) for i, k in row_head.items() if i <= 9830 and not rows[i].get('recovery_source'))
ai = [i for i, _ in base_anchor]
for i, ks in sorted(cands.items()):
    if i in row_head or len(ks) < 2 or i > 9830 or rows[i].get('recovery_source'):
        continue
    j = bisect.bisect_left(ai, i)
    lo = base_anchor[j - 1][1] if j > 0 else -1
    hi = base_anchor[j][1] if j < len(base_anchor) else len(heads)
    inside = [k for k in ks if lo < k < hi and k not in used]
    if len(inside) == 1:
        row_head[i] = inside[0]; used.add(inside[0])
row_span_n = {i: NAME_START[(i, k)] for i, k in row_head.items()}
print(f'spans assigned on entry heads: {len(row_span_n)}/{N}', flush=True)

# span boundaries: heads that carry a printed number or were assigned to a row. A numberless,
# unassigned form-A match is often a quoted critic («- قال ابن سعد:»), not an entry; cutting
# there truncated long entries (Ibn 'Umar: 168 students -> 14 in a trial build).
bound_starts = sorted({heads[k][0] for k in row_head.values()} | {h[0] for h in heads if h[2]})
def span_end(p):
    j = bisect.bisect_right(bound_starts, p)
    return bound_starts[j] if j < len(bound_starts) else len(asm_n)
def span_of(i):
    p = row_span_n.get(i)
    if p is None: return None
    return asm_n[p:span_end(p)]

TEACH = ('روي عن', 'روى عن')
STUD = ('روي عنه', 'روى عنه')
ENDM = ('روي له', 'روى له', 'اخرج له')
VERDICT = ('وقال', 'قال ابو حاتم', 'قال عبد الرحمن')
def find_first(s, markers, start=0):
    best = None
    for m in markers:
        p = s.find(m, start)
        if p >= 0 and (best is None or p < best[0]): best = (p, p + len(m))
    return best
def cut_seg(seg):
    cut = len(seg)
    for e in ENDM:
        q = seg.find(e)
        if 0 <= q < cut: cut = q
    for e in VERDICT:
        q = seg.find(e, 1500)
        if 0 <= q < cut: cut = q
    return seg[:cut]
def parse_list(seg):
    if not seg: return []
    seg = seg.split('وغيرهم')[0].split('واخرين')[0].split('وآخرين')[0]
    if 'E' in RULES:      # E: «(ع) . قال البخاري» — a sigla bracket and a period close an item
        seg = re.sub(r'\)\s*\.', ')،', seg)
    if 'J' in RULES:      # J: «(د) والحسن» — a sigla bracket and «و» separate two items
        seg = re.sub(r'\)\s*\.?\s*(?=و)', ')،', seg)
    items = []
    for raw in seg.replace('؛', '،').split('،'):
        raw = re.sub(r'\([^)]*\)', '', raw).strip().lstrip('و').strip(' :')
        raw = re.sub(r'^(عن|من)\s+', '', raw)
        raw = re.sub(r'\s+', ' ', raw)
        if 3 <= len(raw) <= 80 and not any(w in raw for w in ('قال', 'حديث', 'سمعت', 'حرف')):
            items.append(' '.join(raw.split()[:9]))
    return items

raw_lists = {}
for i in range(N):
    p = row_span_n.get(i)
    if p is None: continue
    sp = asm_n[p:min(span_end(p), p + 60000)]   # E2-g: never read past the next entry head
    tb = find_first(sp, TEACH)
    if tb is not None and tb[0] > 3000: tb = None
    tseg = None
    if tb is not None:
        seg = sp[tb[1]:tb[1] + 20000]
        sb0 = find_first(seg, STUD)
        if sb0 is not None: seg = seg[:sb0[0]]
        tseg = cut_seg(seg)
    sseg = None
    sb = find_first(sp, STUD, tb[1] if tb else 0)
    if sb is None and tb is None:
        sb = find_first(sp, STUD)
        if sb is not None and sb[0] > 3000: sb = None
    if sb is not None:
        sseg = cut_seg(sp[sb[1]:sb[1] + 40000])
    raw_lists[i] = {'t': parse_list(tseg), 's': parse_list(sseg)}
print(f'rows with lists: {len(raw_lists)} | teacher items: {sum(len(v["t"]) for v in raw_lists.values())} | student items: {sum(len(v["s"]) for v in raw_lists.values())}', flush=True)
json.dump({str(k): v for k, v in raw_lists.items()}, open('graph_g12_raw_lists' + ('_' + TAG if TAG else '') + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
# ---------- candidates (rarest-token pools) ----------
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال'}
def na(t):
    """A: a token without its leading article, for comparison only."""
    return t[2:] if 'A' in RULES and t.startswith('ال') and len(t) > 3 else t
core_toks = []
tok2rows = collections.defaultdict(set)
for i, c in enumerate(cores):
    ct = set(c.split())
    core_toks.append(ct)
    for t in ct: tok2rows[t].add(i)
    for t in ct:
        if t.startswith('ال') and len(t) > 3: tok2rows[t[2:]].add(i)
core_toks_a = [{na(t) for t in ct} for ct in core_toks]
# S: alias tokens of a row: the «ال» words (laqab, nisba) and the kunya noun of its header's first clause
# after the core («سليمان بن مهران الاسدي الكاهلي، مولاهم، ابو محمد الكوفي الاعمش» -> الكوفي, الاعمش, محمد)
ALIAS = [set() for _ in range(N)]       # S: all alias tokens of a row (indexed in tok2rows)
ALIAS_L = [set() for _ in range(N)]     # S: «ال» words: count once the item shares a core token
ALIAS_K = [set() for _ in range(N)]     # S: kunya nouns: count only for an item that opens with that kunya
_S_PUNCT = r'[^\s،,:؛.()\[\]«»]'
# the clause stops where the header turns to other people (kin, master, companion) or ends the sentence
_S_STOP = re.compile(r'\.|\n|(?<!\S)(?:وامه|امه|اخو|اخي|اخت|ابن اخي|ابن اخت|والد|جد|زوج|ختن|خال|صاحب|مولي|قال|روي)(?!\S)')
_S_DROP = {na(x) for x in ('المعروف', 'الملقب', 'الصغير', 'الكبير', 'الاكبر', 'الاصغر', 'الله')}
if 'S' in RULES:
    for i, r in enumerate(rows):
        h = norm(r.get('header') or '')
        c = cores[i]
        p = h.find(c) if c else -1
        if p < 0 or not c: continue
        clause = _S_STOP.split(h[p + len(c):p + len(c) + 160])[0]
        # an «ال» word right after بن/ابن/بنت/عبد/ابي/ابو/ام is a name or kunya, not his laqab or nisba
        al = {na(t) for t in re.findall(r'(?<!بن )(?<!ابن )(?<!بنت )(?<!عبد )(?<!ابي )(?<!ابو )(?<!ام )(?<!\S)(ال' + _S_PUNCT + '{2,})', clause)}
        ku = {na(x) for x in re.findall(r'(?<!\S)ابو\s+(' + _S_PUNCT + '+)', clause)}
        drop = core_toks_a[i] | STOP | _S_DROP
        ALIAS_L[i] = {t for t in al - drop if len(t) >= 3}
        ALIAS_K[i] = {t for t in ku - drop if len(t) >= 3}
        ALIAS[i] = ALIAS_L[i] | ALIAS_K[i]
        for t in ALIAS[i]:
            tok2rows[t].add(i)

def candidates(name, owner_i, role, hname=None):
    """hname (K): the name after a kunya, for the head and prefix bonuses only; the tokens of the whole
    item still match («ابو كريب محمد بن العلاء»: «كريب» is the token that finds Abū Kurayb 5133)."""
    toks = {na(t) for t in norm(name).split() if t not in STOP}
    toks.discard('')
    if not toks: return []
    pools = []
    for t in toks:
        p = set(tok2rows.get(t, set()))
        if t.startswith('ال'): p |= tok2rows.get(t[2:], set())
        pools.append((len(p), p, t))
    pools.sort(key=lambda x: (x[0], x[2]))   # Item E: deterministic tie-break (token)
    cand = set()
    for _, p, _t in pools[:2]: cand |= p
    if len(cand) > 600:
        cand = set()
        for _, p, _t in pools: cand |= p
    if len(toks) == 1:
        x = next(iter(toks))
        _w = norm(name).split()
        _kun = None
        if 'K' in RULES and len(_w) == 2 and _w[0] in ('ابو', 'ام'):
            # K: a bare kunya item («ابو هريره») is the man of that kunya; g10's filter below removed
            # exactly those rows, so «ابي هريره» never reached Abū Hurayra 7302
            _kun = {ci for ci in cand if (lambda ct: len(ct) >= 2 and ct[0] == _w[0] and na(ct[1]) == x)(cores[ci].split())}
        if 'S' in RULES and 'K' in RULES and len(_w) == 2 and _w[0] in ('ابو', 'ام'):
            # S: also the rows whose header gives that kunya after the core («ابو معاويه» -> 9362)
            _kun = (_kun or set()) | {ci for ci in cand if x in ALIAS_K[ci]}
        if _kun:
            cand = _kun
        else:
            cand = {ci for ci in cand if not (lambda ct: len(ct) >= 2 and ct[0] in ('ابو', 'ام', 'ابن') and na(ct[1]) == x)(cores[ci].split())}
    oe = ERAS[owner_i]
    T_ON = 'T' in RULES
    out = {} if T_ON else []
    _nseq = [na(t.replace('ابن', 'بن')) for t in norm(hname or name).split()]
    _ht = norm(hname or name).split()
    _h0 = na(_ht[0]) if _ht else None
    _w = norm(name).split()
    _kw = na(_w[1]) if len(_w) >= 2 and _w[0] in ('ابو', 'ام') else None
    S_ON = 'S' in RULES
    for ci in cand:
        if T_ON:
            live = unmerge(ci)                     # T (E3-t): a tombstone scores on its own core, emits its live row
            if ci == owner_i or live == owner_i: continue
        else:
            live = ci
            if ci == owner_i or ci in MERGED: continue
        ct = core_toks_a[ci] - STOP
        cfull = core_toks_a[ci]
        _al = set()
        if S_ON and ALIAS[ci]:
            # S: his kunya noun counts for an item that opens with that kunya; his «ال» words count once
            # the item names him by a core token or by that kunya
            _km = _kw is not None and _kw in ALIAS_K[ci]
            if _km: _al = {_kw}
            if _km or toks & ct: _al = _al | ALIAS_L[ci]
            _al &= toks
        if _al:
            cfull = cfull | _al
            inter = len(toks & (ct | _al))
        else:
            inter = len(toks & ct)
        if inter < min(2, len(toks)): continue
        score = inter / max(len(toks), 1)
        _cseq = [na(t.replace('ابن', 'بن')) for t in cores[ci].split()]
        _pfx = 0
        for _a, _b in zip(_nseq, _cseq):
            if _a == _b: _pfx += 1
            else: break
        score += 0.06 * min(_pfx, 6)
        if live <= 9830: score += 0.02
        if toks <= cfull or ct <= toks: score += 0.5
        _c0 = cores[ci].split()
        if _h0 is not None and _c0 and _h0 == na(_c0[0]): score += 0.5
        ce = ERAS[live]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75: score += 0.4
            elif gap < -60 or gap > 110: score -= 0.8
        if T_ON:
            if live not in out or score > out[live]:
                out[live] = score
        else:
            out.append((ci, score))
    if T_ON:
        out = sorted(out.items(), key=lambda x: (-x[1], x[0]))   # T: ties by live row id
    else:
        out.sort(key=lambda x: -x[1])   # ties keep the (hash-seed-independent) int-set order
    return [(ci, s) for ci, s in out if s >= 0.6]

def era_strict(owner_i, ci, role, relax=False):
    """Birth-aware strict gate. True/False when decidable, None when not.
    relax (Tier A only): unknown student birth + death-gap <= 85 passes —
    the long-lived child-hearer case (Ibn Uyayna b. unknown in dataset,
    d. 198, heard al-Zuhri d. 124); reciprocal attestation is the evidence."""
    stu, tea = (owner_i, ci) if role == 'teacher' else (ci, owner_i)
    ds, dt = med(rows[stu]), med(rows[tea])
    bs = birth(rows[stu])
    if ds and dt:
        if -5 <= ds - dt <= 60: return True
        if bs and bs + 4 <= dt <= ds + 5: return True
        # E1-b: rule 3 (long-lived student, birth known) must respect the same bounds as rule 2:
        # the teacher died after the student was ~4 (bs + 4 <= dt) and not long after him
        # (-5 <= ds - dt). Unbounded, it admitted role reversals and teachers who died before
        # the student was born (al-Walid ibn Muslim b. 119 <- Sa'id ibn Yasar d. 117).
        if bs and ds - bs >= 75 and bs + 4 <= dt and -5 <= ds - dt <= 85: return True
        if relax and bs is None and -5 <= ds - dt <= 85: return True
        return False
    eo, ec = ERAS[stu], ERAS[tea]
    if eo and ec:
        return -10 <= eo - ec <= 55
    return None

# ---------- kin resolution (as v1) ----------
_KIN_WORDS = 'ابيه|اباه|' + ('' if 'K' in RULES else 'ابي|') + 'جده|جد|عمه|خاله|اخيه|امه|ابنه|ابن اخيه'
if 'L' in RULES:    # L: the kin word must end at a space, a colon or the item's end («جدعان» is a name)
    KIN_RE = re.compile(r'^(' + _KIN_WORDS + r')(?:\s*[:：]\s*|\s+|$)(.*)$')
else:
    KIN_RE = re.compile(r'^(' + _KIN_WORDS + r')\s*(.*)$')
# L: relational labels KIN_RE does not resolve; the name after them is resolved as any item
LABEL_RE = re.compile(r'^(?:ابناه|ابنتاه|ابنته|بنته|اخوه|اخواه|اخته|اختاه|زوجته|امراته|ابن ابنه|ابن ابنته|ابن اخته'
                      r'|ابن عمه|ابنا ابنه|حفيده|ربيبه|صهره|ختنه|اخوه لامه|اخوه لابيه)(?:\s*[:：]\s*|\s+)(.+)$')
# M: mawlā items
MAWLA_LEAD = re.compile(r'^(?:مولاه|مولاته|مولاها)(?:\s*[:：]\s*|\s+)(.+)$')
MAWLA_TRAIL = re.compile(r'^(.+?)\s+(?:مولاه|مولاته|مولاها)$')
MAWLA_DESC = re.compile(r'^(.+?)\s+مولي\s+(.+)$')
# K: «ابو X <ism> بن …» -> the name after the kunya (X may be «عبد Y»)
KUNYA_RE = re.compile(r'^(?:ابو|ابي|ام)\s+(?:عبد\s+\S+|\S+)\s+(.+)$')
MSTOP = STOP | {'ابي', 'بني', 'ال', 'ام'}
def _ml(t):
    t = na(t) if 'A' in RULES else (t[2:] if t.startswith('ال') and len(t) > 3 else t)
    return t[1:] if t.startswith('ل') and len(t) > 3 and not t.startswith('لي') else t
def master_of(y):
    """M: the master named after «مولى» in an item: its first name token (the second after «عبد»)."""
    ts = [_ml(t) for t in y.split()[:5] if t not in MSTOP]
    if not ts: return None
    if ts[0] == 'عبد':
        if len(ts) > 1 and ts[1] not in ('الله', 'له'): return {ts[1]}
        return set(ts[2:3]) or None
    return {ts[0]}
def owner_master(i):
    """M: tokens that name the entry's own man after «مولى» in a client's header: his ism (the second
    word of «عبد X» unless X is «الله»), his father's name, and his kunya's noun."""
    ct = [_ml(t) for t in cores[i].split()]
    out = set()
    if ct:
        if ct[0] == 'عبد':
            if len(ct) > 1 and ct[1] not in ('الله', 'له'): out.add(ct[1])
        else: out.add(ct[0])
    for k, t in enumerate(ct):
        if t in ('بن', 'ابن'):
            f = [x for x in ct[k + 1:k + 3] if x not in ('ابي', 'ابو')]
            if f: out.add(f[0])
            break
    m = re.search(r'(?:^|\s)ابو\s+(\S+)', norm(rows[i].get('header') or '')[:200])
    if m: out.add(_ml(m.group(1)))
    return out - MSTOP or None
def master_ok(ci, master):
    for a in (ALIASES.get(ci, [ci]) if 'T' in RULES else [ci]):
        h = norm(rows[a].get('header') or '')[:400].split()
        for k, t in enumerate(h):
            if t == 'مولي' and any(_ml(x) in master for x in h[k + 1:k + 6]): return True
    return False
def prep(name, owner_i):
    """L / M / K: the name to resolve for a list item, the master its candidates must serve, and (K) the
    name after a kunya for the head bonus."""
    n = norm(name)
    master = hn = None
    if 'M' in RULES:
        m = MAWLA_LEAD.match(n)
        if m: n = m.group(1)
    if 'L' in RULES:
        m = LABEL_RE.match(n)
        if m: n = m.group(1)
    if 'M' in RULES:
        m = MAWLA_TRAIL.match(n)
        if m:
            n, master = m.group(1), owner_master(owner_i)
        else:
            m = MAWLA_DESC.match(n)
            if m and master_of(m.group(2)):
                n, master = m.group(1), master_of(m.group(2))
    if 'K' in RULES:
        if n.startswith('ابي '):          # the genitive kunya after «عن»: «ابي هريره» = «ابو هريره»
            n = 'ابو ' + n[4:]
        m = KUNYA_RE.match(n)
        if m:
            rest = m.group(1).split()
            if rest and rest[0] not in ('بن', 'ابن', 'بنت') and any(t in ('بن', 'ابن', 'بنت') for t in rest[1:]):
                hn = m.group(1)
    return n, master, hn
def nasab_chain(owner_i):
    toks = cores[owner_i].split()
    chain, expect = [], True
    for t in toks:
        if t in ('بن', 'ابن'): expect = True; continue
        if expect: chain.append(t); expect = False
    return chain
def kin_bind(item, owner_i, role):
    m = KIN_RE.match(norm(item))
    if not m: return None
    kind, rest = m.group(1), m.group(2).strip()
    if rest:
        cs = candidates(rest, owner_i, role)
        head = na(norm(rest).split()[0]) if norm(rest).split() else None
        for ci, _s in cs:
            if 'T' in RULES:   # T: the head may open the live row's core or a tombstone alias's
                if head and not any(cores[a].split() and na(cores[a].split()[0]) == head for a in ALIASES.get(ci, (ci,))): continue
            elif head and cores[ci].split() and na(cores[ci].split()[0]) != head: continue
            if era_strict(owner_i, ci, role) is not False: return ci
        return None
    chain = nasab_chain(owner_i)
    target = None
    if kind in ('ابيه', 'اباه', 'ابي') and len(chain) >= 2: target = 1
    elif kind in ('جده', 'جد') and len(chain) >= 3: target = 2
    if target is None: return None
    want_ism = chain[target]
    want_father = chain[target + 1] if len(chain) > target + 1 else None
    for ci in range(N):
        if 'T' in RULES:
            live = unmerge(ci)                     # T (E3-t)
            if ci == owner_i or live == owner_i: continue
        else:
            live = ci
            if ci == owner_i or ci in MERGED: continue
        ct = cores[ci].split()
        if not ct or ct[0] != want_ism: continue
        if want_father:
            pos = [k for k, t in enumerate(ct) if t in ('بن', 'ابن')]
            if not pos or pos[0] + 1 >= len(ct) or ct[pos[0] + 1] != want_father: continue
        if era_strict(owner_i, live, role) is False: continue
        return live
    return None

# ---------- Tier A / Tier B ----------
_TWK = {}
def _twin_key(i):
    # the first three name words without بن/ابن/بنت, «عبد X» one word, the article off
    if i not in _TWK:
        w = [na(x) for x in cores[i].split() if x not in ('بن', 'ابن', 'بنت')]
        out = []
        k = 0
        while k < len(w):
            if w[k] == 'عبد' and k + 1 < len(w):
                out.append('عبد ' + w[k + 1]); k += 2
            else:
                out.append(w[k]); k += 1
        _TWK[i] = tuple(out[:3]) if len(out) >= 3 else None
    return _TWK[i]
def is_twin(a, b):
    """W: rows a and b are name twins: one is a synthesis row (> 9830) and the other a base row, their
    cores open with the same three name words (بن/ابن/بنت skipped, «عبد X» one word, the article off),
    and their eras, where both are known, lie within 20 years."""
    if (a > 9830) == (b > 9830): return False
    ka = _twin_key(a)
    if ka is None or ka != _twin_key(b): return False
    ea, eb = ERAS[a], ERAS[b]
    return not (ea and eb and abs(ea - eb) > 20)
cand_cache = {}
def cand_set(i, role, idx):
    key = (i, role, idx)
    if key not in cand_cache:
        name = raw_lists[i]['t' if role == 'teacher' else 's'][idx]
        n, master, hn = prep(name, i) if RULES & {'L', 'M', 'K'} else (name, None, None)
        cs = candidates(n, i, role, hn)
        if master:   # M: only candidates whose header names the master after «مولى»; none -> as g10
            f = [(c, s) for c, s in cs if master_ok(c, master)]
            cs = f if f else candidates(name, i, role)
            PREP_STATS['mawla_filtered' if f else 'mawla_fallback'] += 1
        elif n != norm(name):
            PREP_STATS['renamed'] += 1
        if hn:
            PREP_STATS['kunya_head'] += 1
        cand_cache[key] = cs
    return cand_cache[key]
PREP_STATS = collections.Counter()

edges = {}
def add_edge(s, t, prov):
    if s == t: return
    prio = {'reciprocal': 0, 'kin_resolved': 1, 'teachers_only': 2, 'students_only': 2, 'list_resolved': 2,
            'identity_bound_e1': 2, 'surgical_patch': 3, 'legacy_carry': 4}
    cur = edges.get((s, t))
    if cur is None or prio[prov] < prio[cur]: edges[(s, t)] = prov

stats = collections.Counter()
for i, lists in raw_lists.items():
    for role, key in (('teacher', 't'), ('student', 's')):
        for idx, name in enumerate(lists[key]):
            kb = kin_bind(name, i, role)
            if kb is not None:
                s, t = (i, kb) if role == 'teacher' else (kb, i)
                add_edge(s, t, 'kin_resolved'); stats['kin'] += 1
                continue
            cs = cand_set(i, role, idx)
            if not cs: stats['unbound'] += 1; continue
            locked = None
            for v, sc in cs:
                if sc < cs[0][1] - 0.1: break
                if era_strict(i, v, role, relax=True) is False: continue
                opp_role = 'student' if role == 'teacher' else 'teacher'
                opp_key = 's' if role == 'teacher' else 't'
                if v not in raw_lists: continue
                hit = False
                for jdx in range(len(raw_lists[v][opp_key])):
                    oc = cand_set(v, opp_role, jdx)
                    if oc and oc[0][0] == i: hit = True; break
                if hit: locked = v; break
            if locked is not None:
                s, t = (i, locked) if role == 'teacher' else (locked, i)
                add_edge(s, t, 'reciprocal'); stats['tierA'] += 1
                continue
            top, tops = cs[0]
            if 'W' in RULES:
                # W: a name twin of the top (a synthesis row > 9830 and a base row of one man) is not a
                # rival for the margin; the top binds (the base row, by its +0.02)
                rest = [sc for v, sc in cs[1:] if not is_twin(top, v)]
                second = rest[0] if rest else 0.0
                if len(rest) < len(cs) - 1: stats['twin_skip'] += 1
            else:
                second = cs[1][1] if len(cs) > 1 else 0.0
            gate = era_strict(i, top, role)
            if (tops - second >= 0.25 and gate is True) or (gate is None and tops >= 1.4 and tops - second >= 0.25):
                s, t = (i, top) if role == 'teacher' else (top, i)
                add_edge(s, t, 'teachers_only' if role == 'teacher' else 'students_only')
                stats['tierB'] += 1
            else: stats['rejected'] += 1
print('binding stats:', dict(stats), '| edges so far:', len(edges), '| item prep:', dict(PREP_STATS), flush=True)

g_old = {}
for l in open('graph_v49f.jsonl', encoding='utf-8'):
    o = json.loads(l); g_old[o['row']] = o
SURGICAL = set(range(9823, 9831))
for i in range(N):
    if i in MERGED: continue
    if i in raw_lists and i not in SURGICAL: continue
    prov = 'surgical_patch' if i in SURGICAL else 'legacy_carry'
    o = g_old.get(i, {})
    def carry_ok(s, t):
        if prov == 'surgical_patch': return True
        ds, dt = med(rows[s]), med(rows[t])
        if ds and dt and not (-5 <= ds - dt <= 80): return False
        return True
    for t in o.get('teachers', []):
        t = unmerge(t)
        if t != i and carry_ok(i, t): add_edge(i, t, prov)
    for s in o.get('students', []):
        s = unmerge(s)
        if s != i and carry_ok(s, i): add_edge(s, i, prov)
print('edges after carry:', len(edges), flush=True)

# ---------- Step 5D targeted list-resolution pass (round 107) ----------
def name_matches(item, target):
    toks = set(norm(item).split()) - {'بن', 'ابن', 'ابو', 'ام', 'ال'}
    if not toks: return False
    ct = core_toks[target]
    inter = len(toks & ct)
    return (inter >= min(2, len(toks)) and inter >= 2) or (len(toks) == 1 and toks <= ct)
res_counts = collections.Counter()
for l in open('item5_pointer_audit_ge10.jsonl', encoding='utf-8'):
    o = json.loads(l)
    if o['class'] == 'C_absent_from_both_lists': continue
    s, t = unmerge(o['student']), unmerge(o['teacher'])
    if s == t or (s, t) in edges: continue
    bound = False
    if s in raw_lists:
        for item in raw_lists[s]['t']:
            if not name_matches(item, t): continue
            cs = candidates(item, s, 'teacher')
            if any(ci == t for ci, _ in cs) and era_strict(s, t, 'teacher', relax=True) is not False:
                bound = True; break
    if not bound and t in raw_lists:
        for item in raw_lists[t]['s']:
            if not name_matches(item, s): continue
            cs = candidates(item, t, 'student')
            if any(ci == s for ci, _ in cs) and era_strict(t, s, 'student', relax=True) is not False:
                bound = True; break
    if bound:
        add_edge(s, t, 'list_resolved'); res_counts[o['class']] += 1
    else: res_counts[o['class'] + '_unresolved'] += 1
print('5D resolution pass:', dict(res_counts), flush=True)

# ---------- E1 identity bindings (ruling E1, collaboration/reviews/E1-antigravity.md) ----------
# every verdict-BIND pair of itemE_bind_v2.jsonl that the lists above did not produce
e1_added = 0
if os.path.exists('itemE_bind_v2.jsonl'):
    for l in open('itemE_bind_v2.jsonl', encoding='utf-8'):
        o = json.loads(l)
        if o.get('verdict') != 'BIND': continue
        s, t = unmerge(o['student']), unmerge(o['teacher'])
        if s != t and (s, t) not in edges:
            add_edge(s, t, 'identity_bound_e1'); e1_added += 1
print('E1 identity bindings added:', e1_added, flush=True)

teach = collections.defaultdict(list); stud = collections.defaultdict(list)
for (s, t) in edges: teach[s].append(t); stud[t].append(s)
with open(OUT + '.jsonl', 'w', encoding='utf-8') as f:
    for i in range(N):
        f.write(json.dumps({'row': i, 'teachers': sorted(teach.get(i, [])), 'students': sorted(stud.get(i, []))}, ensure_ascii=False) + '\n')
with open(OUT + '_edges.jsonl', 'w', encoding='utf-8') as f:
    for (s, t), p in sorted(edges.items()):
        f.write(json.dumps({'student': s, 'teacher': t, 'prov': p}, ensure_ascii=False) + '\n')
prov_count = collections.Counter(edges.values())
print('provenance:', dict(prov_count))
empty_s = sum(1 for i in range(N) if not stud.get(i) and (rows[i].get('students_n') or 0) > 0)
empty_t = sum(1 for i in range(N) if not teach.get(i) and (rows[i].get('teachers_n') or 0) > 0)
print(f'empty students (students_n>0): {empty_s} (was 1668) | empty teachers (teachers_n>0): {empty_t} (was 1230)')
ok = bad = 0
for s, t in edges:
    ds, dt = med(rows[s]), med(rows[t])
    if ds and dt:
        if -5 <= ds - dt <= 80: ok += 1
        else: bad += 1
print(f'era plausibility (dated edges): {ok}/{ok + bad} = {ok / max(ok + bad, 1):.3f} (legacy union ~0.85, target >0.95)')
for pair, label in (((9459, 9437), 'Malik -> al-Zuhri'), ((9596, 9148), "Hisham -> 'Urwah"), ((8883, 9437), "Ibn 'Uyayna -> al-Zuhri"), ((2432, 2398), "Shu'ba -> Qatada")):
    print('canary', label, ':', edges.get(pair, 'MISSING'))
print('al-Zuhri students in v49g:', len(stud.get(9437, [])))
# worklist shrinkage
f60 = json.load(open('six_books_fused_v60.json', encoding='utf-8'))
fA = json.load(open('musnad_ahmad_scored_v3.json', encoding='utf-8'))
hopcount = collections.Counter()
def eat(chains):
    for ch in chains:
        bb = [x for x in ch if x is not None]
        for k in range(len(bb) - 1): hopcount[(bb[k], bb[k + 1])] += 1
for book, units in f60['units'].items():
    for u in units: eat(u.get('bound_chains') or [])
for u in fA['units']['ahmad']: eat(u.get('bound_chains') or [])
work = sum(1 for (s, t), c in hopcount.items() if c >= 5 and (s, t) not in edges)
print(f'>=5 co-transmission worklist vs v49g: {work} (was 3717 vs v49f union)')
json.dump({'edges': len(edges), 'provenance': dict(prov_count), 'empty_students': empty_s, 'empty_teachers': empty_t,
           'era_ok': ok, 'era_bad': bad, 'worklist_ge5': work, 'rules': sorted(RULES), 'prep': dict(PREP_STATS)}, open(OUT + '_diagnostics.json', 'w'))
