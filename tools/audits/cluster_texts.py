"""R8: how many cross-book clusters rest on another hadith's text (report only).

    TEXT_DIR=/tmp/texts python3 tools/audits/cluster_texts.py      (texts: see tools/recut/unit_texts.py)

engine/cluster_stem6.py takes a unit's body by printed number (first body wins)
and engine/cluster_fuse14.py takes its chains by printed number (last unit wins).
This repeats the clustering with the engine's own functions:

  stored  bodies by number, as the engine did; must give the stored signatures
          and is compared with the stored clusters
  fixed   bodies by position; everything else the same

Writes docs/proposals/unit_texts/cluster_texts_stats.json.
"""
import json
import os
import re
import sys
import types
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "audits"), str(ROOT / "tools" / "recut")]
from no_chain_units import KINDS, engine_functions  # noqa: E402
from unit_texts import borrow, cut_units  # noqa: E402

CANON, OUT = ROOT / "data" / "canonical", ROOT / "docs" / "proposals" / "unit_texts" / "cluster_texts_stats.json"


def load(name):
    return json.loads((CANON / name).read_text(encoding="utf-8"))


def engine_side():
    eng = engine_functions()
    stem = borrow("stemmer.py", {"PROTECTED", "NUMBERS", "_PRON", "stem"}, {})
    names = {"STOPW", "FRAME_RE", "IHALA_RE", "NAMED_RE", "matn_of_v2", "signature", "EDITORIAL_RE", "_sig_for"}
    return eng, borrow("cluster_stem6.py", names, {"re": re, "_stem": stem["stem"], "fus": types.SimpleNamespace(**eng)})


def inherit(units, header, cs):
    """The referral step of cluster_stem6.main for one book's units, in order."""
    for pos, u in enumerate(units):
        matn = u["matn"]
        if not cs["IHALA_RE"].search(matn) or len(cs["signature"](cs["IHALA_RE"].sub(" ", matn))) >= 8:
            continue
        parent, nm = None, cs["NAMED_RE"].search(matn)
        want = [t for t in (nm.group(1), nm.group(3)) if t] if nm else []
        for v in reversed(units[:pos]) if want else ():
            if len(v["sig"]) >= 8 and all(t in " ".join(header(x) for ch in v["chains"] for x in ch if x is not None) for t in want):
                parent = v
                break
        if parent is None:
            parent = next((v for v in reversed(units[:pos]) if v["companion"] == u["companion"] and len(v["sig"]) >= 8), None)
        u["sig"] = set(parent["sig"]) if parent else set()


def cluster(units):
    """Union-find step of cluster_stem6.main. Where several stems are equally rare
    the engine took whichever the set gave first; here the alphabetically first."""
    root = list(range(len(units)))

    def find(x):
        while root[x] != x:
            root[x] = root[root[x]]
            x = root[x]
        return x
    by_comp = defaultdict(list)
    for i, (comp, sig) in enumerate(units):
        if comp is not None and len(sig) >= 4:
            by_comp[comp].append(i)
    for ids in by_comp.values():
        freq = Counter(t for i in ids for t in units[i][1])
        inv = defaultdict(list)
        for i in ids:
            inv[min(units[i][1], key=lambda t: (freq[t], t))].append(i)
        for group in [ids] if len(ids) <= 60 else inv.values():
            for a, i in enumerate(group):
                for j in group[a + 1:]:
                    sa, sb = units[i][1], units[j][1]
                    if min(len(sa), len(sb)) >= 0.55 * max(len(sa), len(sb)) and len(sa & sb) / len(sa | sb) >= 0.55:
                        ri, rj = find(i), find(j)
                        if ri != rj:
                            root[ri] = rj
    groups = defaultdict(list)
    for i in range(len(units)):
        groups[find(i)].append(i)
    return [tuple(g) for g in groups.values() if len(g) > 1]


def stored_side(item7, other, last):
    """The stored clusters, without repeating anything. A member is stored as
    (book, number, companion), which can fit several units; it counts as wrong
    only if that is certain: no unit it can be is the one the text came from, or
    more units share the key in the cluster than the one that can be right."""
    fits = defaultdict(list)
    for i, x in enumerate(item7):
        if x["book"] == "muslim":
            fits[(str(x["num"]), x["companion"])].append(i)
    n = Counter()
    for c in load("eleven_books_clusters_stem6.json")["clusters"]:
        keys = Counter((str(m["num"]), m["companion"]) for m in c["members"] if m["book"] == "muslim")
        if not keys:
            continue
        size = sum(keys.values())
        n["with_a_muslim_unit"] += 1
        n["muslim_members"] += size
        n["only_muslim"] += size == c["n_units"]
        for name, bad in (("text", other), ("chains", last)):
            wrong = sum(max(0, k - sum(i not in bad for i in fits[key])) for key, k in keys.items())
            n[f"muslim_members_certainly_with_another_units_{name}"] += wrong
            n[f"with_such_{name}"] += wrong > 0
            n[f"every_muslim_member_such_{name}"] += wrong == size
            n[f"possibly_with_such_{name}"] += any(i in bad for key in keys for i in fits[key])
    return dict(n)


