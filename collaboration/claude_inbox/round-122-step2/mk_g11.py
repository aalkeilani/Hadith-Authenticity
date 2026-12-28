"""Build engine/graph_rebuild_g11.py from graph_rebuild_g10.py: E3-t tombstone-core redirect."""
R = r'C:\Hadith-Authenticity\engine'
src = open(R + r'\graph_rebuild_g10.py', encoding='utf-8').read()

doc_old = '''"""Item E (round E2, Claude Code, for review by Antigravity): graph_v49g4 rebuild.'''
assert src.count(doc_old) == 1
src = src.replace(doc_old, '''"""Decision 123 (Claude Code, for review by Antigravity): graph_v49g5 rebuild.
= graph_rebuild_g10.py (graph_v49g4) with ONE rule change, E3-t (tombstone-core redirect):
  E3-t  g10's candidates() and kin_bind() skipped every tombstoned row (`ci in MERGED`). E2
        tombstoned 245 more rows, 106 of them pointer rows («أبو بكرة، اسمه نفيع بن الحارث»);
        a list item that names a man by the tombstoned form («أبي بكرة») then matched nothing,
        or a weaker namesake. Of the g2 edges on those 245 rows, 2,321 were lost in g4 (731 on
        pointer rows) and 1,288 were redirected. g11 scores a tombstone on its own core, then
        emits its live row (unmerge(); best score per live row; the owner itself excluded). Era
        and backbone terms use the live row. Nothing else changes.
Outputs: graph_v49g5.jsonl, graph_v49g5_edges.jsonl, graph_v49g5_diagnostics.json,
graph_g11_raw_lists.json. Inputs as g10.

g10 docstring (round E2: graph_v49g4) follows.
Item E (round E2, Claude Code, for review by Antigravity): graph_v49g4 rebuild.''')

c_old = '''    oe = ERAS[owner_i]
    out = []
    for ci in cand:
        if ci == owner_i or ci in MERGED: continue
        ct = core_toks[ci] - STOP'''
assert src.count(c_old) == 1, 'cand head'
src = src.replace(c_old, '''    oe = ERAS[owner_i]
    out = {}
    for ci in cand:
        live = unmerge(ci)                     # E3-t: a tombstone scores on its own core, emits its live row
        if ci == owner_i or live == owner_i: continue
        ct = core_toks[ci] - STOP''')
c2_old = '''        if ci <= 9830: score += 0.02'''
assert src.count(c2_old) == 1
src = src.replace(c2_old, '''        if live <= 9830: score += 0.02''')
c3_old = '''        ce = ERAS[ci]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75: score += 0.4
            elif gap < -60 or gap > 110: score -= 0.8
        out.append((ci, score))
    out.sort(key=lambda x: -x[1])   # ties keep the (hash-seed-independent) int-set order
    return [(ci, s) for ci, s in out if s >= 0.6]'''
assert src.count(c3_old) == 1, 'cand tail'
src = src.replace(c3_old, '''        ce = ERAS[live]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75: score += 0.4
            elif gap < -60 or gap > 110: score -= 0.8
        if live not in out or score > out[live]:
            out[live] = score
    out = sorted(out.items(), key=lambda x: (-x[1], x[0]))   # E3-t: ties by live row id
    return [(ci, s) for ci, s in out if s >= 0.6]''')

k_old = '''    for ci in range(N):
        if ci == owner_i or ci in MERGED: continue
        ct = cores[ci].split()
        if not ct or ct[0] != want_ism: continue
        if want_father:
            pos = [k for k, t in enumerate(ct) if t in ('بن', 'ابن')]
            if not pos or pos[0] + 1 >= len(ct) or ct[pos[0] + 1] != want_father: continue
        if era_strict(owner_i, ci, role) is False: continue
        return ci
    return None'''
assert src.count(k_old) == 1, 'kin'
src = src.replace(k_old, '''    for ci in range(N):
        live = unmerge(ci)                     # E3-t
        if ci == owner_i or live == owner_i: continue
        ct = cores[ci].split()
        if not ct or ct[0] != want_ism: continue
        if want_father:
            pos = [k for k, t in enumerate(ct) if t in ('بن', 'ابن')]
            if not pos or pos[0] + 1 >= len(ct) or ct[pos[0] + 1] != want_father: continue
        if era_strict(owner_i, live, role) is False: continue
        return live
    return None''')

r_old = '''        for ci, _s in cs:
            if head and cores[ci].split() and cores[ci].split()[0] != head: continue'''
assert src.count(r_old) == 1, 'kin rest'
src = src.replace(r_old, '''        for ci, _s in cs:   # E3-t: the head may open the live row's core or a tombstone alias's
            if head and not any(cores[a].split() and cores[a].split()[0] == head for a in ALIASES.get(ci, (ci,))): continue''')
m_old = '''ERA_MU = {1: 60, 2: 95, 3: 105'''
assert src.count(m_old) == 1, 'alias'
src = src.replace(m_old, '''ALIASES = collections.defaultdict(list)       # E3-t: live row -> itself + the tombstones that resolve to it
for _i in range(N):
    ALIASES[unmerge(_i)].append(_i)
ERA_MU = {1: 60, 2: 95, 3: 105''', 1)
for a, b in (("'graph_g10_raw_lists.json'", "'graph_g11_raw_lists.json'"),
             ("open('graph_v49g4.jsonl', 'w'", "open('graph_v49g5.jsonl', 'w'"),
             ("open('graph_v49g4_edges.jsonl', 'w'", "open('graph_v49g5_edges.jsonl', 'w'"),
             ("open('graph_v49g4_diagnostics.json', 'w')", "open('graph_v49g5_diagnostics.json', 'w')")):
    assert src.count(a) == 1, a
    src = src.replace(a, b)
open(R + r'\graph_rebuild_g11.py', 'w', encoding='utf-8', newline='\n').write(src)
print('ok')
