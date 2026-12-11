#!/usr/bin/env python3
"""Item 8 prep: re-slice the 284 swallow-repaired entries from the
book text (swallow_repair's method) and run Stage-1 extraction,
saving the unresolved residue (failures) per entry for the
Stage-2 pass."""
import json, re, sys
sys.path.insert(0, '.')
import extract12 as E
import extract13 as X

pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
full = '\n'.join(E.norm(p.get('body', '')) for p in pages)
HDR = re.compile(r'(?:^|\n)\s*([٠-٩0-9]{3,4})\s*-\s*')
AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
marks = [(m.start(), m.group(1).translate(AR2EN), m.end()) for m in HDR.finditer(full)]
NUMP = re.compile(r'^\s*[٠-٩0-9]+\s*[-–]\s*')
CDP = re.compile(r'^[خمدتسقعهأبج\s]+[:：]\s*')
def core_of(text):
    t = NUMP.sub('', text or ''); t = CDP.sub('', t)
    t = re.split(r'[،.(]', t)[0]
    return tuple(w for w in t.split() if w not in ('بن', 'ابن') and len(w) >= 2)[:2]
mark_info = [{'pos': p, 'no': n, 'core': core_of(full[e:e + 70]), 'end': e} for p, n, e in marks]
rep = json.load(open('swallow_repair_report.json', encoding='utf-8'))
v34 = [json.loads(l) for l in open('tahdhib_merged_v34.jsonl', encoding='utf-8')]
targets = {}
for entry, hdr in rep['recovered']:
    targets[(str(entry), core_of(hdr))] = 'recovered'
for hi in rep['hosts']:
    r = v34[hi]
    targets[(str(r.get('entry')), core_of(r.get('header') or ''))] = 'host'
out = []
found = 0
for j, mi in enumerate(mark_info):
    key = (mi['no'], mi['core'])
    if key not in targets: continue
    nxt = mark_info[j + 1]['pos'] if j + 1 < len(mark_info) else len(full)
    text = full[mi['pos']:nxt]
    sec, tuples, comps, sama, failures, bio, usage = X.extract_entry(text)
    out.append({'entry': mi['no'], 'kind': targets[key], 'header': sec['header'][:120],
                'n_tuples': len(tuples), 'n_comps': len(comps), 'n_sama': len(sama),
                'failures': failures, 'text_len': len(text)})
    found += 1
print('entries re-extracted:', found, 'of', len(targets))
tot_f = sum(len(o['failures']) for o in out)
print('total failure segments:', tot_f)
print('entries with failures:', sum(1 for o in out if o['failures']))
json.dump(out, open('item8_residue.json', 'w', encoding='utf-8'), ensure_ascii=False)
for o in out[:2]:
    for f in o['failures'][:3]:
        print('SAMPLE FAILURE:', json.dumps(f, ensure_ascii=False)[:220])
