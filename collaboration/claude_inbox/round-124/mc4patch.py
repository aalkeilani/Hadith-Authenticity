"""mc4patch: engine/itemG_mc4.py samples the Variant-B source weight (_src_w) from the same draws as the
hops. Through itemG_mc3, _src_w read posterior means, so a non-Companion source carried no uncertainty.
Every replacement must match exactly once."""
import sys
P = r'C:\Hadith-Authenticity\engine\itemG_mc4.py'
s = open(P, encoding='utf-8').read()
R = [
    ("Output: report_layer_intervals_v4.jsonl. v3 header:\n",
     "Output: report_layer_intervals_v4.jsonl.\n"
     "Fix (found in review 124): the Variant-B source weight _src_w(v) = F_v * TH_v of a non-Companion\n"
     "source is drawn like the hop factors (F_v = expit(1.4 + mem draw), TH_v = expit(3.0 + 0.7 * hon draw)).\n"
     "itemG_mc3 left it at the posterior means, so such a source carried no uncertainty. Rows without a\n"
     "posterior keep e14's footprint value, as in the hops. v3 header:\n"),
    ("    return orig_hop_params(s, t)\n",
     "    return orig_hop_params(s, t)\n"
     "\n"
     "orig_src_w = fus._src_w\n"
     "def src_w_mc(v):\n"
     "    if fus.rows[v].get('is_sahabi'):\n"
     "        return 1.0\n"
     "    if fus.post.get(v) is not None and v in DRAW['hon']:\n"
     "        return float(expit(1.4 + DRAW['mem'][v])) * float(expit(3.0 + 0.7 * DRAW['hon'][v]))\n"
     "    return orig_src_w(v)\n"),
    ("    fus.hop_params = hop_params_mc\n",
     "    fus.hop_params = hop_params_mc\n"
     "    fus._src_w = src_w_mc\n"),
    ("    fus.hop_params = orig_hop_params\n",
     "    fus.hop_params = orig_hop_params\n"
     "    fus._src_w = orig_src_w\n"),
]
for a, b in R:
    n = s.count(a)
    if n != 1:
        sys.exit('match %d: %r' % (n, a[:80]))
    s = s.replace(a, b)
open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('mc4patch: %d replacements' % len(R))
