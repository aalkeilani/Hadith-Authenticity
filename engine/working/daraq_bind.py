"""Free-text mention -> v48e entity binder for the Daraqutni parse.
Candidates: full-header token index (laqab-after-comma reachable, round-73
lesson). Scoring: mention-core containment in header + head match; era and
graph-student corroboration when a hub entity is known. Abstains unless the
top candidate clears a margin over the runner-up."""
import json, re
from collections import defaultdict

rows = [json.loads(l) for l in open('tahdhib_merged_v48e_clean.jsonl', encoding='utf-8')]
graph = {}
for l in open('graph_rank2.jsonl', encoding='utf-8'):
    g = json.loads(l); graph[g['row']] = g

def norm(s):
    s = re.sub(r'[ً-ٰٟ]', '', s or '')
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ة', 'ه').replace('ى', 'ي').replace('ؤ', 'و').replace('ئ', 'ي')
    return re.sub(r'\s+', ' ', s).strip()

KUNYA = {'ابي': 'ابو', 'أبي': 'ابو', 'ابا': 'ابو', 'أبا': 'ابو'}
def toks(s):
    return [KUNYA.get(t, t) for t in re.split(r'[\s,،؛:()]+', norm(s)) if t]

HDR_TOKS = []
SIGLA = {'ع', 'خ', 'م', 'د', 'ت', 'س', 'ق', 'بخ', 'مد', 'سي', 'قد', 'تمييز', '٤', 'خت', 'ل', 'فق', 'عخ', 'مق', 'تم', 'ز', 'صد', 'خد', 'تس', 'سق', 'قن'}
def name_toks(header):
    ts = toks(header)
    k = 0
    while k < len(ts) and (ts[k].isdigit() or ts[k] in SIGLA or ts[k] in ('-', '–')):
        k += 1
    out = []
    for t in ts[k:]:
        had_dot = '.' in t
        t = t.rstrip('.')
        if t in ('يقال', 'روي', 'روى', 'وهو', 'وهي'):
            break
        if t: out.append(t)
        if had_dot: break
    return out
NAME_TOKS = []
for i, r in enumerate(rows):
    HDR_TOKS.append(set(toks(r.get('header') or '')))
    NAME_TOKS.append(name_toks(r.get('header') or ''))
INV = defaultdict(set)
for i, ts in enumerate(HDR_TOKS):
    for t in ts:
        if len(t) >= 3: INV[t].add(i)

def death(r):
    dd = r.get('death')
    if isinstance(dd, list) and dd: return dd[0]
    if isinstance(dd, int): return dd
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c, dict) and isinstance(c.get('value'), int)]
    return sorted(d)[len(d) // 2] if d else None

DEATHS = [death(r) for r in rows]

# students are stored in the teachers direction only: build the reverse index
STUDENTS = defaultdict(set)
for j, g in graph.items():
    for t in g.get('teachers', []):
        STUDENTS[t].add(j)
FAME = {i: len(STUDENTS.get(i, ())) + len(graph.get(i, {}).get('teachers', [])) for i in range(len(rows))}
BLOB = re.compile(r'^\s*[^ ]{1,20}\s*[:：]|، هو[:：]|لقب|جماعه، منهم')

LAQAB = {}
for i, r in enumerate(rows):
    h = norm(r.get('header') or '')
    m = re.match(r'^([ا-ي]{3,20})[،:]\s*(?:هو[:：]?\s*)?(.{4,80})', h)
    if m and ('هو' in h[:34] or ':' in (r.get('header') or '')[:30]):
        val = m.group(2).strip()
        if val.startswith('جماعه'):
            mm = re.search(r'منهم[:\s]*([ا-ي بن]{4,50})', val)
            if mm: val = mm.group(1).strip()
            else: continue
        val = re.split(r'[.\u2022]', val)[0].strip().rstrip('،')
        if len(val) >= 4: LAQAB.setdefault(m.group(1), val)

def _bind_inner(mention, hub=None, teacher_hint=None):
    mt = toks(mention)
    if not mt: return None, 0.0, []
    core = [t for t in mt if t not in ('بن', 'ابن', 'ابو', 'ابي', 'ام')]
    if not core: core = mt
    cand = None
    for t in sorted(set(core), key=lambda t: len(INV.get(t, ()))):
        s = INV.get(t, set())
        cand = set(s) if cand is None else (cand & s)
        if len(cand) <= 3: break
    if cand is None: cand = set()
    if not cand:
        # fall back: any entity sharing the rarest token
        t = min(set(core), key=lambda t: len(INV.get(t, ())), default=None)
        cand = set(INV.get(t, ())) if t else set()
    ELIG = [len(NAME_TOKS[i]) >= 2 or len(rows[i].get('groups', [])) > 0 for i in range(len(rows))]
    scored = []
    hub_students = set()
    if hub is not None:
        hub_students = STUDENTS.get(hub, set())
    DEG = FAME
    for i in cand:
        if not ELIG[i]: continue
        ht = HDR_TOKS[i]
        inter = len(set(core) & ht)
        if inter == 0: continue
        sc = inter / max(1, len(core))
        head = rows[i].get('header') or ''
        head_toks = NAME_TOKS[i]
        if BLOB.search(norm(head)[:60]): sc -= 1.0
        if mt and head_toks[:len(mt)] == mt: sc += 0.8       # name phrase starts with the mention
        elif mt and mt[0] == head_toks[0] if head_toks else False: sc += 0.25
        if len(core) == 1 and head_toks and head_toks[0] != core[0] and head_toks[-1] == core[0]: sc += 0.5  # laqab in final position
        elif len(core) == 1 and head_toks and head_toks[0] != core[0] and core[0] in head_toks[-4:]: sc += 0.4  # nisba/laqab near the end
        if teacher_hint is not None and teacher_hint in graph.get(i, {}).get('teachers', []): sc += 0.9
        # ordered subsequence of core tokens inside the name phrase (nasab ellipsis)
        if len(core) >= 3:
            it = iter(head_toks)
            if all(any(t == c for t in it) for c in core): sc += 0.55
        # contiguous mention phrase inside the name token list
        if len(mt) >= 2:
            for st in range(0, max(0, len(head_toks) - len(mt) + 1)):
                if head_toks[st:st + len(mt)] == mt:
                    sc += 0.6 + (0.2 if st <= 2 else 0.0); break
        if hub is not None and i in hub_students: sc += 0.6
        if hub is not None and DEATHS[i] and DEATHS[hub]:
            dd = DEATHS[i] - DEATHS[hub]
            if dd < -15 or dd > 130: sc -= 0.5
        scored.append((sc, i))
    scored.sort(reverse=True)
    if not scored: return None, 0.0, []
    best_sc, best = scored[0]
    second = scored[1][0] if len(scored) > 1 else 0.0
    if best_sc >= 0.75 and best_sc - second >= 0.15:
        return best, best_sc, scored[:3]
    return None, best_sc, scored[:3]


def bind(mention, hub=None, teacher_hint=None):
    mt0 = toks(mention)
    if len(mt0) == 1 and mt0[0] in LAQAB:
        got, sc, top = _bind_inner(LAQAB[mt0[0]], hub, teacher_hint)
        if got is not None:
            return got, sc, top
        return _bind_inner(mention, hub, teacher_hint)
    return _bind_inner(mention, hub, teacher_hint)
