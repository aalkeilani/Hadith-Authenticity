"""mk_e15 (decision 126): build fusion_v49e15 from engine/fusion_v49e14.py with chosen rule groups.
Usage: mk_e15.py DST OUTJSON GROUP... (GROUP in A, A2, C, K, K2, K3, K4, K5, B, R, H; one K-group at most).
Every replacement must match exactly once. Proposed build (decision 126 as ruled in review 126, plus H from
round 127): A A2 C K R H. The first build (round 126, commit 4eab830) was A A2 C K5; review 126 finding 1
rejected K5.
R : review 126 findings 2 and 3 («آل» / «بني» in KUNYA_NOT_OWN; header core / full end at «. عن:»).
H : round 127: «فصل» heading rows are FRAGMENT; bare relational words («عمه», «أخيه», «أمه» …) never
     token-bind; «أبيها» stays unbound too (review 127 finding 1).
A  : kunya gender rule («أم X» binds only a woman's row; «أبو X» never does).
A2 : own-kunya test reads the token before the kunya without punctuation and treats relational words
     («مولى», «زوج», «أخت», «امرأة», «عن:» …) as not-own; header core / full also end at «روت عن».
C  : list-fragment rows (a genitive «أبي X» list item, «…، وغيره.» list continuation, «X (sigla) . •»)
     never bind.
B  : a bare kunya mention («أبي موسى», «أبي سعيد الخدري») counts its kunya once: no subset or head
     bonus on top of the own-kunya bonus."""
import sys
SRC = r'C:\Hadith-Authenticity\engine\fusion_v49e14.py'
DST, OUTJSON, GROUPS = sys.argv[1], sys.argv[2], set(sys.argv[3:])
s = open(SRC, encoding='utf-8').read()

