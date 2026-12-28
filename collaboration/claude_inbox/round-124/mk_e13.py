"""Generate engine/fusion_v49e13.py from engine/fusion_v49e12.py: review 122s2-123 findings 1-7, 9a and
decision-123 Q6 variant B. Every replacement must match exactly once."""
import sys
SRC, DST = sys.argv[1], sys.argv[2]
src = open(SRC, encoding='utf-8').read()
R = []

# ---- header -----------------------------------------------------------------------------------
R.append(('''Stack read at run time (cwd): tahdhib_merged_v49ks.jsonl, graph_v49g2.jsonl,
fit_pass1_ent19_posteriors.json, pass2_delta_pair_rank5b.jsonl, layer3_edges_ent20h.jsonl,
tadlis_tiers_e4_flat.json, itemA_stub_audit.json. Stage the rescore stack under these names.
Output: six_books_fused_v62.json (e11 wrote v61; the decision-123 D6 runs used a copy that
still wrote v61).
"""''', '''v49e13 (ruling 123, review 122s2-123) = v49e12 + the review's findings 1-7 and 9a + Q6 variant B:
- F1 (D9 twins): a backbone row and a synthesis row are twins only if both are dated within 15
  years of each other (when both dates exist), and the backbone key has >= 3 names or is a kunya
  patronymic («X بن أبي Y») that shares at least one non-name token with the synthesis header.
  The guards filter the candidates before the uniqueness test (the review's measured form: 137
  backbone rows / 142 twins on the E2 table; D9 changes 6 fathers, all right, against 5 of 10 in
  e12). A father found through a twin must be 15-60 years older than the son (when both dated).
- F2 (D11 holes): a ح may carry a «.» and stand before «قال و…» as well as «وقال …»; _PRE crosses
  «قال.» / «يحدث.»; Muslim's «جميعا عن X. قال Y: حدثنا X، عن …» reads on as «جميعا عن X، عن …».
- F3 (D12 joins): marker tails come from the post-join chains of the later segment, a marker is
  taken only inside the isnad span (within 80 characters of the mention before it, and never after
  an ihala such as «بهذا الإسناد»), and a one-name marker tail does not join.
- F4 (D13): the accusative fold applies to every reading of the mention (the anonymous terminal
  test, the nasab-prefix rule, head alignment, the ibn-X rule, the terminal floor). Head alignment
  is skipped for an accusative kunya («أبا X»), which the own-kunya term scores: with the fold,
  «أبا سعيد الخدري» would otherwise head-align to a «سعيد …» row (11 mentions moved off 8826). The
  review's wider form (every «أبو / أبي / أم» mention) cost the binder golden 4 cases («أبو الدرداء»
  ×4 to 8008) and moved «أبو الأحوص» (case 37), so nominative kunyas keep e12's head alignment.
- F5: a mention more than 100 characters after the previous one ends the chain (no hop across
  skipped text), and a mention that carries «صلى الله عليه وسلم» or «نبي الله» is not a narrator.
- F6 (D3): pointer aliases come only from backbone rows (uid < 9831), with leading sigla stripped.
- F7a + Q6 (b): a source node that is not a flagged Companion enters with its own reliability
  F_v * TH_v (_src_w) in the exact reliability, the DP fallback, the bottleneck DP and best_single;
  such a source can be reported as the bottleneck. No new constant.
- F9a: Muslim's ornate page marks «⦗…⦘» are removed with the other page marks.
Stack read at run time (cwd): tahdhib_merged_v49ks.jsonl, graph_v49g2.jsonl,
fit_pass1_ent19_posteriors.json, pass2_delta_pair_rank5b.jsonl, layer3_edges_ent20h.jsonl,
tadlis_tiers_e4_flat.json, itemA_stub_audit.json. Stage the rescore stack under these names.
Output: six_books_fused_v63.json (e12 wrote v62).
"""'''))

# ---- F9a ---------------------------------------------------------------------------------------
R.append(("    txt = re.sub(r'\\(\\d+\\)', ' ', txt)\n    txt = devoc(txt)\n",
          "    txt = re.sub(r'\\(\\d+\\)', ' ', txt)\n"
          "    txt = re.sub(r'⦗[^⦘]{0,16}⦘', ' ', txt)  # v49e13 F9a: Muslim's ornate page marks\n"
          "    txt = devoc(txt)\n"))

