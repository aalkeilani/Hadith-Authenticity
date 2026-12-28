"""stem9patch: engine/cluster_stem9.py, deterministic rarest-token index. Every replacement must match once."""
import sys
P = r'C:\Hadith-Authenticity\engine\cluster_stem9.py'
s = open(P, encoding='utf-8').read()
R = [
    ("item7_cluster_units_v4.jsonl. cluster_stem8 header:\n",
     "item7_cluster_units_v4.jsonl.\n"
     "Fix (determinism): the rarest-token index took min(sig, key=freq) over a Python set of strings, so a\n"
     "tie in frequency was broken by set order, which follows the per-process string hash seed. Candidate\n"
     "pairs of Companion groups larger than 60 units, and so the unions and cluster ids, could differ between\n"
     "two runs of the same script on the same inputs. Ties now break on the token itself: key=(freq, token).\n"
     "cluster_stem8 header:\n"),
    ("            inv[min(units[i]['sig'], key=lambda t: freq[t])].append(i)\n",
     "            inv[min(units[i]['sig'], key=lambda t: (freq[t], t))].append(i)   # stem9: deterministic tie-break\n"),
]
for a, b in R:
    n = s.count(a)
    if n != 1:
        sys.exit('match %d: %r' % (n, a[:80]))
    s = s.replace(a, b)
open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('stem9patch: %d replacements' % len(R))