DOC = {
 'A': ("- Kunya gender. A kunya «أم X» names a woman and «أبو / أبي / أبا X» a man. Through e14 the kunya test\n"
       "  folded «أم» into «أبو» (its forms were «أم X», «أبو X», «أبي X») and the name-token match drops both\n"
       "  heads, so «أم سلمة» bound Abū Salama b. ʿAbd al-Raḥmān (row 6869) and «أم عطية» Abū ʿAṭiyya al-Wādiʿī\n"
       "  (7045): 536 of the 1,178 aligned links with an «أم» surface in the e14 A2 records sat on a row whose\n"
       "  name opens with «أبو». FEMALE[uid]: the row's name (after the number and the sigla) opens with «أم», or\n"
       "  reads «X بنت Y», or, when no man's «X بن Y» or «أبو X» opens it, the entry says «روت عن», «روى عنها»,\n"
       "  «روت عنها», «لها صحبة» or «لها رؤية» in its first 300 characters. A mention headed by «أم» binds only a\n"
       "  FEMALE row and its own-kunya forms are «أم X» alone; one headed by «أبو / أبي / أبا» never binds a\n"
       "  FEMALE row.\n"),
 'A2': ("- Own kunya. The kunya test read the token before the kunya with its punctuation, so «روت عن: أم عطية»\n"
        "  («عن:») made «أم عطية» Umm Shuraḥbīl's own kunya (row 8521). It now strips the punctuation and treats\n"
        "  relational words as not-own (KUNYA_NOT_OWN: «مولى», «زوج», «امرأة», «أخت», «أخو», «ابنة», «صاحب», …),\n"
        "  also behind «و» («وجد أبي بكر»), except «وهو / وهي», which name the man himself («أسعد وهو أبو أمامة»).\n"
        "  header_core / header_full also end at «روت عن», as they end at «روى عن», so a woman's teacher list\n"
        "  is not part of her name.\n"),
 'C': ("- List fragments and kunya pointers. FRAGMENT rows are not entries. A fragment is the tail of the row\n"
       "  before it, cut at a list item (7285 «أبو نضرة العبدي، اسمه: المنذر بن مالك» + 7286 «[روى عن:] أبي سعيد\n"
       "  الخدري (ر م ٤) ، وغيره. روى عنه: قتادة …»): its name part opens with a genitive / accusative kunya\n"
       "  «أبي X» / «أبا X» (hamza; X not «بن»: Ubayy b. Kaʿb; «آبي اللحم» has madda), or reads «… ، وغيره.»\n"
       "  within 60 characters (a student list, or a nisba list «جماعة، منهم:»), or «X (sigla) . •», or\n"
       "  prose that continues the row before («يقول: ما رأيت …», «قال …», «توفي …»). A kunya pointer opens with «أبو /\n"
       "  أم X» and says «مشهور باسمه وكنيته» («أبو موسى محمد بن المثنى العنزي …»). Neither is an entry of its\n"
       "  own: ALIAS maps it to the row of the man it names (the row's own name, bound with the fragments\n"
       "  excluded, kept only when that row carries the name; a bare kunya names a man only when one row has it\n"
       "  as its own; collector references and nisba lists «جماعة …» name none). A mapped row's name reading\n"
       "  counts for its man: the candidate is the man's row, its stub, flagged-stub, synthesis-row and degree\n"
       "  terms are his, and one row enters the DP once, at its best reading. Its graph edges become his (g4\n"
       "  resolved other narrators' lists to these rows: 7286 has 98 students). An unmapped one never binds;\n"
       "  neither does the father resolver use one. Through e14 «أبي سعيد الخدري» bound the fragment 7286 at\n"
       "  1,747 terminals, «أبو بكر بن أبي شيبة» the fragment 7196 at 1,499 links, «أبو موسى» the pointer 7267\n"
       "  (Ibn al-Muthannā) at 377, and «أبي صالح» Abū Ṣāliḥ al-Ashʿarī 6912 (siglum «ق»: Ibn Mājah only) at\n"
       "  388. The kunya-first fragment 6851 «أبو صالح السمان (ع) ، وغيره» names Dhakwān 1702; read for him\n"
       "  with his own degree it carries «أبي صالح» to him (6912 keeps 2 links); scored with the fragment's\n"
       "  empty degree it did not (6912 kept 432).\n"),
 'K': ("- A kunya matches a kunya. For a mention headed by «أبو / أبي / أبا / أم X», the subset bonus (+0.5) needs\n"
       "  the row's core (its name before the first comma, after the number, the sigla and a label such as\n"
       "  «عارم:») to carry «أبو X» as its own kunya (not after KUNYA_NOT_OWN), and the head bonus (+0.6) needs\n"
       "  the core to open with it. Through e14 the name-token\n"
       "  match dropped the kunya head, so «أبي صالح» aligned with «صالح بن أبي صالح السمان» (row 9014, the son of\n"
       "  Abū Ṣāliḥ Dhakwān) and «أبي ذر» was a subset of «عمر بن ذر». Rows whose name is the kunya (Abū Dharr,\n"
       "  Abū Hurayra) keep both bonuses.\n"),
 'K2': ("- A kunya matches a kunya. For a mention headed by «أبو / أبي / أبا / أم X», the subset bonus (+0.5) and\n"
        "  the head bonus (+0.6) need the row's core (its name before the first comma) to carry «أبو X» as its\n"
        "  own kunya (not after KUNYA_NOT_OWN). Head alignment then runs from that kunya, wherever it sits: an\n"
        "  ism-first row «ذكوان أبو صالح السمان» and a kunya-first row «أبو صالح الأشعري» compete equally.\n"
        "  Through e14 the name-token match dropped the kunya head, so «أبي صالح» aligned with «صالح بن أبي\n"
        "  صالح السمان» (row 9014, the son of Abū Ṣāliḥ Dhakwān), «أبي ذر» was a subset of «عمر بن ذر», and only\n"
        "  rows opening with the kunya earned the head bonus (Abū Ṣāliḥ al-Ashʿarī 6912, an Ibn Mājah-only\n"
        "  narrator, took 388 Six-Book bindings from Dhakwān 1702).\n"),
 'K3': ("- A kunya matches a kunya. For a mention headed by «أبو / أبي / أبا / أم X», the subset bonus (+0.5) and\n"
        "  the head bonus (+0.6) go to a row whose name sentence (its header to the first full stop) carries\n"
        "  «أبو X» as the man's own kunya (not after KUNYA_NOT_OWN), wherever it sits: a kunya-first row «أبو\n"
        "  صالح الأشعري», an ism-first row «ذكوان أبو صالح السمان», and a main entry «عبد الله بن قيس … ، أبو\n"
        "  موسى الأشعري» compete equally, and head alignment runs from the kunya. Through e14 the name-token\n"
        "  match dropped the kunya head and used only the core before the first comma: «أبي صالح» aligned\n"
        "  with «صالح بن أبي صالح السمان» (row 9014, Dhakwān's son), «أبي ذر» was a subset of «عمر بن ذر», and\n"
        "  only kunya-first rows earned both bonuses (+1.1 over a main entry), so Abū Ṣāliḥ al-Ashʿarī 6912, an\n"
        "  Ibn Mājah-only narrator, took 388 Six-Book bindings and the pointer 7267 took Abū Mūsā's.\n"),
 'K4': ("- A kunya matches a kunya. For a mention headed by «أبو / أبي / أبا / أم X», the subset bonus (+0.5)\n"
        "  needs the row's core (its name before the first comma, after the number, the sigla and a label such\n"
        "  as «عارم:») to carry «أبو X» as its own kunya (not after KUNYA_NOT_OWN). The head bonus (+0.6) needs\n"
        "  that kunya to head the man's name: the core opens with it («أبو صالح الأشعري»), or a numbered entry\n"
        "  names the man by his ism and then his kunya («١٨١٤ - ع: ذكوان أبو صالح السمان»); alignment runs from\n"
        "  the kunya. Unnumbered rows (kunya sections, laqab lists, cross-references) earn it only when they open\n"
        "  with the kunya, and a kunya later in the core («الحارث بن حصيرة الأزدي أبو النعمان») is a subset\n"
        "  match only. Through e14 the name-token match dropped the kunya head, so «أبي صالح» aligned with «صالح\n"
        "  بن أبي صالح السمان» (row 9014, Dhakwān's son), «أبي ذر» was a subset of «عمر بن ذر», and only rows\n"
        "  opening with the kunya earned the head bonus: Abū Ṣāliḥ al-Ashʿarī 6912, an Ibn Mājah-only narrator\n"
        "  (siglum «ق»), took 388 Six-Book bindings from Dhakwān 1702.\n"),
 'K5': ("- A kunya matches a kunya. For a mention headed by «أبو / أبي / أبا / أم X», the subset bonus (+0.5)\n"
        "  needs the row's name sentence (its header to the first full stop) to carry «أبو X» as the man's own\n"
        "  kunya (not after KUNYA_NOT_OWN), with the mention's other words in that sentence. The head bonus (+0.6)\n"
        "  needs the row's core (its name before the first comma, after the number, the sigla and a label such\n"
        "  as «عارم:») to open with it. Through e14 the name-token match dropped the kunya head and read only the\n"
        "  core, so «أبي صالح» was a subset of «صالح بن أبي صالح السمان» (row 9014, Dhakwān's son) and «أبي ذر»\n"
        "  of «عمر بن ذر», by the father's name; a man whose kunya follows the first comma («زيد بن أسلم …،\n"
        "  أبو أسامة») matched only when his nasab happened to carry the same word («حماد بن أسامة»).\n"),
 'B': ("- Bare kunya. A mention that is only a kunya, with or without a nisba («أبي موسى», «أبي سعيد الخدري»),\n"
       "  counts the kunya once (the own-kunya bonus). Through e14 a row whose name is that kunya («أبو موسى\n"
       "  محمد بن المثنى …», a pointer row) took the subset and head bonuses on top (+1.9 against +1.05 for a\n"
       "  man entered by his ism, ʿAbd Allāh b. Qays), more than a graph edge (+0.8) can offset.\n"),
 'R': ("- Review 126 findings 2 and 3. KUNYA_NOT_OWN also holds «آل» (normalized «ال») and «بني»: 12 rows read\n"
       "  «مولى آل أبي X» / «من آل أبي X» and 2 «من بني أبي X», and the patron's kunya is not the man's own (Sulaymān\n"
       "  b. Mūsā al-Ashdaq 8934, «مولى آل أبي سفيان»). header_core / header_full also end at Tahdhīb's stub form\n"
       "  «<name>. عن: <teacher>» (552 rows), so a stub's teacher list is not part of its name: 6820 «أبو زرعة. عن:\n"
       "  أبي إدريس الخولاني» no longer carries Abū Idrīs al-Khawlānī's kunya.\n"),
 'H': ("- Headings and bare relational words (round 127, found in the R rebuild). A row whose header opens with\n"
       "  «فصل» is a FRAGMENT: 22 rows (the prologue, the nisba / laqab / mubham lists), none an entry, 7 with\n"
       "  is_sahabi. A bare «عمه / عمي / أخيه / أخي / أمه / عمته / خالته / ابنه / امرأته …» (one word, or one word\n"
       "  and a speech verb) never token-binds, as «أبيه / جده» never did; no resolver reads it, so it stays\n"
       "  unbound; «أبيها» too (review 127 finding 1: the father resolver skips «بنت»). The R stub cut took\n"
       "  «عمه» from the stub 7603 «السعدي. عن: أبيه أو\n"
       "  عمه» to the heading 7362 «فصل فيمن اشتهر بالنسبة إلى أبيه أو جده أو أمه أو عمه …» (flagged is_sahabi),\n"
       "  and, with the heading out, to «أم فروة عمة القاسم» by the «ة / ه» fold.\n"),
}
order = [g for g in ('A', 'A2', 'C', 'K', 'K2', 'K3', 'K4', 'K5', 'B', 'R', 'H') if g in GROUPS]
R = [("Output: six_books_fused_v64.json.\n\"\"\"",
      "Output: six_books_fused_v64.json.\n"
      "v49e15 (decision 126) = v49e14 + Companion-identity rules of the binder. No new constant.\n"
      + ''.join(DOC[g] for g in order) +
      "Output: %s.\n\"\"\"" % OUTJSON),
     ("open('six_books_fused_v64.json', 'w', encoding='utf-8')", "open('%s', 'w', encoding='utf-8')" % OUTJSON)]