# ---- F2c: _PRE crosses «قال.» / «يحدث.» --------------------------------------------------------
R.append(("        r'(?:(?:قال|قالت|قالا|قالوا|يقول|تقول|' + _YVB + r')[:\\s،؛]*)?(?:' + _ALL + r'[:\\s،؛]+)?'\n"
          "        r'(?:(?:قال|قالا|قالوا)[:\\s،؛]*)?')",
          "        r'(?:(?:قال|قالت|قالا|قالوا|يقول|تقول|' + _YVB + r')[:\\s،؛.]*)?(?:' + _ALL + r'[:\\s،؛]+)?'\n"
          "        r'(?:(?:قال|قالا|قالوا)[:\\s،؛.]*)?')  # v49e13 F2c: «قال.» / «يحدث.» before a verb"))

# ---- F2a: Muslim «جميعا عن X. قال Y: حدثنا X، عن …» ------------------------------------------
R.append(("_ALL_RE = re.compile(r'(?<![^\\s،.])' + _ALL + r'[:\\s،]+(?:(?:قال|قالا|قالوا)[:\\s]*)?(?:عن|' + _VB + r')\\s')\n",
          "_ALL_RE = re.compile(r'(?<![^\\s،.])' + _ALL + r'[:\\s،]+(?:(?:قال|قالا|قالوا)[:\\s]*)?(?:عن|' + _VB + r')\\s')\n"
          "# v49e13 F2a: Muslim's «حدثنا أبو بكر وأبو كريب جميعا عن أبي معاوية. قال أبو بكر: حدثنا أبو معاوية، عن\n"
          "# الأعمش …». The «.» closed the chain at its second name, so D12 dropped it. The joint shaykh's own\n"
          "# wording is cut: «… جميعا عن أبي معاوية، عن الأعمش …».\n"
          "_ALL_QALA = re.compile(r'(?P<keep>(?<![^\\s،.])' + _ALL + r'[:\\s،]+(?:(?:قال|قالا|قالوا)[:\\s]*)?(?:عن|' + _VB\n"
          "                       + r')\\s+[^.،؛:]{2,60}?)\\s*\\.\\s*قال\\s+[^.،؛:()]{2,40}?\\s*[:،]?\\s*' + _HV\n"
          "                       + r'\\s+[^.،؛:]{2,60}?(?=\\s*[،.]|\\s+عن\\s|\\s+قال)')\n"
          "_IHALA_RE = re.compile(r'بهذا الاسناد|باسناده|بمثله|نحوه|بهذا الحديث|بمعناه')  # v49e13 F3b\n"
          "_GAP_CAP = 100  # v49e13 F5: characters between consecutive mentions of one chain\n"
          "E13_STATS = Counter()\n"))

# ---- F3a + F3c: _join_hawala tails ------------------------------------------------------------
R.append(("        later = [c for j in range(i + 1, len(segc)) for c in out[j]]\n"
          "        tails = [segc[j][2] for j in range(i + 1, len(segc)) if segc[j][2]]\n",
          "        later = [c for j in range(i + 1, len(segc)) for c in out[j]]\n"
          "        tails = []  # v49e13 F3a: from the post-join chains, from the marker mention on\n"
          "        for j in range(i + 1, len(segc)):\n"
          "            T = segc[j][2]\n"
          "            if not T:\n"
          "                continue\n"
          "            best = None\n"
          "            for c in out[j]:\n"
          "                for p in range(len(c)):\n"
          "                    if c[p:p + len(T)] == T:\n"
          "                        if best is None or len(c) - p > len(best):\n"
          "                            best = c[p:]\n"
          "                        break\n"
          "            best = best or T\n"
          "            if len(best) >= 2:  # v49e13 F3c: a one-name marker tail does not join\n"
          "                tails.append(best)\n"
          "            else:\n"
          "                D12_STATS['marker_tail_one_name'] += 1\n"))

