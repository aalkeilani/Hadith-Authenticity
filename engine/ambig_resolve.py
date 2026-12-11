"""Rank 3: resolve the strict linker's AMBIGUOUS entries with neighborhood
evidence (the entry's own روى عن/روى عنه names binding into exactly one
candidate's graph neighborhood). Non-decisive cases stay ambiguous."""
import json, re
from collections import Counter
from daraq_bind import _bind_inner, bind, rows, graph

BOOKS = ('jarh', 'mizan', 'kamil', 'lisan', 'tarikh', 'majruhin', 'uqayli')
resolved, unresolved = [], []
for book in BOOKS:
    links = [json.loads(l) for l in open(f'{book}_links_strict.jsonl', encoding='utf-8')]
    entries = [json.loads(l) for l in open(f'{book}_entries.jsonl', encoding='utf-8')]
    by_idx = {e.get('idx', i): e for i, e in enumerate(entries)}
    for lk in links:
        if lk.get('status') != 'AMBIGUOUS': continue
        e = by_idx.get(lk['entry_idx'])
        if e is None: continue
        hdr = (e.get('header_raw') or e.get('header') or '')
        _, _, top = _bind_inner(hdr.split('،')[0])
        cands = [i for _, i in top]
        if lk.get('entity') is not None and lk['entity'] not in cands: cands.append(lk['entity'])
        body = e.get('body') or ''
        names = []
        for m in re.finditer(r'(?:روى عن|روي عن|حدث عن|روى عنه|روي عنه|حدث عنه)[:\s]*([^.؛\n]{4,120})', body[:1500]):
            for nm in re.split(r'[،,و]\s*', m.group(1)):
                nm = nm.strip()
                if 3 < len(nm) < 40: names.append(nm)
        hits = Counter()
        for nm in names[:14]:
            got, _, _ = bind(nm)
            if got is None: continue
            for c in cands:
                g = graph.get(c, {})
                if got in g.get('teachers', []) or got in g.get('students', []):
                    hits[c] += 1
        ranked = hits.most_common()
        if ranked and (len(ranked) == 1 or ranked[0][1] >= ranked[1][1] + 1) and ranked[0][1] >= 2:
            resolved.append({'book': book, 'entry_idx': lk['entry_idx'], 'entity': ranked[0][0],
                             'evidence_hits': ranked[0][1], 'header': hdr[:60]})
        else:
            unresolved.append({'book': book, 'entry_idx': lk['entry_idx'], 'header': hdr[:60],
                               'hits': dict(hits), 'candidates': cands})
print('resolved:', len(resolved), '| unresolved:', len(unresolved))
for r in resolved: print(' *', r['book'], r['entry_idx'], '->', r['entity'], f"(hits {r['evidence_hits']})", r['header'][:40])
json.dump({'resolved': resolved, 'unresolved': unresolved}, open('ambig_resolution.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