NAME_PART = (
    "_SIGLA_TOK = {'د', 'س', 'ق', 'ت', 'م', 'ع', 'خ', 'بخ', '٤', 'سي', 'خت', 'تمييز', 'مد', 'عس', 'فق', 'قد', 'عخ',\n"
    "              'تم', 'ص', 'دس', 'ر', 'ل', 'صد', 'كن', 'خد', 'مق', 'دق', 'ي', 'دت', 'كد', 'دسي', 'ف', 'رم', 'رد',\n"
    "              'مدت', 'ز', 'سن', 'دفق', 'قدس', 'مدس', 'دعس', 'خدق', 'رق', 'مكرر', 'زم', 'صدق', 'دكن', 'دسن', 'رمق',\n"
    "              'خدص', 'رس', 'مدق', 'سى', 'دسى'}\n"
    "def _name_part(h):\n"
    "    \"\"\"v49e15: the header without its entry number and sigla («٧٤٠٩ - ع: أبو سلمة …» -> «أبو سلمة …»).\n"
    "    The sigla prefix is cut only when every token before the colon is a sigla (data vocabulary), so an\n"
    "    unnumbered «أم سلمة زوج النبي ﷺ. روى عنها: …» keeps its name.\"\"\"\n"
    "    h = re.sub(r'^[\\s\\d\\u0660-\\u0669]+-\\s*', '', (h or '').strip())\n"
    "    m = re.match(r'^([^:]{1,40}):\\s*-?\\s*', h)\n"
    "    if m and all(t.strip('()[]،.,-') in _SIGLA_TOK for t in m.group(1).split()):\n"
    "        h = h[m.end():]\n"
    "    return h\n")
FEM = (
    "# v49e15 (decision 126) A: women's rows, for the kunya gender rule in _bind_dp\n"
    "_FEM_SELF = re.compile(r'(?:^|[\\s.،])(?:روت عن|روي عنها|روت عنها|لها صحبه|لها رؤيه)(?:\\s|[:.،(]|$)')\n"
    "def _female(h):\n"
    "    h = norm(_name_part(h))\n"
    "    w = h.split()\n"
    "    if w[:1] == ['ام'] or (len(w) >= 2 and w[1] == 'بنت'):\n"
    "        return True\n"
    "    if (len(w) >= 2 and w[1] in ('بن', 'ابن')) or w[:1] in (['ابو'], ['ابي']):\n"
    "        return False                                   # a man's nasab or kunya opens the name\n"
    "    return bool(_FEM_SELF.search(h[:300]))\n"
    "FEMALE = [_female(r.get('header') or '') for r in rows]\n")
