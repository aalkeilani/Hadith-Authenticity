"""mk_e16 (decision 127): build fusion_v49e16 from engine/fusion_v49e15.py (the review-126 build, A A2 C K R)
with a rescue of candidates cut by the ten-best prune. Usage: mk_e16.py DST VARIANT, VARIANT in
  edge : a candidate below the ten re-enters when the graph links it to a kept candidate of a
         neighbouring mention (measured, not adopted: see decision 127);
  tie  : as edge, and only when its name score (its score without the degree term) is at least the best
         name score among the kept ten, i.e. the prune cut it on the degree term alone.
SRC (optional third argument) is another e15 build to start from (default engine/fusion_v49e15.py); decision 127
measured the tie rescue on the K5 build too. Every replacement must match exactly once."""
import sys
DST, VAR = sys.argv[1], sys.argv[2]
SRC = sys.argv[3] if len(sys.argv) > 3 else r'C:\Hadith-Authenticity\engine\fusion_v49e15.py'
assert VAR in ('edge', 'tie'), VAR
s = open(SRC, encoding='utf-8').read()
DOC = (
    "v49e16 (decision 127) = v49e15 + a rescue of candidates cut by the ten-best prune. No new constant.\n"
    "- _bind_dp keeps the ten best-scored candidates per mention (scored[:10]) before the DP. A bare\n"
    "  «عبد الله» matches the 616 rows whose name opens with it, all with the same name score; the degree term\n"
    "  (0.06 log(1 + degree)) orders them, and Ibn Masʿūd (9114) ranks 11th, behind Ibn ʿUmar, Ibn al-Mubārak,\n"
    "  Ibn ʿAbbās, Ibn ʿAmr, Ibn Idrīs, Ibn Numayr, Ibn Wahb, Ibn Lahīʿa and others. So «عن أبي وائل، عن عبد\n"
    "  الله» and «عن علقمة، عن عبد الله» bound Ibn ʿUmar or Ibn ʿAbbās, although g4 has the edges Abū Wāʾil → Ibn\n"
    "  Masʿūd and ʿAlqama → Ibn Masʿūd and none to Ibn ʿUmar; the DP never saw the reading the edges support.\n"
    "- The rescue: a candidate below the ten re-enters the DP when the graph makes it a teacher of a kept\n"
    "  candidate of the mention before it, or a student of a kept candidate of the mention after it (the\n"
    "  neighbours' kept lists, so the order of positions is moot)"
    + (", and only when its name score (its\n"
       "  score without the degree term) is at least the best name score among the kept ten: the prune cut it on\n"
       "  the degree term alone, among equal name matches. A weaker name match does not re-enter, so two graph\n"
       "  edges (+1.6) cannot carry a partial match past a full one (decision 127: the edge-only rescue moved\n"
       "  «محمد بن كعب» to Muḥammad b. Qaraẓa and «أيوب» to Abū Ayyūb al-Marāghī in the ʿIlal)." if VAR == 'tie' else '.')
    + " The DP then weighs it\n  as before.\n")
TIE = VAR == 'tie'
R = [
    ("Output: six_books_fused_v65.json.\n\"\"\"",
     "Output: six_books_fused_v65.json.\n" + DOC + "Output: six_books_fused_v66.json.\n\"\"\""),
    ("def _bind_dp(mentions, ban=frozenset()):\n    cand_lists = []\n",
     "def _bind_dp(mentions, ban=frozenset()):\n    cand_lists = []\n"
     "    _rest = {}   # v49e16: each position's candidates below the ten best\n"),
    ("            s += 0.06 * np.log1p(net_degree(_cu) + (rows[_cu].get('students_n') or 0))  # v49e15 C: the man's\n"
     "            scored.append((s, ALIAS.get(ci, ci)))  # v49e15 C: a fragment / pointer reads for its man\n",
     "            _dt = 0.06 * np.log1p(net_degree(_cu) + (rows[_cu].get('students_n') or 0))  # v49e15 C: the man's\n"
     "            _nsc[(s + _dt, ALIAS.get(ci, ci))] = s   # v49e16: the name score, before the degree term\n"
     "            s += _dt\n"
     "            scored.append((s, ALIAS.get(ci, ci)))  # v49e15 C: a fragment / pointer reads for its man\n"),
    ("        scored = []\n        for ci in cand:\n",
     "        scored = []\n        _nsc = {}\n        for ci in cand:\n"),
    ("        cand_lists.append(scored[:10])\n    if ban:\n",
     "        cand_lists.append(scored[:10])\n"
     + ("        _top = max((_nsc[x] for x in scored[:10]), default=0.0)\n"
        "        _rest[len(cand_lists) - 1] = [x for x in scored[10:] if _nsc[x] >= _top]   # v49e16: cut on degree alone\n"
        if TIE else
        "        _rest[len(cand_lists) - 1] = scored[10:]\n")
     + "    # v49e16 (decision 127): the rescue. A candidate cut by the ten-best prune re-enters when the graph\n"
     "    # makes it a teacher of a kept candidate of the mention before it, or a student of a kept candidate\n"
     "    # of the mention after it (the neighbours' kept lists, so the order of positions is moot).\n"
     "    _kept = [[c for _s, c in cl] for cl in cand_lists]\n"
     "    for _j, _r in _rest.items():\n"
     "        _add = [(s_, c_) for s_, c_ in _r\n"
     "                if (_j > 0 and any(c_ in teachers_of.get(p_, ()) for p_ in _kept[_j - 1]))\n"
     "                or (_j + 1 < len(_kept) and any(n_ in teachers_of.get(c_, ()) for n_ in _kept[_j + 1]))]\n"
     "        if _add:\n"
     "            cand_lists[_j] = sorted(cand_lists[_j] + _add, reverse=True)\n"
     "    if ban:\n"),
    ("open('six_books_fused_v65.json', 'w', encoding='utf-8')", "open('six_books_fused_v66.json', 'w', encoding='utf-8')"),
]
for a, b in R:
    n = s.count(a)
    if n != 1:
        sys.exit('match %d: %r' % (n, a[:80]))
    s = s.replace(a, b)
open(DST, 'w', encoding='utf-8', newline='\n').write(s)
print('mk_e16 %s: %d replacements -> %s' % (VAR, len(R), DST))