def main():
    d = Path(os.environ.get("TEXT_DIR", "/tmp/texts"))
    eng, cs = engine_side()
    with open(ROOT / "data/units/item7_cluster_units_v0.jsonl", encoding="utf-8") as fh:
        item7 = [json.loads(line) for line in fh]
    with open(CANON / "tahdhib_merged_v49ks.jsonl", encoding="utf-8") as fh:
        heads = [re.sub(r"^[٠-٩0-9]{1,4}\s*-\s*", "", json.loads(line).get("header") or "") for line in fh]
    header = lambda x: heads[x] if x < len(heads) else ""  # noqa: E731
    fused = load("six_books_fused_v61.json")["units"]
    sigs, other, last, sig_match, at = {"stored": [], "fixed": []}, set(), set(), {}, 0
    for book in KINDS:
        units, kept = cut_units(book, d, eng)
        first = {}
        for n, body in units:
            first.setdefault(n, body)
        rows, final = fused[book], {u["num"]: k for k, u in enumerate(fused[book])}
        if [n for n, _ in kept] != [u["num"] for u in rows] or [x["num"] for x in item7[at:at + len(rows)]] != [u["num"] for u in rows]:
            raise ValueError(f"{book}: lists do not line up")
        for name, bodies in (("stored", [first[u["num"]] for u in rows]), ("fixed", [b for _, b in kept])):
            us = []
            for k, (u, body) in enumerate(zip(rows, bodies)):
                chains, matn = u.get("bound_chains") or [], cs["matn_of_v2"](body)
                us.append({"matn": matn, "sig": cs["_sig_for"](body, chains, matn), "chains": chains,
                           "companion": item7[at + k]["companion"]})
            inherit(us, header, cs)
            sigs[name] += [(u["companion"], frozenset(u["sig"])) for u in us]
        sig_match[book] = [sum(set(item7[at + k]["sig"]) == sigs["stored"][at + k][1] for k in range(len(rows))), len(rows)]
        other |= {at + k for k, u in enumerate(rows) if kept[k][1] != first[u["num"]]}
        last |= {at + k for k, u in enumerate(rows) if final[u["num"]] != k}
        at += len(rows)
    rest = [(x["companion"], frozenset(x["sig"])) for x in item7[at:]]
    got = {name: cluster(s + rest) for name, s in sigs.items()}
    key = lambda i: (item7[i]["book"], str(item7[i]["num"]), item7[i]["companion"])  # noqa: E731
    canon = Counter(tuple(sorted((m["book"], str(m["num"]), str(m["companion"])) for m in c["members"]))
                    for c in load("eleven_books_clusters_stem6.json")["clusters"])
    mine = Counter(tuple(sorted((a, b, str(c)) for a, b, c in map(key, g))) for g in got["stored"])
    is_m = lambda i: item7[i]["book"] == "muslim"  # noqa: E731
    st = {"status": "REPORT - nothing canonical changed", "signatures_reproduced": sig_match,
          "stored_clusters": stored_side(item7, other, last)}
    with_m = [g for g in got["stored"] if any(map(is_m, g))]
    fixed_sets = set(got["fixed"])
    others_of = {tuple(i for i in f if not is_m(i)) for f in fixed_sets if any(map(is_m, f))}
    partner = lambda gs: {i: frozenset(g) - {i} for g in gs for i in g if is_m(i)}  # noqa: E731
    before, after = partner(got["stored"]), partner(got["fixed"])
    st["repeat"] = {
        "clusters_stored": sum(canon.values()), "clusters_repeated_here": len(got["stored"]),
        "clusters_identical_to_stored": sum((canon & mine).values()),
        "clusters_with_a_muslim_unit": len(with_m),
        "of_these_with_a_muslim_unit_on_another_hadiths_text": sum(any(is_m(i) and i in other for i in g) for g in with_m),
        "of_these_every_muslim_unit_on_another_hadiths_text": sum(all(i in other for i in g if is_m(i)) for g in with_m),
        "of_these_only_muslim_units": sum(all(map(is_m, g)) for g in with_m),
        "of_these_with_a_unit_whose_chains_come_from_another_unit": sum(any(is_m(i) and i in last for i in g) for g in with_m),
        "of_these_unchanged_when_texts_are_fixed": sum(g in fixed_sets for g in with_m),
        "muslim_units_in_clusters": len(before), "of_these_on_another_hadiths_text": sum(i in other for i in before),
        "clusters_when_texts_are_fixed": len(got["fixed"]),
        "clusters_with_a_muslim_unit_when_fixed": sum(any(map(is_m, g)) for g in got["fixed"]),
        "muslim_units_in_clusters_when_fixed": len(after),
        "muslim_units_with_the_same_partners": sum(after.get(i) == p for i, p in before.items()),
        "clusters_without_muslim_unchanged": [sum(g in fixed_sets for g in got["stored"] if not any(map(is_m, g))),
                                               len(got["stored"]) - len(with_m)],
        "clusters_without_muslim_that_only_gain_muslim_units": sum(
            g not in fixed_sets and g in others_of for g in got["stored"] if not any(map(is_m, g))),
        "bukhari_muslim_clusters": [sum({"bukhari", "muslim"} <= {item7[i]["book"] for i in g} for g in got[n]) for n in ("stored", "fixed")],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(st, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(st, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
