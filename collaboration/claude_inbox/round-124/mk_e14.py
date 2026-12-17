"""mk_e14: engine/fusion_v49e14.py = engine/fusion_v49e13.py + the sink rule (decision 124 Q6).
Every replacement must match exactly once."""
import sys
SRC = r'C:\Hadith-Authenticity\engine\fusion_v49e13.py'
DST = r'C:\Hadith-Authenticity\engine\fusion_v49e14.py'
s = open(SRC, encoding='utf-8').read()
R = [
    ("Output: six_books_fused_v63.json (e12 wrote v62).\n\"\"\"",
     "Output: six_books_fused_v63.json (e12 wrote v62).\n"
     "v49e14 (decision 124 Q6) = v49e13 + the sink rule:\n"
     "- fuse_unit's sinks (edge to the collector, weight 1) are the collector-side ends of the used chains,\n"
     "  as the design note above states (\"over the collector's unit teachers\"). Through e13 a sink was a node\n"
     "  that teaches no one in the pooled DAG, so a chain extended by one front link («X» + chain A) took the\n"
     "  sink away from A, and every path had to cross the extra hop (cluster 75156: Ibn Khuzayma 0.377 alone,\n"
     "  0.006 pooled with Ibn Hibban's «عيسى بن يونس» + A). With chain ends as sinks, adding a chain only adds\n"
     "  paths. The same holds inside a unit («حدثنا X ح وحدثنا Y عن X»). No new constant.\n"
     "Output: six_books_fused_v64.json.\n\"\"\""),
    ("    terminals = [v for v in nodes if v not in sources and\n"
     "                 not any(v in ts for ts in teachers_in.values())] or list(students)\n",
     "    terminals = sorted({c[0] for c in used if c[0] not in sources} or set(students))  # v49e14 Q6: chain ends\n"),
    ("open('six_books_fused_v63.json', 'w', encoding='utf-8')",
     "open('six_books_fused_v64.json', 'w', encoding='utf-8')"),
]
for a, b in R:
    n = s.count(a)
    if n != 1:
        sys.exit('match %d: %r' % (n, a[:80]))
    s = s.replace(a, b)
open(DST, 'w', encoding='utf-8', newline='\n').write(s)
print('mk_e14: %d replacements -> %s' % (len(R), DST))
