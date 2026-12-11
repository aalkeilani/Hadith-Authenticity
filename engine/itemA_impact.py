import json, importlib.util
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old = load("fold", "fusion_v49e10.py"); new = load("fnew", "fusion_v49e11.py")
tot = synth_o = synth_n = stub_o = stub_n = 0
pos_tot = pos_same = term_same = 0
out = open("itemA_impact_result.txt", "w", encoding="utf-8")
for b in ["muwatta", "darimi", "ibn_khuzayma", "ibn_hibban"]:
    bt = bs_o = bs_n = 0
    for line in open(f"item6_units_{b}_prod.jsonl", encoding="utf-8"):
        u = json.loads(line)
        for ch in u.get("chains") or []:
            if len(ch) < 2: continue
            ob = old.bind_chain(ch); nb = new.bind_chain(ch)
            tot += 1; bt += 1
            nn_o = [x for x in ob if x is not None]; nn_n = [x for x in nb if x is not None]
            if nn_o and nn_o[-1] >= 9831: synth_o += 1; bs_o += 1
            if nn_n and nn_n[-1] >= 9831: synth_n += 1; bs_n += 1
            if nn_o and nn_o[-1] == 11018: stub_o += 1
            if nn_n and nn_n[-1] == 11018: stub_n += 1
            if ob and nb:
                if ob[-1] == nb[-1]: term_same += 1
                for x, y in zip(ob[:-1], nb[:-1]):
                    pos_tot += 1
                    if x == y: pos_same += 1
    out.write(f"{b}: chains {bt}, synth terminals old {bs_o} -> new {bs_n}\n"); out.flush()
out.write(f"TOTAL chains: {tot}\n")
out.write(f"synthesis terminals: old {synth_o} -> new {synth_n} | row-11018 terminals: old {stub_o} -> new {stub_n}\n")
out.write(f"terminal agreement old-vs-new: {term_same}/{tot} = {term_same/tot:.3f}\n")
out.write(f"non-terminal position agreement: {pos_same}/{pos_tot} = {pos_same/pos_tot:.4f}\n")
out.close()
print("done")
