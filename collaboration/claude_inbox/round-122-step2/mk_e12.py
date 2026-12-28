"""Build the binder candidate fusion_v49e12.py = e11 + D8 (terminal-mention trim). D3 is added after
ruling 122. Writes to the path in argv[1]."""
import sys
src = open(r'C:\Hadith-Authenticity\engine\fusion_v49e11.py', encoding='utf-8').read()
old_doc_end = 'Output: six_books_fused.json (stub rule: soft prior -1.2, Item 5)\n"""'
assert src.count(old_doc_end) == 1
new_doc_end = '''Output: six_books_fused.json (stub rule: soft prior -1.2, Item 5)

v49e12 (decision 122, Phase-4 combined rescore) = v49e11 + D8:
- D8, the terminal-mention trim (six-books extractor only). The regex extractor below takes up
  to 60 characters before a delimiter, so 22% of six-books terminal mentions carry matn after
  the name («عمر بن الخطاب ﵁ علي المنبر», «عبد الله بن عمرو ان رجلا سال»).
  - e10 bound these loosely, often to a namesake whose full header contained the tail words.
  - e11's terminal evidence floor (Item A) needs a full-token match, so it leaves them
    unbound, and the unit drops out (the partial-chain rule needs a bound Companion suffix).
  - D8 cuts the terminal mention at the first name-boundary marker after its first token: an
    honorific ligature (U+FD40-FD4F, U+FDFA-FDFB), «رضي الله», a colon, or a whole-token
    «قال قالت قالا يقول تقول ان انه انها انهم انما كان كانت سمع سمعت».
  - «علي» is never a cut point, because it is ambiguous (ʿAlī / «على»).
  - Mid-chain mentions are untouched. The Item-6 / Musnad callers pass their own parsed
    chains to bind_chain, so the binder golden (itemA_gate) is unaffected by construction.
Stack read at run time (cwd): tahdhib_merged_v49ks.jsonl, graph_v49g2.jsonl,
fit_pass1_ent19_posteriors.json, pass2_delta_pair_rank5b.jsonl, layer3_edges_ent20h.jsonl,
tadlis_tiers_e4_flat.json, itemA_stub_audit.json. Stage the rescore stack under these names.
"""'''
src = src.replace(old_doc_end, new_doc_end)
old = '''        if len(mentions) >= 2:
            key = tuple(mentions)'''
assert src.count(old) == 1
new = '''        if len(mentions) >= 2:
            mentions[-1] = _trim_terminal(mentions[-1])  # v49e12 D8
            key = tuple(mentions)'''
src = src.replace(old, new)
old_def = 'def extract_all_chains(body):'
assert src.count(old_def) == 1
trim = '''_TRIM_TOK = {'قال', 'قالت', 'قالا', 'يقول', 'تقول', 'ان', 'انه', 'انها', 'انهم', 'انما',
             'كان', 'كانت', 'سمع', 'سمعت'}
_TRIM_HON = re.compile(r'[\\ufd40-\\ufd4f\\ufdfa\\ufdfb]|رضي الله|:')

def _trim_terminal(name):
    """v49e12 D8: cut a terminal mention at the first name-boundary marker after its first token."""
    m = _TRIM_HON.search(name)
    cut = name[:m.start()] if m else name
    toks = cut.split()
    for i in range(1, len(toks)):
        if toks[i] in _TRIM_TOK:
            toks = toks[:i]
            break
    out = ' '.join(toks).strip(' ،')
    if len(out) < 3 or not toks or toks[0] in _TRIM_TOK:
        return name  # no name token before the marker: leave the mention as extracted
    return out

def extract_all_chains(body):'''
src = src.replace(old_def, trim)

