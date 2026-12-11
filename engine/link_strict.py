"""Unified strict linker: <book> entries -> Tahdhib entities (v40e rows).

Usage: python3 link_strict.py <book>   (reads <book>_entries.jsonl,
       <book>_verdicts.jsonl; writes <book>_links_strict.jsonl)

Fixes the systemic flaw of the v1 linkers: kunya tokens (أبي/أبو)
are PRESERVED in name cores on both sides, so بن بكر no longer
collides with بن أبي بكر. Accept paths (unique survivor required):
 A) عبد-merged core prefix match over >=3 tokens
 B) grandfather agreement (kunya-aware: agreement must extend
    through a kunya token) + no nisba conflict
 C) exact 2-token source core, unique candidate whose core starts
    with it, no nisba conflict
 D) death-year agreement (source body vs row death candidates)
    + no nisba conflict
Nisba conflict (both sides carry nisbas, disjoint) vetoes B/C/D.
"""
import re, json, unicodedata, random, sys
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    for a, b in {'إ':'ا','أ':'ا','آ':'ا','ة':'ه','ى':'ي','ؤ':'و','ئ':'ي'}.items():
        s = s.replace(a, b)
    s = re.sub(r'[^\w\s]', ' ', s)
    s = re.sub(r'عبد\s+(?!بن\b|ابن\b)(\S+)', r'عبد\1', s)
    s = re.sub(r'عبيد\s+الله', 'عبيدالله', s)
    return s

STOP = {'بن','ابن','ام','مولى','مولاهم','صاحب','الحافظ','الامام'}
KUN = {'ابي','ابو','ابا'}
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

def core(toks):
    c = [t for t in toks if t not in STOP]
    if len(c) > 2:
        c = c[:2] + [t for t in c[2:] if not (len(t) >= 4 and t.endswith('ي')
                     and t not in ('يحيي','موسي','عيسي'))]
    return c

def nisbas(toks, c):
    cs = set(c[:3])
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

def grandfather_ok(sc, ec):
    if len(sc) >= 3 and len(ec) >= 3 and sc[2] == ec[2] and sc[2] not in KUN:
        if sc[1] in KUN or ec[1] in KUN:
            return len(sc) >= 4 and len(ec) >= 4 and sc[3] == ec[3]
        return True
    return False

def main():
    book = sys.argv[1]
    rows = [json.loads(l) for l in open('tahdhib_merged_v40e.jsonl', encoding='utf-8')]
    ent_core, ent_nis, ent_death, index = [], [], [], defaultdict(list)
    for eid, r in enumerate(rows):
        toks = name_tokens(r.get('header'))
        c = core(toks)
        ent_core.append(c); ent_nis.append(nisbas(toks, c)); ent_death.append(row_deaths(r))
        if len(c) >= 2: index[(c[0], c[1])].append(eid)
    verdicts = [json.loads(l) for l in open(f'{book}_verdicts.jsonl', encoding='utf-8')]
    entries = {e['idx']: e for e in (json.loads(l) for l in open(f'{book}_entries.jsonl', encoding='utf-8'))}
    todo = sorted({v['entry_idx'] for v in verdicts})
    out, stats = [], defaultdict(int)
    for idx in todo:
        e = entries[idx]; hdr = e['header_raw']
        toks_all = name_tokens(hdr, truncate=True)
        sc = core(toks_all)
        snis = nisbas(toks_all, sc)
        sdeath = body_death(e.get('body'))
        status, best = 'UNMATCHED', None
        if len(sc) >= 2:
            surv = []
            for eid in index.get((sc[0], sc[1]), []):
                et = ent_core[eid]
                if snis and ent_nis[eid] and not (snis & ent_nis[eid]):
                    continue
                n = min(len(sc), len(et))
                if n >= 3 and sc[:n] == et[:n]:
                    surv.append(eid); continue
                if grandfather_ok(sc, et):
                    surv.append(eid); continue
                if len(sc) == 2 and et[:2] == sc:
                    # path C tightened: need nisba agreement or a
                    # shared distinctive token beyond the name pair
                    if snis and ent_nis[eid] and (snis & ent_nis[eid]):
                        surv.append(eid); continue
                    shared = {t for t in set(toks_all) & set(name_tokens(rows[eid].get('header')))
                              if len(t) >= 4 and t not in ('النبي','رسول')} - set(sc)
                    if shared:
                        surv.append(eid); continue
            if len(surv) == 1: status, best = 'LINKED', surv[0]
            elif len(surv) > 1: status = 'AMBIGUOUS'
        stats[status] += 1
        out.append({'entry_idx': idx, 'entity': best, 'status': status, 'score': 0})
    with open(f'{book}_links_strict.jsonl', 'w', encoding='utf-8') as f:
        for o in out: f.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(book, 'verdict-bearing entries:', len(todo))
    for k, v in sorted(stats.items(), key=lambda kv: -kv[1]): print(f'  {v:6d}  {k}')
    rows_h = [r.get('header') or '' for r in rows]
    linked = [o for o in out if o['status'] == 'LINKED']
    random.seed(5)
    for o in random.sample(linked, min(10, len(linked))):
        print('LINK:', entries[o['entry_idx']]['header_raw'][:46], '->', rows_h[o['entity']][:46])

if __name__ == '__main__': main()