FRAG = (
    "# v49e15 (decision 126) C: list fragments and kunya pointer rows are not entries of their own\n"
    "_FRAG_RE = re.compile(r'^(?:(?:أبي|أبا) (?!بن )|[^.]{3,60}?،\\s*وغيره\\s*\\.|[^.:]{3,60}?\\([^)]{1,25}\\)\\s*\\.\\s*•'\n"
    "                      r'|(?:يقول|وقال|قال|وروى|روى له|توفي|مات|سنة)[\\s:])')   # prose continuing the row before\n"
    "ALIAS = {}   # fragment / pointer row -> the row of the man it names (filled once the binder is defined)\n"
    "_PTR_RE = re.compile(r'^(?:أبو|أم) .{0,120}?مشهور (?:باسمه وكنيته|بكنيته واسمه)')\n"
    "def _raw_name(h):\n"
    "    return re.sub(r'[\\u064b-\\u0652\\u0670]', '', _name_part(h or ''))\n"
    "FRAGMENT = {i for i, r in enumerate(rows)\n"
    "            if _FRAG_RE.search(_raw_name(r.get('header'))) or _PTR_RE.search(_raw_name(r.get('header')))}\n"
    "def _alias_name(h):\n"
    "    \"\"\"The man a fragment / pointer row names, for carrying its graph edges to his own row:\n"
    "    «أبي سعيد الخدري (ر م ٤) ، وغيره …» -> «أبو سعيد الخدري»; «أبو موسى محمد بن المثنى العنزي …،\n"
    "    مشهور باسمه وكنيته» -> «محمد بن المثنى العنزي …»; «…، اسمه سعد بن مالك، …» -> «سعد بن مالك».\"\"\"\n"
    "    t = _raw_name(h)\n"
    "    m = re.search(r'(?:^|[\\s،])اسمه:?\\s+([^،.(]{3,60})', t[:160])   # not «مشهور باسمه»\n"
    "    if _PTR_RE.search(t) and m:\n"
    "        return m.group(1).strip()\n"
    "    if _PTR_RE.search(t):\n"
    "        w = re.split(r'[،.(]', t)[0].split()\n"
    "        w = re.split(r'\\s*مشهور ', ' '.join(w))[0].split()\n"
    "        return ' '.join(w[2:]) if len(w) > 3 and ('بن' in w[2:] or len(w) > 4) else ' '.join(w)\n"
    "    nm = re.split(r'[،.(:]', t)[0].strip()\n"
    "    nm = re.sub(r'^(?:أبي|أبا) ', 'أبو ', nm)\n"
    "    return '' if nm.startswith('جماعة') or len(nm.split()) < 2 else nm\n")
ALIAS = (
    "# v49e15 C (decision 126): a fragment / pointer row names a man; ALIAS maps it to his own row, found by\n"
    "# binding the row's own name with the fragment rows excluded. From then on the row's name reading counts\n"
    "# for him (_bind_dp) and its graph edges are his (g4 resolved other narrators' lists «… عن أبي سعيد\n"
    "# الخدري» to the fragment 7286). A target is kept only when its own row carries the name: a kunya name as\n"
    "# the row's own kunya (not after KUNYA_NOT_OWN) with its other tokens in the full header, an ism name as\n"
    "# the opening of the row's core (ism and father).\n"
    "def _names_row(nm, t):\n"
    "    w = [_acc_fold(x) for x in norm(nm).split()]\n"
    "    if len(w) < 2:\n"
    "        return False\n"
    "    if w[0] in ('ابو', 'ام'):\n"
    "        f = [x.strip(':،.,؛()') for x in fulls[t].split()]\n"
    "        own = any(f[k] in (w[0], 'ابي' if w[0] == 'ابو' else w[0]) and f[k + 1] == w[1]\n"
    "                  and (k == 0 or not _not_own(f[k - 1])) for k in range(len(f) - 1))\n"
    "        return own and set(w[2:]) <= full_toks[t]\n"
    "    c = [x.strip('.,؛:،') for x in cores[t].split()]\n"
    "    while c and (c[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in c[0]) or c[0].isdigit() or len(c[0]) == 1):\n"
    "        c = c[1:]\n"
    "    if 'بن' not in w:\n"
    "        return False\n"
    "    k = w.index('بن') + 2                              # ism and father («عبد الرحمن بن عمرو»)\n"
    "    if k <= len(w) and w[k - 1] in ('عبد', 'عبيد', 'ابي', 'ابو'):\n"
    "        k += 1                                         # «… بن عبد الله», «… بن أبي شيبة»\n"
    "    return k <= len(w) and c[:k] == w[:k]\n"
    "def _zone(t):\n"
    "    \"\"\"A row's name sentence: its full header to the first full stop, matching tokens.\"\"\"\n"
    "    z = [_acc_fold(x.strip('.,؛:،()')) for x in re.split(r'\\.(?:\\s|$)', fulls[t], 1)[0].split()]\n"
    "    while z and (z[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in z[0]) or z[0].isdigit() or len(z[0]) <= 1):\n"
    "        z = z[1:]\n"
    "    return z\n"
    "def _kunya_owner(w):\n"
    "    \"\"\"The one numbered entry (fragments excluded) whose name sentence carries the kunya «w[0] w[1]» as the\n"
    "    man's own (not after KUNYA_NOT_OWN) and the name's other words; None when no row or several do.\"\"\"\n"
    "    out = []\n"
    "    for t in sorted(tok2ent.get(w[1], ())):\n"
    "        if t in FRAGMENT or not rows[t].get('entries'):\n"
    "            continue\n"
    "        z = _zone(t)\n"
    "        if any(z[k] in ({'ام'} if w[0] == 'ام' else {'ابو', 'ابي'}) and z[k + 1] == w[1]\n"
    "               and (k == 0 or not _not_own(z[k - 1])) for k in range(len(z) - 1)) \\\n"
    "                and set(w[2:]) <= set(z):\n"
    "            out.append(t)\n"
    "    return out[0] if len(out) == 1 else None\n"
    "_al = {}\n"
    "_PROSE_NM = {'في', 'عن', 'حديث', 'حديثا', 'روي', 'قال', 'وهو', 'هو'}\n"
    "for _a in sorted(FRAGMENT):\n"
    "    _nm = _alias_name(rows[_a].get('header'))\n"
    "    _w = [_acc_fold(x) for x in norm(_nm).split()]\n"
    "    if not _nm or set(_w) & _PROSE_NM:\n"
    "        continue                                       # «أبو داود في فضائل الأنصار»: a collector reference\n"
    "    if _w[0] in ('ابو', 'ام'):                       # a kunya name: its one owner, or none\n"
    "        _t = _kunya_owner(_w)\n"
    "        if _t is not None:\n"
    "            _al[_a] = _t\n"
    "        continue\n"
    "    _pk = [_acc_fold(x) for x in norm(_raw_name(rows[_a].get('header'))).split()[:2]]\n"
    "    _pk = _pk if _PTR_RE.search(_raw_name(rows[_a].get('header'))) else None   # a pointer's own kunya\n"
    "    for _try in (_nm, ' '.join(_nm.split()[:5]), ' '.join(_nm.split()[:4]), ' '.join(_nm.split()[:3])):\n"
    "        _b = bind_chain([_try])\n"
    "        if _b and _b[0] is not None and _b[0] not in FRAGMENT and _names_row(_try, _b[0]) \\\n"
    "                and (_pk is None or _names_row(' '.join(_pk), _b[0])):  # the pointer's man has its kunya\n"
    "            _al[_a] = _b[0]\n"
    "            break\n"
    "ALIAS.update(_al)   # built against an empty ALIAS, so no alias depends on another\n"
    "for _a, _t in sorted(ALIAS.items()):\n"
    "    for _s in sorted(students_of.get(_a, ())):\n"
    "        teachers_of.setdefault(_s, set()).add(_t); students_of[_t].add(_s)\n"
    "    for _x in sorted(teachers_of.get(_a, ())):\n"
    "        teachers_of.setdefault(_t, set()).add(_x); students_of[_x].add(_t)\n")
