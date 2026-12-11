#!/usr/bin/env python3
"""Phase 3 Item 1 Step 1B: Q1 TRIGGER 3 (graph neighborhood presence) for the
class-(b) pool. A candidate fires iff his name (nasab match: ism+father,
grandfather non-conflict; exact-core match for fatherless kunya/ism forms)
appears in the raw teachers/students lists of chunks belonging to >=2
distinct backbone dataset rows."""
import json, re, sys, collections
sys.path.insert(0, '.')
import extract13 as ex

def ordered_core(name):
    toks = [w.strip(' ،:') for w in re.split(r'\s+', ex.norm(name or ''))]
    out = []
    for w in toks:
        if len(w) <= 1 or any(c.isdigit() for c in w):
            continue
        w = 'بن' if w == 'ابن' else w
        w = {'أبي': 'أبو', 'أبا': 'أبو'}.get(w, w)
        out.append(w)
    return out

def nasab2(toks):
    if len(toks) < 3:
        return None
    n_ism = 2 if toks[0] in ('عبد', 'أبو', 'أبي', 'أم') else 1
    ism = ' '.join(toks[:n_ism])
    rest = toks[n_ism:]
    idxs = [j for j, t in enumerate(rest) if t in ('بن', 'بنت')]
    father = grandfather = None
    if idxs and idxs[0] <= 1 and idxs[0] + 1 < len(rest):
        father = rest[idxs[0] + 1]
        later = [j for j in idxs if j > idxs[0] + 1]
        if later and later[0] + 1 < len(rest):
            grandfather = rest[later[0] + 1]
    return (ism, father, grandfather)

pool = json.load(open('taqrib_unlinked.json', encoding='utf-8'))
cands = {}
for t in pool:
    core = ordered_core(t['name'])
    if not core:
        continue
    cands[t['no']] = {'name': t['name'], 'core': core, 'ns': nasab2(core)}
by_first = collections.defaultdict(list)
for no, c in cands.items():
    by_first[c['core'][0]].append(no)

rows = [json.loads(l) for l in open('tahdhib_merged_v49e4s.jsonl', encoding='utf-8')]
member_of = {}
for i, r in enumerate(rows):
    for m in (r.get('member_rows') or []):
        if isinstance(m, int):
            member_of[m] = i
chunks = ex.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl')
hits = collections.defaultdict(set)  # taq_no -> dataset rows
for ci, (no_, title, text, fn, x) in enumerate(chunks):
    drow = member_of.get(ci)
    if drow is None:
        continue
    sec = ex.split_sections(text)
    for item in (sec['teachers'] + sec['students']):
        icore = ordered_core(item)
        if not icore:
            continue
        ins = nasab2(icore)
        for no in by_first.get(icore[0], []):
            c = cands[no]
            if c['ns'] and ins:
                a, b = c['ns'], ins
                if a[1] and b[1] and a[0] == b[0] and a[1] == b[1] \
                   and not (a[2] and b[2] and a[2] != b[2]):
                    hits[no].add(drow)
            elif not (c['ns'] and c['ns'][1]):
                if icore[:len(c['core'])] == c['core']:
                    hits[no].add(drow)
out = {str(no): {'name': cands[no]['name'], 'rows': len(rs)}
       for no, rs in hits.items() if len(rs) >= 2}
json.dump(out, open('classb_trigger3.json', 'w'), ensure_ascii=False)
print('class-b pool:', len(pool), '| trigger-3 (>=2 rows) hits:', len(out),
      '| named in >=1 row:', sum(1 for rs in hits.values() if len(rs) >= 1))
