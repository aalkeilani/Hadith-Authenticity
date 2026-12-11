#!/usr/bin/env python3
"""Candidate generation for the manual audit: top-5 entity
candidates per Tabaqat head by token overlap + chain prefix."""
import json, re, unicodedata, sys
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s).strip()
NUMP = re.compile(r'^\s*[٠-٩0-9]+\s*[-–]\s*')
CDP = re.compile(r'^[خمدتسقعهأبج\s]+[:：]\s*')
def abd_merge(toks):
    out, i = [], 0
    while i < len(toks):
        if toks[i] == 'عبد' and i + 1 < len(toks) and toks[i + 1] != 'بن':
            out.append('عبد' + toks[i + 1]); i += 2
        elif toks[i] == 'عبيد' and i + 1 < len(toks) and toks[i + 1] == 'الله':
            out.append('عبيدالله'); i += 2
        else: out.append(toks[i]); i += 1
    return out
def header_tokens(h):
    t = NUMP.sub('', norm(h)); t = CDP.sub('', t)
    t = re.split(r'[،.(]', t)[0]
    return abd_merge([w for w in t.split() if w not in ('بن', 'ابن')])
def head_tokens(h):
    return abd_merge([w for w in norm(h).split() if w not in ('بن', 'ابن')])
rows = [json.loads(l) for l in open('tahdhib_merged_v47e_clean.jsonl', encoding='utf-8')]
htoks = [header_tokens(r.get('header') or '') for r in rows]
hsets = [set(t) for t in htoks]
by_tok = {}
for i, s in enumerate(hsets):
    for w in s: by_tok.setdefault(w, []).append(i)
entries = json.load(open('tabaqat_entries.json', encoding='utf-8'))
lo, hi = int(sys.argv[1]), int(sys.argv[2])
for e in entries:
    if not (lo <= e['num'] <= hi): continue
    ht = head_tokens(e['head'])
    cand = {}
    for w in set(ht):
        for i in by_tok.get(w, []): cand[i] = cand.get(i, 0) + 1
    scored = []
    for i, ov in cand.items():
        p = 0
        for x, y in zip(ht, htoks[i]):
            if x == y: p += 1
            else: break
        scored.append((ov + 2 * p, p, ov, i))
    scored.sort(reverse=True)
    print(f"### {e['num']} t{e['tier']} | {e['head']}")
    for s, p, ov, i in scored[:5]:
        print(f"    [{i}] p{p} ov{ov} | {(rows[i].get('header') or '')[:64]}")
