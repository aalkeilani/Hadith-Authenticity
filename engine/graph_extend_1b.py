#!/usr/bin/env python3
"""Phase 3 Item 1 Step 1B: graph extension for v49f.
Base = graph_rank2d.jsonl (9,831 records) — old-old edges are preserved
EXACTLY (they carry curated fixes: kin resolver, 5654 purge, Rank-2/5
repairs). Changes, all surgical:
- 33 host rows: SUBTRACTIVE eviction only (v2) — drop a host edge only when
  its counterpart is a bound member of the swallowed entry's own lists.
  (v1 recomputed host sets from member chunks and dropped 190 incident
  edges incl. genuine span-derived ones; superseded.)
- New rows (uids 9831+): R1/R2 lists from new_row_lists.json bound the same
  way; class-b rows start empty.
- Inbound scan: every old row's member-chunk lists are re-bound; binds that
  land on NEW uids are added (both directions). Old-old rebinds are ignored.
Output: graph_v49f.jsonl + graph_extend_audit.json."""
import json, re, sys, unicodedata
from collections import defaultdict
sys.path.insert(0, '.')
import extract13 as ex

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v49fs.jsonl', encoding='utf-8')]
N = len(rows)
OLD = 9831
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def header_core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'يروي عن|روي عن|روى عن', h)[0]
    return re.split(r'[،(]', h)[0].strip()
def header_full(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'يروي عن|روي عن|روى عن', h)[0]
    return h