anchor = "    for t in ft:\n        tok2ent[t].add(i)\n"
add = NAME_PART + (FEM if 'A' in GROUPS else '') + (FRAG if 'C' in GROUPS else '')
R.append((anchor, anchor + add))
if 'A' in GROUPS:
    R += [
        ("        _fn = [_acc_fold(x) for x in norm(name).split()]  # v49e13 F4: every reading folds\n",
         "        _fn = [_acc_fold(x) for x in norm(name).split()]  # v49e13 F4: every reading folds\n"
         "        _khead = (_fn[0] if len(_fn) >= 2 and _fn[0] in ('ام', 'ابو', 'ابي', 'ابا') else None)  # v49e15\n"
         "        _kbare = _khead is not None and not ({'بن', 'ابن', 'بنت'} & set(_fn))  # v49e15 B: kunya (+ nisba) only\n"),
        ("        for ci in cand:\n            hdr = rows[ci].get('header') or ''\n",
         "        for ci in cand:\n"
         "            if _khead is not None and FEMALE[ci] != (_khead == 'ام'):\n"
         "                continue  # v49e15 A (decision 126): «أم X» is a woman, «أبو X» a man\n"
         + ("            if ci in FRAGMENT and ci not in ALIAS:\n"
            "                continue  # v49e15 C: a fragment is no entry; one that names a man stands for him\n" if 'C' in GROUPS else '')
         + "            hdr = rows[ci].get('header') or ''\n"),
        ("                _kforms = {raw[0] + ' ' + raw[1], 'ابو ' + raw[1], 'ابي ' + raw[1]}\n",
         "                _kforms = ({'ام ' + raw[1]} if raw[0] == 'ام' else  # v49e15 A: «أم X» is not «أبو X»\n"
         "                           {raw[0] + ' ' + raw[1], 'ابو ' + raw[1], 'ابي ' + raw[1]})\n"),
    ]
if 'A2' in GROUPS:
    R += [
        ("    h = re.split(r'يروي عن|روي عن|روى عن', h)[0]  # stub headers embed\n",
         "    h = re.split(r'يروي عن|روي عن|روى عن|روت عن', h)[0]  # stub headers embed (v49e15 A2: «روت عن»)\n"),
        ("    h = re.split(r'يروي عن|روي عن|روى عن', h)[0]\n    return re.sub(",
         "    h = re.split(r'يروي عن|روي عن|روى عن|روت عن', h)[0]  # v49e15 A2\n    return re.sub("),
        ("                        if _k == 0 or _ftoks[_k - 1] not in ('بن', 'ابن', 'هو', 'هي', 'عن', 'قال', 'يقول'):\n",
         "                        if _k == 0 or not _not_own(_ftoks[_k - 1]):  # v49e15 A2\n"),
        ("def _bind_dp(mentions, ban=frozenset()):\n",
         "# v49e15 A2 (decision 126): a kunya after one of these is someone else's («مولى أبي أيوب», «روت عن: أم عطية»)\n"
         "KUNYA_NOT_OWN = {'بن', 'ابن', 'بنت', 'هو', 'هي', 'عن', 'قال', 'يقول', 'مولي', 'مولاه', 'زوج', 'زوجه', 'امراه',\n"
         "                 'اخت', 'اخو', 'اخي', 'ابنه', 'صاحب', 'خادم', 'كاتب', 'ربيب', 'ربيبه', 'جد', 'جده', 'عم', 'عمه',\n"
         "                 'خال', 'خاله', 'والد', 'والده', 'ختن', 'حليف', 'غلام', 'سريه', 'حاجب', 'وعنه', 'وعنها', 'روي',\n"
         "                 'اسم', 'واسم',   # «واسم أبي صالح ذكوان»: the father's kunya\n"
         "                 'ولد', 'وقال', 'قالت', 'وقالت',   # «من ولد أبي موسى», «وقال أبو موسى»\n"
         "                 'عنه', 'عنها', 'تحت'}   # «روى عنه: أبو بكر بن أبي شيبة»: a student; «وكانت تحت أبي سعيد»\n"
         "def _not_own(p):\n"
         "    \"\"\"p, the word before a kunya, makes it someone else's (also with the conjunction: «وجد أبي بكر»;\n"
         "    not «وهو / وهي», which name the man himself: «أسعد وهو أبو أمامة بن سهل»).\"\"\"\n"
         "    p = p.strip(':،.,؛()')\n"
         "    return p in KUNYA_NOT_OWN or (len(p) > 2 and p[0] == 'و' and p[1:] in KUNYA_NOT_OWN\n"
         "                                  and p[1:] not in ('هو', 'هي'))\n"
         "def _bind_dp(mentions, ban=frozenset()):\n"),
    ]
