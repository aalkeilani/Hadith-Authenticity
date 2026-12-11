#!/usr/bin/env python3
"""Phase-3 Item 1 census v4: definitive entry-number census of Tahdhib al-Kamal.

Instrument:
- Assembly (c): '\\n'.join(extract13.norm(body)) over tahdhib_pages sorted by
  sequence_num (len must be 13,337,945). Chunk texts from load_book_hybrid are
  contiguous substrings of this assembly, so chunk spans are located by
  sequential search.
- Header candidates: line-start (1-4 digit number) + '-' + optional sigla +
  name head, scanned over the whole assembly.
- A chunk's OWN header = first candidate at/near its start. Any further
  candidate strictly inside the chunk span = a SWALLOWED entry (class a).
- Main stream = longest increasing run of chunk-own numbers. Numbers in its
  range with no candidate anywhere in the main chunk range = class (b)
  absence candidates.
Outputs census4.json.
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
assert len(asm) == 13337945, f'assembly len {len(asm)} != 13337945'
print('assembly (c) ok, len', len(asm))

chunks = ex.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl')
print('chunks:', len(chunks))

# --- locate chunk spans by sequential search ---
# NOTE: header_offset() can anchor a chunk INSIDE the previous entry's tail
# (known mis-anchor class), so chunk order in the text is NOT monotone.
# Locate each chunk independently with a global find of its text head, then
# validate the anchor against the chunk's own header number where known.
spans = []          # [start, end] per chunk index; None if not found
notfound = []
ambig = []
for ci, (no, title, text, fn, x) in enumerate(chunks):
    start = -1
    for probe_len in (120, 60, 40):
        probe = text[:probe_len]
        if not probe:
            break
        j = asm.find(probe)
        if j >= 0:
            # check for a second occurrence -> ambiguous anchor
            if asm.find(probe, j + 1) >= 0:
                ambig.append(ci)
            start = j
            break
    if start < 0:
        notfound.append(ci)
        spans.append(None)
        continue
    spans.append([start, start + len(text)])
print('chunk spans located:', len(chunks) - len(notfound), '| NOT found:', notfound[:20])
print('ambiguous anchors (probe occurs >1x):', len(ambig), ambig[:10])
# chunk end = min(own start + len(text), next chunk start after this one in TEXT order)
order = sorted((spans[ci][0], ci) for ci in range(len(chunks)) if spans[ci] is not None)
for k, (s0, ci) in enumerate(order):
    nxt = order[k + 1][0] if k + 1 < len(order) else len(asm)
    spans[ci][1] = min(spans[ci][0] + len(chunks[ci][2]), nxt)

# --- header candidates over the whole assembly ---
HDRX = re.compile(r'(?:^|\n)\s*([٠-٩0-9]{1,4})\s*-\s*([^\n]{4,60})')
cands = []
for m in HDRX.finditer(asm):
    # off = position of the number itself (m.start() points at the preceding
    # newline, which sits 1 char BEFORE a chunk that starts at its header)
    cands.append({'off': m.start(1), 'num': int(m.group(1).translate(ex.AR2EN)),
                  'name': m.group(2).strip()})
print('header candidates total:', len(cands))

# --- assign candidates to chunks ---
import bisect
starts = [spans[ci][0] if spans[ci] else -1 for ci in range(len(chunks))]
valid = [(s, ci) for ci, s in enumerate(starts) if s >= 0]
valid.sort()
vstarts = [s for s, _ in valid]

def chunk_at(off):
    k = bisect.bisect_right(vstarts, off) - 1
    if k < 0:
        return None
    return valid[k][1]

own = {}            # chunk idx -> candidate (its own header = FIRST candidate in span)
swallowed = []      # any later candidate inside the same chunk span
for c in cands:     # cands are in offset order (finditer)
    ci = chunk_at(c['off'])
    if ci is None or spans[ci] is None:
        continue
    if ci not in own:
        own[ci] = c
    else:
        swallowed.append({**c, 'host_chunk': ci})
print('chunks with own header candidate:', len(own))
print('swallowed candidates (in-chunk, not own header):', len(swallowed))

# --- main stream: anchored greedy chain from the body start ---
# The names body starts at the first chunk (idx >= 30) whose own number is 1.
# Extend greedily: next chain chunk = next chunk in order whose own number is
# greater than the last chain number (tolerance: skip noisy chunks freely).
start_ci = next(ci for ci in sorted(own) if ci >= 30 and own[ci]['num'] == 1)
chain = [start_ci]
last_num = 1
for ci in range(start_ci + 1, len(chunks)):
    if ci in own and own[ci]['num'] > last_num:
        chain.append(ci)
        last_num = own[ci]['num']
        if last_num > 8700:      # body numbers end ~8798; kunya stream restarts low
            break
main_chunks = chain
lo_num, hi_num = 1, last_num
print(f'main chain: {len(chain)} chunks, chunk idx {chain[0]}..{chain[-1]}, numbers 1..{hi_num}')

main_end_chunk = chain[-1]
# numbers attested anywhere within the main chunk-index range
attested = {}
for c in cands:
    ci = chunk_at(c['off'])
    if ci is not None and main_chunks[0] <= ci <= main_end_chunk:
        attested.setdefault(c['num'], []).append({'chunk': ci, 'off': c['off'], 'name': c['name'],
                                                   'own': own.get(ci) is c})
in_range = {n: v for n, v in attested.items() if lo_num <= n <= hi_num}
gaps_b = [n for n in range(lo_num, hi_num + 1) if n not in in_range]
# swallowed candidates in body range whose tail (to next candidate / chunk end)
# is biography-shaped (>=150 chars) = real swallowed-entry candidates
cand_offs = sorted(c['off'] for c in cands)
swallowed_main = []
for s in swallowed:
    if not (main_chunks[0] <= s['host_chunk'] <= main_end_chunk and lo_num <= s['num'] <= hi_num):
        continue
    k = bisect.bisect_right(cand_offs, s['off'])
    nxt = cand_offs[k] if k < len(cand_offs) else len(asm)
    s = {**s, 'tail_len': nxt - s['off']}
    swallowed_main.append(s)
swallowed_bio = [s for s in swallowed_main if s['tail_len'] >= 150]
print('class (b) absence candidates in main range:', len(gaps_b))
print('swallowed in main range:', len(swallowed_main), '| biography-shaped tail >=150:', len(swallowed_bio))

# chunks whose own header the OLD extractor missed (no extract13 'no' but HDRX own candidate)
old_missed = [ci for ci in own if not chunks[ci][0]]
print('chunks with HDRX own header but extract13 found no number:', len(old_missed))

json.dump({'notfound_chunks': notfound,
           'own': {str(ci): own[ci] for ci in own},
           'swallowed': swallowed,
           'main_stream': {'chunks': main_chunks, 'lo': lo_num, 'hi': hi_num},
           'gaps_b_main': gaps_b,
           'swallowed_main': swallowed_main,
           'swallowed_bio': swallowed_bio,
           'old_missed_chunks': old_missed},
          open('census4.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('saved census4.json')
print('first 40 class-(b):', gaps_b[:40])
print('first 15 biography-shaped swallowed:')
for s in swallowed_bio[:15]:
    print('  num', s['num'], '| host chunk', s['host_chunk'], '| tail', s['tail_len'], '| name:', s['name'][:48])