# ---- F2b: ح split -----------------------------------------------------------------------------
R.append(("    segs = re.split(r'\\sح\\s+(?=و?(?:قال[:\\s]*)?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حثنا))', body)\n",
          "    body, _nq = _ALL_QALA.subn(lambda m: m.group('keep'), body)  # v49e13 F2a\n"
          "    E13_STATS['all_qala_cut'] += _nq\n"
          "    # v49e13 F2b: «ح.» and «ح قال وحدثنا» split too\n"
          "    segs = re.split(r'\\sح\\.?\\s+(?=(?:و?قال[:\\s]*)?و?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حثنا))', body)\n"))

# ---- F5 + F3b: the mention loop ---------------------------------------------------------------
R.append(("        mentions = []\n        _st, _end = [], 0\n",
          "        mentions = []\n        _st, _end = [], 0\n        _en = []  # v49e13 F3b: mention ends\n"))
R.append(("            name = re.sub(r'\\s+', ' ', name)\n"
          "            if len(name) >= 3 and not any(w in name for w in ('رسول', 'النبي', 'باب', 'كتاب')):\n"
          "                mentions.append(name)\n"
          "                _st.append(m.start()); _end = m.end()\n",
          "            name = re.sub(r'\\s+', ' ', name)\n"
          "            if mentions and m.start() - _end > _GAP_CAP:  # v49e13 F5: no hop across skipped text\n"
          "                E13_STATS['gap_cap_break'] += 1\n"
          "                break\n"
          "            if len(name) >= 3 and not any(w in name for w in ('رسول', 'النبي', 'باب', 'كتاب',\n"
          "                                                              'صلي الله عليه وسلم', 'نبي الله')):  # v49e13 F5\n"
          "                mentions.append(name)\n"
          "                _st.append(m.start()); _end = m.end(); _en.append(m.end())\n"))
R.append(("                mentions = []  # a lone first mention before a chain end is not a chain start\n"
          "                _st = []\n",
          "                mentions = []  # a lone first mention before a chain end is not a chain start\n"
          "                _st = []\n                _en = []\n"))
R.append(("        _mk = _ALL_RE.search(seg)\n"
          "        _tail = [x for x, s in zip(mentions, _st) if _mk and s > _mk.start()] if len(_st) == len(mentions) else []\n",
          "        # v49e13 F3b: a marker counts only inside the isnad span: after the first mention, before the\n"
          "        # last one's end, within 80 characters of the mention before it, and never after an ihala\n"
          "        _mk = None\n"
          "        if mentions and len(_st) == len(mentions) == len(_en):\n"
          "            for _m in _ALL_RE.finditer(seg, 0, _end + 1):\n"
          "                if _m.start() < _st[0]:\n"
          "                    continue\n"
          "                _prev = max((e for s_, e in zip(_st, _en) if s_ < _m.start()), default=None)\n"
          "                if _prev is None or _m.start() - _prev > 80 or _IHALA_RE.search(seg, 0, _m.start()):\n"
          "                    E13_STATS['marker_rejected'] += 1\n"
          "                    break\n"
          "                _mk = _m\n"
          "                break\n"
          "        _tail = [x for x, s in zip(mentions, _st) if _mk and s > _mk.start()] if _mk else []\n"))

# ---- F6: D3 pointer aliases -------------------------------------------------------------------
R.append(("_PTR_ALIAS = {_i: (_r.get('header') or '', _r['merged_into']) for _i, _r in enumerate(rows)\n"
          "              if _r.get('merged_into') is not None and 'اسمه' in devoc(_r.get('header') or '')}\n",
          "_PTR_ALIAS = {_i: (_r.get('header') or '', _r['merged_into']) for _i, _r in enumerate(rows)\n"
          "              if _i < 9831 and _r.get('merged_into') is not None  # v49e13 F6: backbone pointers only\n"
          "              and 'اسمه' in devoc(_r.get('header') or '')}\n"
          "_D3_SIGLA = {'خت', 'ع', 'خ', 'م', 'د', 'ت', 'س', 'ق', 'عس', 'بخ', 'مد', 'خد', 'فق', 'عخ', 'ل', 'ر', 'ص', 'كن', 'سي',\n"
          "             'قد', 'تم', 'رم', '٤'}\n"
          "def _strip_sigla(a):\n"
          "    \"\"\"v49e13 F6: leading sigla («رم د س ق: …») are not part of the alias.\"\"\"\n"
          "    t = a.split()\n"
          "    while t and (t[0].strip(':：') in _D3_SIGLA or t[0] in (':', '：')):\n"
          "        last = t[0].endswith((':', '：'))\n"
          "        t = t[1:]\n"
          "        if last:\n"
          "            break\n"
          "    return ' '.join(t)\n"))