if 'C' in GROUPS:
    R.append(("_post_by_key = {}\n", ALIAS + "_post_by_key = {}\n"))
    R += [
        ("            r_ = rows[ci]\n            is_stub = (r_.get('teachers_n') or 0) + (r_.get('students_n') or 0) == 0 and not r_.get('groups') and net_degree(ci) == 0\n",
         "            _cu = ALIAS.get(ci, ci)  # v49e15 C: the man a fragment / pointer reading stands for\n"
         "            r_ = rows[_cu]\n"
         "            is_stub = (r_.get('teachers_n') or 0) + (r_.get('students_n') or 0) == 0 and not r_.get('groups') and net_degree(_cu) == 0\n"),
        ("                if ci in FLAGGED_STUBS:\n                    _namesake = (_ism_of(ci), _patronymic(ci, 1)) in BACKBONE_KEYS\n",
         "                if _cu in FLAGGED_STUBS:  # v49e15 C: the man's row\n"
         "                    _namesake = (_ism_of(_cu), _patronymic(_cu, 1)) in BACKBONE_KEYS\n"),
        ("                elif ci >= 9831:\n", "                elif _cu >= 9831:\n"),
        ("            s += 0.06 * np.log1p(net_degree(ci) + (rows[ci].get('students_n') or 0))\n",
         "            s += 0.06 * np.log1p(net_degree(_cu) + (rows[_cu].get('students_n') or 0))  # v49e15 C: the man's\n"),
        ("            scored.append((s, ci))\n        scored.sort(reverse=True)\n",
         "            scored.append((s, ALIAS.get(ci, ci)))  # v49e15 C: a fragment / pointer reads for its man\n"
         "        _best = {}  # v49e15 C: one entry per row, at its best reading\n"
         "        for _s, _c in scored:\n"
         "            if _c not in _best or _s > _best[_c]:\n"
         "                _best[_c] = _s\n"
         "        scored = [(_s, _c) for _c, _s in _best.items()]\n"
         "        scored.sort(reverse=True)\n"),
        ("            if _ism_of(t) == fk and (not gk or _patronymic(t, 1) == gk)\n",
         "            if t not in FRAGMENT and _ism_of(t) == fk and (not gk or _patronymic(t, 1) == gk)  # v49e15 C\n"),
        ("        if (_ism_of(v) != fk and _kunya_of(v) != fk) or _patronymic(v, 1) != gk: continue\n",
         "        if (_ism_of(v) != fk and _kunya_of(v) != fk) or _patronymic(v, 1) != gk: continue\n"
         "        if v in FRAGMENT: continue  # v49e15 C\n"),
    ]
if 'K3' in GROUPS:
    R += [
        ("            if (toks <= core_toks[ci] or ct <= toks) and (len(core_toks[ci]) <= 12 or not _prose):\n",
         "            _ckown = None  # v49e15 K3: where the row's name sentence carries the mention's kunya as its own\n"
         "            if _khead is not None:\n"
         "                _cr = [_acc_fold(x.strip('.,؛:،()')) for x in re.split(r'\\.(?:\\s|$)', fulls[ci], 1)[0].split()]\n"
         "                while _cr and (_cr[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in _cr[0])\n"
         "                               or _cr[0].isdigit() or len(_cr[0]) <= 1):\n"
         "                    _cr = _cr[1:]\n"
         "                _kf2 = {'ام ' + _fn[1]} if _khead == 'ام' else {'ابو ' + _fn[1], 'ابي ' + _fn[1]}\n"
         "                for _k in range(len(_cr) - 1):\n"
         "                    if _cr[_k] + ' ' + _cr[_k + 1] in _kf2 and (_k == 0 or not _not_own(_cr[_k - 1])):\n"
         "                        _ckown = _k\n"
         "                        break\n"
         "            if (len(core_toks[ci]) <= 12 or not _prose) and (\n"
         "                    (_khead is None and (toks <= core_toks[ci] or ct <= toks))\n"
         "                    or (_ckown is not None and (toks <= set(_cr) or ct <= toks))):  # v49e15 K3\n"),
        ("            if _mt2 and norm(name).split()[:1] != ['ابا']:  # v49e13 F4: «أبا X» is left to _kown\n",
         "            if _mt2 and norm(name).split()[:1] != ['ابا'] and (_khead is None or _ckown is not None):  # v49e13 F4; v49e15 K3\n"),
        ("                if _ct2 and _ct2[0] == _mt2[0]:\n",
         "                if _khead is not None:  # v49e15 K3: align from the row's own kunya, wherever it sits in\n"
         "                    _ct2 = [t for t in _cr[_ckown + 1:] if t not in STOP]  # its name sentence\n"
         "                if _ct2 and _ct2[0] == _mt2[0]:\n"),
    ]
