#!/usr/bin/env python3
"""Item 6b: additions-only re-bind of graph_e3's unbound list names.
Full-header candidate index (the round-73 fix), original scoring
shape, conservative margin rule. Output: graph_e5.jsonl."""
import json, re, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v45e_clean.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def hcore(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'يروي عن|روي عن|روى عن|روي حديثه|روى حديثه', h)[0]
    return re.split(r'[،(]', h)[0].strip()
def hfull(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'يروي عن|روي عن|روى عن', h)[0]
cores = [hcore(r.get('header') or '') for r in rows]
fulls = [hfull(r.get('header') or '') for r in rows]
def tokset(x):
    return {t.strip('.,؛:') for t in x.split() if t.strip('.,؛:')}
tok2ent = defaultdict(set); core_toks = []; full_toks = []
POINTER = [i for i, r in enumerate(rows)
           if 'تقدم' in fulls[i] and 'هو' in fulls[i] and not r.get('groups')]
POINTER_SET = set(POINTER)
for i, c in enumerate(cores):
    ct = tokset(c); core_toks.append(ct)
    ft = tokset(fulls[i]); full_toks.append(ft)
    if i in POINTER_SET: continue  # index/cross-reference signposts
    for t in ft: tok2ent[t].add(i)
def era_of(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    if d: return sorted(d)[len(d) // 2]
    dd = r.get('death')
    if isinstance(dd, list) and dd: return dd[0]
    if isinstance(dd, int): return dd
    return None
ERAS = [era_of(r) for r in rows]
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال'}
CODE = re.compile(r'\([^)]*\)')
def clean_name(n):
    n = CODE.sub('', n or '')
    n = n.strip().lstrip(':').strip()
    n = re.sub(r'\s+', ' ', n)
    return n

def bind2(name, owner, role):
    toks = {t.strip('.,؛:') for t in norm(name).split() if t not in STOP and t.strip('.,؛:')}
    if not toks: return None
    cand = set()
    for t in toks: cand |= tok2ent.get(t, set())
    if len(toks) == 1:
        x = next(iter(toks))
        cand = {ci for ci in cand if not (lambda ct: len(ct) >= 2 and ct[0] in ('ابو', 'ام', 'ابن') and ct[1] == x)(cores[ci].split())}
    oe = ERAS[owner]
    scored = []
    for ci in cand:
        if ci == owner: continue
        ft = full_toks[ci] - STOP
        inter = len(toks & ft)
        if inter < min(2, len(toks)): continue
        s = inter / max(len(toks), 1)
        if toks <= core_toks[ci] or (core_toks[ci] - STOP) <= toks: s += 0.5
        elif toks <= ft: s += 0.25
        ce = ERAS[ci]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75: s += 0.4
            elif gap < -60 or gap > 110: s -= 0.8
        scored.append((s, ci))
    if not scored: return None
    scored.sort(reverse=True)
    best_s, best = scored[0]
    second = scored[1][0] if len(scored) > 1 else 0.0
    if (best_s >= 0.9 and best_s - second >= 0.25) or (best_s >= 0.75 and best_s - second >= 0.35):
        return best
    return None

G = {}
for l in open('graph_e3.jsonl', encoding='utf-8'):
    g = json.loads(l); G[g['row']] = g
added_t = added_s = attempted = 0
for e, g in G.items():
    tset = set(g.get('teachers', [])); sset = set(g.get('students', []))
    for n in g.get('teacher_names', []):
        attempted += 1
        b = bind2(clean_name(n), e, 'teacher')
        if b is not None and b not in tset:
            tset.add(b); added_t += 1
    for n in g.get('student_names', []):
        attempted += 1
        b = bind2(clean_name(n), e, 'student')
        if b is not None and b not in sset:
            sset.add(b); added_s += 1
    g['teachers'] = sorted(tset); g['students'] = sorted(sset)
with open('graph_e5.jsonl', 'w', encoding='utf-8') as f:
    for e in sorted(G):
        f.write(json.dumps(G[e], ensure_ascii=False) + '\n')
print(f'names attempted: {attempted} | edges added: teachers {added_t}, students {added_s}')
zero = sum(1 for e, g in G.items() if not g['teachers'] and not g['students']
           and ((rows[e].get('teachers_n') or 0) + (rows[e].get('students_n') or 0)) > 0)
print('zero-edge with stored lists after patch:', zero)
print('TEST 1a Abu Muawiya(9362) -> A\'mash(2282):', 2282 in G[9362]['teachers'])
print('TEST 1b A\'mash(2282) -> Abu Salih(1702):', 1702 in G[2282]['teachers'])
Q = 2398
for nm, s in (('Hisham Dastawai', 6022), ('Said b. Abi Aruba', 8861), ('Shuba', 2432)):
    print(f'TEST 2 {nm}: lists-Qatada={Q in G[s]["teachers"]} | Qatada-lists-him={s in G[Q]["students"]}')