cores = [header_core(r.get('header') or '') for r in rows]
fulls = [header_full(r.get('header') or '') for r in rows]
tok2rows = defaultdict(set)
core_toks, full_toks = [], []
for i, c in enumerate(cores):
    ct = set(c.split()); core_toks.append(ct)
    ft = set(fulls[i].split()); full_toks.append(ft)
    for t in ft:
        tok2rows[t].add(i)
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def era_of(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c, dict) and isinstance(c.get('value'), int)]
    if d:
        return sorted(d)[len(d) // 2]
    t = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
    return ERA_MU.get(t)
ERAS = [era_of(r) for r in rows]
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال'}
def bind(name, owner_i, role):
    toks = {t for t in norm(name).split() if t not in STOP}
    if not toks:
        return None
    cand = set()
    for t in toks:
        cand |= tok2rows.get(t, set())
    if len(toks) == 1:
        x = next(iter(toks))
        cand = {ci for ci in cand
                if not (lambda ct: len(ct) >= 2 and ct[0] in ('ابو', 'ام', 'ابن') and ct[1] == x)(cores[ci].split())}
    oe = ERAS[owner_i]
    best, bs = None, 0.0
    for ci in cand:
        if ci == owner_i:
            continue
        ct = core_toks[ci] - STOP
        ft = full_toks[ci] - STOP
        inter = len(toks & ft)
        if inter < min(2, len(toks)):
            continue
        score = inter / max(len(toks), 1)
        if toks <= (core_toks[ci]) or (core_toks[ci] - STOP) <= toks:
            score += 0.5
        elif toks <= ft:
            score += 0.25
        ce = ERAS[ci]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75:
                score += 0.4
            elif gap < -60 or gap > 110:
                score -= 0.8
        if score > bs:
            best, bs = ci, score
    return best if bs >= 0.6 else None

# base graph
G = {}
for l in open('graph_rank2d.jsonl', encoding='utf-8'):
    o = json.loads(l)
    G[o['row']] = {'row': o['row'], 'teachers': set(o.get('teachers') or []),
                   'students': set(o.get('students') or [])}
for i in range(N):
    G.setdefault(i, {'row': i, 'teachers': set(), 'students': set()})

def add_edge(student, teacher):
    if student == teacher:
        return False
    new = teacher not in G[student]['teachers']
    G[student]['teachers'].add(teacher)
    G[teacher]['students'].add(student)
    return new

def drop_edge(student, teacher):
    G[student]['teachers'].discard(teacher)
    G[teacher]['students'].discard(student)

chunks = ex.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl')
chunk_lists = {}
def lists_of_chunk(ci):
    if ci not in chunk_lists:
        sec = ex.split_sections(chunks[ci][2])
        chunk_lists[ci] = (sec['teachers'], sec['students'])
    return chunk_lists[ci]

host_updates = json.load(open('recovery_host_updates.json', encoding='utf-8'))
sidecar = json.load(open('new_row_lists.json', encoding='utf-8'))
_rec_audit = json.load(open('recovery_audit.json', encoding='utf-8'))
_uid_map = json.load(open('v49f_build_audit.json', encoding='utf-8'))['uid_map']
_num2uid = {m['entry']: int(u) for u, m in _uid_map.items()
            if m['source'] == 'phase3_r1_slice'}
_chunk2uid = {a['host_chunk']: _num2uid[a['num']] for a in _rec_audit
              if a['class'] == 'R1' and a.get('host_chunk') is not None
              and a['num'] in _num2uid}
audit = {'host_rows': [], 'new_edges_from_lists': 0, 'inbound_added': 0,
         'host_edges_dropped': 0, 'host_edges_added': 0}
# --- hosts: SUBTRACTIVE eviction only (v2, replaces the v1 recompute). ---
# graph_rank2d's host edges are span-derived and largely curated; the v1
# chunk-recompute dropped 190 incident edges incl. genuine ones (host 68 is
# a cross-ref shell whose span edges belong to the real entry's orbit).
# Drop only edges whose counterpart is a bound member of the swallowed
# entry's own lists (same names, same binder, owner = the recovered uid).
for drow_s, chunks_d in host_updates.items():
    drow = int(drow_s)
    audit['host_rows'].append(drow)
    for chunk_s in chunks_d:
        u = _chunk2uid.get(int(chunk_s))
        if u is None:
            continue
        lists = sidecar.get(str(u)) or {}
        for name in lists.get('teachers') or []:
            b = bind(name, u, 'teacher')
            if b is not None and b in G[drow]['teachers']:
                drop_edge(drow, b); audit['host_edges_dropped'] += 1
        for name in lists.get('students') or []:
            b = bind(name, u, 'student')
            if b is not None and b in G[drow]['students']:
                drop_edge(b, drow); audit['host_edges_dropped'] += 1
# --- new rows' own lists ---
for uid_s, lists in sidecar.items():
    uid = int(uid_s)
    for name in lists.get('teachers') or []:
        b = bind(name, uid, 'teacher')
        if b is not None and add_edge(uid, b):
            audit['new_edges_from_lists'] += 1
    for name in lists.get('students') or []:
        b = bind(name, uid, 'student')
        if b is not None and add_edge(b, uid):
            audit['new_edges_from_lists'] += 1
# --- inbound scan over old rows ---
member_chunks = defaultdict(list)
for i in range(OLD):
    for m in rows[i].get('member_rows') or []:
        if isinstance(m, int) and m < len(chunks):
            member_chunks[i].append(m)
for i in range(OLD):
    if i in audit['host_rows']:
        continue
    for m in member_chunks[i]:
        tl, sl = lists_of_chunk(m)
        for name in tl:
            b = bind(name, i, 'teacher')
            if b is not None and b >= OLD and add_edge(i, b):
                audit['inbound_added'] += 1
        for name in sl:
            b = bind(name, i, 'student')
            if b is not None and b >= OLD and add_edge(b, i):
                audit['inbound_added'] += 1
with open('graph_v49f.jsonl', 'w', encoding='utf-8') as f:
    for i in range(N):
        f.write(json.dumps({'row': i, 'teachers': sorted(G[i]['teachers']),
                            'students': sorted(G[i]['students'])}, ensure_ascii=False) + '\n')
audit['total_edges'] = sum(len(G[i]['teachers']) for i in range(N))
audit['new_row_edges'] = {str(i): len(G[i]['teachers']) + len(G[i]['students'])
                          for i in range(OLD, N) if G[i]['teachers'] or G[i]['students']}
json.dump(audit, open('graph_extend_audit.json', 'w'), ensure_ascii=False, indent=1)
print('edges total:', audit['total_edges'], '| new-list edges:', audit['new_edges_from_lists'],
      '| inbound added:', audit['inbound_added'], '| host dropped:', audit['host_edges_dropped'],
      '| host added:', audit['host_edges_added'], '| new rows with edges:', len(audit['new_row_edges']))
