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
     Review 130 fixes: (2a) a Tier B bind whose match used alias tokens needs the row's core and those
     tokens to cover every token of the item, and a personal-name word of the core among the matches
     (Tier A reciprocal binds are not restricted); (2b) the clause also stops at «وليس» / «ليس» / «انه
     غير» («حميد بن طرخان، وليس بحميد الطويل»); (2c) «ابو عبد الله» gives no kunya alias, and only an
     item opening with «ابو» uses kunya aliases.
  W  twin margin: in Tier B, a name twin of the top candidate (a synthesis row > 9830 and a base row
     whose cores open with the same three name words, بن/ابن skipped and «عبد X» / «عبيد X» / «ابو X»
     one word, eras within 20 years) is not the runner-up. C's clean
     cores made twins tie («ابو بكر بن عياش»: 6632 2.66, 11002 2.64), and a tie binds neither.
     Review 130 fixes: (3a) only for a top whose core covers every token of the item; (3b) «عبيد X» and
     «ابو X» («ابي X») are one word in the twin key, as «عبد X» was.
     Off by default (round 131): its fresh sample on the final rules held 16-17 of 20, under review 130's
     90%. With the twin aside, a core that covers the item by skipping words outranks the row that
     reads as the item does («محمد بن صالح المدني»: 4952 al-Tammār 2.60, 4955 «محمد بن صالح المدني
     الازرق» 2.26, whose own list names the student). It added 236 one-sided edges, none reciprocal.
     F keeps its own use of the twin test: without it two wrong fathers return (4345, 82).
  F  kin ties (review 130 finding 4): a kin item («ابيه بريده بن الحصيب», «اخيه الفضل بن العباس», or a
     bare «ابيه») bound the first row that passed, often a list-less stub, a synthesis twin or a namesake
     with a lower row id (7848 for Burayda, 607 for Ayman al-Ḥabashī), while the father's own list
     («ابنه عبد الله») bound the real row: the son then had two fathers. F takes every row that passes
     (with a name: those that tie the first); several -> for a father or son item the one row whose header
     or the owner's ties the two by «والد» («والد عبد الله بن بريده»), else the first when the others are
     its name twins (W), else none: an item with a name goes on to Tier A / B, a bare kin word binds no
     one. A synthesis row so chosen hands the edge to its one base twin among the rows that pass (W).
     With a name, a row ranked below one the era gate turned out stands in for it only if it carries
     every word of the name («ابيه يوسف بن عبد الله بن سلام»: 6500's era fails for 5282, and 10987 «يوسف
     بن عبد الله بن الحارث» is another man); else the item goes on to Tier A / B.
  V  name order (round-131 spot checks): «X بن Y» never names a row whose core reads «Y بن X» («خلف
     ابن يحيي قاضي الري» is not Yaḥyā b. Khalaf 6228), and «ابو X» never names «X بن ابي X», his son
     («مولاه ابي بصره الغفاري»: Ḥumayl 8703, not Baṣra b. Abī Baṣra 727). Units as W's twin key. Not
     when the row's header gives the item's order as another form of his name, after «ويقال» / «وقيل» /
     «او» (Ibn Qāriẓ 220: «ويقال: عبد الله بن ابراهيم بن قارظ»), or that kunya as his own in its opening
     clause.
  H  her lists (round-131 spot checks): a woman's entry opens her teachers with «روت عن» and her
     students with «روى عنها». g10's markers were «روى عن» / «روى عنه» only, and «روى عن» matched inside
     «روى عنها»: her students were read as her teachers, and the teachers after «روت عن» were never
     read (Umm Jundab 8495: «ها: ابنها سليمان بن عمرو», «عبد الله بن شداد بن الهاد» as her teachers).
     H adds «روت عن» / «روت عنه» and strips a woman's relational label before the name («ابنها»,
     «ابن اخيها», «ابيها» …). The same first-marker reading hit men's entries with a student list and no
     teacher list («روى عنه:» first), and entries whose life story says «وروي عنه انه قال» before the
     lists (Suwayd b. Ghafala 2356: his lists were never read). Under H the list markers are the ones
     with a colon; a student-form first list marker opens the teachers only when the next list marker is
     also of the student form with no «قال» between (a misprinted «روى عن»: Jubayr b. Nufayr 9824,
     Thābit al-Bunānī 792), else it opens the students of an entry with no teacher list; a colonless
     «روى عن» before it stays the teacher marker; a span with no colon marker keeps g10's first marker
     with the same student-form test. 386 rows change markers (332 students-only, 24 colonless
     students-only, 30 narrative markers passed over); a 20-row draw of them: 19 right, 1 junk under both
     readings (Rukāna 1797). The bare first draft (skip every «عنه») read Jubayr's teachers as students.
     A spot draw of H's adds then found two more faults, fixed under H. (1) HER_RE also stripped «امها»
     in men's lists, where it names another woman's mother. It now applies only to the women's rows:
     «بنت» or «ام» in the core, or a span with «روت عن», «روى عنها» or «روى لها». (2) Masculine kin
     («ابنه», «ابيه») in a woman's list is the previous man's kin, not hers, and gets no edge. H's adds
     on the final rules (771) drew 19/20; the one fault is a stub row whose core holds the next stub's
     text (7383 «ابن جرهد … • ابن جريج، هو: …» took «ابن جريج»).
  X  OFF by default. Core cut (split from H in round 131): a header with no comma runs its core on into
     the lists (8499 «ام حرام … روت عن: ام سلمه» took «ام سلمه»); X stops the core at the first list
     marker. It also turns the mubhamat rows («سفيان الثوري. عن: رجل، عن الحسن …» 8183: the entry is
     the unnamed man) into clean name cores, and they take the named man's edges (Sufyān al-Thawrī →
     Abū Bakr b. ʿAyyāsh on 8183, Ḥumayd b. ʿAbd al-Raḥmān b. ʿAwf on 8163), and it frees non-book
     names whose junk-core rival had held them unbound («ابو عبد الرحمن السلمي» → 6997, «محمد بن مخلد
     العطار الدوري» → al-Dūrī 2756). With X: +1,051 −1,458 edges; H+X adds drew 13/20.
  B  span bounds (round-131 spot checks): a numberless head that no row claimed ends the span when its
     block is real sigla. See the comment at bound_starts.
  P  OFF by default. Periods (round-131 spot checks): a period ends an item («مصعب بن عبد الله الزبيري.
     روي عنه: ابن ماجه» -> «مصعب بن عبد الله الزبيري»), and an item is cut at « في ». 7,193 of 170,014
     items carried a period on a token, and 1,641 more ended in a bare «.» («ابنها داود بن صالح.»
     matched only 1658 «تمييز داود بن ابي صالح. حجازي», not her son 8723). The text before the first
     period is often a sentence's fragment («المقدام», «يعني: عبد الله بن عمرو», «او نحوه»), or a man
     with no row bound on part of his name («محمد بن عمر بن يحيي العلوي الكوفي» → 5264 «محمد بن
     يحيي»). P's Tier-B adds drew 7/20, then 14/20 with Q's filter.
  Q  sentences (split from P in round 131): an item holding a sentence word (P_JUNK: «ذكره», «مات»,
     «سنه», «ثقه», «لا», «ان», «اخبرنا», «غيره» …; a token's period is ignored for the test) is no item.
     g4 bound «ذكره ابن حبان في كتاب الثقات .» to 5384, whose core is that sentence, «غيره.» to 7983, «مات
     سنه خمسين ومئتين» to 45, «ثقه» to 2387.
     Review 131 (round 132): an editorial tail («- ان كان محفوظا -», «. ذكره …») is cut before the test, so the
     name before it stays (Shuʿayb b. Muḥammad 8991 -> his father 5001).
  N  mubhamat rows (review 131 Q4): the entries of unnamed narrators under a named man's name («سفيان
     الثوري. عن: رجل»), base and synthesis, are no candidate and take no edge. See MUBHAM.
