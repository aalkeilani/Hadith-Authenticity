"""Item E (residue sweep), identity-binding proposals v2 — Claude Code, for review by Antigravity.

Role: analysis only, NO mutation of the canonical stack. Proposes graph edges for the
unresolved chain pairs (itemE_unresolved_pairs.json: chain hops student -> teacher with no
graph_v49g2 edge although one side's Tahdhib list names the other), under the round-112
ruling 8(a): "bind the edge on identity certainty (city + 2-hop, golden-gated)".

Why v2: itemE_build.py part (2) asked which candidate a list item binds to and kept the
single candidate passing city + 2-hop; on the 548 pairs that selected a *different* row
than the pair's other side in most cases (e.g. «الأزرق بن قيس» in Hammad ibn Salama's list
-> 4233 instead of row 319 al-Azraq ibn Qays). The ruling's question is narrower: does the
owner's list item identify the pair's OTHER narrator? v2 asks exactly that.

A pair (owner list item -> other) is proposed as BIND when all hold:
  1. full-name containment: every non-stop token of the item is in the other row's core
     name (ال-insensitive), the item has >= 2 such tokens (bare single names never bind),
     and the item's first name is the row's first name (a father's name inside a son's
     nasab is not a match);
  2. era: era_strict(owner, other, relax=True) is not False;
  3. city: the item's nisbas (if any) are among the other row's nisbas/city tags;
  4. 2-hop: owner and other share >= 1 graph neighbour in graph_v49g3;
  5. uniqueness: no other row passes 1-4 for the same item.
Otherwise the pair gets a reason class (NO_ITEM, ERA, CITY, NO_2HOP, AMBIGUOUS). A pair whose
edge graph_v49g3 already holds is IN_GRAPH (the pair list was built against g2).

Inputs (cwd): graph_rebuild_g9.py (head only: rows, lists, norm, era_strict with the E1 rule-3
bound) and its inputs (tahdhib_merged_v49ksb.jsonl, asm_c.txt, spans_c.json), graph_v49g3_edges.jsonl,
itemE_unresolved_pairs.json.
Outputs: itemE_bind_v2.jsonl (one record per pair), summary on stdout.
Stack: v49ksb rows, graph_v49g3 (round E1).
"""
import json, collections
src = open('graph_rebuild_g9.py', encoding='utf-8').read()
ns = {}
exec(compile(src[:src.index('edges = {}')], 'g8_head', 'exec'), ns)
rows, era_strict, raw_lists = ns['rows'], ns['era_strict'], ns['raw_lists']
core_toks, norm, MERGED, unmerge = ns['core_toks'], ns['norm'], ns['MERGED'], ns['unmerge']
tok2rows, cores = ns['tok2rows'], ns['cores']
N = len(rows)
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال', 'بنت'}

nb = collections.defaultdict(set)
in_graph = set()
for l in open('graph_v49g3_edges.jsonl', encoding='utf-8'):
    o = json.loads(l); nb[o['student']].add(o['teacher']); nb[o['teacher']].add(o['student'])
    in_graph.add((o['student'], o['teacher']))

NISBA = {'البصري', 'الكوفي', 'الشامي', 'المروزي', 'البغدادي', 'الدمشقي', 'الحمصي', 'الواسطي',
         'المدني', 'المكي', 'الخراساني', 'الاصبهاني', 'النيسابوري', 'الرازي', 'الحلبي', 'المصري',
         'اليماني', 'الحجازي', 'الجزري', 'الموصلي', 'الكرخي', 'الانباري', 'الطوسي', 'الجرجاني',
         'الهمداني', 'القزويني', 'الشيرازي', 'الرقي', 'الحراني', 'الايلي', 'الطائفي', 'الصنعاني',
         'البلخي', 'الهروي', 'البخاري', 'الافريقي', 'المصيصي', 'الرملي', 'العسقلاني', 'المديني'}
CITY_EQ = {'المديني': 'المدني'}


def toks_of(name):
    return {t for t in norm(name).split() if t and t not in STOP}


def has_tok(t, ct):
    return t in ct or ('ال' + t) in ct or (t.startswith('ال') and t[2:] in ct)


