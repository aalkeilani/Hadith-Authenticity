import json, importlib.util, sys
from collections import Counter

BOOKS = ["muwatta", "darimi", "ibn_khuzayma", "ibn_hibban"]
RAW = {b: open(f"{b}_raw.txt", encoding="utf-8").read() for b in BOOKS}

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

def run(mod, book):
    return mod.parse(RAW[book])

def key(u): return u["seq"]

out = {}
for tag, pathfmt in [("installed", "parse_{b}.py"), ("new_off", "claude_inbox/round-13b/parse_{b}.py")]:
    for b in BOOKS:
        mod = load(f"{tag}_{b}", pathfmt.format(b=b))
        units = run(mod, b)
        out[(tag, b)] = units
        print(tag, b, "units:", len(units), flush=True)

# 1. chains byte-identical installed vs new (guard off), all units
tot = 0; diffs = []
for b in BOOKS:
    a = {u["seq"]: u for u in out[("installed", b)]}
    c = {u["seq"]: u for u in out[("new_off", b)]}
    assert set(a) == set(c), (b, "seq sets differ")
    for s in a:
        tot += 1
        if a[s].get("chains") != c[s].get("chains"):
            diffs.append((b, s))
print("TOTAL units compared:", tot, "| chain diffs (guard off):", len(diffs), diffs[:5])

# 2. an_subject counts (new, guard off)
cnt = Counter(); nfield = 0
for b in BOOKS:
    for u in out[("new_off", b)]:
        a = u.get("an_subject")
        if a:
            nfield += 1; cnt[(a["kind"], a["appended"])] += 1
print("an_subject units:", nfield, dict(cnt))

# 3. golden gate (new, guard off)
for gname in ["golden_item6_dev.jsonl", "golden_item6_acceptance.jsonl"]:
    gold = [json.loads(l) for l in open(gname, encoding="utf-8")]
    exact = 0; bad = []
    for g in gold:
        u = {x["seq"]: x for x in out[("new_off", g["book"])]}[g["seq"]]
        ok = (u.get("chains") == g["chains"] and u.get("balagha", False) == g["balagha"]
              and str(u.get("num")) == str(g["num"]) and u.get("section") == g["section"])
        if ok: exact += 1
        else: bad.append((g["book"], g["seq"]))
    print(gname, "exact:", exact, "/", len(gold), "| diffs:", bad)

json.dump({f"{b}": out[("new_off", b)] for b in BOOKS}, open("/tmp/r13_off.json", "w"), ensure_ascii=False)
print("saved /tmp/r13_off.json")
