"""musnad_sec.py UNITS.jsonl SECTION_SUBSTR SCORED.json [...]: terminal rows of the first bound chain, per scored
Musnad file, for the units whose section contains SECTION_SUBSTR (units matched by num)."""
import json, sys
from collections import Counter
units = [json.loads(l) for l in open(sys.argv[1], encoding='utf-8')]
sub = sys.argv[2]
nums = {str(u['num']) for u in units if sub in (u.get('section') or '')}
print('units in section:', len(nums))
for p in sys.argv[3:]:
    m = json.load(open(p, encoding='utf-8'))['units']['ahmad']
    term, pen = Counter(), Counter()
    for o in m:
        if str(o['num']) in nums and o.get('bound_chains'):
            bc = o['bound_chains'][0]
            term[bc[-1]] += 1
            if len(bc) > 1 and bc[-1] == 3482:
                pen[bc[-2]] += 1
    print(p.split('\\')[-2], '| terminals:', term.most_common(6), '| before 3482:', pen.most_common(4))
