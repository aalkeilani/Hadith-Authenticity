import re, sys
from collections import Counter
g, l, both, nei, same = Counter(), Counter(), Counter(), Counter(), Counter()
rx = re.compile(r"^\('([^']+)', '([^']+)'(?:, '([^']+)')?(?:, '([^']+)')?\) (\d+)")
for line in open(sys.argv[1], encoding='utf-8'):
    m = rx.match(line)
    if not m:
        continue
    k, c, o, n, v = m.group(1), m.group(2), m.group(3), m.group(4), int(m.group(5))
    if c == 'same_start':
        same[k] += v; continue
    if o == 'nocomp':
        continue
    if o == '-' and n == 'new': g[k] += v
    elif o == 'old' and n == '-': l[k] += v
    elif o == 'old' and n == 'new': both[k] += v
    else: nei[k] += v
for k in sorted(set(g) | set(l) | set(both) | set(nei)):
    print(f'{k:24s} gain {g[k]:4d}  loss {l[k]:3d}  both {both[k]:4d}  neither {nei[k]:4d}')
print('TOTAL gain', sum(g.values()), 'loss', sum(l.values()), 'both', sum(both.values()),
      'neither', sum(nei.values()), 'same_start', sum(same.values()))
