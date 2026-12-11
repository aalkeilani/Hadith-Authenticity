"""Link Lisan entries to Tahdhib entities (v40e backbone) — STRICT.

Rules (precision over recall; Lisan's population is mostly narrators
Tahdhib omits, so a loose scorer crowns wrong namesakes):
- tokenize with عبد-compounds merged (عبد الله -> عبدالله)
- truncate source header at teacher references (عن / روى / حدث)
- candidate core must prefix-match the source core (or vice versa)
  over >=3 compared tokens; exact 2-token cores need a shared
  distinctive token (len>=4) elsewhere in the headers
- unique survivor required, else AMBIGUOUS
Output: lisan_links.jsonl {entry_idx, entity|null, status, score}
"""
import re, json, unicodedata, random
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    for a, b in {'إ':'ا','أ':'ا','آ':'ا','ة':'ه','ى':'ي','ؤ':'و','ئ':'ي'}.items():
        s = s.replace(a, b)
    s = re.sub(r'[^\w\s]', ' ', s)
    s = re.sub(r'عبد\s+(الله|الرحمن|الملك|العزيز|الرحيم|القادر|الوهاب|الحميد|المجيد|السلام|المؤمن|الجبار|الكريم|اللطيف|الخالق|البارئ|المصور|الغفار|القهار|الباسط|الخافض|الرافع|المعز|المذل|السميع|البصير|الحكم|العدل|الخبير|الحليم|العظيم|الغفور|الشكور|العلي|الكبير|الحفيظ|المقيت|الحسيب|الجليل|الرقيب|الواسع|الحكيم|الودود|الباعث|الشهيد|الحق|الوكيل|القوي|المتين|الولي|الحميد)', r'عبد\1', s)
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

def prefix_match(a, b):
    n = min(len(a), len(b))
    return n >= 3 and a[:n] == b[:n]

def main():
    rows = [json.loads(l) for l in open('tahdhib_merged_v40e.jsonl', encoding='utf-8')]
    index = defaultdict(list); ent_core, ent_full = [], []
    for eid, r in enumerate(rows):
        toks = core(name_tokens(r.get('header')))
        ent_core.append(toks); ent_full.append(set(name_tokens(r.get('header'))))
        if len(toks) >= 2: index[(toks[0], toks[1])].append(eid)
    verdicts = [json.loads(l) for l in open('lisan_verdicts.jsonl', encoding='utf-8')]
    entries = {e['idx']: e for e in (json.loads(l) for l in open('lisan_entries.jsonl', encoding='utf-8'))}
    todo = sorted({v['entry_idx'] for v in verdicts})
    out, stats = [], defaultdict(int)
    for idx in todo:
        e = entries[idx]
        toks = core(name_tokens(e['header_raw'], truncate=True))
        src_full = set(name_tokens(e['header_raw']))
        status, best = 'UNMATCHED', None
        if len(toks) >= 2:
            surv = []
            for eid in index.get((toks[0], toks[1]), []):
                et = ent_core[eid]
                if prefix_match(toks, et):
                    surv.append(eid)
                elif len(toks) == 2 and len(et) == 2 and toks == et:
                    shared = {t for t in src_full & ent_full[eid] if len(t) >= 4} - set(toks)
                    if shared: surv.append(eid)
            if len(surv) == 1: status, best = 'LINKED', surv[0]
            elif len(surv) > 1: status = 'AMBIGUOUS'
        stats[status] += 1
        out.append({'entry_idx': idx, 'entity': best, 'status': status, 'score': 0})
    with open('lisan_links.jsonl', 'w', encoding='utf-8') as f:
        for o in out: f.write(json.dumps(o, ensure_ascii=False) + '\n')
    print('verdict-bearing entries:', len(todo))
    for k, v in sorted(stats.items(), key=lambda kv: -kv[1]): print(f'  {v:6d}  {k}')
    rows_h = [r.get('header') or '' for r in rows]
    linked = [o for o in out if o['status'] == 'LINKED']
    random.seed(7)
    for o in random.sample(linked, min(12, len(linked))):
        print('LINK:', entries[o['entry_idx']]['header_raw'][:46], '->', rows_h[o['entity']][:46])

if __name__ == '__main__': main()
