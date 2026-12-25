"""Item E (residue sweep): tombstone guard for the 69 held PROBABLE synthesis duplicates —
Claude Code, for review by Antigravity.

Role: analysis only, NO mutation. Applies the round-112 rule 8(b) — tombstone a synthesis
row into its backbone target only with >= 2 shared graph neighbours OR >= 1 shared rare
neighbour (degree < 20) — and adds the identity check the neighbour rule cannot make:
 N  nasab consistency: the synthesis and target nasab chains (ism, father, grandfather;
    «ابي X» compared as a unit) must agree wherever both are present, and the synthesis
    chain must not be longer than the target's on a conflicting position;
 D  death: if both rows are dated, |Δ med_death| <= 10.
A row is PROPOSED for tombstoning when 8(b) and N and D pass; otherwise it stays held,
with the failing reason.

Inputs (cwd): dup_tombstone_plan.json ('weak' = the 69 held rows), dup_audit2.jsonl
(synth core + target), graph_v49g3_edges.jsonl.  Output: itemE_tombstone_guard_v2.json.
Supersedes part (1) of itemE_build.py (which keyed dup_audit2 by a missing 'row' field and
also re-checked the 30 already-tombstoned rows, whose edges moved to their targets).
stdlib only.
"""
import json, collections

plan = json.load(open('dup_tombstone_plan.json', encoding='utf-8'))
audit = {json.loads(l)['synth']: json.loads(l) for l in open('dup_audit2.jsonl', encoding='utf-8')}
nb = collections.defaultdict(set)
for l in open('graph_v49g3_edges.jsonl', encoding='utf-8'):
    o = json.loads(l)
    nb[o['student']].add(o['teacher']); nb[o['teacher']].add(o['student'])
deg = collections.Counter({k: len(v) for k, v in nb.items()})


def nasab(core):
    """[ism, father, grandfather, ...] from a normalized core; «ابي X» / «ابو X» kept as one."""
    w = core.split()
    out, i, expect = [], 0, True
    while i < len(w):
        t = w[i]
        if t in ('بن', 'ابن', 'بنت'):
            expect = True; i += 1; continue
        if not expect:
            break
        if t in ('ابي', 'ابو', 'ام', 'عبد') and i + 1 < len(w):
            out.append(('ام ' if t == 'ام' else 'عبد ' if t == 'عبد' else 'ابي ') + w[i + 1]); i += 2
        else:
            out.append(t); i += 1
        expect = False
    return out


res = []
for s in plan['weak']:
    a = audit[s]
    t = a['targets'][0]['row']
    shared = nb[s] & nb[t]
    rare = [x for x in shared if deg[x] < 20]
    g8b = len(shared) >= 2 or len(rare) >= 1
    ns_, nt = nasab(a['core']), nasab(a['targets'][0]['core'])
    conflict = [(k, x, y) for k, (x, y) in enumerate(zip(ns_, nt)) if x != y]
    n_ok = not conflict
    d1, d2 = a.get('med_death'), a['targets'][0].get('med_death')
    d_ok = d1 is None or d2 is None or abs(d1 - d2) <= 10
    reason = [] if g8b else ['8b_neighbours']
    if not n_ok:
        reason.append('nasab_conflict')
    if not d_ok:
        reason.append('death_conflict')
    res.append({'synth': s, 'target': t, 'synth_core': a['core'], 'target_core': a['targets'][0]['core'],
                'shared_n': len(shared), 'rare_n': len(rare), 'nasab_synth': ns_, 'nasab_target': nt,
                'conflict': conflict, 'death': [d1, d2], 'proposed': not reason, 'held_reason': reason})
json.dump(res, open('itemE_tombstone_guard_v2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
c = collections.Counter(tuple(r['held_reason']) for r in res)
print('held rows', len(res), '| proposed', sum(r['proposed'] for r in res), '| reasons', dict(c))
for r in res:
    if r['proposed'] or r['shared_n'] or r['rare_n']:
        print(r['synth'], '->', r['target'], r['proposed'], r['held_reason'], '|', r['synth_core'], '||', r['target_core'], '| shared', r['shared_n'], 'rare', r['rare_n'])