R.append(("    _a = CD.sub('', NUM.sub('', _a.strip())).strip()\n",
          "    _a = _strip_sigla(CD.sub('', NUM.sub('', _a.strip())).strip())  # v49e13 F6\n"))

# ---- F1: D9 twins -----------------------------------------------------------------------------
R.append(("    _c = [_u for _u in _BB_KEY.get((_n[0], _n[1]), ())\n"
          "          if 'تمييز' not in (rows[_u].get('header') or '')[:40]\n"
          "          and (lambda a, b: a[:len(b)] == b or b[:len(a)] == a)(_nasab_key(_u), _n)]\n"
          "    if len(_c) == 1:\n"
          "        _TWINS_OF[_c[0]].append(_v)\n",
          "    _c = [_u for _u in _BB_KEY.get((_n[0], _n[1]), ())\n"
          "          if 'تمييز' not in (rows[_u].get('header') or '')[:40]\n"
          "          and (lambda a, b: a[:len(b)] == b or b[:len(a)] == a)(_nasab_key(_u), _n)]\n"
          "    _c = [_u for _u in _c if _twin_ok(_u, _v)]  # v49e13 F1: the guards filter before the uniqueness test\n"
          "    if len(_c) == 1:\n"
          "        _TWINS_OF[_c[0]].append(_v)\n"))
R.append(("_TWINS_OF = defaultdict(list)   # D9: backbone row -> synthesis rows of the same man\n",
          "_TWINS_OF = defaultdict(list)   # D9: backbone row -> synthesis rows of the same man\n"
          "def _name_toks(u):\n"
          "    return {w for p in _nasab_key(u) for w in p.split()}\n"
          "def _twin_ok(u, v):\n"
          "    \"\"\"v49e13 F1 (review 122s2-123): dated within 15 years of each other; the backbone key has >= 3\n"
          "    names, or is a kunya patronymic sharing a non-name token with the synthesis header.\"\"\"\n"
          "    du, dv = med_death(rows[u]), med_death(rows[v])\n"
          "    if du is not None and dv is not None and abs(du - dv) > 15:\n"
          "        return False\n"
          "    nu = _nasab_key(u)\n"
          "    if len(nu) >= 3:\n"
          "        return True\n"
          "    if len(nu) < 2 or not nu[1].startswith('ابو '):\n"
          "        return False\n"
          "    shared = {t for t in (full_toks[u] & full_toks[v]) - _name_toks(u) - _name_toks(v) - STOP_D3\n"
          "              if len(t) >= 3 and t not in _SIGLA and not any(ch.isdigit() for ch in t)}\n"
          "    return bool(shared)\n"))
R.append(("        cand = sorted({_backbone_swap(t) for t in _tt\n"
          "                       if (_ism_of(t) == fk or fk in _kunyas(t)) and (not gk or _patronymic(t, 1) == gk)\n"
          "                       and (not ggk or _patronymic(t, 2) == ggk)})\n",
          "        cand = sorted({_backbone_swap(t) for t in _tt\n"
          "                       if (_ism_of(t) == fk or fk in _kunyas(t)) and (not gk or _patronymic(t, 1) == gk)\n"
          "                       and (not ggk or _patronymic(t, 2) == ggk)})\n"
          "        _du = med_death(rows[u])  # v49e13 F1: the father must be 15-60 years older (when dated)\n"
          "        cand = [t for t in cand if _du is None or med_death(rows[t]) is None\n"
          "                or 15 <= _du - med_death(rows[t]) <= 60]\n"))

# ---- F4: the accusative fold everywhere -------------------------------------------------------
R.append(("        if _is_last and {t for t in norm(name).split()} & ANON_TERMINAL and len(norm(name).split()) <= 3:\n",
          "        _fn = [_acc_fold(x) for x in norm(name).split()]  # v49e13 F4: every reading folds\n"
          "        if _is_last and set(_fn) & ANON_TERMINAL and len(_fn) <= 3:\n"))
