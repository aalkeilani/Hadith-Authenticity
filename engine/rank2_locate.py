"""Rank 2: locate the 5 Tabaqat hubs' Tahdhib entries in the E.norm assembly,
slice them, Stage-1 extract, and scan for host absorption (hub phrases found
inside other rows' groups)."""
import json, re, sys
sys.path.insert(0, '.')
import extract12 as E
import extract13 as X

pages = []
for line in open('tahdhib_pages.jsonl', encoding='utf-8'):
    if line.strip(): pages.append(json.loads(line))
pages.sort(key=lambda p: p.get('sequence_num', 0))
full = '\n'.join(E.norm(p.get('body', '')) for p in pages)
TR = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ة': 'ه', 'ى': 'ي', 'ؤ': 'و', 'ئ': 'ي'})
srch = full.translate(TR)
HDR = re.compile(r'(?:^|\n)\s*([٠-٩0-9]{3,4})\s*-\s*')
marks = sorted(m.start() for m in HDR.finditer(full))
rows33 = [json.loads(l) for l in open('tahdhib_merged_v33f.jsonl', encoding='utf-8')]

def start_of(pat):
    i = srch.find(pat)
    if i < 0: return None
    pre = full[max(0, i-40):i]
    mm = re.search(r'([٠-٩0-9]{3,4})\s*-\s*[^\n]{0,25}$', pre)
    return i - (len(pre) - mm.start()) if mm else i

def end_of(start, neighborhood_rows):
    cands = [m for m in marks if m > start + 300]
    end = cands[0] if cands else len(full)
    for r in neighborhood_rows:
        h = (r.get('header') or '').translate(TR)
        # distinctive header probe: chars 5..45 of the normalized header
        probe = re.sub(r'^[٠-٩0-9\s\-:]+', '', h)[:38].strip()
        if len(probe) < 12: continue
        j = srch.find(probe, start + 300)
        if 0 <= j < end: end = j
    return end

HUBS = [
    ('sakhtiyani', 'ايوب بن ابي تميمه، واسمه كيسان', rows33[600:645], '605'),
    ('jubayr', 'جبير بن نفير بن مالك', [r for r in rows33 if (r.get('entry') or '').isdigit() and 870 <= int(r['entry']) <= 945], '905'),
    ('hajjaj', 'حجاج بن ارطاه بن ثور', [r for r in rows33 if (r.get('entry') or '').isdigit() and 1075 <= int(r['entry']) <= 1160], '1112'),
    ('yazid', 'يزيد بن ابي زياد القرشي', [r for r in rows33 if (r.get('entry') or '').isdigit() and 6950 <= int(r['entry']) <= 7030], '6991'),
]
out = {}
for key, pat, neigh, entry_no in HUBS:
    s = start_of(pat)
    if s is None:
        print(key, 'START NOT FOUND'); continue
    e = end_of(s, neigh)
    text = full[s:e]
    sec, tuples, comps, sama, failures, bio, usage = X.extract_entry(text)
    groups = X.pool(tuples)
    death, birth, dcands = X.extract_dates(text)
    print(f'== {key} entry {entry_no}: slice [{s}:{e}] len {len(text)} | teachers {len(sec["teachers"])} students {len(sec["students"])} | groups {len(groups)} | death {death}')
    print('   header:', sec['header'][:110])
    for g in groups[:8]:
        print('   group:', g.get('critic'), '|', (g.get('phrases') or [''])[:2])
    out[key] = {'entry': entry_no, 'start': s, 'end': e, 'text': text,
                'header': sec['header'][:240], 'teachers': sec['teachers'],
                'students': sec['students'], 'groups': groups,
                'comparatives': comps, 'sama_notes': sama, 'death': death,
                'birth': birth, 'death_candidates': dcands,
                'failures_n': len(failures)}
    # absorption scan: hub phrase strings inside other rows' groups
    hub_phrases = set()
    for g in groups:
        for p in g.get('phrases', []): hub_phrases.add(p)
    hits = []
    for idx, r in enumerate(rows33):
        for g in r.get('groups', []):
            shared = hub_phrases & set(g.get('phrases', []))
            if shared: hits.append((idx, r.get('entry'), g.get('critic'), sorted(shared)[:2]))
    print('   absorption hits:', hits[:10], f'({len(hits)} total)')
json.dump(out, open('rank2_hub_slices.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('saved rank2_hub_slices.json')
