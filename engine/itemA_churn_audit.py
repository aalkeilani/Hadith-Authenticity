"""Sample non-terminal bind changes e10 -> e11 (Darimi) for hand judgment."""
import json, importlib.util, random
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old = load("fold", "fusion_v49e10.py"); new = load("fnew", "fusion_v49e11.py")
rows = new.rows
def hdr(uid):
    if uid is None: return "UNBOUND"
    r = rows[uid]
    return (r.get('header') or '')[:45]
diffs = []
for line in open("item6_units_darimi_prod.jsonl", encoding="utf-8"):
    u = json.loads(line)
    for ci, ch in enumerate(u.get("chains") or []):
        if len(ch) < 3: continue
        ob = old.bind_chain(ch); nb = new.bind_chain(ch)
        for k in range(len(ch) - 1):  # non-terminal positions only
            if ob[k] != nb[k]:
                diffs.append({"seq": u["seq"], "chain": ci, "pos": k, "mention": ch[k],
                              "old": ob[k], "new": nb[k], "old_h": hdr(ob[k]), "new_h": hdr(nb[k]),
                              "ctx": ch[max(0, k-1):k+2]})
print("darimi non-terminal position changes:", len(diffs))
random.seed(7)
with open("itemA_churn_sample.json", "w", encoding="utf-8") as f:
    json.dump(random.sample(diffs, min(24, len(diffs))), f, ensure_ascii=False, indent=1)
json.dump({"n_changes": len(diffs)}, open("itemA_churn_count.json", "w"))
print("sample written")
