#!/usr/bin/env python3
"""Build tadlis_tiers_e3.json from the audited Tabaqat picks.
Ibn Hajar's tier wins over the e2 heuristic on conflict; e2-only
entities are carried as source='heuristic' for adjudication."""
import json
from collections import Counter
entries = {e['num']: e for e in json.load(open('tabaqat_entries.json', encoding='utf-8'))}
picks = {int(k): v for k, v in json.load(open('tadlis_picks.json', encoding='utf-8')).items()}
e2 = {int(k): v for k, v in json.load(open('tadlis_tiers_e2.json', encoding='utf-8')).items()}
out, conflicts, audit = {}, [], []
for num, ent in sorted(picks.items()):
    e = entries[num]
    if isinstance(ent, int):
        tier = e['tier']
        prev = e2.get(ent)
        out[str(ent)] = {'tier': tier, 'source': 'tabaqat', 'num': num}
        if prev is not None and prev != tier:
            conflicts.append({'entity': ent, 'num': num, 'head': e['head'], 'heuristic': prev, 'ibn_hajar': tier})
        audit.append({'num': num, 'tier': tier, 'head': e['head'], 'entity': ent, 'status': 'LINKED'})
    else:
        audit.append({'num': num, 'tier': e['tier'], 'head': e['head'], 'entity': None,
                      'status': ent or 'NO_TAHDHIB_ENTRY'})
heur_only = {k: v for k, v in e2.items() if str(k) not in out}
for k, v in heur_only.items():
    out[str(k)] = {'tier': v, 'source': 'heuristic'}
json.dump(out, open('tadlis_tiers_e3.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(audit, open('tabaqat_link_audit.json', 'w', encoding='utf-8'), ensure_ascii=False)
linked = [a for a in audit if a['status'] == 'LINKED']
print('Tabaqat entries:', len(audit), '| linked:', len(linked),
      '| no entity (swallowed):', sum(1 for a in audit if a['status'] == 'NO_ENTITY'),
      '| no Tahdhib entry:', sum(1 for a in audit if a['status'] == 'NO_TAHDHIB_ENTRY'))
print('linked per tier:', Counter(a['tier'] for a in linked))
print('heuristic-only entities carried:', len(heur_only))
print('tier conflicts (heuristic -> Ibn Hajar):', len(conflicts))
for c in conflicts: print('  ', c['head'][:40], '| ent', c['entity'], '|', c['heuristic'], '->', c['ibn_hajar'])