Round 132 also changed F (an open kin item with a name binds in Tier A only, without its kin word; «والد»
ties two name units), V (a reversed name stays as a margin rival and is refused at the bind), K («ابيه ابي X»)
and H (no colonless student form opens the teachers; «جد» is no kin word in a woman's list).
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

_RULES_DEFAULT = 'T,C,J,E,L,K,A,M,S,F,V,H,B,Q,N'    # W, Z, P, X off (decision 128, rounds 131-132)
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
if 'X' in RULES:
    # X (split from H in round 131): a header with no comma ran on into the lists, and the core kept the
    # teachers' names («صفيه بنت عصمه. روت عن: عائشه ام المؤمنين» 8408, «ام حرام … قنفذ. روت عن: ام سلمه»
    # 8499 took «ام سلمه زوج النبي»): the core stops at the entry's first list marker
    _H_CORE = re.compile(r'\s*\.?\s*(?:(?<!\S)[يو]?(?:روي|روى|روت) عن|(?<!\S)و?عن(?:ه|ها)?\s*[:：])')
    _hc = [_H_CORE.split(c, 1)[0].strip() if c else c for c in cores]
    print(f'X: cores cut at a list marker: {sum(1 for a, b in zip(cores, _hc) if a != b)}', flush=True)
    cores = [b if b else a for a, b in zip(cores, _hc)]
core = core_g10           # spans and every other use keep g10's core; only the matching cores above change
MERGED = {i: r['merged_into'] for i, r in enumerate(rows) if r.get('merged_into') is not None}
# N (review 131 Q4): the mubhamat rows: the entry of an unnamed narrator under the named man's name
# («سفيان الثوري. عن: رجل، عن الحسن …»; «عبد الرحمن ابن ابي بكره الثقفي عن امه اسمها هوله»). Under N they are
# no candidate and take no edge. They sit in the books' own mubhamat sections (Tahdhib: base rows from 8150;
# the synthesis source: rows from 11010, its named women 11021-11028 between carry no «عن»). Outside them the
# same words open real entries («محمد ابن يزيد ابن ركانه عن ابيه عن جده» 10841, «عمرو بن المرقع … عن: ابيه»
# 4241), so there only a stranger («رجل», «شيخ», «امراه») marks the row.
_N_STRANGER = r'(?:رجل|شيخ|امراه|نفر|بعض|رجال|ناس|غير واحد|اشياخ)'
_N_KIN = (r'(?:عمه|عم|عمته|عميه|ابيه|امه|اخيه|اخته|جده|جدته|خاله|خالته|اصحاب|مولي|مولاه|بنت|ابن|ام|زوجته|اهل)')
_N_BASE = re.compile(r'^\s*[^\d٠-٩.:]{3,70}\.\s*(?:عن|روي عن|روت عن)\s*:\s*(?:(' + _N_STRANGER + r')|' + _N_KIN + r')(?![^\s،,])')
_N_SYN = re.compile(r'^\s*[^\d٠-٩.:،]{3,70}?\s+(?:عن|حدثني)\s')
MUBHAM = set()
if 'N' in RULES:
    for _i, _r0 in enumerate(rows):
        _h = norm(_r0.get('header') or '')
        if _i <= 9830:
            _m = _N_BASE.match(_h)
            if _m and (_i >= 8150 or _m.group(1)): MUBHAM.add(_i)
        elif _i >= 11010 and _N_SYN.match(_h): MUBHAM.add(_i)
    print(f'N: mubhamat rows: {len(MUBHAM)} (synthesis {sum(1 for x in MUBHAM if x > 9830)})', flush=True)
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
HEAD_SIG = {}                                 # B: match_start -> (form A?, its sigla block)
for m in HEAD.finditer(asm_n):
    HEAD_SIG[m.start()] = (m.group(2) is not None, m.group(2) if m.group(2) is not None else (m.group(4) or ''))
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
if 'B' in RULES:
    # B: a numberless form-A head that no row claimed still ends the span before it when its block is made
    # of real sigla («• م س: ابو حمزه بن سليم», «- خ م ت س: اسماعيل بن محمد بن سعد», «• (وهم) :»): the
    # cross-reference entries of the kunya section and heads whose number the print lost. g10 read on into
    # them: 380 rows took the next entry's lists (Abū ʿAmr b. Muḥammad b. Ḥurayth 7077 got al-Awzāʿī's
    # teachers). Sigla are the tokens seen >= 3 times in numbered heads' blocks; «• ليس شبيها بعلي قال:»
    # (a half-line of verse inside al-Ḥasan b. ʿAlī's entry) is not a head.
    def _sig_toks(g):
        return [t.strip('()[]') for t in re.split(r'[\s:：\-–]+', g) if t.strip('()[]')]
    _sc = collections.Counter(t for h in heads if h[2] for t in _sig_toks(HEAD_SIG[h[0]][1]))
    SIG_OK = {t for t, c in _sc.items() if c >= 3 and len(t) <= 3 and not (t.isdigit() and t not in ('٤', '4'))} | {'وهم'}
    _bs = set(bound_starts)
    _extra = []
    for h in heads:
        fa, g = HEAD_SIG[h[0]]
        if h[0] in _bs or not fa: continue
        tk = _sig_toks(g)
        if 'تمييز' in g or (tk and all(t in SIG_OK for t in tk)):
            _extra.append(h[0])
    bound_starts = sorted(_bs | set(_extra))
    print(f'B: numberless sigla heads that now end a span: {len(_extra)}', flush=True)
def span_end(p):
    j = bisect.bisect_right(bound_starts, p)
    return bound_starts[j] if j < len(bound_starts) else len(asm_n)
def span_of(i):
    p = row_span_n.get(i)
    if p is None: return None
    return asm_n[p:span_end(p)]

TEACH = ('روي عن', 'روى عن')
STUD = ('روي عنه', 'روى عنه')
if 'H' in RULES:
    # H: a woman's entry opens her teachers with «روت عن» and her students with «روى عنها». g10 knew
    # neither: it took «روي عن» inside «روي عنها» for the teacher marker, so her students became her
    # teachers and her own teachers were never read (167 rows, Asmāʾ bint ʿUmays 8320 among them)
    TEACH = TEACH + ('روت عن',)
    STUD = STUD + ('روت عنه',)   # «روت عنها»: a woman's women students
ENDM = ('روي له', 'روى له', 'اخرج له')
VERDICT = ('وقال', 'قال ابو حاتم', 'قال عبد الرحمن')
def find_first(s, markers, start=0):
    best = None
    for m in markers:
        p = s.find(m, start)
        if p >= 0 and (best is None or p < best[0]): best = (p, p + len(m))
    return best
_H_QUOTE = re.compile(r'(?<!\S)و?قال(?![^\s:：])')
_H_LIST = re.compile(r'(?:روي|روى|روت) عن(ها|ه)?\s*[:：]')
H_STATS = collections.Counter()
def _ha(s, m):      # H: «روي عنه» matched inside «روي عنها»: the list starts after the «ا»
    return (m[0], m[1] + 1) if m is not None and s[m[1]:m[1] + 1] == 'ا' and s[m[1] - 1:m[1]] == 'ه' else m
def find_teach(s):
    """The teacher marker (g10): the entry's first «روى عن», whatever follows it."""
    return find_first(s, TEACH)
def h_markers(s):
    """H: (teacher marker, student marker) of a span, each (start, end of marker) or None. List markers
    carry a colon («روى عن:», «روت عن:», «روى عنه:», «روى عنها:»); «وروي عنه انه قال» in Suwayd b.
    Ghafala's 2356 life story is not one (g10 read it as his teachers and never reached his lists). A
    student-form first list marker opens the teachers only when the next list marker is also of the
    student form with no «قال» between (a misprinted «روى عن»: Jubayr b. Nufayr 9824, Thābit al-Bunānī
    792); else it opens the students of an entry with no teacher list. A span with no colon marker falls
    back to g10's first marker; a student form there opens the students."""
    ms = [(m.start(), m.end(), m.group(1)) for m in _H_LIST.finditer(s)]
    if ms:
        H_STATS['colon'] += 1
        a = ms[0]
        if a[0] > 3000: return None, None
        if a[2] is None:
            sb = next(((x[0], x[1]) for x in ms[1:] if x[2]), None) or _ha(s, find_first(s, STUD, a[1]))
            return (a[0], a[1]), sb
        f = find_first(s, TEACH)
        if f[0] < a[0] and s[f[1]:f[1] + 1] != 'ه':
            H_STATS['teacher_no_colon'] += 1       # «روى عن فلان. روى عنه: …»: g10's teacher marker
            return f, (a[0], a[1])
        b = ms[1] if len(ms) > 1 else None
        if b is not None and b[2] and not _H_QUOTE.search(s, a[1], b[0]):
            H_STATS['misprint'] += 1
            return (a[0], a[1]), (b[0], b[1])
        H_STATS['students_only'] += 1
        return None, (a[0], a[1])
    first = find_first(s, TEACH)
    if first is None: return None, None
    H_STATS['fallback'] += 1
    q = first[1]
    if s[q:q + 1] != 'ه':
        return first, _ha(s, find_first(s, STUD, first[1]))
    k = q + (2 if s[q:q + 2] == 'ها' else 1)
    # review 131 finding 3: a colonless student form never opens the teachers («عن: النبي … روي عنه جبير», 7458)
    H_STATS['fallback_students_only'] += 1
    return None, (first[0], k)
def cut_seg(seg):
    cut = len(seg)
    for e in ENDM:
        q = seg.find(e)
        if 0 <= q < cut: cut = q
    for e in VERDICT:
        q = seg.find(e, 1500)
        if 0 <= q < cut: cut = q
    return seg[:cut]
# Q (and P): words that make an item a sentence, not a name. «… (د) . وذكره ابن حبان في كتاب الثقات» (an item
# since J) and «لا باس به» bind to rows whose own core is such a sentence (5384 «تمييز مخلد بن خداش . يروي
# عن: … ذكره ابن حبان في كتاب الثقات»; once P freed the period, it took 2,007 of the first P build's 5,652
# adds). That build also split «X. وY» into two items; its Tier-B adds drew 7/20, so the split was dropped.
P_JUNK = {'لا', 'ما', 'هو', 'كان', 'ذكره', 'وذكره', 'مات', 'توفي', 'سنه', 'اعلم', 'الثقات', 'باس', 'يحتج', 'ثقه',
          'صدوق', 'ضعيف', 'مجهول', 'كتاب', 'له', 'لها', 'انه', 'ان', 'قد', 'لم', 'ليس', 'قلت', 'يروي', 'روي',
          'به', 'بها', 'استشهد', 'اخبرنا', 'حدثنا', 'اخبرني', 'حدثني', 'انبانا', 'غيره', 'وغيره'}
# «ابيه محمد بن عبد الله بن عمرو بن العاص - ان كان محفوظا -» (8991 -> 5001, 188 chains), «X - وقيل: لم يسمع منه -»,
# «X وهو اخر من روي عنه», «X . ذكره ابن حبان …»
Q_TAIL = re.compile(r'\s*[-–]\s*(?:ان كان|وقيل|قيل|لم )|\s+ان كان محفوظا|\s+وهو اخر من روي'
                    r'|\s*\.\s*(?:و?ذكره|مات|توفي|روي له|كان|ثقه)')
P_STATS = collections.Counter()
def parse_list(seg):
    if not seg: return []
    seg = seg.split('وغيرهم')[0].split('واخرين')[0].split('وآخرين')[0]
    if 'E' in RULES:      # E: «(ع) . قال البخاري» — a sigla bracket and a period close an item
        seg = re.sub(r'\)\s*\.', ')،', seg)
    if 'J' in RULES:      # J: «(د) والحسن» — a sigla bracket and «و» separate two items
        seg = re.sub(r'\)\s*\.?\s*(?=و)', ')،', seg)
    items = []
    for raw in seg.replace('؛', '،').split('،'):
        if 'P' in RULES:  # P: a period ends the item («داود بن صالح.» matched only a core with «صالح.»)
            raw = re.sub(r'\([^)]*\)', '', raw).strip(' .').split('.')[0]
        raw = re.sub(r'\([^)]*\)', '', raw).strip().lstrip('و').strip(' :')
        raw = re.sub(r'^(عن|من)\s+', '', raw)
        raw = re.sub(r'\s+', ' ', raw)
        if 'P' in RULES:  # P: the split frees sentences («ذكره ابن حبان في كتاب الثقات»)
            raw = raw.split(' في ')[0]
        if 'Q' in RULES:  # Q (review 131 finding 4): an editorial tail goes, the name before it stays
            raw = Q_TAIL.split(raw, maxsplit=1)[0].strip(' .-–')
        if RULES & {'P', 'Q'}:  # Q (split from P in round 131): a sentence is never an item
            if P_JUNK & {t.strip('.') for t in raw.split()}:
                P_STATS['sentence_dropped'] += 1
                continue
        if 3 <= len(raw) <= 80 and not any(w in raw for w in ('قال', 'حديث', 'سمعت', 'حرف')):
            items.append(' '.join(raw.split()[:9]))
    return items

raw_lists = {}
# H: the women's rows: «بنت» second in the core or «ام» first, or a span that speaks of her («روت عن»,
# «روى عنها», «روى لها»)
WOMEN = {i for i, c in enumerate(cores) if c and (c.split()[0] == 'ام' or 'بنت' in c.split()[1:2])} if 'H' in RULES else set()
_H_HER = re.compile(r'روت عن(?!ه)|رو[يى] عنها|رو[يى] لها')
for i in range(N):
    p = row_span_n.get(i)
    if p is None: continue
    sp = asm_n[p:min(span_end(p), p + 60000)]   # E2-g: never read past the next entry head
    if 'H' in RULES and _H_HER.search(sp, 0, 3000): WOMEN.add(i)
    if 'H' in RULES:
        tb, sb = h_markers(sp)
        if tb is not None and tb[0] > 3000: tb = None
        if sb is not None and tb is None and sb[0] > 3000: sb = None
        if sb is not None and tb is not None and sb[0] < tb[1]: sb = None
    else:
        tb = find_teach(sp)
        if tb is not None and tb[0] > 3000: tb = None
    tseg = None
    if tb is not None:
        seg = sp[tb[1]:tb[1] + 20000]
        sb0 = (sb[0] - tb[1], 0) if 'H' in RULES and sb is not None else find_first(seg, STUD)
        if sb0 is not None: seg = seg[:sb0[0]]
        tseg = cut_seg(seg)
    sseg = None
    if 'H' not in RULES:
        sb = find_first(sp, STUD, tb[1] if tb else 0)
        if sb is None and tb is None:
            sb = find_first(sp, STUD)
            if sb is not None and sb[0] > 3000: sb = None
    if sb is not None:
        sseg = cut_seg(sp[sb[1]:sb[1] + 40000])
    raw_lists[i] = {'t': parse_list(tseg), 's': parse_list(sseg)}
print(f'rows with lists: {len(raw_lists)} | teacher items: {sum(len(v["t"]) for v in raw_lists.values())} | student items: {sum(len(v["s"]) for v in raw_lists.values())}'
      + (f' | H markers: {dict(sorted(H_STATS.items()))}' if 'H' in RULES else '')
      + (f' | P: {dict(P_STATS)}' if 'P' in RULES else ''), flush=True)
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
# review 130 (2b): and at a negation («حميد بن طرخان، وليس بحميد الطويل» gave 1425 «الطويل»)
_S_STOP = re.compile(r'\.|\n|(?<!\S)(?:وامه|امه|اخو|اخي|اخت|ابن اخي|ابن اخت|والد|جد|زوج|ختن|خال|صاحب|مولي|قال|روي'
                     r'|وليس|ليس|انه غير)(?!\S)')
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
        ALIAS_K[i] = {t for t in ku - drop - {'عبد', 'عبيد'} if len(t) >= 3}   # review 130 (2c): «ابو عبد الله» names no one
        ALIAS[i] = ALIAS_L[i] | ALIAS_K[i]
        for t in ALIAS[i]:
            tok2rows[t].add(i)

def _pers(c):
    """review 130 (2a): a core's personal-name words: its first word and each word after بن/ابن/بنت (with
    the word after «عبد» / «عبيد» / «ابو» / «ام»), not its nisbas; «عبد», «عبيد», «الله», «ابو», «ام» are no
    name alone."""
    w = [na(x) for x in c.split()]
    out, expect = set(), True
    for k, t in enumerate(w):
        if t in ('بن', 'ابن', 'بنت'): expect = True; continue
        if expect:
            out.add(t)
            if t in ('عبد', 'عبيد', 'ابو', 'ام') and k + 1 < len(w): out.add(w[k + 1])
            expect = False
    return out - {'عبد', 'عبيد', 'ابو', 'ام', na('الله')}
PERS = [_pers(c) for c in cores]
def _units(c):
    """V: a name's units in order, بن/ابن/بنت dropped, «عبد X» / «عبيد X» / «ابو X» («ابي X») / «ام X» one
    unit, the article off; and per unit whether بن/ابن/بنت follows it."""
    w = c.split()
    out, nb, k = [], [], 0
    while k < len(w):
        x = w[k]
        if x in ('بن', 'ابن', 'بنت'):
            if nb: nb[-1] = True
            k += 1; continue
        if x in ('عبد', 'عبيد', 'ابو', 'ابي', 'ام') and k + 1 < len(w):
            out.append(('ابو' if x == 'ابي' else x) + ' ' + na(w[k + 1])); k += 2
        else:
            out.append(na(x)); k += 1
        nb.append(False)
    return out, nb
CUNITS = [_units(c) for c in cores]
_HUN = {}
def _hunits(ci):
    """V: the units of row ci's header opening (300 characters, punctuation off the words)."""
    if ci not in _HUN:
        _HUN[ci] = _units(' '.join(x.strip('،,:؛.()[]«»') for x in norm(rows[ci].get('header') or '')[:300].split()))
    return _HUN[ci]
def v_bar(iu, inb, ci):
    """V: True when row ci's core reads the item's name the other way round. «X بن Y» never names «Y بن X»
    («خلف ابن يحيي قاضي الري» is not Yaḥyā b. Khalaf 6228), and «ابو X» never names «X بن ابي X», his son
    («ابو بصره الغفاري» is Ḥumayl 8703, not Baṣra b. Abī Baṣra 727). Not when the row's header gives the
    item's order too («ابراهيم بن عبد الله بن قارظ، ويقال: عبد الله بن ابراهيم بن قارظ» 220, whom ʿUmar b.
    ʿAbd al-ʿAzīz 9197's list names the second way: the order right after «ويقال» / «يقال» / «وقيل» / «قيل» /
    «او»; a father and grandfather inside his own nasab do not count, 3128 «عبد الوارث بن عبد الصمد بن عبد
    الوارث» is no «عبد الصمد بن عبد الوارث»), or that kunya as his own (in the opening clause, not after بن,
    «مولي», «والد», «عن»)."""
    cu, cnb = CUNITS[ci]
    if len(cu) < 2 or not cnb[0]: return False
    if len(iu) >= 2 and inb[0] and iu[0] != iu[1] and cu[0] == iu[1] and cu[1] == iu[0]:
        hu, hnb = _hunits(ci)
        return not any(hu[k] == iu[0] and hnb[k] and hu[k + 1] == iu[1] and hu[k - 1] in _V_ALT
                       for k in range(1, len(hu) - 1))
    if iu and iu[0].startswith('ابو ') and cu[1] == iu[0] and cu[0] == iu[0][4:]:
        hu, hnb = _hunits(ci)
        return not any(hu[k] == iu[0] and not hnb[k - 1] and hu[k - 1] not in _V_NOTOWN
                       for k in range(1, min(len(hu), len(cu) + 3)))
    return False
_V_ALT = {'ويقال', 'يقال', 'وقيل', 'قيل', 'او'}
_V_NOTOWN = {'مولي', 'والد', 'جد', 'اخو', 'صاحب', 'عن', 'روي'}
class Cands(list):
    """candidates()' result, best first. cover: rows whose core (and matched alias tokens) cover every
    token of the item; s_part (S, review 130 2a): rows whose match used alias tokens without covering the
    item or without a personal-name token of the core. Tier B binds no s_part row, and W's twin skip needs
    the top in cover (3a)."""
    cover = frozenset()
    s_part = frozenset()
    v_bad = frozenset()   # V: rows whose best reading is the item's name the other way round; never bound
def _cands_like(cs, items):
    out = Cands(items)
    out.cover, out.s_part = getattr(cs, 'cover', frozenset()), getattr(cs, 's_part', frozenset())
    out.v_bad = getattr(cs, 'v_bad', frozenset())
    return out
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
        if 'S' in RULES and 'K' in RULES and len(_w) == 2 and _w[0] == 'ابو':   # review 130 (2c): ALIAS_K holds «ابو» kunyas only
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
    _kw = na(_w[1]) if len(_w) >= 2 and _w[0] == 'ابو' else None   # review 130 (2c): as ALIAS_K
    S_ON = 'S' in RULES
    V_ON = 'V' in RULES
    _iu, _inb = _units(norm(name)) if V_ON else ((), ())
    _bad = {}
    _cov, _sp = {}, {}   # per emitted row: cover / s_part of the reading that gave its score (Cands)
    for ci in cand:
        if T_ON:
            live = unmerge(ci)                     # T (E3-t): a tombstone scores on its own core, emits its live row
            if ci == owner_i or live == owner_i: continue
        else:
            live = ci
            if ci == owner_i or ci in MERGED: continue
        if ci in MUBHAM or live in MUBHAM: continue   # N
        _vb = V_ON and v_bar(_iu, _inb, ci)   # V: the name read the other way round. It stays as a rival for the
        # margin and is refused at the bind (review 131 finding 2: dropped here, it freed the runner-up)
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
        _flags = (toks <= cfull, bool(_al) and not (toks <= cfull and toks & ct & PERS[ci]))
        if not T_ON or live not in out or score > out[live]: _bad[live] = _vb
        if T_ON:
            if live not in out or score > out[live]:
                out[live] = score
                _cov[live], _sp[live] = _flags
        else:
            out.append((ci, score))
            _cov[ci], _sp[ci] = _flags
    if T_ON:
        out = sorted(out.items(), key=lambda x: (-x[1], x[0]))   # T: ties by live row id
    else:
        out.sort(key=lambda x: -x[1])   # ties keep the (hash-seed-independent) int-set order
    res = Cands((ci, s) for ci, s in out if s >= 0.6)
    res.cover = frozenset(c for c, _s in res if _cov[c])
    res.s_part = frozenset(c for c, _s in res if _sp[c])
    res.v_bad = frozenset(c for c, _s in res if _bad[c])
    return res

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
# H: a woman's relational labels («ابنها سليمان بن عمرو», «ابن اخيها», «مولاها», «ابيها عابس بن ربيعة»): the
# name after them is resolved as any item
HER_RE = re.compile(r'^(?:(?:ابن|بنت|ابنه|ابنا)\s+)?(?:ابن|ابنت|بنت|مولا|مولات|زوج|اخو|اخي|اخت|ابو|ابي|ابا|ام|عم|خال'
                    r'|حفيد|جد|سيد|ختن|ربيب|ابنا)ها(?:\s*[:：]\s*|\s+)(.+)$')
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
    if 'F' in RULES:   # F (review 131 finding 1a): the kin word is no part of the name («ابنه X» met «ابنه …» rows)
        m = KIN_RE.match(n)
        if m and m.group(2).strip(): n = m.group(2).strip()
    if 'M' in RULES:
        m = MAWLA_LEAD.match(n)
        if m: n = m.group(1)
    if 'L' in RULES:
        m = LABEL_RE.match(n)
        if m: n = m.group(1)
    if 'H' in RULES and owner_i in WOMEN:    # her own kin: in a man's list «امها» is another woman's mother
        m = HER_RE.match(n)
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
def _lineage(ws):
    """F: (the names linked by بن in a token list, every token without بن); «عبد X» / «ابو X» one unit."""
    lin, flat, linked, k = [], [], True, 0
    while k < len(ws):
        if ws[k] in ('بن', 'ابن', 'بنت'):
            linked = True; k += 1; continue
        n = 2 if ws[k] in ('عبد', 'عبيد', 'ابو', 'ابي', 'ام') and k + 1 < len(ws) else 1
        u = ' '.join(['ابو' if ws[k] == 'ابي' else na(ws[k])] + [na(x) for x in ws[k + 1:k + n]])
        if linked and len(lin) == len(flat): lin.append(u)
        flat.append(u); linked = False; k += n
    return lin, flat
def _clash(x, y):
    return any(p != q for p, q in zip(x, y))
def _common(x, y):
    n = 0
    for p, q in zip(x, y):
        if p != q: break
        n += 1
    return n
_LIN = {}
def _lin(i):
    if i not in _LIN: _LIN[i] = _lineage(cores[i].split())
    return _LIN[i]
_LIN2 = collections.defaultdict(list)     # first two names -> the live base rows that open with them
for _i in range(min(N, 9831)):
    if _i not in MERGED and _i not in MUBHAM and len(_lin(_i)[0]) >= 2: _LIN2[tuple(_lin(_i)[0][:2])].append(_i)
def _walid_names(a, b):
    """F: row a's header names row b after «والد» (a is b's father). The son's phrase and b agree on two names
    (or b's only one) and clash nowhere in their lineages, a's own lineage does not clash with b's after his
    ism, and the tie is b's own: a's name repeats b's from the father on for two words, or b fits the phrase
    better than any other base row (review 131 finding 1b, round 132: on two names alone «والد محمد بن عبد الله
    المعروف بالديباج» 3490 still claimed 5001, whose father is another ʿAbd Allāh b. ʿAmr)."""
    h = [x.strip('،,:؛.()') for x in norm(rows[a].get('header') or '')[:300].split()]
    bl, bf = _lin(b)
    al, af = _lin(a)
    if not bl: return False
    for j, t in enumerate(h):
        if t != 'والد': continue
        pl, pf = _lineage(h[j + 1:j + 13])
        k = min(2, len(bl))
        if pl[:k] != bl[:k] or _clash(pl, bl): continue
        if al and not al[0].startswith('ابو ') and _clash(al, bl[1:]): continue
        if _common(af, bf[1:]) >= 2: return True
        me = _common(pf, bf)
        if len(bl) < 2 or all(_clash(pl, _lin(c)[0]) or _common(pf, _lin(c)[1]) < me for c in _LIN2[tuple(bl[:2])] if c != b): return True
    return False
KIN_STATS = collections.Counter()
KIN_CLASH = []
KIN_OPEN = -1   # F: a bare kin word whose rows rival each other binds no one
def kin_pick(pool, owner_i, kind):
    """F (review 130 finding 4): the rows a kin item may name, best first. One -> it. Several: for a father
    or son item, the one row whose header or the owner's ties the two as father and son («والد»); else the
    first when every other is its name twin (W); else None."""
    if len(pool) == 1: return pool[0]
    KIN_STATS['pool>1'] += 1
    if kind in ('ابيه', 'اباه', 'ابي', 'ابنه'):
        w = [ci for ci in pool if _walid_names(ci, owner_i) or _walid_names(owner_i, ci)]
        if len(w) == 1:
            KIN_STATS['walid'] += 1
            return w[0]
    if all(is_twin(pool[0], ci) for ci in pool[1:]):
        KIN_STATS['twin'] += 1
        return pool[0]
    KIN_STATS['open'] += 1
    return None
def kin_bind(item, owner_i, role):
    m = KIN_RE.match(norm(item))
    if not m: return None
    kind, rest = m.group(1), m.group(2).strip()
    if 'H' in RULES and owner_i in WOMEN:
        # H: «ابنه» / «ابيه» in a woman's list is the kin of the man named before it, not hers (Zaynab bint
        # Muʿāwiya 8382: «ابنه محمد بن عمرو بن الحارث» went to 4817, born two centuries after her)
        KIN_STATS['her_masc'] += 1
        return KIN_OPEN
    if rest:
        hn = None
        if 'K' in RULES and rest.startswith('ابي '):   # K (review 131 finding 5): «ابيه ابي بكره» -> «ابو بكره»
            rest, _m, hn = prep(rest, owner_i)
        cs = candidates(rest, owner_i, role, hn)
        _hw = norm(hn or rest).split()
        head = na(_hw[0]) if _hw else None
        _il = _lineage(_hw)[0]
        if len(norm(item).split()) >= 9: _il = _il[:-1]   # parse_list cuts an item at nine words: its last name may be half
        ok = []
        _era_out = False
        for ci, _s in cs:
            if ci in getattr(cs, 'v_bad', ()): continue
            if 'T' in RULES:   # T: the head may open the live row's core or a tombstone alias's
                if head and not any(cores[a].split() and na(cores[a].split()[0]) == head for a in ALIASES.get(ci, (ci,))): continue
            elif head and cores[ci].split() and na(cores[ci].split()[0]) != head: continue
            if era_strict(owner_i, ci, role) is not False:
                if 'F' not in RULES: return ci
                ok.append((ci, _s))
            elif not ok:
                _era_out = True
        if not ok: return None
        # F: a lower row stands in for a better one the era gate turned out only if it carries every word of
        # the rest («ابيه يوسف بن عبد الله بن سلام»: 6500's era 165 fails for 5282, and 10987 «يوسف بن عبد الله
        # بن الحارث» is another man)
        if _era_out and ok[0][0] not in getattr(cs, 'cover', ()):
            KIN_STATS['era_fallback_open'] += 1
            return None
        # F: the rows that tie the first that passes; an open tie returns None and the item goes on to Tier A / B
        # («اخيه الفضل بن العباس»: 4488 and 9288 tie at 1.09, and 9288's list names Ibn ʿAbbās). A window of
        # 0.25 (review 130's margin) left 903 items open and lost true fathers (Muʿādh 5553 for 10507, 80 hops)
        pick = kin_pick([ci for ci, s in ok if s >= ok[0][1] - 1e-9], owner_i, kind)
        if pick is not None and pick > 9830:
            # F: a synthesis row hands the edge to its base twin among the rows that pass («ابيه: شبيب بن سعيد»:
            # 10202 2.58 by its death date, base row 2393 2.20; the father's own list binds 2393)
            b = [ci for ci, s in ok if ci <= 9830 and is_twin(pick, ci)]
            if len(b) == 1:
                KIN_STATS['to_base_twin'] += 1
                pick = b[0]
        if pick is not None and all(_clash(_il, _lin(a)[0]) for a in ALIASES.get(pick, (pick,))):
            # F: another man's lineage («ابن اخيه عمرو بن عثمان بن سعيد الجعفي» is not 9229 «عمرو بن عثمان بن عبد
            # الرحمن»). Refused after the pick: refused before it, the runner-up came in
            KIN_STATS['clash_open'] += 1
            KIN_CLASH.append((owner_i, item, pick))
            return None
        return pick
    chain = nasab_chain(owner_i)
    target = None
    if kind in ('ابيه', 'اباه', 'ابي') and len(chain) >= 2: target = 1
    elif kind in ('جده', 'جد') and len(chain) >= 3: target = 2
    if target is None: return None
    want_ism = chain[target]
    want_father = chain[target + 1] if len(chain) > target + 1 else None
    found = []
    for ci in range(N):
        if ci in MUBHAM or unmerge(ci) in MUBHAM: continue   # N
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
        if 'F' not in RULES: return live
        if live not in found: found.append(live)   # F: every row that fits, in row order
    if not found: return None
    pick = kin_pick(found, owner_i, kind)
    return KIN_OPEN if pick is None else pick

# ---------- Tier A / Tier B ----------
_TWK = {}
def _twin_key(i):
    # the first three name words without بن/ابن/بنت, «عبد X» / «عبيد X» / «ابو X» («ابي X») one word, the
    # article off (review 130 3b: «عبيد الله» and «ابي سلمه» took two slots, so the third word compared
    # «عبيد» or «ابي», not the grandfather: 6520 / 10992, 3171 / 10493, 6626 / 11001 paired)
    if i not in _TWK:
        w = [na(x) for x in cores[i].split() if x not in ('بن', 'ابن', 'بنت')]
        out = []
        k = 0
        while k < len(w):
            if w[k] in ('عبد', 'عبيد', 'ابو', 'ابي') and k + 1 < len(w):
                out.append(('ابو' if w[k] == 'ابي' else w[k]) + ' ' + w[k + 1]); k += 2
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
        n, master, hn = prep(name, i) if RULES & {'L', 'M', 'K', 'H'} else (name, None, None)
        cs = candidates(n, i, role, hn)
        if master:   # M: only candidates whose header names the master after «مولى»; none -> as g10
            f = _cands_like(cs, [(c, s) for c, s in cs if master_ok(c, master)])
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
    if i in MUBHAM: continue   # N
    for role, key in (('teacher', 't'), ('student', 's')):
        for idx, name in enumerate(lists[key]):
            kb = kin_bind(name, i, role)
            if kb == KIN_OPEN:   # F: a bare kin word with rival rows: no edge, and no name to fall back on
                stats['kin_open'] += 1; continue
            if kb is not None:
                s, t = (i, kb) if role == 'teacher' else (kb, i)
                add_edge(s, t, 'kin_resolved'); stats['kin'] += 1
                continue
            cs = cand_set(i, role, idx)
            if not cs: stats['unbound'] += 1; continue
            locked = None
            for v, sc in cs:
                if sc < cs[0][1] - 0.1: break
                if v in getattr(cs, 'v_bad', ()): continue
                if era_strict(i, v, role, relax=True) is False: continue
                opp_role = 'student' if role == 'teacher' else 'teacher'
                opp_key = 's' if role == 'teacher' else 't'
                if v not in raw_lists: continue
                hit = False
                for jdx in range(len(raw_lists[v][opp_key])):
                    oc = cand_set(v, opp_role, jdx)
                    if oc and oc[0][0] == i and i not in getattr(oc, 'v_bad', ()): hit = True; break
                if hit: locked = v; break
            if locked is not None:
                s, t = (i, locked) if role == 'teacher' else (locked, i)
                add_edge(s, t, 'reciprocal'); stats['tierA'] += 1
                continue
            _km = KIN_RE.match(norm(name)) if 'F' in RULES else None
            if _km and _km.group(2).strip():
                stats['kin_rest_open'] += 1; continue   # F (review 131 finding 1a): an open kin item binds in Tier A only
            top, tops = cs[0]
            if top in getattr(cs, 'v_bad', ()):
                stats['rejected_v'] += 1; continue
            if top in getattr(cs, 's_part', ()):
                # review 130 (2a): a one-sided bind that leans on S's alias tokens must cover the whole item
                # and match a personal name of the row («الرعيني الحمصي», «قدامه بن عتاب الكوفي» -> 4589)
                stats['rejected_s_part'] += 1; continue
            if 'W' in RULES and top in getattr(cs, 'cover', ()):   # review 130 (3a): only for a top that covers the item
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
print('binding stats:', dict(stats), '| edges so far:', len(edges), '| item prep:', dict(PREP_STATS), '| kin pick (F):', dict(KIN_STATS), flush=True)

g_old = {}
for l in open('graph_v49f.jsonl', encoding='utf-8'):
    o = json.loads(l); g_old[o['row']] = o
SURGICAL = set(range(9823, 9831))
for i in range(N):
    if i in MERGED or i in MUBHAM: continue
    if i in raw_lists and i not in SURGICAL: continue
    prov = 'surgical_patch' if i in SURGICAL else 'legacy_carry'
    o = g_old.get(i, {})
    def carry_ok(s, t):
        if s in MUBHAM or t in MUBHAM: return False   # N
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