# ---- D3: pointer-row kunya aliases ----
D3 = '--no-d3' not in sys.argv
if D3:
    old_blank = '''rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
for _r in rows:'''
    assert src.count(old_blank) == 1
    src = src.replace(old_blank, '''rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
# v49e12 D3: remember pointer tombstones («X، اسمه Y») before their headers are blanked
_PTR_ALIAS = {_i: (_r.get('header') or '', _r['merged_into']) for _i, _r in enumerate(rows)
              if _r.get('merged_into') is not None and 'اسمه' in devoc(_r.get('header') or '')}
for _r in rows:''')
    old_graph = '''graph = {}
for l in open('graph_v49g2.jsonl', encoding='utf-8'):'''
    assert src.count(old_graph) == 1
    src = src.replace(old_graph, '''# v49e12 D3: a pointer tombstone's own name (the part before «اسمه», after any «•» list
# marker, sigla stripped, cut at the first «،» or at «صاحب / له») is an alias of its live
# target. It is appended to the target's FULL header only when it adds tokens the target's
# stored header lacks, so the kunya reaches candidate lookup, the own-kunya term and the
# full-header subset term. The core header (head alignment) is untouched.
D3_ALIASED = {}
for _p, (_h, _t) in sorted(_PTR_ALIAS.items()):
    _seen = set()
    while rows[_t].get('merged_into') is not None and _t not in _seen:
        _seen.add(_t); _t = rows[_t]['merged_into']
    _a = norm(_h).split('اسمه')[0].split('•')[-1]
    _a = CD.sub('', NUM.sub('', _a.strip())).strip()
    _a = re.split(r'[،(]|\\sصاحب\\s|\\sله\\s', ' ' + _a + ' ')[0].strip(' .،')
    _at = {t.strip('.,؛:') for t in _a.split() if t.strip('.,؛:')}
    if len(_at) < 2 or not (_at - STOP_D3) - full_toks[_t]:
        continue
    fulls[_t] = fulls[_t] + ' ، ' + _a
    full_toks[_t] |= _at
    for _tok in _at:
        tok2ent[_tok].add(_t)
    D3_ALIASED[_p] = (_t, _a)
graph = {}
for l in open('graph_v49g2.jsonl', encoding='utf-8'):''')
    old_tok = 'tok2ent = defaultdict(set)'
    assert src.count(old_tok) == 1
    src = src.replace(old_tok, "STOP_D3 = {'بن', 'ابن', 'ابو', 'ابي', 'ام', 'ال'}\ntok2ent = defaultdict(set)")
    src = src.replace('''v49e12 (decision 122, Phase-4 combined rescore) = v49e11 + D8:''',
                      '''v49e12 (decision 122, Phase-4 combined rescore) = v49e11 + D3 + D8:
- D3, pointer-row kunya aliases. E2 tombstoned the RESOLVED pointer rows («أبو بكرة الثقفي …،
  اسمه: نفيع ابن الحارث» -> 5914), and their headers were blanked, so a kunya missing from the
  target's own header became unreachable (binder-golden case 30). The pointer's own name is
  appended to the live target's full header when it adds tokens (D3_ALIASED lists them).''')
# ---- D10 (decision 123): the Arabic comma in full-header tokens ----
if '--no-d10' not in sys.argv:
    old_hf = '''def header_full(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'يروي عن|روي عن|روى عن', h)[0]
    return h'''
    assert src.count(old_hf) == 1, 'hf'
    src = src.replace(old_hf, '''def header_full(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'يروي عن|روي عن|روى عن', h)[0]
    return re.sub(r'\\s*،\\s*', ' ، ', h)  # v49e12 D10: «الزهري، أبو بكر» -> «الزهري ، أبو بكر»''')
    old_tk = '''    ft = {t.strip('.,؛:') for t in fulls[i].split() if t.strip('.,؛:')}'''
    assert src.count(old_tk) == 1, 'tk'
    src = src.replace(old_tk, '''    ft = {t.strip('.,؛:،') for t in fulls[i].split() if t.strip('.,؛:،')}  # v49e12 D10''')
    _hd = 'v49e12 (decision'
    assert src.count(_hd) == 1
    src = src.replace('''Stack read at run time (cwd):''', '''- D10 (decision 123), the Arabic comma in full-header tokens. e10/e11 strip «.,؛:» from header
  tokens but not «،», so «… القرشي الزهري، أبو بكر المدني» indexed «الزهري،», never «الزهري»: a
  bare «الزهري» could not reach al-Zuhri (9437) by name, and own-kunya bigrams broke on
  «أبو محمد،». In Bukhari alone e10 bound 471 of 563 bare «الزهري» to Abu Salama (6869), e11
  361 to Salih ibn Kathir (2499); «الأوزاعي» and «الشعبي» likewise went to namesakes. D10
  pads «،» with spaces in the full header and strips it from tokens.
Stack read at run time (cwd):''', 1)

