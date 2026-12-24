"""R9: candidate cross-book clusters, with texts and chains taken by position.

    TEXT_DIR=/tmp/texts WORK=/tmp/k5 python3 tools/clusters/rebuild.py

TEXT_DIR holds the six raw texts (tools/recut/unit_texts.py); WORK holds the
engine's inputs (tools/bukhari/rescore.py). Nothing under data/ or engine/ changes.

engine/cluster_stem6.py looks bodies up by printed number (the first unit wins) and
engine/cluster_fuse14.py looks chains up by printed number (the last unit wins). Here
every unit is one position in item7_cluster_units_v0.jsonl, with its own body and its
own stored chains. A Muslim body ends where its own record ends (R6, R8). Signatures,
referral step, threshold and `fuse_unit` are the engine's.

One step differs. The engine compares units of a large Companion group only when they
share the same rarest stem, and settles ties in Python's set order, which changes from
run to run. Here every pair of one Companion is compared, so the result is the same
each time and holds every pair the engine's shortcut could have found. The engine's
shortcut is run too, for comparison.

Checks that stop the run: all 31,063 stored Six Books signatures and all 2,898 stored
cluster scores must be reproduced first.

Writes docs/proposals/clusters/: clusters_candidate.jsonl (every pair compared),
clusters_engine_rule.jsonl (the engine's shortcut, by position), clusters_stats.json,
pairs_sample.json (Bukhari-Muslim clusters, and pairs only the full comparison finds,
drawn for reading).
"""
import json
import os
import random
import re
import statistics
import sys
import types
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / d) for d in ("audits", "recut", "bukhari")]
from cluster_texts import cluster as cluster_by_rarest_stem, engine_side, inherit, load  # noqa: E402
from no_chain_units import KINDS  # noqa: E402
from rescore import fuse, load_engine  # noqa: E402
from unit_texts import borrow, cut_units, muslim_own  # noqa: E402

OUT = ROOT / "docs" / "proposals" / "clusters"
NEW = ("muwatta", "darimi", "ibn_khuzayma", "ibn_hibban")
THRESHOLD, SEED, SAMPLE = 0.55, 2032, 10


def signature_side():
    """cluster_stem6.py's own functions on the normaliser it really ran with.

    It imports fusion_v49e9.py, whose `norm` does not yet spell «طاووس» as «طاوس».
    cluster_texts.py used the later fusion_v49e11.py; that was its 22 misses."""
    eng, cs = engine_side()
    cs["fus"] = types.SimpleNamespace(**borrow("fusion_v49e9.py", {"devoc", "norm", "VERBS", "CHAIN_RE"},
                                               {"re": re, "unicodedata": unicodedata}))
    return eng, cs


def jaccard(a, b):
    return len(a & b) / max(1, len(a | b))


def similar_pairs(units):
    """Every pair (i, j) with one Companion, 4+ stems each and Jaccard >= THRESHOLD."""
    by_comp = defaultdict(list)
    for i, (comp, sig) in enumerate(units):
        if comp is not None and len(sig) >= 4:
            by_comp[comp].append(i)
    for ids in by_comp.values():
        having = defaultdict(list)
        for j in ids:
            shared = Counter(i for t in units[j][1] for i in having[t])
            for i, n in shared.items():
                if n / (len(units[i][1]) + len(units[j][1]) - n) >= THRESHOLD:
                    yield i, j
            for t in units[j][1]:
                having[t].append(j)


def components(pairs):
    root = {}

    def find(x):
        while root.setdefault(x, x) != x:
            root[x] = root[root[x]]
            x = root[x]
        return x
    for i, j in pairs:
        root[find(i)] = find(j)
    groups = defaultdict(list)
    for x in sorted(root):
        groups[find(x)].append(x)
    return sorted(tuple(g) for g in groups.values())


def six_books(text_dir, eng, cs, item7, fused, header):
    """-> (signatures as stored, signatures by position, bodies by position), Six Books order."""
    was, now, bodies = [], [], []
    for book in KINDS:
        units, kept = cut_units(book, text_dir, eng)
        rows, at, first = fused[book], len(was), {}
        for n, body in units:
            first.setdefault(n, body)
        nums = [u["num"] for u in rows]
        if [n for n, _ in kept] != nums or [x["num"] for x in item7[at:at + len(rows)]] != nums:
            raise ValueError(f"{book}: lists do not line up")
        own = [b for _, b in (muslim_own(text_dir, eng, kept) if book == "muslim" else kept)]
        for out, texts in ((was, [first[n] for n in nums]), (now, own)):
            out += signatures(texts, rows, [x["companion"] for x in item7[at:at + len(rows)]], cs, header)
        bodies += own
    return was, now, bodies


