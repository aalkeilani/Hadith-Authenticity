"""Item E analysis (NO mutation): (1) rarity guard for the 69 held duplicates;
(2) identity-binding proposals for the 538 unresolved list pairs (city + 2-hop gates)."""
import json, collections
src = open('graph_rebuild_g8.py', encoding='utf-8').read()
head = src[:src.index('edges = {}')]
ns = {}
exec(compile(head, 'g8_head', 'exec'), ns)
rows, candidates, era_strict = ns['rows'], ns['candidates'], ns['era_strict']
raw_lists, core_toks, norm = ns['raw_lists'], ns['core_toks'], ns['norm']
MERGED = ns['MERGED']; unmerge = ns['unmerge']
N = len(rows)

teach = collections.defaultdict(set); stud = collections.defaultdict(set)
for l in open('graph_v49g2_edges.jsonl', encoding='utf-8'):
    o = json.loads(l); teach[o['student']].add(o['teacher']); stud[o['teacher']].add(o['student'])
deg = {i: len(teach.get(i, ())) + len(stud.get(i, ())) for i in range(N)}
def neigh(i): return teach.get(i, set()) | stud.get(i, set())

# ---------- (1) tombstone rarity guard ----------
plan = json.load(open('dup_tombstone_plan.json', encoding='utf-8'))
audit = {}
for l in open('dup_audit2.jsonl', encoding='utf-8'):
    o = json.loads(l); audit[o['row']] = o
tomb = []
for tier in ('strong', 'weak'):
    for s in plan[tier]:
        t = audit[s]['targets'][0]['row']
        shared = neigh(s) & neigh(t)
        rare = [x for x in shared if deg[x] < 20]
        tomb.append({'synth': s, 'target': t, 'tier': tier, 'shared_n': len(shared),
                     'rare_n': len(rare), 'guard_pass': len(shared) >= 2 or len(rare) >= 1})
json.dump(tomb, open('itemE_tombstone_guard.json', 'w'), ensure_ascii=False, indent=0)
print('tombstone guard: pass', sum(x['guard_pass'] for x in tomb), '/', len(tomb), flush=True)

# ---------- (2) identity bindings ----------
NISBA = {'البصري','الكوفي','الشامي','المروزي','البغدادي','الدمشقي','الحمصي','الواسطي','المدني',
         'المكي','الخراساني','الأصبهاني','النيسابوري','الري','الحلبي','المصري','اليماني','الحجازي',
         'الجزري','الموصلي','الكرخي','الأنباري','الطوسي','الجرجاني','الهمداني','القزويني','الشيرازي'}
def nisbas(text):
    return {w for w in norm(text).split() if w in NISBA or (w.endswith('ي') and ('ال' + w) in NISBA)}
def name_matches(item, target):
    toks = set(norm(item).split()) - {'بن', 'ابن', 'ابو', 'ام', 'ال'}
    if not toks: return False
    ct = core_toks[target]
    inter = len(toks & ct)
    return (inter >= min(2, len(toks)) and inter >= 2) or (len(toks) == 1 and toks <= ct)

unres = json.load(open('itemE_unresolved_pairs.json', encoding='utf-8'))
props = []
for o in unres:
    s0, t0, cls = o['student'], o['teacher'], o['class']
    sides = []
    if cls.startswith('A') or cls.startswith('E'):
        sides.append(('student', s0, 't', t0))
    if cls.startswith('B') or cls.startswith('D'):
        sides.append(('teacher', t0, 's', s0))
    found = None
    for owner_role, owner, key, other in sides:
        if owner not in raw_lists: continue
        for item in raw_lists[owner][key]:
            if not name_matches(item, other): continue
            cs = candidates(item, owner, 'teacher' if key == 't' else 'student')
            if not cs: continue
            item_nis = nisbas(item)
            scored = []
            for ci, sc in cs:
                if ci == owner or ci in MERGED: continue
                s_c, t_c = (owner, ci) if key == 't' else (ci, owner)
                if ci in teach.get(s_c, set()) if key == 't' else ci in stud.get(t_c, set()) if False else False: pass
                if key == 't' and ci in teach.get(owner, set()): continue
                if key == 's' and ci in stud.get(owner, set()): continue
                if era_strict(owner, ci, 'teacher' if key == 't' else 'student', relax=True) is False: continue
                cand_nis = nisbas(rows[ci].get('header', '')) | {w for w in core_toks[ci] if w in NISBA}
                city_ok = (not item_nis) or bool(item_nis & cand_nis)
                hop2 = len(neigh(owner) & neigh(ci)) >= 1
                scored.append({'cand': ci, 'score': round(sc, 3), 'city_ok': city_ok, 'hop2': hop2})
            if scored:
                found = {'pair': [s0, t0], 'class': cls, 'via': owner_role, 'item': item[:60], 'cands': scored}
                break
        if found: break
    if found: props.append(found)
json.dump(props, open('itemE_binding_proposals.json', 'w'), ensure_ascii=False, indent=0)
elig = [p for p in props if len([c for c in p['cands'] if c['city_ok'] and c['hop2']]) == 1]
print(f"pairs with any candidate: {len(props)}/548 | exactly-one gated candidate: {len(elig)}")
