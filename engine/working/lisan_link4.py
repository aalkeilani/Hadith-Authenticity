"""Link Lisan entries to Tahdhib entities (v40e) — corroborated linker.

Accept paths (unique survivor required in both):
 A) strict prefix match of عبد-merged cores over >=3 tokens
 B) (ism, father) match + corroboration score >= 3 from:
    grandfather token agreement +3; a header teacher mention
    (عن X) matching a graph teacher core +3; a header student
    mention (عنه Y) matching an inverted-graph student core +3;
    shared nisba token beyond the name pair +1 (max +2)
Output: lisan_links.jsonl
"""
import re, json, unicodedata, random
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    for a, b in {'إ':'ا','أ':'ا','آ':'ا','ة':'ه','ى':'ي','ؤ':'و','ئ':'ي'}.items():
        s = s.replace(a, b)
    s = re.sub(r'[^\w\s]', ' ', s)
    s = re.sub(r'عبد\s+(الله|الرحمن|الملك|العزيز|الرحيم|القادر|الوهاب|الحميد|المجيد|الكريم|اللطيف)', r'عبد\1', s)
    return s

STOP = {'بن','ابن','ابو','ابا','ابي','ام','مولى','مولاهم','صاحب','الحافظ','الامام'}

def name_tokens(header, truncate=False):
    h = re.sub(r'\([^)]{0,14}\)', ' ', header or '')
    h = re.sub(r'\[[^\]]{0,30}\]', ' ', h)
    h = re.sub(r'^\s*[٠-٩0-9]+\s*[-–]\s*', '', h)
    h = re.sub(r'^\s*[أ-ي]{1,4}\s*:\s*', '', h)
    if truncate:
        h = re.split(r'\s+عن\s+|\s+روى\s+|\s+حدث\s+', h)[0]
    return [t for t in norm(h).split() if len(t) >= 2]

def core(toks): return [t for t in toks if t not in STOP]

def mention_core(header, marker):
    m = re.search(marker + r'\s+([^،.]{2,40})', header or '')
    if not m: return None
    toks = core(name_tokens(m.group(1)))
    return tuple(toks[:2]) if len(toks) >= 2 else None

def main():
    rows = [json.loads(l) for l in open('tahdhib_merged_v40e.jsonl', encoding='utf-8')]
    ent_core, index = [], defaultdict(list)
    for eid, r in enumerate(rows):
        toks = core(name_tokens(r.get('header')))
        ent_core.append(toks)
        if len(toks) >= 2: index[(toks[0], toks[1])].append(eid)
    graph = {}
    for l in open('graph_e3.jsonl', encoding='utf-8'):
        d = json.loads(l); graph[d['row']] = d
    teachers_of, students_of = defaultdict(set), defaultdict(set)
    for eid in range(len(rows)):
        g = graph.get(eid)
        if not g: continue
        for t in g.get('teachers') or []:
            if isinstance(t, int) and 0 <= t < len(rows):
                teachers_of[eid].add(t); students_of[t].add(eid)
    def pair_set(eids):
        out = set()
        for e in eids:
            c = ent_core[e]
            if len(c) >= 2: out.add((c[0], c[1]))
        return out
    verdicts = [json.loads(l) for l in open('lisan_verdicts.jsonl', encoding='utf-8')]
    entries = {e['idx']: e for e in (json.loads(l) for l in open('lisan_entries.jsonl', encoding='utf-8'))}
    todo = sorted({v['entry_idx'] for v in verdicts})
    out, stats = [], defaultdict(int)
    for idx in todo:
        e = entries[idx]; hdr = e['header_raw']
        toks = core(name_tokens(hdr, truncate=True))
        status, best, score = 'UNMATCHED', None, 0
        if len(toks) >= 2:
            tm = mention_core(hdr, 'عن'); sm = mention_core(hdr, 'عنه')
            scored = []
            for eid in index.get((toks[0], toks[1]), []):
                et = ent_core[eid]
                n = min(len(toks), len(et))
                if n >= 3 and toks[:n] == et[:n]:
                    scored.append((99, eid)); continue
                s = 0
                if len(toks) >= 3 and len(et) >= 3 and toks[2] == et[2]: s += 3
                if tm and tm in pair_set(teachers_of[eid]): s += 3
                if sm and sm in pair_set(students_of[eid]): s += 3
                extra = (set(toks[2:]) & set(et[2:]))
                s += min(2, len(extra))
                if s >= 3: scored.append((s, eid))
            if scored:
                scored.sort(reverse=True)
                top = scored[0][0]
                tops = [eid for s, eid in scored if s == top]
                if len(tops) == 1: status, best, score = 'LINKED', tops[0], top
                else: status = 'AMBIGUOUS'
        stats[status] += 1
        out.append({'entry_idx': idx, 'entity': best, 'status': status, 'score': score})
    with open('lisan_links.jsonl', 'w', encoding='utf-8') as f:
        for o in out: f.write(json.dumps(o, ensure_ascii=False) + '\n')
    print('verdict-bearing entries:', len(todo))
    for k, v in sorted(stats.items(), key=lambda kv: -kv[1]): print(f'  {v:6d}  {k}')
    rows_h = [r.get('header') or '' for r in rows]
    linked = [o for o in out if o['status'] == 'LINKED']
    random.seed(11)
    for o in random.sample(linked, min(14, len(linked))):
        print('LINK:', entries[o['entry_idx']]['header_raw'][:46], '->', rows_h[o['entity']][:46])

if __name__ == '__main__': main()