def signatures(texts, rows, companions, cs, header):
    us = []
    for body, u, comp in zip(texts, rows, companions):
        chains, matn = u.get("bound_chains") or [], cs["matn_of_v2"](body)
        us.append({"matn": matn, "sig": cs["_sig_for"](body, chains, matn) if body else set(),
                   "chains": chains, "companion": comp})
    inherit(us, header, cs)
    return [frozenset(u["sig"]) for u in us]


def ahmad_side(cs, item7, header):
    """-> (rows that were clustered, their positions in the book, their signatures).

    Rows marked `continuation` are not clustered, so the n-th clustered row is not at
    position n of the book."""
    scored = load("musnad_ahmad_scored_v4.json")["units"]["ahmad"]
    with open(ROOT / "data/units/musnad_units.jsonl", encoding="utf-8") as fh:
        raw = [json.loads(line) for line in fh]
    if len(raw) != len(scored) or any(str(a["num"]) != b["num"].split("#")[0] for a, b in zip(raw, scored)):
        raise ValueError("ahmad: lists do not line up")
    keep = [k for k, u in enumerate(scored) if not u.get("continuation")]
    rows = [scored[k] for k in keep]
    if [u["num"] for u in rows] != [x["num"] for x in item7]:
        raise ValueError("ahmad: cluster units do not line up")
    return rows, keep, signatures([raw[k]["body"] for k in keep], rows, [x["companion"] for x in item7], cs, header)


def all_units(text_dir):
    """Every clustered unit by position, with what the engine used and what is its own."""
    eng, cs = signature_side()
    with open(ROOT / "data/units/item7_cluster_units_v0.jsonl", encoding="utf-8") as fh:
        item7 = [json.loads(line) for line in fh]
    with open(ROOT / "data/canonical/tahdhib_merged_v49ks.jsonl", encoding="utf-8") as fh:
        heads = [re.sub(r"^[٠-٩0-9]{1,4}\s*-\s*", "", json.loads(line).get("header") or "") for line in fh]
    header = lambda x: heads[x] if x < len(heads) else ""  # noqa: E731
    fused = load("six_books_fused_v61.json")["units"]
    was, now, bodies = six_books(text_dir, eng, cs, item7, fused, header)
    stored = [frozenset(x["sig"]) for x in item7]
    if was != stored[:len(was)]:
        raise ValueError("the stored Six Books signatures are not reproduced")
    n_ahmad = sum(x["book"] == "ahmad" for x in item7)
    ahmad, ahmad_pos, ahmad_sigs = ahmad_side(cs, item7[len(now):len(now) + n_ahmad], header)
    item6 = load("item6_books_fused.json")["units"]
    rows = [u for b in KINDS for u in fused[b]] + ahmad + [u for b in NEW for u in item6[b]]
    sigs = now + ahmad_sigs + stored[len(now) + n_ahmad:]      # the other four were keyed by a unique number
    if len(rows) != len(item7) or len(sigs) != len(item7):
        raise ValueError("the unit lists do not line up")
    seen, units = Counter(), []
    for x, u, sig, old in zip(item7, rows, sigs, stored):
        pos = ahmad_pos[seen["ahmad"]] if x["book"] == "ahmad" else seen[x["book"]]
        units.append({"book": x["book"], "pos": pos, "num": x["num"], "companion": x["companion"],
                      "sig": sig, "stored_sig": old, "chains": u.get("bound_chains") or [], "fused": u.get("fused")})
        seen[x["book"]] += 1
    return units, bodies


def score(mod, members):
    """The loop body of cluster_fuse14.main. members: [(book, chains)]."""
    pooled, per_book, seen = [], defaultdict(list), set()
    for book, chains in members:
        for b in chains:
            key = tuple(-1 if x is None else x for x in b)
            if key not in seen:
                seen.add(key)
                pooled.append((book, b))
                per_book[book].append(b)
    if len(pooled) < 2:
        return None
    fused, single, bottleneck, used = mod.fuse_unit([b for _, b in pooled])
    if fused is None:
        return None
    part = lambda ok: [b for book, b in pooled if ok(book)]  # noqa: E731
    six, old = part(lambda b: b != "ahmad"), part(lambda b: b not in NEW)
    six_only = mod.fuse_unit(six)[0] if "ahmad" in per_book and six else None
    without_new = mod.fuse_unit(old)[0] if set(NEW) & set(per_book) and old else None
    return {"n_chains": len(pooled), "n_used": used, "fused": fused, "best_single": single,
            "fused_six_only": six_only, "ahmad_delta": None if six_only is None else fused - six_only,
            "fused_without_new": without_new, "new_books_delta": None if without_new is None else fused - without_new,
            "bottleneck": bottleneck, "book_scores": {b: mod.fuse_unit(c)[0] for b, c in per_book.items()}}


