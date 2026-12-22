"""B1: key-uniqueness audit of the canonical stack (report only, read-only).

    python3 tools/audits/key_uniqueness.py
Writes docs/proposals/key_uniqueness_audit.json. For every artifact that
identifies a unit or a narrator by a key, it counts rows, the key convention
in use, and how many keys are not unique. Positional alignment between
artifacts is measured where a key cannot be trusted.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANON, UNITS = ROOT / "data" / "canonical", ROOT / "data" / "units"
OUT = ROOT / "docs" / "proposals" / "key_uniqueness_audit.json"


def jl(p):
    with open(p, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                yield json.loads(line)


def dup_stats(keys):
    c = Counter(keys)
    dups = {k: v for k, v in c.items() if v > 1}
    return {"rows": len(keys), "distinct": len(c), "duplicate_keys": len(dups),
            "rows_under_a_duplicate_key": sum(dups.values()), "max_multiplicity": max(c.values(), default=0)}


def types(vals):
    return dict(Counter(type(v).__name__ for v in vals))


def main():
    rep = {"units": {}, "sidecars": {}, "narrators": {}}

    # ---- fused unit files: the spine every sidecar joins to
    fused = {}
    for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
        for book, us in json.loads((CANON / name).read_text(encoding="utf-8"))["units"].items():
            fused[book] = us
            e = {"artifact": name, "fields": sorted(k for k in us[0] if k != "bound_chains"),
                 "num_type": types(u.get("num") for u in us), "by_num": dup_stats([str(u.get("num")) for u in us])}
            if "seq" in us[0]:
                e["seq_type"] = types(u.get("seq") for u in us)
                e["by_seq"] = dup_stats([u.get("seq") for u in us])
            e["scored"] = sum(1 for u in us if u.get("fused") is not None)
            # can (num, fused) disambiguate? only for scored units
            e["by_num_and_fused_scored"] = dup_stats([(str(u["num"]), u["fused"]) for u in us if u.get("fused") is not None])
            rep["units"][book] = e

    # ---- sidecars
    def sidecar(name, rows, key_field="key"):
        by_book = defaultdict(list)
        for r in rows:
            by_book[r["book"]].append(r)
        out = {}
        for book, rs in by_book.items():
            e = {"rows": len(rs), "key_type": types(r[key_field] for r in rs),
                 "by_key": dup_stats([str(r[key_field]) for r in rs])}
            us = fused.get(book)
            if us:
                nums = Counter(str(u["num"]) for u in us)
                seqs = {str(u.get("seq")) for u in us if u.get("seq") is not None}
                e["key_is"] = ("seq" if seqs and all(str(r[key_field]) in seqs for r in rs)
                               and not all(str(r[key_field]) in nums for r in rs) else "num")
                e["rows_whose_key_is_ambiguous_in_fused"] = sum(1 for r in rs if nums.get(str(r[key_field]), 0) > 1) \
                    if e["key_is"] == "num" else 0
                if "fused" in rs[0]:
                    scored = [u for u in us if u.get("fused") is not None]
                    if len(scored) == len(rs):
                        e["positional_vs_scored_units"] = sum(
                            1 for u, r in zip(scored, rs)
                            if r["fused"] == u["fused"] and str(r[key_field]) in (str(u["num"]), str(u.get("seq"))))
                    pairs = Counter((str(u["num"]), u["fused"]) for u in us if u.get("fused") is not None)
                    pairs.update((str(u.get("seq")), u["fused"]) for u in us if u.get("fused") is not None and u.get("seq") is not None)
                    e["joinable_on_key_and_fused"] = sum(1 for r in rs if pairs.get((str(r[key_field]), r["fused"]), 0) >= 1)
                    e["ambiguous_on_key_and_fused"] = sum(1 for r in rs if pairs.get((str(r[key_field]), r["fused"]), 0) > 1
                                                          and e["key_is"] == "num")
            out[book] = e
        rep["sidecars"][name] = out

    sidecar("tahdhib_core_columns.jsonl (Item D)", list(jl(CANON / "tahdhib_core_columns.jsonl")))
    sidecar("report_layer_intervals.jsonl (Item G)", list(jl(CANON / "report_layer_intervals.jsonl")))
    matn = list(jl(UNITS / "matn_units.jsonl"))
    sidecar("matn_units.jsonl", matn, "num")
    for book in {r["book"] for r in matn}:
        rs = [r for r in matn if r["book"] == book]
        us = fused.get(book, [])
        rep["sidecars"]["matn_units.jsonl"][book]["idx_is_position"] = sum(
            1 for r in rs if r["idx"] < len(us) and str(us[r["idx"]]["num"]) == str(r["num"]))
    sidecar("item7_cluster_units.jsonl", list(jl(UNITS / "item7_cluster_units.jsonl")), "num")
    members = [{"book": m["book"], "num": m["num"], "companion": m["companion"]}
               for c in json.loads((CANON / "eleven_books_clusters_stem6.json").read_text(encoding="utf-8"))["clusters"]
               for m in c["members"]]
    sidecar("eleven_books_clusters_stem6.json members", members, "num")

    # ---- narrator keys
    rows = list(jl(CANON / "tahdhib_merged_v49ks.jsonl"))
    rep["narrators"]["tahdhib_merged_v49ks.jsonl"] = {
        "rows": len(rows), "note": "uid = row index (used by every chain, edge and Layer-3 row)",
        "by_entry": dup_stats([str(r.get("entry")) for r in rows]),
        "empty_entry": sum(1 for r in rows if not str(r.get("entry") or "").strip()),
        "by_entry_and_header20": dup_stats([f"{r.get('entry')}|{(r.get('header') or '')[:20]}" for r in rows]),
        "by_entry_and_full_header": dup_stats([f"{r.get('entry')}|{r.get('header') or ''}" for r in rows]),
    }
    key_rows = defaultdict(list)
    for uid, r in enumerate(rows):
        key_rows[f"{r.get('entry')}|{(r.get('header') or '')[:20]}"].append(uid)
    post = json.loads((CANON / "fit_pass1_ent19_posteriors.json").read_text(encoding="utf-8"))
    multi = [p for p in post if len(key_rows.get(f"{p['entry']}|{p['header'][:20]}", [])) > 1]
    unresolved_rows = set()
    for p in multi:
        uids = key_rows[f"{p['entry']}|{p['header'][:20]}"]
        if len([u for u in uids if rows[u]["header"] == p["header"]]) != 1:
            unresolved_rows.update(uids)
    rep["narrators"]["fit_pass1_ent19_posteriors.json"] = {
        "rows": len(post), "key": "entry|header[:20] (a list, never positional)",
        "by_key": dup_stats([f"{p['entry']}|{p['header'][:20]}" for p in post]),
        "posteriors_matching_no_row": sum(1 for p in post if f"{p['entry']}|{p['header'][:20]}" not in key_rows),
        "posteriors_whose_key_hits_several_rows": len(multi),
        "tahdhib_rows_left_ambiguous_after_exact_header": len(unresolved_rows),
        "ambiguous_row_uids": sorted(unresolved_rows),
    }
    for name, a, b in (("graph_v49g2_edges.jsonl", "student", "teacher"), ("layer3_edges_ent20h.jsonl", "student_uid", "teacher_uid")):
        es = list(jl(CANON / name))
        rep["narrators"][name] = {"key": f"({a}, {b}) row indices", "by_pair": dup_stats([(e[a], e[b]) for e in es]),
                                  "uids_out_of_range": sum(1 for e in es if not (0 <= e[a] < len(rows) and 0 <= e[b] < len(rows)))}

    OUT.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    return rep


if __name__ == "__main__":
    r = main()
    for book, e in r["units"].items():
        print(f"{book:13s} units {e['by_num']['rows']:6d} dup-num keys {e['by_num']['duplicate_keys']:5d} rows under dup {e['by_num']['rows_under_a_duplicate_key']:5d}"
              f" | seq dup {e.get('by_seq', {}).get('duplicate_keys', '-')} | (num,fused) dup among scored {e['by_num_and_fused_scored']['duplicate_keys']}")
    for name, books in r["sidecars"].items():
        print("==", name)
        for b, e in books.items():
            print("  ", b, {k: v for k, v in e.items() if k != "by_key"}, "dupkeys", e["by_key"]["duplicate_keys"])
    print(json.dumps(r["narrators"], ensure_ascii=False)[:1500])