def nisbas_of_text(text):
    return {CITY_EQ.get(w, w) for w in norm(text).split() if w in NISBA}


def row_nisbas(i):
    r = rows[i]
    out = nisbas_of_text(r.get('header') or '') | {CITY_EQ.get(w, w) for w in core_toks[i] if w in NISBA}
    for c in (r.get('city_tags') or []):
        out |= nisbas_of_text(c if isinstance(c, str) else '')
    return out


def gates(item, owner, ci, role):
    """role = the role ci plays for owner ('teacher' if the item is in owner's teacher list)."""
    it = toks_of(item)
    ct = core_toks[ci]
    if len(it) < 2 or not all(has_tok(t, ct) for t in it):
        return 'NO_ITEM'
    # head ism must agree: «الليث بن سعد» is contained in «شعيب بن الليث بن سعد» but is not him
    h_item = [t for t in norm(item).split() if t not in STOP][:1]
    h_row = [t for t in norm(cores[ci]).split() if t not in STOP][:1]
    if not h_item or not h_row or not (h_item[0] == h_row[0] or 'ال' + h_item[0] == h_row[0]
                                       or h_item[0] == 'ال' + h_row[0]):
        return 'NO_ITEM'
    if era_strict(owner, ci, role, relax=True) is False:
        return 'ERA'
    inis = nisbas_of_text(item)
    if inis and not (inis & row_nisbas(ci)):
        return 'CITY'
    if not (nb[owner] & nb[ci]):
        return 'NO_2HOP'
    return 'OK'


def rivals(item, owner, other, role):
    it = toks_of(item)
    pool = None
    for t in it:
        p = set(tok2rows.get(t, set())) | set(tok2rows.get('ال' + t, set()))
        if t.startswith('ال'):
            p |= tok2rows.get(t[2:], set())
        pool = p if pool is None else pool & p
    out = []
    for ci in (pool or ()):
        if ci in (owner, other) or ci in MERGED:
            continue
        if gates(item, owner, ci, role) == 'OK':
            out.append(ci)
    return out


pairs = json.load(open('itemE_unresolved_pairs.json', encoding='utf-8'))
res, cnt = [], collections.Counter()
for o in pairs:
    s, t = unmerge(o['student']), unmerge(o['teacher'])
    best = None
    rank = {'OK': 0, 'AMBIGUOUS': 1, 'NO_2HOP': 2, 'CITY': 3, 'ERA': 4, 'NO_ITEM': 5}
    for owner, other, key, role in ((s, t, 't', 'teacher'), (t, s, 's', 'student')):
        if s == t or owner not in raw_lists:
            continue
        for item in raw_lists[owner][key]:
            g = gates(item, owner, other, role)
            rv = []
            if g == 'OK':
                rv = rivals(item, owner, other, role)
                if rv:
                    g = 'AMBIGUOUS'
            cand = {'verdict': g, 'via': 'student_list_of_teacher' if key == 's' else 'teacher_list_of_student',
                    'owner': owner, 'item': item[:80], 'rivals': rv[:5]}
            if best is None or rank[g] < rank[best['verdict']]:
                best = cand
            if g == 'OK':
                break
        if best and best['verdict'] == 'OK':
            break
    if best is None:
        best = {'verdict': 'NO_ITEM', 'via': None, 'owner': None, 'item': None, 'rivals': []}
    v = 'BIND' if best['verdict'] == 'OK' else best['verdict']
    if (s, t) in in_graph:
        v = 'IN_GRAPH'      # the pairs were listed against g2; g3 already holds this edge (review E1)
    cnt[v] += 1
    res.append({'student': s, 'teacher': t, 'hops': o['hops'], 'class': o['class'], 'verdict': v,
                'via': best['via'], 'item': best['item'], 'rivals': best['rivals'],
                'student_head': (rows[s].get('header') or '').strip()[:70],
                'teacher_head': (rows[t].get('header') or '').strip()[:70]})
with open('itemE_bind_v2.jsonl', 'w', encoding='utf-8', newline='\n') as f:
    for r in res:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('pairs', len(res), dict(cnt))
print('hops covered by BIND:', sum(r['hops'] for r in res if r['verdict'] == 'BIND'), '/', sum(r['hops'] for r in res))
