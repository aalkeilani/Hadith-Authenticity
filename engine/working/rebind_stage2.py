#!/usr/bin/env python3
"""Position-based Stage-2 rebinding v2: locate each Stage-2 segment in the
book text; accept the position-derived row ONLY when it is a namesake of the
segment's entry string (same printed number, different row) or the same row —
the defect scope. Everything else keeps the old attachment, flagged.
"""
import json, re, glob, unicodedata, bisect
from collections import Counter

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
book = norm(' '.join(p.get('body', '') for p in pages))
print('book chars:', len(book))

rows = [json.loads(l) for l in open('tahdhib_merged_v31.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
def header_key(h):
    h = norm(h)
    h = re.sub(r'^[\d\s٠-٩\-–:،.]*', '', h)
    h = CD.sub('', h).strip()
    h = re.split(r'[،(]', h)[0].strip()
    return h
ordered = []
for i, r in enumerate(rows):
    key = header_key(r.get('header') or '')
    if len(key) < 8:
        continue
    pos = book.find(key[:30])
    if pos >= 0:
        ordered.append((pos, i))
ordered.sort()
print(f'row headers located: {len(ordered)}/{len(rows)}')
starts = [p for p, _ in ordered]
def row_at(pos):
    j = bisect.bisect_right(starts, pos) - 1
    return ordered[j][1] if j >= 0 else None

first_row = {}
for i, r in enumerate(rows):
    first_row.setdefault(str(r.get('entry')), i)

def locate(seg):
    for a, b in ((0, 50), (80, 130), (160, 210)):
        chunk = seg[a:b]
        if len(chunk) >= 20:
            pos = book.find(chunk)
            if pos >= 0:
                return row_at(pos)
    return None

moved = Counter()
out = []
for wave, pat in (('w1', 'stage2_results/shard_*_results.jsonl'), ('w2', 'stage2_wave2_results/shard_*_results.jsonl')):
    for rp in sorted(glob.glob(pat)):
        shard = rp.split('/')[-1].replace('_results', '')
        ip = ('stage2_shards/' + shard) if wave == 'w1' else ('stage2_wave2_shards/' + shard)
        inputs = [json.loads(l) for l in open(ip, encoding='utf-8')]
        results = [json.loads(l) for l in open(rp, encoding='utf-8')]
        assert len(inputs) == len(results)
        for inp, res in zip(inputs, results):
            entry = str(res.get('entry', ''))
            old_uid = first_row.get(entry)
            seg = norm(inp.get('seg', ''))
            cand = locate(seg) if len(seg) >= 25 else None
            verified = cand is not None and str(rows[cand].get('entry')) == entry
            if res.get('class') == 'SCOPED_VERDICT':
                if verified and cand != old_uid:
                    moved['verdict_MOVED'] += 1
                elif verified:
                    moved['verdict_same_verified'] += 1
                else:
                    moved['verdict_unverified'] += 1
            final_uid = cand if verified else old_uid
            out.append({'row_uid': final_uid, 'old_row_uid': old_uid, 'entry': entry,
                        'verified': bool(verified), 'wave': wave, 'result': res})
print('verdict movements:', dict(moved))
with open('stage2_rebound.jsonl', 'w', encoding='utf-8') as f:
    for o in out:
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
print('stage2_rebound.jsonl written:', len(out))