# ---- D9 (candidate, decision 123): kin resolution through synthesis twins ----
if '--twin-kin' in sys.argv:
    old_rf = '''    cand = [t for t in teachers_of.get(u, ())
            if _ism_of(t) == fk and (not gk or _patronymic(t, 1) == gk)
            and (not ggk or _patronymic(t, 2) == ggk)]
    if len(cand) == 1: return _backbone_swap(cand[0])'''
    assert src.count(old_rf) == 1, 'rf'
    src = src.replace(old_rf, '''    cand = [t for t in teachers_of.get(u, ())
            if _ism_of(t) == fk and (not gk or _patronymic(t, 1) == gk)
            and (not ggk or _patronymic(t, 2) == ggk)]
    if not cand and u in _TWINS_OF:
        # v49e12 D9: no father among u's own teachers -> look among the teachers of u's
        # synthesis twins (same person, second row; E3 merges them). The father must match
        # by ism or by any kunya in his full header (D3 aliases included).
        _tt = set().union(*(teachers_of.get(v, set()) for v in _TWINS_OF[u]))
        cand = sorted({_backbone_swap(t) for t in _tt
                       if (_ism_of(t) == fk or fk in _kunyas(t)) and (not gk or _patronymic(t, 1) == gk)
                       and (not ggk or _patronymic(t, 2) == ggk)})
    if len(cand) == 1: return _backbone_swap(cand[0])''')
    old_rf2 = 'def resolve_father(u):'
    assert src.count(old_rf2) == 1
    _hd = '''v49e12 (decision 122, Phase-4 combined rescore) = v49e11 + D3 + D8:'''
    assert src.count(_hd) == 1
    src = src.replace(_hd, '''v49e12 (decisions 122-123, Phase-4 combined rescore) = v49e11 + D3 + D8 + D9:
- D9 (decision 123, for ruling), kin resolution through synthesis twins. resolve_father(u) looks
  only at u's own graph teachers. When the table holds one man on two rows (backbone u and a
  synthesis row v, E3 deferred), the list edge to the father can sit on v: g4 put
  «ابنه عبد الرحمن ابن ابي بكره» (5914's student list) on synthesis 10387, so 3260 had no
  Abu Bakra edge and «أبيه» after 3260 stayed unbound (binder-golden case 30). When u's own
  teachers give no father, D9 looks among the teachers of u's twins. A twin is a live
  synthesis row that names no «تمييز», carries ism + at least two more nasab names, and is
  prefix-compatible with exactly one live backbone row with the same ism and first
  patronymic. The father must match by ism or by any kunya in his full header (D3 aliases
  included). _TWINS_OF holds 207 backbone rows (231 twins) on the E2 table.''')
    src = src.replace(old_rf2, '''def _kunyas(v):
    t = fulls[v].split()
    return {'ابو ' + t[k + 1].strip('.,؛:') for k in range(len(t) - 1)
            if t[k] in ('ابو', 'ابي', 'ام') and (k == 0 or t[k - 1] not in ('بن', 'ابن'))}
def _nasab_key(u):
    return [_ism_of(u)] + [p for p in (_patronymic(u, k) for k in (1, 2, 3, 4)) if p]
_BB_KEY = defaultdict(list)
for _u in range(min(9831, len(rows))):
    if rows[_u].get('merged_into') is None:
        _n = _nasab_key(_u)
        if len(_n) >= 2 and _n[0]:
            _BB_KEY[(_n[0], _n[1])].append(_u)
_TWINS_OF = defaultdict(list)   # D9: backbone row -> synthesis rows of the same man
for _v in range(9831, len(rows)):
    if rows[_v].get('merged_into') is not None or 'تمييز' in (rows[_v].get('header') or '')[:40]:
        continue
    _n = _nasab_key(_v)
    if len(_n) < 3 or not _n[0]:
        continue   # ism + two names at least: «احمد بن خالد» alone is not an identity
    _c = [_u for _u in _BB_KEY.get((_n[0], _n[1]), ())
          if 'تمييز' not in (rows[_u].get('header') or '')[:40]
          and (lambda a, b: a[:len(b)] == b or b[:len(a)] == a)(_nasab_key(_u), _n)]
    if len(_c) == 1:
        _TWINS_OF[_c[0]].append(_v)

def resolve_father(u):''')
# ---- header title, output name (decision 123) ----
_hd = 'v49e12 (decisions 122-123, Phase-4 combined rescore) = v49e11 + D3 + D8 + D9:'
if _hd in src and '--no-d10' not in sys.argv:
    src = src.replace(_hd, _hd[:-1] + ' + D10:')