def stored_scores_again(mod, units, clusters):
    """Score the stored clusters as the engine did (last unit with the number wins)."""
    by_num = {(u["book"], u["num"]): u["chains"] for u in units}
    stored = {c["cluster"]: c for c in load("eleven_books_clusters_fused_stem6.json")["clusters"]}
    bad = 0
    for c in clusters:
        got = score(mod, [(m["book"], by_num.get((m["book"], m["num"]), [])) for m in c["members"]])
        want = stored.get(c["cluster"])
        bad += (got is None) != (want is None) or (got is not None and abs(got["fused"] - want["fused"]) > 1e-9)
    if bad:
        raise ValueError(f"{bad} stored cluster scores are not reproduced")
    return stored


def key_of(u):
    return u["book"], str(u["num"]), u["companion"]


def compare(units, groups, scores, clusters, stored):
    """Stored clusters against candidate ones. A stored member is (book, number,
    Companion), so a match is by that key; Muslim numbers can fit several units."""
    keys = lambda c: tuple(sorted((m["book"], str(m["num"]), str(m["companion"])) for m in c["members"]))  # noqa: E731
    mine = defaultdict(list)
    for g in groups:
        mine[tuple(sorted((a, b, str(c)) for a, b, c in map(key_of, (units[i] for i in g))))].append(g)
    same, moved, has_m = 0, [], Counter()
    group_at = {i: n for n, g in enumerate(groups) for i in g}
    homes = defaultdict(set)
    for i, u in enumerate(units):
        homes[tuple(map(str, key_of(u)))].add(group_at.get(i))
    for c in clusters:
        hit = mine[keys(c)].pop() if mine[keys(c)] else None
        kind = "with_muslim" if "muslim" in c["books"] else "without_muslim"
        has_m[kind] += 1
        inside = set.intersection(*(homes[(m["book"], str(m["num"]), str(m["companion"]))] for m in c["members"])) - {None}
        has_m[kind + "_inside_one_candidate"] += bool(inside)
        if hit is None:
            continue
        same += 1
        has_m[kind + "_same_members"] += 1
        a, b = stored.get(c["cluster"]), scores[hit]
        if a and b:
            moved.append((b["fused"] - a["fused"], kind))
    return {"stored": len(clusters), "same_members": same, **has_m, "same_members_both_scored": len(moved),
            "of_these_score_changed": sum(abs(d) > 1e-9 for d, _ in moved),
            "of_these_changed_without_muslim": sum(abs(d) > 1e-9 and k == "without_muslim" for d, k in moved)}


def describe(units, groups, scores=None):
    books = [{units[i]["book"] for i in g} for g in groups]
    pairs = Counter(b for s in books for b in s)
    out = {"clusters": len(groups), "units": sum(map(len, groups)), "largest": max(map(len, groups)),
           "in_two_books_or_more": sum(len(s) > 1 for s in books), "with_a_unit_of": dict(sorted(pairs.items())),
           "only_muslim": sum(s == {"muslim"} for s in books),
           "bukhari_and_muslim": sum({"bukhari", "muslim"} <= s for s in books),
           "muslim_and_another_book": sum("muslim" in s and len(s) > 1 for s in books)}
    if scores:
        got = [s["fused"] for s in scores.values() if s]
        out |= {"scored": len(got), "fused_p50": round(statistics.median(got), 4)}
    return out


def suspect_chains():
    """Muslim positions whose stored chains the engine extracted from text that is not theirs (R6)."""
    with open(ROOT / "docs/proposals/muslim/muslim_recut_units.jsonl", encoding="utf-8") as fh:
        return {r["canonical_pos"] for r in map(json.loads, fh) if r["canonical_pos"] is not None and r["chains_changed"]}


def write_clusters(name, units, groups, scores, suspect):
    with open(OUT / name, "w", encoding="utf-8", newline="\n") as fh:
        for g in groups:
            members = [{k: units[i][k] for k in ("book", "pos", "num", "companion")}
                       | ({"chains_suspect": True} if units[i]["book"] == "muslim" and units[i]["pos"] in suspect else {}) for i in g]
            row = {"cluster": g[0], "books": sorted({m["book"] for m in members}), "n_units": len(g), "members": members}
            fh.write(json.dumps(row | (scores[g] or {"fused": None}), ensure_ascii=False) + "\n")


