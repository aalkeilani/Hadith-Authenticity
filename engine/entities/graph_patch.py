"""Step 2b graph patch: rebuild graph records for swallow hosts and
recovered rows from their corrected Stage-1 name lists, using
graph_rebuild5's bind() machinery verbatim (cores, eras, kunya guard).
Output: graph_uid4.jsonl (graph_uid3 minus stale hosts, plus fresh
records for hosts + recovered rows).
"""
import json, re, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v34.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def header_core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()
cores = [header_core(r.get('header') or '') for r in rows]

tok2rows = defaultdict(set)
core_toks = []
for i, c in enumerate(cores):
    ct = set(c.split())
    core_toks.append(ct)
    for t in ct:
        tok2rows[t].add(i)
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def era_of(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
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
        inter = len(toks & ct)
        if inter < min(2, len(toks)):
            continue
        score = inter / max(len(toks), 1)
        if toks <= core_toks[ci] or (core_toks[ci] - STOP) <= toks:
            score += 0.5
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

rep = json.load(open('swallow_repair_report.json', encoding='utf-8'))
hosts = set(rep['hosts'])
targets = sorted(hosts | set(range(11579, len(rows))))
old = [json.loads(l) for l in open('graph_uid3.jsonl', encoding='utf-8')]
kept = [g for g in old if g['row'] not in hosts]
print('old records:', len(old), '| kept:', len(kept), '| targets:', len(targets))
out = list(kept)
for i in targets:
    r = rows[i]
    tnames = r.get('_teachers') or []
    snames = r.get('_students') or []
    tb = sorted({b for b in (bind(nm, i, 'teacher') for nm in tnames) if b is not None})
    sb = sorted({b for b in (bind(nm, i, 'student') for nm in snames) if b is not None})
    out.append({'row': i, 'teachers': tb, 'students': sb, 'teacher_names': tnames, 'student_names': snames})
with open('graph_uid4.jsonl', 'w', encoding='utf-8') as f:
    for g in out:
        f.write(json.dumps(g, ensure_ascii=False) + '\n')
ata = next((g for g in out if g['row'] == len(rows) - 151 + [r['entry'] for r in rows[11579:]].index('3933')), None)
print('total records:', len(out))
for g in out:
    if rows[g['row']].get('entry') == '3933' and 'رباح' in (rows[g['row']].get('header') or ''):
        print('Ata graph record: teachers bound', len(g['teachers']), '| students bound', len(g['students']))
    if g['row'] == 4403:
        print('stub 4403 graph record: teachers', len(g['teachers']), 'students', len(g['students']))