R.append(("            _mtoks = [t for t in norm(name).split() if t not in STOP]\n"
          "            _rawt = norm(name).split()\n",
          "            _mtoks = [t for t in _fn if t not in STOP]  # v49e13 F4\n"
          "            _rawt = _fn\n"))
R.append(("            _head_ok = False\n"
          "            _mt2 = [t for t in norm(name).split() if t not in STOP]\n"
          "            if _mt2:\n",
          "            _head_ok = False\n"
          "            _mt2 = [t for t in _fn if t not in STOP]  # v49e13 F4\n"
          "            if _mt2 and norm(name).split()[:1] != ['ابا']:  # v49e13 F4: «أبا X» is left to _kown\n"))
R.append(("                elif _mt2[0] in _ct2 and norm(name).split()[0] not in ('ابن', 'بن', 'ابو', 'ابي', 'ام'):\n",
          "                elif _mt2[0] in _ct2 and _fn[0] not in ('ابن', 'بن', 'ابو', 'ابي', 'ام', 'ابا'):  # v49e13 F4\n"))
R.append(("            _rawm = norm(name).split()\n",
          "            _rawm = _fn  # v49e13 F4\n"))
R.append(("                _ordered = [t for t in norm(name).split() if t not in STOP]\n",
          "                _ordered = [t for t in _fn if t not in STOP]  # v49e13 F4\n"))

# ---- Q6 (b) + F7a: the chain-source rule ------------------------------------------------------
R.append(("def fuse_unit(bound_chains):\n",
          "def _src_w(v):\n"
          "    \"\"\"v49e13, ruling 123 Q7 (variant B): a DAG source that is not a flagged Companion (is_sahabi)\n"
          "    enters with its own node reliability F_v * TH_v, the student-side factors of hop_params without\n"
          "    a teacher: F_v = expit(1.4 + mem_mean_v) (footprint_eta for rows without a posterior), TH_v =\n"
          "    expit(3.0 + 0.7 * hon_mean_v). No new constant. The missing link above him is not charged.\"\"\"\n"
          "    r = rows[v]\n"
          "    if r.get('is_sahabi'):\n"
          "        return 1.0\n"
          "    o = post.get(v)\n"
          "    eta_m = o.get('mem_mean', 0.0) if o else footprint_eta(r)\n"
          "    return float(expit(1.4 + eta_m)) * float(expit(3.0 + 0.7 * (o.get('hon_mean', 0.0) if o else 0.0)))\n\n"
          "def fuse_unit(bound_chains):\n"))
R.append(("        if k == 0:\n            surv = 1.0\n",
          "        if k == 0:\n            surv = _src_w(bound[-1])  # v49e13 Q6 (b)\n"))
R.append(("    for v in sources:\n        edges[(SS, v)] = 1.0\n",
          "    for v in sources:\n        edges[(SS, v)] = _src_w(v)  # v49e13 Q6 (b)\n"))
R.append(("            if not ts:\n                faithful[v] = 1.0; continue\n",
          "            if not ts:\n                faithful[v] = _src_w(v); continue  # v49e13 Q6 (b)\n"))
R.append(("        if not ts:\n            faithful[v] = 1.0; continue\n",
          "        if not ts:\n            faithful[v] = _src_w(v); continue  # v49e13 F7a\n"))
R.append(("    cand = [(faithful[v], v) for v in nodes if v not in sources]\n",
          "    cand = [(faithful[v], v) for v in nodes if v not in sources or not rows[v].get('is_sahabi')]  # v49e13 F7a\n"))

# ---- output -----------------------------------------------------------------------------------
R.append(("open('six_books_fused_v62.json', 'w', encoding='utf-8')", "open('six_books_fused_v63.json', 'w', encoding='utf-8')"))

for a, b in R:
    n = src.count(a)
    assert n == 1, (n, a[:200])
    src = src.replace(a, b)
open(DST, 'w', encoding='utf-8', newline='\n').write(src)
print('written', DST, len(R), 'replacements')
