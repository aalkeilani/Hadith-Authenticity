#!/usr/bin/env python3
"""Phase-3 Item 1 census v5: header shapes A (numbered) + B (unnumbered).

Discovery (round-95 work): in the Shamela text, entries after the first in a
same-name group carry headers WITHOUT a printed number: ' - <sigla>: <name>'
or ' - تمييز: <name>'. The edition's numbering counts them anyway, so the
number of an unnumbered entry = previous numbered entry + count of
unnumbered entries since. Census v4's 'gaps' are largely these.

This script walks the assembly in offset order over all header events
(A and B), reconstructs the implied sequence, and reports:
- implied-number conflicts (an A header whose printed number != implied)
- the A-number gaps that remain unexplained after B accounting
- B events list with implied numbers (recovery candidates when no dataset
  row / stage1 header carries the name)
"""
import json, re, sys
sys.path.insert(0, '.')
import extract13 as ex

pages = []
for line in open('tahdhib_pages.jsonl', encoding='utf-8'):
    line = line.strip()
    if line:
        pages.append(json.loads(line))
pages.sort(key=lambda p: p.get('sequence_num', 0))
asm = '\n'.join(ex.norm(p.get('body', '')) for p in pages)
assert len(asm) == 13337945

HA = re.compile(r'(?:^|\n)\s*([٠-٩0-9]{1,4})\s*-\s*([^\n]{4,60})')
HB = re.compile(r'(?:^|\n)\s*-\s*((?:تمييز\s*[:：]?|وهم\s*[:：]?|[خمدتسقعكنبفليص]{1,5}\s*[:：]?)\s*[^\n]{4,60})')
# shape C: number with NO dash ('٥ ومن الأوهام:' / '٥ أحمد بن ...')
HC = re.compile(r'(?:^|\n)\s*([٠-٩0-9]{1,4})\s+(ومن الأوهام|تمييز|[^\n]{4,60})')

events = []
for m in HA.finditer(asm):
    events.append({'off': m.start(1), 'kind': 'A', 'num': int(m.group(1).translate(ex.AR2EN)),
                   'name': m.group(2).strip()})
for m in HB.finditer(asm):
    events.append({'off': m.start(), 'kind': 'B', 'num': None, 'name': m.group(1).strip()})
# shape C only counts when its number is exactly implied+1 (validated in walk);
# collect raw candidates here, filter during the walk
c_raw = [{'off': m.start(1), 'kind': 'C', 'num': int(m.group(1).translate(ex.AR2EN)),
          'name': m.group(2).strip()} for m in HC.finditer(asm)]
events.sort(key=lambda e: e['off'])
# dedupe: an A and B at ~same offset (B pattern can fire on A's dash) -> keep A
ded = []
for e in events:
    if ded and e['off'] - ded[-1]['off'] < 4 and ded[-1]['kind'] == 'A' and e['kind'] == 'B':
        continue
    ded.append(e)
events = ded
print('events: A =', sum(1 for e in events if e['kind'] == 'A'),
      '| B =', sum(1 for e in events if e['kind'] == 'B'), '| C raw =', len(c_raw))

# walk RESTRICTED to the names body: from entry 1's header (first A with
# num==1 at off > 150000) to the end of the names sequence (largest offsets
# still in the main stream; kunya/women sections follow but their events are
# walked separately by their own anchors if needed)
body_start = next(e['off'] for e in events if e['kind'] == 'A' and e['num'] == 1 and e['off'] > 150000)
body = [e for e in events if e['off'] >= body_start]
c_body = sorted([c for c in c_raw if c['off'] >= body_start], key=lambda c: c['off'])
print('body events (off >= %d): A = %d | B = %d | C raw = %d' % (
    body_start, sum(1 for e in body if e['kind'] == 'A'),
    sum(1 for e in body if e['kind'] == 'B'), len(c_body)))
import bisect as _bis
c_offs = [c['off'] for c in c_body]
implied = None
conflicts = []
b_events = []
c_events = []
merged = sorted(body + c_body, key=lambda e: e['off'])
for e in merged:
    if e['kind'] == 'C':
        # accept ONLY as the immediate next slot, in offset order
        if implied is not None and e['num'] == implied + 1:
            implied += 1
            e['implied'] = e['num']
            c_events.append(e)
        continue
    if e['kind'] == 'A':
        if implied is not None and e['num'] != implied + 1:
            conflicts.append({'off': e['off'], 'printed': e['num'], 'implied_prev': implied,
                              'jump': e['num'] - implied - 1, 'name': e['name'][:50]})
        implied = e['num']
        e['implied'] = e['num']
    else:
        if implied is not None:
            implied += 1
            e['implied'] = implied
            b_events.append(e)
print('C events accepted (number == implied+1):', len(c_events))
big = [c for c in conflicts if c['jump'] > 0]
neg = [c for c in conflicts if c['jump'] < 0]
print('in-body conflicts:', len(conflicts), '| forward jumps (unexplained numbers):', len(big),
      '| total unexplained:', sum(c['jump'] for c in big), '| backward/resets:', len(neg))
for c in big[:20]:
    print('  JUMP off', c['off'], '| printed', c['printed'], '| implied prev', c['implied_prev'], '| jump', c['jump'], '|', c['name'])
print('B events with implied numbers:', len(b_events))
json.dump({'conflicts': conflicts, 'b_events': b_events, 'c_events': c_events,
           'body_start': body_start},
          open('census5.json', 'w', encoding='utf-8'), ensure_ascii=False)
