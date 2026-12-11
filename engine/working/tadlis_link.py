#!/usr/bin/env python3
"""Item 9 linker: Tabaqat heads -> v47e entities, link_strict
conventions (kunya preserved, abd-merge, nisba veto, unique
survivor). Prints every decision for manual audit."""
import json, re, unicodedata
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s).strip()
NUMP = re.compile(r'^\s*[٠-٩0-9]+\s*[-–]\s*')
CDP = re.compile(r'^[خمدتسقعهأبج\s]+[:：]\s*')
NISBA = re.compile(r'ي$')
def abd_merge(toks):
    out, i = [], 0
    while i < len(toks):
        if toks[i] == 'عبد' and i + 1 < len(toks) and toks[i + 1] != 'بن':
            out.append('عبد' + toks[i + 1]); i += 2
        elif toks[i] == 'عبيد' and i + 1 < len(toks) and toks[i + 1] == 'الله':
            out.append('عبيدالله'); i += 2
        else:
            out.append(toks[i]); i += 1
    return out
def core_of_header(h):
    t = NUMP.sub('', norm(h)); t = CDP.sub('', t)
    t = re.split(r'[،.(]', t)[0]
    return abd_merge([w for w in t.split() if w not in ('بن', 'ابن')])
def core_of_head(h):
    t = norm(h)
    t = re.split(r'[،.(]', t)[0]
    return abd_merge([w for w in t.split() if w not in ('بن', 'ابن')])
def split_nisba(toks):
    chain, nisb = [], []
    for i, w in enumerate(toks):
        if i >= 2 and NISBA.search(w) and w not in ('النبي',):
            nisb.append(w)
        else:
            chain.append(w)
    return chain, nisb
rows = [json.loads(l) for l in open('tahdhib_merged_v47e_clean.jsonl', encoding='utf-8')]
cores = [core_of_header(r.get('header') or '') for r in rows]
chains = [split_nisba(c) for c in cores]
by_first2 = {}
for i, (ch, nb) in enumerate(chains):
    if len(ch) >= 2: by_first2.setdefault(tuple(ch[:2]), []).append(i)
    if len(ch) >= 1: by_first2.setdefault((ch[0],), []).append(i)
entries = json.load(open('tabaqat_entries.json', encoding='utf-8'))
def lcp(a, b):
    n = 0
    for x, y in zip(a, b):
        if x == y: n += 1
        else: break
    return n
results = []
for e in entries:
    hc = core_of_head(e['head'])
    hch, hnb = split_nisba(hc)
    cands = set(by_first2.get(tuple(hch[:2]), [])) | set(by_first2.get((hch[0],), []))
    scored = []
    for i in cands:
        ch, nb = chains[i]
        p = lcp(hch, ch)
        if p < 2: continue
        # nisba conflict veto: both sides carry nisba, disjoint sets
        if hnb and nb and not (set(hnb) & set(nb)): continue
        kunya_bonus = 1 if (set(hch) & {'ابو', 'أبو'}) and any(w.startswith('ابو') for w in ch) else 0
        scored.append((p, kunya_bonus, i))
    scored.sort(reverse=True)
    best = scored[0] if scored else None
    second = scored[1] if len(scored) > 1 else None
    status, ent = 'UNMATCHED', None
    if best and best[0] >= 3:
        if second and second[0] == best[0] and second[1] == best[1]:
            status = 'AMBIGUOUS'
        else:
            status, ent = 'LINKED', best[2]
    elif best and best[0] == 2:
        status = 'WEAK2'
    results.append({'num': e['num'], 'tier': e['tier'], 'head': e['head'],
                    'status': status, 'entity': ent,
                    'cand': [(s[0], s[2]) for s in scored[:3]]})
json.dump(results, open('tabaqat_links.json', 'w', encoding='utf-8'), ensure_ascii=False)
from collections import Counter
print(Counter(r['status'] for r in results))
for r in results:
    eh = (rows[r['entity']].get('header') or '')[:52] if r['entity'] is not None else ''
    print(f"{r['num']:3d} t{r['tier']} {r['status']:9s} | {r['head'][:46]} -> {eh}")