if 'K5' in GROUPS:
    R += [
        ("            if (toks <= core_toks[ci] or ct <= toks) and (len(core_toks[ci]) <= 12 or not _prose):\n",
         "            _ckown = None  # v49e15 K5: where the row's core carries the mention's kunya as its own\n"
         "            _zown = None   # v49e15 K5: where the row's name sentence carries it as the man's own\n"
         "            if _khead is not None:\n"
         "                _cr = cores[ci].split()  # the head test's prefix strip: sigla, numbers, labels «عارم:»\n"
         "                while _cr and (_cr[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in _cr[0])\n"
         "                               or _cr[0].isdigit() or _cr[0].endswith(':') or len(_cr[0]) == 1):\n"
         "                    _cr = _cr[1:]\n"
         "                _cr = [x.strip('.,؛:،') for x in _cr]\n"
         "                _kf2 = {'ام ' + _fn[1]} if _khead == 'ام' else {'ابو ' + _fn[1], 'ابي ' + _fn[1], 'ابا ' + _fn[1]}\n"
         "                for _k in range(len(_cr) - 1):\n"
         "                    if _cr[_k] + ' ' + _cr[_k + 1] in _kf2 and (_k == 0 or not _not_own(_cr[_k - 1])):\n"
         "                        _ckown = _k\n"
         "                        break\n"
         "                _zn = _zone(ci)\n"
         "                for _k in range(len(_zn) - 1):\n"
         "                    if _zn[_k] + ' ' + _zn[_k + 1] in _kf2 and (_k == 0 or not _not_own(_zn[_k - 1])):\n"
         "                        _zown = _k\n"
         "                        break\n"
         "            if (len(core_toks[ci]) <= 12 or not _prose) and (\n"
         "                    (_khead is None and (toks <= core_toks[ci] or ct <= toks))\n"
         "                    or (_zown is not None and (toks <= set(_zn) or ct <= toks))):  # v49e15 K5\n"),
        ("            if _mt2 and norm(name).split()[:1] != ['ابا']:  # v49e13 F4: «أبا X» is left to _kown\n",
         "            if _mt2 and norm(name).split()[:1] != ['ابا'] and (_khead is None or _ckown == 0):  # v49e13 F4; v49e15 K5\n"),
    ]
if ('K' in GROUPS or 'K2' in GROUPS or 'K4' in GROUPS) and 'K3' not in GROUPS and 'K5' not in GROUPS:
    R += [
        ("            if (toks <= core_toks[ci] or ct <= toks) and (len(core_toks[ci]) <= 12 or not _prose):\n",
         "            _ckown = None  # v49e15 K: where the row's core carries the mention's kunya as its own\n"
         "            if _khead is not None:\n"
         "                _cr = cores[ci].split()  # the head test's prefix strip: sigla, numbers, labels «عارم:»\n"
         "                while _cr and (_cr[0] in _SIGLA or any(ch in '٠١٢٣٤٥٦٧٨٩' for ch in _cr[0])\n"
         "                               or _cr[0].isdigit() or _cr[0].endswith(':') or len(_cr[0]) == 1):\n"
         "                    _cr = _cr[1:]\n"
         "                _cr = [x.strip('.,؛:،') for x in _cr]\n"
         "                _kf2 = {'ام ' + _fn[1]} if _khead == 'ام' else {'ابو ' + _fn[1], 'ابي ' + _fn[1], 'ابا ' + _fn[1]}\n"
         "                for _k in range(len(_cr) - 1):\n"
         "                    if _cr[_k] + ' ' + _cr[_k + 1] in _kf2 and (_k == 0 or not _not_own(_cr[_k - 1])):\n"
         "                        _ckown = _k\n"
         "                        break\n"
         "            if (toks <= core_toks[ci] or ct <= toks) and (len(core_toks[ci]) <= 12 or not _prose) \\\n"
         "                    and (_khead is None or _ckown is not None):  # v49e15 K: a kunya matches a kunya\n"),
    ]
if 'K4' in GROUPS and 'K2' not in GROUPS and 'K3' not in GROUPS:
    R += [
        ("            if _mt2 and norm(name).split()[:1] != ['ابا']:  # v49e13 F4: «أبا X» is left to _kown\n",
         "            _khd = _khead is None or _ckown == 0 or (_ckown == 1 and bool(rows[ci].get('entries')))  # v49e15 K4\n"
         "            if _mt2 and norm(name).split()[:1] != ['ابا'] and _khd:  # v49e13 F4; v49e15 K4: the kunya heads the name\n"),
        ("                if _ct2 and _ct2[0] == _mt2[0]:\n",
         "                if _khead is not None:  # v49e15 K4: align from the row's own kunya («ذكوان أبو صالح السمان»)\n"
         "                    _ct2 = [t for t in _cr[_ckown + 1:] if t not in STOP]\n"
         "                if _ct2 and _ct2[0] == _mt2[0]:\n"),
    ]
if 'K' in GROUPS and 'K2' not in GROUPS and 'K3' not in GROUPS and 'K4' not in GROUPS and 'K5' not in GROUPS:
    R += [
        ("            if _mt2 and norm(name).split()[:1] != ['ابا']:  # v49e13 F4: «أبا X» is left to _kown\n",
         "            if _mt2 and norm(name).split()[:1] != ['ابا'] and (_khead is None or _ckown == 0):  # v49e13 F4; v49e15 K\n"),
    ]
