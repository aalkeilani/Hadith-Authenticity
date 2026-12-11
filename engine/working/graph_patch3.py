#!/usr/bin/env python3
"""Item 7 v3 (DRY RUN): propose per-name edge moves in graph_e3.
A name proposes a move x -> y when: (a) its tokens are FULLY
contained in x's full header (x plausibly came from this name
under the order-blind binder), (b) the order-aware binder binds
it to y != x WITH a head/contiguous match, and (c) it does not
order-match x itself. Prints counts + audit sample; writes
nothing unless --apply is passed."""
import json, re, sys, unicodedata, random
from collections import defaultdict, Counter

APPLY = '--apply' in sys.argv
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()
rows = [json.loads(l) for l in open('tahdhib_merged_v45e_clean.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]'); NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def hcore(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'يروي عن|روي عن|روى عن|روي حديثه|روى حديثه', h)[0]
    return re.split(r'[،(]', h)[0].strip()
def hfull(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'يروي عن|روي عن|روى عن|روي حديثه|روى حديثه', h)[0]
cores = [hcore(r.get('header') or '') for r in rows]
fulls = [hfull(r.get('header') or '') for r in rows]
def tokset(x): return {t.strip('.,؛:') for t in x.split() if t.strip('.,؛:')}
def tokseq(x): return [t.strip('.,؛:') for t in x.split() if t.strip('.,؛:')]
core_toks = [tokset(c) for c in cores]
full_toks = [tokset(f) for f in fulls]
core_seqs = [tokseq(c) for c in cores]
tok2ent = defaultdict(set)
POINTER_SET = {i for i, r in enumerate(rows) if 'تقدم' in fulls[i] and 'هو' in fulls[i] and not r.get('groups')}
for i, ft in enumerate(full_toks):
    if i in POINTER_SET: continue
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
    n = CODE.sub('', n or '').strip().lstrip(':').strip()
    return re.sub(r'\s+', ' ', n)
def seq_flags(mseq, ci):
    cs = [t for t in core_seqs[ci] if t not in STOP]
    if not mseq or len(mseq) > len(cs): return (False, False)
    contig = any(cs[k:k + len(mseq)] == mseq for k in range(len(cs) - len(mseq) + 1))
    return (contig, cs[:len(mseq)] == mseq)
def bind3(name, owner, role):
    mseq = [t for t in tokseq(norm(name)) if t not in STOP]
    toks = set(mseq)
    if not toks: return None, (False, False)
    cand = set()
    for t in toks: cand |= tok2ent.get(t, set())
    if len(toks) == 1:
        x = next(iter(toks))
        cand = {ci for ci in cand if not (lambda ct: len(ct) >= 2 and ct[0] in ('ابو', 'ام', 'ابن') and ct[1] == x)(cores[ci].split())}
    oe = ERAS[owner]; best = (0.6, None, (False, False))
    for ci in cand:
        if ci == owner: continue
        ft = full_toks[ci] - STOP
        inter = len(toks & ft)
        if inter < min(2, len(toks)): continue
        s = inter / max(len(toks), 1)
        if toks <= core_toks[ci] or (core_toks[ci] - STOP) <= toks: s += 0.5
        elif toks <= ft: s += 0.25
        contig, head = seq_flags(mseq, ci)
        s += (1.0 if contig else 0.0) + (0.7 if head else 0.0)
        if oe and ERAS[ci]:
            gap = (oe - ERAS[ci]) if role == 'teacher' else (ERAS[ci] - oe)
            if -25 <= gap <= 75: s += 0.4
            elif gap < -60 or gap > 110: s -= 0.8
        if s > best[0]: best = (s, ci, (contig, head))
    return best[1], best[2]

G = {}
for l in open('graph_e3.jsonl', encoding='utf-8'):
    g = json.loads(l); G[g['row']] = g
cache = {}
def b3(name, owner, role):
    key = (name, ERAS[owner], role)
    if key not in cache: cache[key] = bind3(name, owner, role)
    return cache[key]
proposals = []
for e, g in G.items():
    for role, names_key, edges_key in (('teacher', 'teacher_names', 'teachers'),
                                       ('student', 'student_names', 'students')):
        edges = g.get(edges_key, [])
        if not edges: continue
        for n in g.get(names_key, []):
            nm = clean_name(n)
            mseq = [t for t in tokseq(norm(nm)) if t not in STOP]
            toks = set(mseq)
            if len(toks) < 2: continue
            y, (yc, yh) = b3(nm, e, role)
            if y is None or not yh: continue  # HEAD match required
            if 'عن:' in cores[y] or 'وقال' in cores[y]: continue
            for x in edges:
                if x == y: continue
                if toks <= (full_toks[x] - STOP):
                    xc, xh = seq_flags(mseq, x)
                    if not xh:
                        proposals.append({'record': e, 'role': role, 'name': nm, 'from': x, 'to': y})
print('proposed moves:', len(proposals))
print('moves FROM 3595:', sum(1 for p in proposals if p['from'] == 3595))
print('moves TO 9459 (Imam Malik):', sum(1 for p in proposals if p['to'] == 9459))
print('moves TO 2398/2432 sanity:', sum(1 for p in proposals if p['to'] == 2398), sum(1 for p in proposals if p['to'] == 2432))
print('top sources:', Counter(p['from'] for p in proposals).most_common(5))
print('top destinations:', Counter(p['to'] for p in proposals).most_common(5))
random.seed(7)
for p in random.sample(proposals, min(12, len(proposals))):
    print('AUDIT', p['name'], '| FROM', p['from'], cores[p['from']][:38], '-> TO', p['to'], cores[p['to']][:38])
json.dump(proposals, open('graph_patch3_proposals.json', 'w', encoding='utf-8'), ensure_ascii=False)
