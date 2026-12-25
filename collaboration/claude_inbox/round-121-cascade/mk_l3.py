"""Create engine/layer3_build_ent21.py from ent20h: inputs re-pointed, logic unchanged."""
R = r'C:\Hadith-Authenticity\engine'
t = open(R + r'\layer3_build_ent20h.py', encoding='utf-8').read()
i = t.index('"""'); j = t.index('"""', i + 3) + 3
new_doc = '''"""Layer 3, ent21: the ent20h build re-pointed at the combined-rescore stack (decision 121, gate 2).

Role: P_link per attested graph edge (era/death gate x 0.97 x mode, with majority sama' clamps),
hop fidelity F = expit(1.4 + mem_mean + Delta_mem(pair)) and honesty TH = expit(3.0 + 0.7*hon_mean).
Logic unchanged from ent20h. Inputs changed:
- tahdhib_merged_v49ksc.jsonl (E2) for v49ks; graph_v49g4.jsonl (E2, 69,030 edges) for graph_v49g2;
- fit_pass1_ent21_posteriors.json (beta = 0, ruling 121) for ent19;
- pass2_delta_pair_rank8.jsonl (full refit) for rank5b.
Also unchanged, on purpose: the `_ROWIDX = {}` reset below. It disables the scanned tadlis tiers
(tadlis_tiers_e4_flat.json) in Layer 3, and has done so since ent10. Ruling 121 asks that this be
tracked apart (decision 122, D1, open); until it is ruled, tiers act only in fusion, on unattested hops.
Inputs (cwd): the four above + sama_e4.jsonl + tadlis_tiers_e4_flat.json.
Output (cwd): layer3_edges_ent21.jsonl.
"""'''
t = t[:i] + new_doc + t[j:]
reps = [("open('tahdhib_merged_v49ks.jsonl'", "open('tahdhib_merged_v49ksc.jsonl'"),
        ("open('graph_v49g2.jsonl'", "open('graph_v49g4.jsonl'"),
        ("open('fit_pass1_ent19_posteriors.json'", "open('fit_pass1_ent21_posteriors.json'"),
        ("open('pass2_delta_pair_rank5b.jsonl'", "open('pass2_delta_pair_rank8.jsonl'"),
        ("open('layer3_edges_ent20h.jsonl', 'w'", "open('layer3_edges_ent21.jsonl', 'w'"),
        ("print('layer3_edges_ent20h.jsonl written')", "print('layer3_edges_ent21.jsonl written')")]
for a, b in reps:
    assert t.count(a) == 1, (a, t.count(a))
    t = t.replace(a, b)
open(R + r'\layer3_build_ent21.py', 'w', encoding='utf-8').write(t)
print('ok')