def draw(units, bodies, groups, scores, old_pairs):
    """New Bukhari-Muslim clusters for reading: SAMPLE of them, with full texts."""
    new = [g for g in groups if {"bukhari", "muslim"} <= {units[i]["book"] for i in g} and not old_pairs & set(both(units, g))]
    out = []
    for g in random.Random(SEED).sample(new, min(SAMPLE, len(new))):
        b, m = max(both(units, g), key=lambda p: jaccard(units[p[0]]["sig"], units[p[1]]["sig"]))
        out.append({"cluster": g[0], "n_units": len(g), "jaccard": round(jaccard(units[b]["sig"], units[m]["sig"]), 3),
                    "fused": scores[g] and scores[g]["fused"], "companion": units[b]["companion"],
                    **{units[i]["book"]: {"pos": units[i]["pos"], "num": units[i]["num"], "body": bodies[i]} for i in (b, m)}})
    return out, len(new)


def draw_full_only(units, bodies, pairs, shortcut):
    """Six Books pairs that the engine's shortcut leaves in different clusters."""
    at = {i: n for n, g in enumerate(shortcut) for i in g}
    only = [(i, j) for i, j in pairs if max(i, j) < len(bodies) and (at.get(i) is None or at.get(i) != at.get(j))]
    side = lambda i: {k: units[i][k] for k in ("book", "pos", "num")} | {"body": bodies[i]}  # noqa: E731
    return [{"jaccard": round(jaccard(units[i]["sig"], units[j]["sig"]), 3), "a": side(i), "b": side(j)}
            for i, j in random.Random(SEED).sample(sorted(only), min(SAMPLE, len(only)))], len(only)


def both(units, g):
    side = lambda name: [i for i in g if units[i]["book"] == name]  # noqa: E731
    return [(b, m) for b in side("bukhari") for m in side("muslim")]


def main():
    d, work = Path(os.environ.get("TEXT_DIR", "/tmp/texts")), os.environ.get("WORK", "/tmp/k5")
    units, bodies = all_units(d)
    mod = load_engine(work)
    clusters = load("eleven_books_clusters_stem6.json")["clusters"]
    stored = stored_scores_again(mod, units, clusters)
    old, new = ([(u["companion"], u[k]) for u in units] for k in ("stored_sig", "sig"))
    pairs = list(similar_pairs(new))
    groups = {"stored_texts_every_pair": components(similar_pairs(old)), "candidate": components(pairs),
              "stored_texts_engine_shortcut": sorted(map(tuple, cluster_by_rarest_stem(old))),
              "by_position_engine_shortcut": sorted(map(tuple, cluster_by_rarest_stem(new)))}
    cand, rule = groups["candidate"], groups["by_position_engine_shortcut"]
    scores = {g: score(mod, [(units[i]["book"], units[i]["chains"]) for i in g]) for g in {*cand, *rule}}
    old_pairs = {p for g in groups["stored_texts_every_pair"] for p in both(units, g)}
    sample, n_new = draw(units, bodies, cand, scores, old_pairs)
    full_only, n_full_only = draw_full_only(units, bodies, pairs, rule)
    suspect = suspect_chains()
    st = {"status": "CANDIDATE - not canonical; Pax adopts or rejects",
          "checks": {"six_books_signatures_reproduced": sum(u["book"] in KINDS for u in units),
                     "stored_clusters": len(clusters), "stored_cluster_scores_reproduced": len(stored)},
          "signatures_changed_by_position": dict(Counter(u["book"] for u in units if u["sig"] != u["stored_sig"])),
          "runs": {n: describe(units, g, {k: scores[k] for k in g} if g in (cand, rule) else None) for n, g in groups.items()},
          "candidate_against_stored": compare(units, cand, scores, clusters, stored),
          "engine_rule_against_stored": compare(units, rule, scores, clusters, stored),
          "similar_pairs": len(pairs), "six_books_pairs_only_the_full_comparison_joins": n_full_only,
          "new_bukhari_muslim_clusters": n_new,
          "muslim_members": sum(units[i]["book"] == "muslim" for g in cand for i in g),
          "muslim_members_with_suspect_chains": sum(units[i]["book"] == "muslim" and units[i]["pos"] in suspect for g in cand for i in g),
          "clusters_with_suspect_chains": sum(any(units[i]["book"] == "muslim" and units[i]["pos"] in suspect for i in g) for g in cand)}
    OUT.mkdir(parents=True, exist_ok=True)
    write_clusters("clusters_candidate.jsonl", units, cand, scores, suspect)
    write_clusters("clusters_engine_rule.jsonl", units, rule, scores, suspect)
    for name, x in (("clusters_stats.json", st), ("pairs_sample.json", {"bukhari_muslim": sample, "only_full_comparison": full_only})):
        (OUT / name).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(st, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