src = src.replace('''tadlis_tiers_e4_flat.json, itemA_stub_audit.json. Stage the rescore stack under these names.
"""''', '''tadlis_tiers_e4_flat.json, itemA_stub_audit.json. Stage the rescore stack under these names.
Output: six_books_fused_v62.json (e11 wrote v61; the decision-123 D6 runs used a copy that
still wrote v61).
"""''', 1)
_out = "open('six_books_fused_v61.json', 'w', encoding='utf-8'), ensure_ascii=False)"
assert src.count(_out) == 1
src = src.replace(_out, "open('six_books_fused_v62.json', 'w', encoding='utf-8'), ensure_ascii=False)")

# ---- D11 (decision 123): chain-end boundaries in the six-books extractor ----
if '--no-d11' not in sys.argv:
    old_re = '''CHAIN_RE = re.compile(
    r'(?:قال[:\\s]*)?' + VERBS + r'\\s+([^،.؛]{2,60}?)(?=\\s*(?:،\\s*)?(?:قال[:\\s]*)?(?:' + VERBS + r'|عن\\s|،\\s*عن\\s|ﷺ|رسول الله|النبي\\s|قال[:\\s]*["“]|$))'
    r'|عن\\s+([^،.؛]{2,60}?)(?=\\s*(?:،\\s*)?(?:قال[:\\s]*)?(?:' + VERBS + r'|عن\\s|ﷺ|رسول الله|قال[:\\s]*["“]|$))')'''
    assert src.count(old_re) == 1, 're'
    src = src.replace(old_re, '''# v49e12 D11 (decision 123). e11 accepted a name only when a transmission verb, «عن», the Prophet
# or a QUOTED «قال» followed it, so «عن أنس، قال: لما …», «عن جابر ﵁ قال» and «عن أبي هريرة، أن
# رسول الله» were never captured and the chain ended on the Successor. D11:
# - CONT (continuation) may pass a ligature or «رضي الله عنه», a «،», «.» or «؛», an unquoted
#   «قال/قالت/قالا/قالوا/يقول/تقول:», and «و» before the verb; «أن X حدثه/أخبره» continues too;
# - TERM (chain-end boundary): an honorific ligature, «رضي الله», «.»/«؛», or a whole-word
#   «قال/يقول/أن/أنه …» that no transmission verb follows. A mention before TERM closes the chain;
#   a lone first mention before TERM is dropped instead (e11 never captured it either);
# - «سمع», «قرأت على», «قرئ على» introduce a name like the verbs, and «أن X حدثه/أخبره» names X.
_VB = (r'(?<![^\\s،:؛.,\\-و"“(«])(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حدثتني|حدثتنا|اخبرتني|اخبرتنا|حدث(?!ان)(?!\\s+ايضا)|سمعت'
       r'|سمع|قرات علي|قرئ علي)')  # «الحدثان» is a name; «أخبرتني عمرة»; a verb starts a word or follows
# «و»: «يحدثنا» / «يحدث» are not «حدثنا» / «حدث»
_HON = r'[\\ufd40-\\ufd4f\\ufdfa\\ufdfb]'
_YVB = r'(?:يحدثنا|يحدثهم|يحدثه|يحدث|تحدثنا|تحدث|يخبرنا|يخبرهم|يخبر)'  # «سمعت ابن جريج يحدثنا عن عطاء»
_ANNA =r'(?:حدثه|حدثهم|حدثها|حدثته|حدثهما|اخبره|اخبرهم|اخبرها|اخبرته|اخبرهما)(?=[\\s،.:؛]|$)'
_ALL = r'(?:كلاهما|كلهما|كلهم|كلاهم|جميعا|ثلاثتهم|اربعتهم)'  # hawala tail marker («كلهم عن يحيى»)
_PRE = (r'\\s*(?:' + _HON + r'\\s*|رضي الله عن(?:هما|هم|ها|ه)\\s*)?(?:[-،]?\\s*المعني\\s*-?\\s*)?(?:[،.؛]\\s*)?'
        r'(?:(?:قال|قالت|قالا|قالوا|يقول|تقول|' + _YVB + r')[:\\s،؛]*)?(?:' + _ALL + r'[:\\s،؛]+)?'
        r'(?:(?:قال|قالا|قالوا)[:\\s،؛]*)?')  # «سمعت أبا هريرة يحدث عن النبي»; «سمعت عطاء يخبر، قال: أخبرني»
_NM = r'[^،.؛\\ufd40-\\ufd4f\\ufdfa\\ufdfb]'  # a name never runs through a ligature
_HONX = r'\\s*(?:' + _HON + r'\\s*|رضي الله عن(?:هما|هم|ها|ه)\\s*)?'
_ANNA_X = r'(?:\\s*،)?' + _HONX + r'\\s' + _ANNA  # «أن الحسن بن مسلم، أخبره»
_CONT_ANNA = r'ان\\s+' + _NM + r'{2,40}?' + _ANNA_X
_SAMIA = (r'(?:انه|انها|انهما|انهم)\\s+(?:سمع|(?:حدثه|حدثهم|حدثها|حدثهما|اخبره|اخبرهم|اخبرها|اخبرهما)'
          r'(?=[\\s،؛]))')  # «؛ أنه سمع ابن عمر», «عن يحيى بن عبد الرحمن أنه حدثهم، عن ابن عمر»
_DOTS = re.compile(r'(?:\\s*\\.){3,}')  # «عبد الله بن . . . . سليمان»: page-gap dots (Musnad text)
_HV = r'(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا)'
_NOTNAME = (r'(?:قال|قالت|كان|كانت|قد|هكذا|كذا|تابع|رواه|روي|يروي|زاد|ذكر|اخرج|حدث|حاث|حث|اخبر|انبا|سمع|في|هذا|هو'
            r'|هي|لم|لا|ليس|ان|اذا|ثم|عن|به|بهذا|بمثل|بنحو|مثل|نحو)')
# «حدثنا محمد بن جعفر، حدثنا شعبة. وحجاج، أخبرني شعبة، عن الحكم»: when everything before the «.»
# is isnad (verb + name links only), «. و» + a name (or a verb) that a transmission follows starts a
# second path: Ahmad's hawala without «ح». It becomes « ح وحدثنا حجاج، …» for matching; D12 joins.
_PAR_SHAYKH = re.compile(r'\\.\\s+و(?:(?=' + _HV + r'\\s)|(?!' + _NOTNAME + r')(?=[^.،؛:\\s][^.،؛:]{1,40}?'
                         r'(?:\\s*،\\s*|\\s+)(?:(?:قال|قالا)[:\\s]*)?(?:' + _HV + r'|عن\\s)))')
_HEAD = re.compile(r'(?:\\s*(?:ح\\s+)?(?:قال[:\\s]*)?و?(?:' + _HV + r'|عن)\\s+[^.،؛:]{2,60}?'
                   r'(?:\\s*،\\s*(?:قال[:\\s]*)?|\\s+(?=ح\\s|عن\\s|قال)|\\s*$))+')
_VERB_AT = re.compile(_HV + r'\\s')
_HAWALA_PAREN = re.compile(r'\\(\\s*ح\\s*\\)')  # Abu Dawud prints «(ح)»

def _par_shaykh(body):
    """v49e12 D11: rewrite «X. وY، حدثنا» to «X ح وحدثنا Y، حدثنا» while the text before is pure isnad."""
    pos = 0
    for _ in range(4):
        m = _PAR_SHAYKH.search(body, pos, min(len(body), 400))
        if not m or not _HEAD.fullmatch(body, 0, m.start()):
            break
        body = body[:m.start()] + (' ح و' if _VERB_AT.match(body, m.end()) else ' ح وحدثنا ') + body[m.end():]
        pos = m.start() + 4
    return body
_TERM = (r'\\s*' + _HON + r'|\\s+رضي الله|(?:\\s+|\\s*[،:؛]\\s*)(?:قال|قالت|قالا|قالوا|يقول|تقول|' + _YVB + r'|ان|انه|انها'
         r'|انهما|انهم)'
         r'(?=[\\s:،؛."“]|$)|\\s*[.؛]')  # Muslim: «سمعت أبا السوار يحدث؛ أنه سمع»
CHAIN_RE = re.compile(
    r'(?:قال[:\\s]*)?' + _VB + r'\\s+(?P<n1>' + _NM + r'{2,60}?)(?=(?P<c1>' + _PRE + r'(?:و?' + _VB + r'|' + _CONT_ANNA
    + r'|' + _SAMIA + r'|عن\\s|،\\s*عن\\s|ﷺ|رسول الله|النبي\\s|قال[:\\s]*["“]|$))|(?P<t1>' + _TERM + r'))'
    r'|عن\\s+(?P<n2>' + _NM + r'{2,60}?)(?=(?P<c2>' + _PRE + r'(?:و?' + _VB + r'|' + _CONT_ANNA
    + r'|' + _SAMIA + r'|عن\\s|ﷺ|رسول الله|قال[:\\s]*["“]|$))|(?P<t2>' + _TERM + r'))'
    r'|(?<![^\\s،])ان\\s+(?P<n3>' + _NM + r'{2,40}?)(?=' + _ANNA_X + r'(?P<c3>' + _PRE + r'(?:و?' + _VB + r'|'
    + _CONT_ANNA + r'|' + _SAMIA + r'|عن\\s))?)')
_INTRO = re.compile(r'(?:^|[\\s،])(?:عن|و?' + _VB + r')\\s+(?!رسول الله|النبي|نبي الله)\\S')

def _prophet_next(seg, m):
    """v49e12 D11: e11 stopped when «رسول الله» lay within 30 characters after a mention (or «ﷺ»
    from its start). That fired one mention early when the next name is short («عن الأعرج، عن
    أبي هريرة أن رسول الله»). Stop only when no other narrator is introduced before the Prophet."""
    if 'ﷺ' in seg[m.start():m.end()]:
        return True
    w = seg[m.end():m.end() + 30]
    js = [x for x in (w.find('رسول الله'), w.find('ﷺ'), w.find('النبي')) if x >= 0]
    return bool(js) and not _INTRO.search(w[:min(js)])''')
    old_loop = '''            name = (m.group(1) or m.group(2) or '').strip(' ،')
            name = re.sub(r'\\s+', ' ', name)
            if len(name) >= 3 and not any(w in name for w in ('رسول', 'النبي', 'باب', 'كتاب')):
                mentions.append(name)
            if 'رسول الله' in seg[m.end():m.end() + 30] or 'ﷺ' in seg[m.start():m.end() + 30]:
                break'''
    assert src.count(old_loop) == 1, 'loop'
    src = src.replace(old_loop, '''            name = (m.group('n1') or m.group('n2') or m.group('n3') or '').strip(' ،')
            name = re.sub(r'\\s+', ' ', name)
            if len(name) >= 3 and not any(w in name for w in ('رسول', 'النبي', 'باب', 'كتاب')):
                mentions.append(name)
            if (m.group('t1') is not None or m.group('t2') is not None
                    or (m.group('n3') is not None and m.group('c3') is None)):  # v49e12 D11: chain end
                if len(mentions) >= 2:
                    break
                mentions = []  # a lone first mention before a chain end is not a chain start
                continue
            if _prophet_next(seg, m):  # v49e12 D11 (e11: any «رسول الله» within 30 characters)
                break''')
    old_split = '''    body = norm(body)
    segs = re.split('''
    assert src.count(old_split) == 1, 'split'
    src = src.replace(old_split, '''    body = norm(body)
    body = _DOTS.sub(' ', body)  # v49e12 D11: page-gap dots inside a name (Musnad text)
    body = _HAWALA_PAREN.sub(' ح ', body)  # v49e12 D11: «(ح)» is the hawala mark
    body = _par_shaykh(body)  # v49e12 D11: «… شعبة. وحجاج، أخبرني شعبة» is a hawala
    segs = re.split(''')
    if '--no-d12' not in sys.argv:
        # ---- D12 (decision 123): hawala heads joined to their tail ----
        reps = [
            ('''    chains, seen = [], set()
    for seg in segs:
        mentions = []
        seg = seg[:1200]
        for m in CHAIN_RE.finditer(seg):''', '''    chains, seen = [], set()
    _segc = []  # v49e12 D12: per segment (chains, is_head, marker tail)
    for seg in segs:
        mentions = []
        _st, _end = [], 0
        _c0 = len(chains)
        seg = seg[:1200]
        for m in CHAIN_RE.finditer(seg):'''),
            ('''                mentions.append(name)
            if (m.group('t1') is not None''', '''                mentions.append(name)
                _st.append(m.start()); _end = m.end()
            if (m.group('t1') is not None'''),
            ('''                mentions = []  # a lone first mention before a chain end is not a chain start''',
             '''                mentions = []  # a lone first mention before a chain end is not a chain start
                _st = []'''),
            ('''                        if k2 not in seen:
                            seen.add(k2); chains.append(alt)
                    break
    return chains''', '''                        if k2 not in seen:
                            seen.add(k2); chains.append(alt)
                    break
        _mk = _ALL_RE.search(seg)
        _tail = [x for x, s in zip(mentions, _st) if _mk and s > _mk.start()] if len(_st) == len(mentions) else []
        _segc.append((chains[_c0:], len(mentions) >= 2 and len(seg) - _end <= 30, _tail))
    if len(_segc) > 1:
        chains = _join_hawala(_segc)
    _n = len(chains)
    chains = [c for c in chains if len(c) >= 3]  # v49e12 D12: no complete Six-Book isnad has < 3 names
    D12_STATS['dropped_short'] += _n - len(chains)
    return chains'''),
            ('''def extract_all_chains(body):''', '''_ALL_RE = re.compile(r'(?<![^\\s،.])' + _ALL + r'[:\\s،]+(?:(?:قال|قالا|قالوا)[:\\s]*)?(?:عن|' + _VB + r')\\s')
_FOLD_P = {'ابو', 'ابي', 'ابا', 'ام', 'ابن', 'بن', 'عبد'}
D12_STATS = Counter()

def _same_name(a, b):
    """v49e12 D12: article-folded token-prefix match («ليث» = «الليث» = «الليث بن سعد»)."""
    ta = [re.sub(r'^ال', '', t) for t in a.split()]
    tb = [re.sub(r'^ال', '', t) for t in b.split()]
    n = min(len(ta), len(tb))
    return n > 0 and not (n == 1 and ta[0] in _FOLD_P) and ta[:n] == tb[:n]

def _join_hawala(segc):
    """v49e12 D12: a ح segment that is only an isnad head («حدثنا قتيبة. حدثنا ليث. ح») gave a chain
    whose last narrator never met the shared tail, so in the DAG he was a source (faithful = 1) and
    the short head path alone could carry the unit (Muslim units with a <=2-node chain among several:
    median fused 0.80 against 0.535 in v61). A head is a non-final segment that ends within 30
    characters of its last name. Each head, latest first, continues a later chain from its last
    narrator (article-folded prefix match; a match on that chain's own last narrator leaves it as
    it is), else, when it has at most 3 names, takes the names after a later «كلهم/كلاهما/جميعا عن».
    Otherwise it is kept as extracted (the >= 3-name rule then decides)."""
    out = [None] * len(segc)
    for i in range(len(segc) - 1, -1, -1):
        chs, head, tail = segc[i]
        if not head or i == len(segc) - 1:
            out[i] = chs
            continue
        later = [c for j in range(i + 1, len(segc)) for c in out[j]]
        tails = [segc[j][2] for j in range(i + 1, len(segc)) if segc[j][2]]
        new = []
        for c in chs:
            hit = next((l[p + 1:] for l in later for p in range(len(l)) if _same_name(l[p], c[-1])), None)
            if hit is not None:
                new.append(c + hit); D12_STATS['joined_by_name' if hit else 'shares_terminal'] += 1
            elif tails and len(c) <= 3:
                new.append(c + tails[0]); D12_STATS['joined_by_marker'] += 1
            else:
                new.append(c); D12_STATS['head_unjoined'] += 1
        out[i] = new
    flat, seen = [], set()
    for chs in out:
        for c in chs:
            if tuple(c) not in seen:
                seen.add(tuple(c)); flat.append(c)
    return flat

def extract_all_chains(body):'''),
        ]
        for o, n in reps:
            assert src.count(o) == 1, ('d12', o[:40])
            src = src.replace(o, n)
    _D12DOC = ('''  page-gap dot runs inside names and reads «حدثنا شعبة. وحجاج، أخبرني شعبة» as a hawala.
Stack read at run time (cwd):''', '''  page-gap dot runs inside names and reads «حدثنا شعبة. وحجاج، أخبرني شعبة» as a hawala.
- D12 (decision 123), hawala heads. A ح segment that is only an isnad head («حدثنا قتيبة. حدثنا ليث.
  ح») gave a chain whose last narrator never met the shared tail, so in the DAG he was a source
  (faithful = 1) and the short head path alone could carry the unit: in v61, Muslim units with a
  two-node chain among several have median fused 0.80 against 0.535. D12 joins each head to a later
  chain at its last narrator (article-folded prefix match), else (heads of at most 3 names) to the
  names after a later «كلهم/كلاهما/جميعا عن». Finally a chain needs at least 3 names: no complete
  Six-Book isnad has fewer (the thulathiyyat have 3), and in v61 the 2,353 units (9.2%) scored only
  on chains of <= 2 nodes have median fused 0.686 against 0.286, because the DAG takes the last
  extracted narrator as a source with faithful = 1.
Stack read at run time (cwd):''')
    _hd ='v49e12 (decisions 122-123, Phase-4 combined rescore) = v49e11 + D3 + D8 + D9 + D10:'
    assert src.count(_hd) == 1, 'hd11'
    src = src.replace(_hd, _hd[:-1] + (' + D11:' if '--no-d12' in sys.argv else ' + D11 + D12:'))
    src = src.replace('''Stack read at run time (cwd):''', '''- D11 (decision 123), chain-end boundaries in the six-books extractor. CHAIN_RE accepted a name only
  when a transmission verb, «عن», the Prophet or a QUOTED «قال» followed, and the Prophet test
  looked 30 characters ahead. So in 68% of first chains the last «عن X» was never captured
  («عن أنس، قال: لما»; «عن جابر ﵁ قال»; «عن الأعرج، عن أبي هريرة أن رسول الله»), and the
  chain ended on the Successor, whose own reliability and last link were then never scored. D8
  only covers the cases where no «،» precedes the matn. D11 adds chain-end boundaries that close
  the chain, lets a continuation pass a ligature, «رضي الله عنه», «.», an unquoted «قال:» or «و»,
  reads «سمع», «قرأت على» and «أن X حدثه/أخبره» as transmission, and stops at the Prophet only
  when no other narrator comes first. A verb must start a word or follow «و» or punctuation, so
  «يحدثنا», «المسمعي» and «وأنا أسمع» hold none; «يحدث / يحدثنا / يخبر …» after a name lead on
  to the next transmission or close the chain. Anna-chains without a verb («عن عروة أن عائشة قالت») still
  end on the Successor. For the Musnad (musnad_fusion8 imports this extractor) it also blanks
  page-gap dot runs inside names and reads «حدثنا شعبة. وحجاج، أخبرني شعبة» as a hawala.
Stack read at run time (cwd):''', 1)
    if '--no-d12' not in sys.argv:
        assert src.count(_D12DOC[0]) == 1, 'd12doc'
        src = src.replace(*_D12DOC)

