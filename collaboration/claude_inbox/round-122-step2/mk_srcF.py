"""Measurement copy for decision 123 Q6 (not an engine version): fusion_v49e12 with the chain-source
rule changed. In fuse_unit a source node (no teacher in the unit DAG) enters with weight 1.0, so a
chain that ends on a Successor or later scores as if that narrator were infallible and the link
above him were intact. Variant B: a source that is not a flagged Companion (is_sahabi) enters with
its own node reliability F_v * TH_v, the student-side factors of hop_params without a teacher:
F_v = expit(1.4 + mem_mean_v) (footprint_eta for rows without a posterior), TH_v =
expit(3.0 + 0.7 * hon_mean_v). No new constant. The missing link above him is still not charged.
Applied in the exact reliability, the DP fallback and best_single alike.
Usage: mk_srcF.py <fusion_v49e12.py> <out.py>"""
import sys
src = open(sys.argv[1], encoding='utf-8').read()
reps = [
    ("def fuse_unit(bound_chains):",
     "def _src_w(v):  # decision-123 Q6 variant B (measurement copy)\n"
     "    r = rows[v]\n"
     "    if r.get('is_sahabi'):\n"
     "        return 1.0\n"
     "    o = post.get(v)\n"
     "    eta_m = o.get('mem_mean', 0.0) if o else footprint_eta(r)\n"
     "    return float(expit(1.4 + eta_m)) * float(expit(3.0 + 0.7 * (o.get('hon_mean', 0.0) if o else 0.0)))\n\n"
     "def fuse_unit(bound_chains):"),
    ("        if k == 0:\n            surv = 1.0\n",
     "        if k == 0:\n            surv = _src_w(bound[-1])\n"),
    ("    for v in sources:\n        edges[(SS, v)] = 1.0\n",
     "    for v in sources:\n        edges[(SS, v)] = _src_w(v)\n"),
    ("            if not ts:\n                faithful[v] = 1.0; continue\n",
     "            if not ts:\n                faithful[v] = _src_w(v); continue\n"),
]
for a, b in reps:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
open(sys.argv[2], 'w', encoding='utf-8', newline='\n').write(src)
print('written', sys.argv[2])
