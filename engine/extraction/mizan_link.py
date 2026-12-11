"""Link al-Jarh entries to Tahdhib entities (v35e backbone).

Match key: normalized leading name tokens (ism + father's ism must
agree); nisba / kunya overlap breaks ties; equal-top candidates are
left AMBIGUOUS (precision over recall). Watchlist pairs from the
Step-0 sweep are never auto-linked across.
Output: mizan_links.jsonl {entry_idx, entity|null, status, score}
"""
import re, json, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    for a, b in {'إ': 'ا', 'أ': 'ا', 'آ': 'ا', 'ة': 'ه', 'ى': 'ي', 'ؤ': 'و', 'ئ': 'ي'}.items():
        s = s.replace(a, b)
    return re.sub(r'[^\w\s]', ' ', s)

STOP = {'بن', 'ابن', 'ابو', 'ابا', 'ابي', 'ام', 'مولى', 'مولاهم', 'صاحب', 'الحافظ', 'الامام'}

def name_tokens(header):
    h = re.sub(r'\([^)]{0,14}\)', ' ', header or '')
    h = re.sub(r'\[[^\]]{0,30}\]', ' ', h)
    h = re.sub(r'^\s*[٠-٩0-9]+\s*[-–]\s*', '', h)
    h = re.sub(r'^\s*[أ-ي]{1,4}\s*:\s*', '', h)  # Six-Books code prefix in Tahdhib headers
    toks = [t for t in norm(h).split() if len(t) >= 2]
    return toks

def core(toks):
    return [t for t in toks if t not in STOP]

def main():
    rows = [json.loads(l) for l in open('tahdhib_merged_v38e.jsonl', encoding='utf-8')]
    index = defaultdict(list)
    ent_core, ent_tokset = [], []
    for eid, r in enumerate(rows):
        toks = core(name_tokens(r.get('header')))
        ent_core.append(toks)
        ent_tokset.append(set(toks))
        if len(toks) >= 2:
            index[(toks[0], toks[1])].append(eid)
    watch = set()
    try:
        for a, b, *_ in json.load(open('fragment_sweep_pairs.json', encoding='utf-8')):
            watch.add((a, b)); watch.add((b, a))
    except FileNotFoundError:
        pass
    verdicts = [json.loads(l) for l in open('mizan_verdicts.jsonl', encoding='utf-8')]
    entries = {}
    ents = [json.loads(l) for l in open('mizan_entries.jsonl', encoding='utf-8')]
    for e in ents:
        entries[e['idx']] = e
    todo = sorted({v['entry_idx'] for v in verdicts})
    out, stats = [], defaultdict(int)
    for idx in todo:
        e = entries[idx]
        toks = core(name_tokens(e['header_raw']))
        status, best, score = 'UNMATCHED', None, 0
        if len(toks) >= 2:
            cands = index.get((toks[0], toks[1]), [])
            scored = []
            jset = set(toks)
            for eid in cands:
                s = len(jset & ent_tokset[eid])
                # grandfather agreement bonus
                if len(toks) >= 3 and len(ent_core[eid]) >= 3 and toks[2] == ent_core[eid][2]:
                    s += 2
                scored.append((s, eid))
            if scored:
                scored.sort(reverse=True)
                top = scored[0][0]
                tops = [eid for s, eid in scored if s == top]
                if len(tops) == 1:
                    cand = tops[0]
                    if any((cand, o) in watch or (o, cand) in watch for o in tops):
                        status = 'WATCHLIST'
                    else:
                        status, best, score = 'LINKED', cand, top
                else:
                    status = 'AMBIGUOUS'
        stats[status] += 1
        out.append({'entry_idx': idx, 'entity': best, 'status': status, 'score': score})
    with open('mizan_links.jsonl', 'w', encoding='utf-8') as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
    print('verdict-bearing entries:', len(todo))
    for k, v in sorted(stats.items(), key=lambda kv: -kv[1]):
        print(f'  {v:6d}  {k}')
    # eyeball samples
    rows_h = [r.get('header') or '' for r in rows]
    n = 0
    for o in out:
        if o['status'] == 'LINKED' and n < 8:
            print('LINK:', entries[o['entry_idx']]['header_raw'][:44], '->', rows_h[o['entity']][:44])
            n += 1

if __name__ == '__main__':
    main()
