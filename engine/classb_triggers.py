#!/usr/bin/env python3
"""Phase 3 Item 1 Step 1B prep: Q1 trigger measurement for the class-(b) pool
(Taqrib entries with no Tahdhib backbone row; taqrib_unlinked.json).
TRIGGER 2 (verdict presence): the narrator's name strictly matches (nasab:
ism+father, grandfather non-conflict) the header of a verdict in a cross-book
pool whose strict link is UNMATCHED — i.e. a real verdict exists that only
lacks a backbone row. Pools: jarh, mizan, kamil, uqayli, lisan, tarikh,
majruhin (strict link files). Triggers 1 (chain presence) and 3 (graph
neighborhood) are measured inside the 1B build itself."""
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

def match(a, b):
    if not a or not b or not a[1] or not b[1]:
        return False
    if a[0] != b[0] or a[1] != b[1]:
        return False
    if a[2] and b[2] and a[2] != b[2]:
        return False
    return True

POOLS = {'jarh': ('jarh_verdicts.jsonl', 'jarh_links_strict.jsonl'),
         'mizan': ('mizan_verdicts.jsonl', 'mizan_links_strict.jsonl'),
         'kamil': ('kamil_verdicts.jsonl', 'kamil_links_strict.jsonl'),
         'uqayli': ('uqayli_verdicts.jsonl', 'uqayli_links_strict.jsonl'),
         'lisan': ('lisan_verdicts.jsonl', 'lisan_links_clean.jsonl'),
         'tarikh': ('tarikh_verdicts.jsonl', 'tarikh_links_strict.jsonl'),
         'majruhin': ('majruhin_verdicts.jsonl', 'majruhin_links_strict.jsonl')}
unmatched_names = []  # (pool, entry_idx, nasab, header)
for pool, (vf, lf) in POOLS.items():
    try:
        links = {json.loads(l)['entry_idx']: json.loads(l) for l in open(lf, encoding='utf-8')}
        verdicts = [json.loads(l) for l in open(vf, encoding='utf-8')]
    except FileNotFoundError as e:
        print('pool skipped:', pool, e.filename)
        continue
    n_un = 0
    for v in verdicts:
        lk = links.get(v['entry_idx'])
        if lk is not None and lk.get('entity') is not None:
            continue
        ns = nasab2(ordered_core(v.get('header_raw') or ''))
        if ns and ns[1]:
            unmatched_names.append((pool, v['entry_idx'], ns, (v.get('header_raw') or '')[:50]))
            n_un += 1
    print(pool, ': unmatched verdict names indexed:', n_un)
by_first = collections.defaultdict(list)
for rec in unmatched_names:
    by_first[rec[2][0].split()[0]].append(rec)

pool_entries = json.load(open('taqrib_unlinked.json', encoding='utf-8'))
hits = {}
for t in pool_entries:
    ns = nasab2(ordered_core(t['name']))
    if not ns or not ns[1]:
        continue
    found = []
    for (pool, eidx, vns, hdr) in by_first.get(ns[0].split()[0], []):
        if match(ns, vns):
            found.append({'pool': pool, 'entry_idx': eidx, 'header': hdr})
    if found:
        hits[str(t['no'])] = {'name': t['name'], 'tabaqa': t['tabaqa'], 'death': t['death'],
                              'grade_raw': t['grade_raw'], 'hits': found}
json.dump(hits, open('classb_trigger2.json', 'w'), ensure_ascii=False)
print('class-b pool:', len(pool_entries), '| trigger-2 (verdict presence) hits:', len(hits))
