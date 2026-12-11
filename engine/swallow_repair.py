"""Step 2b: swallow repair.

A mark (numbered entry header in the book text) is MISSING if no row
carries both its entry number AND a matching name core (entry numbers
repeat across letter sections — the round-21 sweep keyed on number
alone and was blind to section collisions). Missing marks are sliced
to the next mark and extracted with the Stage-1 extractor (the
round-21 recipe). Each missing mark's HOST — the row of the nearest
preceding mark — is re-sliced to end at the first swallowed mark and
re-extracted, shrinking it to its own biography.
Output: tahdhib_merged_v34.jsonl + swallow_repair_report.json
"""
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
    t = NUMP.sub('', text or '')
    t = CDP.sub('', t)
    t = re.split(r'[،.(]', t)[0]
    toks = [w for w in t.split() if w not in ('بن', 'ابن') and len(w) >= 2]
    return tuple(toks[:2])

mark_info = []
for pos, no, end in marks:
    mark_info.append({'pos': pos, 'no': no, 'core': core_of(full[end:end + 70])})

rows = [json.loads(l) for l in open('tahdhib_merged_v33f.jsonl', encoding='utf-8')]
row_keys = {}
for i, r in enumerate(rows):
    if r.get('entry'):
        row_keys.setdefault((str(r['entry']), core_of(r.get('header') or '')), []).append(i)

missing_idx = []
for j, mi in enumerate(mark_info):
    if (mi['no'], mi['core']) not in row_keys:
        missing_idx.append(j)
print('marks:', len(marks), '| missing (number+core):', len(missing_idx))

def build_row(no, text, repaired_kind):
    sec, tuples, comps, sama, failures, bio, usage = X.extract_entry(text)
    groups = X.pool(tuples)
    death, birth, dcands = X.extract_dates(text)
    return {'entry': no, 'header': sec['header'][:240], 'is_sahabi': False,
            'death': death, 'birth': birth, 'death_candidates': dcands,
            'teachers_n': len(sec['teachers']), 'students_n': len(sec['students']),
            'groups': groups, 'comparatives': comps, 'sama_notes': sama,
            'cross_book_refs': [], 'canonical_usage': usage,
            'failures_n': len(failures), 'taqrib': None, 'repaired': repaired_kind,
            '_failures': failures, '_teachers': sec['teachers'], '_students': sec['students']}

recovered, hosts_fixed = [], {}
for j in missing_idx:
    mi = mark_info[j]
    end = mark_info[j + 1]['pos'] if j + 1 < len(mark_info) else len(full)
    text = full[mi['pos']:end]
    if len(text) < 200:
        continue
    row = build_row(mi['no'], text, 'swallow')
    if not row['_teachers'] and not row['groups'] and not row['failures_n']:
        continue
    recovered.append(row)
    # host: nearest preceding mark that HAS a row
    for k in range(j - 1, -1, -1):
        hk = (mark_info[k]['no'], mark_info[k]['core'])
        if hk in row_keys:
            host_i = row_keys[hk][0]
            if host_i not in hosts_fixed:
                h_end = mark_info[k + 1]['pos'] if k + 1 < len(mark_info) else len(full)
                h_text = full[mark_info[k]['pos']:h_end]
                if len(h_text) >= 100:
                    new_host = build_row(mark_info[k]['no'], h_text, None)
                    hosts_fixed[host_i] = new_host
            break
print('recovered rows:', len(recovered), '| hosts re-extracted:', len(hosts_fixed))
for r in recovered[:14]:
    print(' +', r['entry'], '| groups', len(r['groups']), '| T/S', r['teachers_n'], r['students_n'], '|', r['header'][:52])

out = []
for i, r in enumerate(rows):
    if i in hosts_fixed:
        nh = hosts_fixed[i]
        keep = {k: r.get(k) for k in ('taqrib', 'taqrib_purged')}
        nh.update({k: v for k, v in keep.items() if v is not None})
        nh['header'] = r.get('header') or nh['header']
        nh['repaired'] = 'swallow_host'
        out.append(nh)
    else:
        out.append(r)
out += recovered
with open('tahdhib_merged_v34.jsonl', 'w', encoding='utf-8') as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump({'recovered': [(r['entry'], r['header'][:60]) for r in recovered],
           'hosts': sorted(hosts_fixed)}, open('swallow_repair_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('v34 rows:', len(out))
