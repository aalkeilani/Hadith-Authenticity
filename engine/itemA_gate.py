import json, importlib.util, sys
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
old = load("fold", "fusion_v49e10.py"); new = load("fnew", "fusion_v49e11.py")
gold = [json.loads(l) for l in open("golden_terminal_pairs.jsonl", encoding="utf-8")]
prod = {}
for b in ["muwatta", "darimi", "ibn_khuzayma", "ibn_hibban"]:
    for line in open(f"item6_units_{b}_prod.jsonl", encoding="utf-8"):
        u = json.loads(line); prod[(b, u["seq"])] = u
npass = nfail = nloc = 0; fails = []
for g in gold:
    u = prod[(g["book"], g["seq"])]
    chain = None
    for ch in u.get("chains") or []:
        if len(ch) < 2: continue
        ob = old.bind_chain(ch)
        lastpos = ob[-1] if ob else None
        if lastpos == g["current_uid"]: chain = ch; break
    if chain is None:
        # fall back: chain whose last non-None == current or whose terminal mention matches
        for ch in u.get("chains") or []:
            if ch and ch[-1] == g["mention"]: chain = ch; break
    if chain is None: nloc += 1; fails.append((g["case"], "chain not located")); continue
    nb = new.bind_chain(chain)
    got = nb[-1] if nb else None
    if got == g["gold_uid"]: npass += 1
    else: nfail += 1; fails.append((g["case"], g["book"], g["seq"], "mention:", g["mention"], "got:", got, "gold:", g["gold_uid"], "was:", g["current_uid"]))
print(f"GATE: pass {npass}/50 | fail {nfail} | unlocated {nloc}")
for f in fails: print(" FAIL", f)
