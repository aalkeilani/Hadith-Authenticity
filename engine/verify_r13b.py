import json, importlib.util
from collections import Counter
BOOKS = ["muwatta", "darimi", "ibn_khuzayma", "ibn_hibban"]
RAW = {b: open(f"{b}_raw.txt", encoding="utf-8").read() for b in BOOKS}
off = json.load(open("/tmp/r13_off.json", encoding="utf-8"))
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
on = {}
for b in BOOKS:
    on[b] = load(f"on_{b}", f"/tmp/r13b_on/parse_{b}.py").parse(RAW[b])
    print(b, "units:", len(on[b]), flush=True)
# changed units vs guard-off
changed = {}
for b in BOOKS:
    a = {u["seq"]: u for u in off[b]}; c = {u["seq"]: u for u in on[b]}
    assert set(a) == set(c)
    for s in a:
        if a[s].get("chains") != c[s].get("chains") or a[s].get("an_subject") != c[s].get("an_subject"):
            changed[(b, s)] = (a[s], c[s])
print("changed units (guard on vs off):", len(changed))
# compare against Claude's changes file
rows = [json.loads(l) for l in open("claude_inbox/round-13b/item6_round13b_changes.jsonl", encoding="utf-8")]
print("changes file rows:", len(rows))
mine = set(changed); his = set()
bad = []
for r in rows:
    k = (r["book"], r["seq"]); his.add(k)
    if k not in changed: bad.append(("missing_in_mine", k)); continue
    a, c = changed[k]
    if a.get("chains") != r.get("chains_before") or c.get("chains") != r.get("chains_after"):
        bad.append(("chain_mismatch", k))
print("set equal:", mine == his, "| problems:", bad[:6])
# golden with guard on
for gname in ["golden_item6_dev.jsonl", "golden_item6_acceptance.jsonl"]:
    gold = [json.loads(l) for l in open(gname, encoding="utf-8")]
    exact = 0; badg = []
    for g in gold:
        u = {x["seq"]: x for x in on[g["book"]]}[g["seq"]]
        ok = (u.get("chains") == g["chains"] and u.get("balagha", False) == g["balagha"]
              and str(u.get("num")) == str(g["num"]) and u.get("section") == g["section"])
        if ok: exact += 1
        else: badg.append((g["book"], g["seq"]))
    print(gname, "guard-on exact:", exact, "/", len(gold), "| diffs:", badg)
# an_subject counts guard on
cnt = Counter(); n = 0
for b in BOOKS:
    for u in on[b]:
        a = u.get("an_subject")
        if a: n += 1; cnt[(a["kind"], a["appended"])] += 1
print("an_subject guard-on:", n, dict(cnt))
# IH5779 kept?
u = {x["seq"]: x for x in on["ibn_hibban"]}[5779]
print("IH5779 chains:", u.get("chains"))
json.dump(on, open("/tmp/r13b_on_out.json", "w"), ensure_ascii=False)
