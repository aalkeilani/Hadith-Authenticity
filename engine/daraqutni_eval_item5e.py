"""daraqutni_eval_item5e (decision 139): daraqutni_eval_item5d on ilal_score_ent29 (ratings by row). Method unchanged. item5d header:
Item 3 Step 3C: blind Daraqutni evaluation of the frozen blame transfer.
Each dispute branch is compared on its (S -> H) hop loss AFTER the frozen
transfer (tau=0.0, lambda=1.0) — the transfer is what imports the upward
topology (H -> T') into the local split. Baseline: lambda=0 (local split
only). Mursal ablation: + mu (median Mode A deficit, 0.147) on the erring
branch when it drops the link above the hub that the correct side keeps.
Decision form mirrors Mode B: softplus pooling of branch scores = -L'.
"""
import json, collections
import numpy as np
src = open('ilal_score_ent29.py', encoding='utf-8').read()
cut = src.rindex("\nbound = [json.loads(l) for l in open(os.environ.get('ILAL_BOUND'")
exec(src[:cut])
PARAMS = json.load(open('item3_frozen_params.json', encoding='utf-8'))
TAU, LAM, MU = PARAMS['tau_hub'], PARAMS['lambda_shift'], PARAMS['mu_mursal']
hub_pairs = {int(h): v for h, v in json.load(open('hub_branch_table_v60.json', encoding='utf-8')).items()}
up_tab = collections.defaultdict(collections.Counter)
for h, pairs in hub_pairs.items():
    for s, t in pairs: up_tab[(h, s)][t] += 1
def upward(H, S):
    c = up_tab.get((H, S))
    return c.most_common(1)[0][0] if c else None
def companion_above(H, T):
    cur_hub, cur_stu, seen = T, H, set()
    for _ in range(5):
        if cur_hub is None or cur_hub in seen: return None
        seen.add(cur_hub)
        if rows[cur_hub].get('is_sahabi'): return cur_hub
        nxt = upward(cur_hub, cur_stu)
        if nxt is None: return cur_hub if rows[cur_hub].get('is_sahabi') else None
        cur_stu, cur_hub = cur_hub, nxt
    return cur_hub if rows[cur_hub].get('is_sahabi') else None
def transferred_L(S, H, T, lam):
    """(S -> H) hop loss after the blame transfer for segment [S, H, T]."""
    l0 = HL(S, H)['total']
    if T is None or lam == 0: return l0, False
    etaH, etaS = eta_mem(rows[H]), eta_mem(rows[S])
    if not (etaH > TAU and etaS < etaH): return l0, False
    l1 = HL(H, T)['total']
    deficit = None
    comp = companion_above(H, T)
    if comp is not None:
        peers = peer_tab.get((comp, H), {})
        pc = collections.Counter()
        for s, cnt in peers.items():
            if s != S: pc.update(cnt)
        if sum(pc.values()) >= 2:
            tstar, nstar = pc.most_common(1)[0]
            if tstar != T and nstar >= 2: deficit = max(0.0, l1 - HL(H, tstar)['total'])
    if deficit is None:
        alts = [t for t in alt_tab.get(H, []) if t != T and era_gate(rows[H], rows[t]) >= 0.85]
        if len(alts) >= 2:
            deficit = max(0.0, l1 - float(np.median([HL(H, t)['total'] for t in alts])))
    if deficit and deficit > 0: return l0 + lam * deficit, True
    return l0, False
def softplus(x): return float(np.logaddexp(0.0, x))
dq = [json.loads(l) for l in open('daraqutni_eval_frozen.jsonl', encoding='utf-8')]
def run(lam, mursal):
    out = {'n': 0, 'ok': 0, 'strata': {1: [0, 0], 2: [0, 0]}, 'unassembled': 0}
    for d in dq:
        H, E, Cs = d.get('hub'), d.get('erring'), d.get('correct_side') or []
        if H is None or E is None or not Cs: out['unassembled'] += 1; continue
        Tp = upward(H, E)
        Tstars = {C: upward(H, C) for C in Cs}
        stratum = 1 if (Tp is not None and any(t is not None and t != Tp for t in Tstars.values())) else 2
        is_mursal = Tp is None and any(t is not None for t in Tstars.values())
        l_err, _ = transferred_L(E, H, Tp, lam)
        if mursal and is_mursal: l_err += MU
        w_corr = sum(softplus(-transferred_L(C, H, Tstars[C], lam)[0]) for C in Cs)
        ok = w_corr > softplus(-l_err)
        out['n'] += 1; out['ok'] += int(ok)
        out['strata'][stratum][0] += int(ok); out['strata'][stratum][1] += 1
    return out
for label, lam, mu_ in (('baseline (local split, lambda=0)', 0.0, False),
                        ('divergence (frozen transfer)', LAM, False),
                        ('divergence + mursal mu', LAM, True)):
    r = run(lam, mu_)
    s1, s2 = r['strata'][1], r['strata'][2]
    print(f"{label}: {r['ok']}/{r['n']} = {r['ok']/max(r['n'],1):.3f} | stratum1 (distinct upward) {s1[0]}/{s1[1]} | stratum2 (local split) {s2[0]}/{s2[1]} | unassembled {r['unassembled']}")
    json.dump(r, open(f"item5d_daraqutni_{'base' if lam == 0 else ('mursal' if mu_ else 'div')}.json", 'w'))