if 'K2' in GROUPS and 'K3' not in GROUPS:
    R += [
        ("            if _mt2 and norm(name).split()[:1] != ['ابا']:  # v49e13 F4: «أبا X» is left to _kown\n",
         "            if _mt2 and norm(name).split()[:1] != ['ابا'] and (_khead is None or _ckown is not None):  # v49e13 F4; v49e15 K\n"),
        ("                if _ct2 and _ct2[0] == _mt2[0]:\n",
         "                if _khead is not None:  # v49e15 K: align from the row's own kunya, wherever it sits in\n"
         "                    _ct2 = [t for t in _cr[_ckown + 1:] if t not in STOP]  # the core («ذكوان أبو صالح»)\n"
         "                if _ct2 and _ct2[0] == _mt2[0]:\n"),
    ]
if 'B' in GROUPS:
    R += [
        ("            if (toks <= core_toks[ci] or ct <= toks) and (len(core_toks[ci]) <= 12 or not _prose):\n",
         "            if (toks <= core_toks[ci] or ct <= toks) and (len(core_toks[ci]) <= 12 or not _prose) and not _kbare:  # v49e15 B\n"),
        ("            if _mt2 and norm(name).split()[:1] != ['ابا']:  # v49e13 F4: «أبا X» is left to _kown\n",
         "            if _mt2 and norm(name).split()[:1] != ['ابا'] and not _kbare:  # v49e13 F4; v49e15 B: kunya once\n"),
    ]
if 'R' in GROUPS:
    assert 'A2' in GROUPS, 'R patches the A2 code'
    R += [
        ("    h = re.split(r'يروي عن|روي عن|روى عن|روت عن', h)[0]  # stub headers embed (v49e15 A2: «روت عن»)\n",
         "    h = re.split(r'\\.\\s*عن\\s*:|يروي عن|روي عن|روى عن|روت عن', h)[0]  # stub headers embed (v49e15 A2: «روت عن»;\n"
         "    # review 126 F3: the stub form «<name>. عن: <teacher>»)\n"),
        ("    h = re.split(r'يروي عن|روي عن|روى عن|روت عن', h)[0]  # v49e15 A2\n    return re.sub(",
         "    h = re.split(r'\\.\\s*عن\\s*:|يروي عن|روي عن|روى عن|روت عن', h)[0]  # v49e15 A2; review 126 F3\n    return re.sub("),
        ("                 'عنه', 'عنها', 'تحت'}   # «روى عنه: أبو بكر بن أبي شيبة»: a student; «وكانت تحت أبي سعيد»\n",
         "                 'عنه', 'عنها', 'تحت',   # «روى عنه: أبو بكر بن أبي شيبة»: a student; «وكانت تحت أبي سعيد»\n"
         "                 'ال', 'بني'}   # review 126 F2: «مولى آل أبي سفيان», «من بني أبي الحرام»\n"),
    ]
if 'H' in GROUPS:
    assert 'C' in GROUPS, 'H extends the C fragments'
    R += [
        ("            if _FRAG_RE.search(_raw_name(r.get('header'))) or _PTR_RE.search(_raw_name(r.get('header')))}\n",
         "            if _FRAG_RE.search(_raw_name(r.get('header'))) or _PTR_RE.search(_raw_name(r.get('header')))\n"
         "            or _raw_name(r.get('header')).startswith('فصل ')}   # v49e15 H: a «فصل» heading is no entry\n"),
        ("KIN_FATHER = {'ابي', 'ابيه', 'اباه'}\n",
         "KIN_FATHER = {'ابي', 'ابيه', 'اباه'}\n"
         "# v49e15 H: other bare relational references (uncle, aunt, brother, sister, mother, son, daughter, spouse)\n"
         "# never token-bind either; no resolver reads them, so they stay unbound. «أبيها» is here, not in\n"
         "# KIN_FATHER (review 127 finding 1): _patronymic skips «بنت», so the father resolver would give a\n"
         "# woman's grandfather (8434 Fāṭima bint al-Ḥusayn -> ʿAlī 3954)\n"
         "KIN_OTHER = {'عمه', 'عمي', 'عمها', 'عمته', 'عمتي', 'عمتها', 'خاله', 'خالي', 'خالها', 'خالته', 'خالتي', 'خالتها',\n"
         "             'اخيه', 'اخي', 'اخيها', 'اخته', 'اختي', 'اختها', 'امه', 'امي', 'امها', 'ابنه', 'ابنها', 'ابنته',\n"
         "             'ابنتها', 'زوجها', 'زوجته', 'امراته', 'ابيها'}\n"
         "def _other_kin(name):\n"
         "    t = norm(name).strip(' ،.').split()\n"
         "    return (len(t) == 1 or (len(t) == 2 and t[1] in ('قال', 'يقول', 'حدثنا', 'اخبرنا'))) and t[0] in KIN_OTHER\n"),
        ("        if _pure_kin(name) is not None:\n            cand_lists.append([])  # kin references never token-bind;\n",
         "        if _pure_kin(name) is not None or _other_kin(name):  # v49e15 H\n"
         "            cand_lists.append([])  # kin references never token-bind;\n"),
    ]
for a, b in R:
    n = s.count(a)
    if n != 1:
        sys.exit('match %d: %r' % (n, a[:80]))
    s = s.replace(a, b)
open(DST, 'w', encoding='utf-8', newline='\n').write(s)
print('mk_e15 %s: %d replacements -> %s (%s)' % (' '.join(order), len(R), DST, OUTJSON))
