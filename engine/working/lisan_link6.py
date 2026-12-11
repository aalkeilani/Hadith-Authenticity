"""Link Lisan entries to Tahdhib entities (v40e) — v5, evidence-graded.

Lessons from v1-v4 audits: (ism,father) pairs collide heavily in
Lisan's population; teacher-name pairs are too common to corroborate;
dropping أبي conflates distinct nasabs (يحيى بن أبي زكريا vs
يحيى بن زكريا بن يحيى). v5 keeps أبي in cores and uses:
 A) strict prefix match over >=3 core tokens -> accept
 B) score: grandfather agreement +3; death-year agreement (Lisan
    body vs row death candidates) +3; nisba agreement +2;
    nisba CONFLICT (both sides carry nisbas, disjoint) -> veto
 Unique top with score >=3 required. Precision over recall.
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

STOP = {'بن','ابن','ام','مولى','مولاهم','صاحب','الحافظ','الامام'}
AR2 = {'٠':0,'١':1,'٢':2,'٣':3,'٤':4,'٥':5,'٦':6,'٧':7,'٨':8,'٩':9}
def ar_num(s):
    try: return int(''.join(str(AR2[c]) if c in AR2 else c for c in s))
    except Exception: return None

def name_tokens(header, truncate=False):
    h = re.sub(r'\([^)]{0,14}\)', ' ', header or '')
    h = re.sub(r'\[[^\]]{0,30}\]', ' ', h)
    h = re.sub(r'^\s*[٠-٩0-9]+\s*[-–]\s*', '', h)
    h = re.sub(r'^\s*[أ-ي]{1,4}\s*:\s*', '', h)
    if truncate:
        h = re.split(r'\s+عن\s+|\s+روى\s+|\s+حدث\s+', h)[0]
    return [t for t in norm(h).split() if len(t) >= 2]

def core(toks): return [t for t in toks if t not in STOP]

def nisbas(toks, core_toks):
    cs = set(core_toks[:3])
    return {t for t in toks if len(t) >= 4 and t.endswith('ي') and t not in cs
            and t not in ('يحيي','موسي','عيسي')}

DEATH_RE = re.compile(r'(?:مات|توفي|توفى|ماتت)\s+(?:سنة\s+)?([٠-٩\d]{2,3})')
def body_death(body):
    m = DEATH_RE.search(body or '')
    return ar_num(m.group(1)) if m else None

def row_deaths(r):
    out = set()
    d = r.get('death')
    if isinstance(d, int): out.add(d)
    for c in r.get('death_candidates') or []:
        if isinstance(c, int): out.add(c)
        elif isinstance(c, dict):
            for v in c.values():
                if isinstance(v, int): out.add(v)
    return out

def main():
    rows = [json.loads(l) for l in open('tahdhib_merged_v40e.jsonl', encoding='utf-8')]
    ent_core, ent_nis, ent_death, index = [], [], [], defaultdict(list)
    for eid, r in enumerate(rows):
        toks = name_tokens(r.get('header'))
        c = core(toks)
        ent_core.append(c); ent_nis.append(nisbas(toks, c)); ent_death.append(row_deaths(r))
        if len(c) >= 2: index[(c[0], c[1])].append(eid)
    verdicts = [json.loads(l) for l in open('lisan_verdicts.jsonl', encoding='utf-8')]
    entries = {e['idx']: e for e in (json.loads(l) for l in open('lisan_entries.jsonl', encoding='utf-8'))}
    todo = sorted({v['entry_idx'] for v in verdicts})
    out, stats = [], defaultdict(int)
    for idx in todo:
        e = entries[idx]; hdr = e['header_raw']
        toks_all = name_tokens(hdr)
        toks = core(name_tokens(hdr, truncate=True))
        snis = nisbas(toks_all, toks)
        sdeath = body_death(e['body'])
        status, best, score = 'UNMATCHED', None, 0
        if len(toks) >= 2:
            scored = []
            for eid in index.get((toks[0], toks[1]), []):
                et = ent_core[eid]
                if snis and ent_nis[eid] and not (snis & ent_nis[eid]):
                    continue  # nisba conflict veto
                n = min(len(toks), len(et))
                if n >= 3 and toks[:n] == et[:n]:
                    scored.append((99, eid)); continue
                s = 0
                # grandfather signal: void when a kunya token sits in
                # positions 1-2 on either side (agreement on أبي itself
                # is worthless); then require agreement THROUGH the
                # kunya (the token after أبي must also agree).
                KUN = {'ابي','ابو','ابا'}
                if len(toks) >= 3 and len(et) >= 3 and toks[2] == et[2] and toks[2] not in KUN:
                    if (toks[1] in KUN or et[1] in KUN):
                        if len(toks) >= 4 and len(et) >= 4 and toks[3] == et[3]: s += 3
                    else:
                        s += 3
                if sdeath and sdeath in ent_death[eid]: s += 3
                if snis and ent_nis[eid] and (snis & ent_nis[eid]): s += 2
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
    random.seed(41)
    for o in random.sample(linked, min(20, len(linked))):
        print('LINK:', entries[o['entry_idx']]['header_raw'][:48], '->', rows_h[o['entity']][:48])

if __name__ == '__main__': main()