# ---- D13 (decision 123): accusative mention forms in the binder (matching only) ----
if '--no-d13' not in sys.argv:
    for o, n in [
        ('''def bind_chain(mentions):''', '''_ACC_FIX = {'عمرا': 'عمرو'}
_CORE_TOKS_ALL = set().union(*core_toks)  # every token of every row's name core
def _acc_fold(t):
    """v49e12 D13: the case form a mention takes after «سمعت / أن» («أبا هريرة», «أنسًا»,
    «جابرًا»). D11 now captures these Companions, and the binder never matched them. Matching
    only: «ابا» reads «ابو»; a token ending in alif that no row's name core contains reads
    without it when that stem is indexed («جابرا» reads «جابر», «عمرا» reads «عمرو»). The core
    test, not the whole index, decides: «جابرا» also sits in one row's prose."""
    if t == 'ابا':
        return 'ابو'
    if t in _ACC_FIX:
        return _ACC_FIX[t]
    if len(t) >= 4 and t.endswith('ا') and t not in _CORE_TOKS_ALL and t[:-1] in tok2ent:
        return t[:-1]
    return t

def bind_chain(mentions):'''),
        ('''        toks = {t for t in norm(name).split() if t not in STOP}''',
         '''        toks = {_acc_fold(t) for t in norm(name).split()} - STOP  # v49e12 D13'''),
        ('''            raw = norm(name).split()''',
         '''            raw = [_acc_fold(x) for x in norm(name).split()]  # v49e12 D13'''),
        ('''Stack read at run time (cwd):''', '''- D13 (decision 123), accusative mention forms. D11 now captures the Companion after «سمعت»,
  where he stands in the accusative («سمعت أبا هريرة», «سمعت أنسًا»). The binder read «ابا» and
  «انسا» as unknown tokens, left the terminal unbound, and the chain went unused. _acc_fold reads
  «ابا» as «ابو», and an alif-final token that no row's name core contains as its indexed stem
  («جابرا» as «جابر», «عمرا» as «عمرو»). Matching only.
Stack read at run time (cwd):'''),
    ]:
        assert src.count(o) == 1, ('d13', o[:40])
        src = src.replace(o, n)
    _hd13 = [h for h in ('+ D11 + D12:', '+ D11:', '+ D10:') if h in src.split('\n', 30)[25]]
    src = src.replace('Phase-4 combined rescore) = v49e11 + D3 + D8 + D9 + D10' + (' + D11 + D12' if _hd13 and 'D12' in _hd13[0] else ' + D11' if _hd13 and 'D11' in _hd13[0] else ''),
                      'Phase-4 combined rescore) = v49e11 + D3 + D8 + D9 + D10' + (' + D11 + D12' if _hd13 and 'D12' in _hd13[0] else ' + D11' if _hd13 and 'D11' in _hd13[0] else '') + ' + D13', 1)

open(sys.argv[1], 'w', encoding='utf-8', newline='\n').write(src)
print('written', sys.argv[1])
