import json, random, importlib.util
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e10.py')
fus = importlib.util.module_from_spec(spec); spec.loader.exec_module(fus)
rows = fus.rows
flagged = set(int(k) for k in json.load(open("itemA_stub_audit.json", encoding="utf-8")))
random.seed(42)
def hdr(uid): return (rows[uid].get("header") or "")[:70] if uid is not None else None
pools = {"r11018": [], "flagged": [], "synth": [], "backbone": []}
for b in ["muwatta", "darimi", "ibn_khuzayma", "ibn_hibban"]:
    for line in open(f"item6_units_{b}_prod.jsonl", encoding="utf-8"):
        u = json.loads(line)
        for ci, ch in enumerate(u.get("chains") or []):
            if len(ch) < 2: continue
            bound = fus.bind_chain(ch)
            nn = [x for x in bound if x is not None]
            if not nn: continue
            t = nn[-1]
            rec = {"book": b, "seq": u["seq"], "chain_idx": ci, "mention": ch[-1],
                   "chain_tail": ch[-3:], "current_uid": t, "current_hdr": hdr(t),
                   "body_head": u["body"][:300]}
            if t == 11018: pools["r11018"].append(rec)
            elif t in flagged: pools["flagged"].append(rec)
            elif t >= 9831: pools["synth"].append(rec)
            else: pools["backbone"].append(rec)
for k, v in pools.items(): print(k, len(v))
sel = (random.sample(pools["r11018"], 18) + random.sample(pools["flagged"], 8)
       + random.sample(pools["synth"], 8) + random.sample(pools["backbone"], 16))
random.shuffle(sel)
json.dump(sel, open("itemA_golden_candidates.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("selected:", len(sel))
