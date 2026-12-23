"""B6: Item-E tombstone candidates (proposal table only; nothing is merged).

    python3 tools/audits/tombstone_candidates.py

Question: which synthesis rows (uid > 9830) in data/canonical/tahdhib_merged_v49ks.jsonl
duplicate a backbone row, under the round-112 ruling 8b:
    tombstone only if the pair shares >= 2 graph neighbours,
    OR >= 1 shared neighbour that is rare (degree < 20).

Step 1, name match: the matcher of engine/dup_audit2.py, restated (not
imported: that script runs on import and reads an older file). A pair is a
name match when the normalised name cores are token-set equal, or share a
token prefix >= 8, or have token Jaccard >= 0.55 with the same first three
tokens. Rows already tombstoned (merged_into) are skipped on both sides.
Step 2, date gate (same as dup_audit2): median death within 10 years, or
Taqrib tabaqa within 1. The tabaqa is used as an identity gate here, not for
tuning any score.
Step 3, the round-112 neighbour rule on data/canonical/graph_v49g2.jsonl.
A neighbour is any teacher or student; degree = teachers + students.

Writes docs/proposals/tombstone_candidates.json.
"""
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "data" / "canonical"
OUT = ROOT / "docs" / "proposals" / "tombstone_candidates.json"
FIRST_SYNTH = 9831
RARE = 20


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = re.sub(r"[\u064b-\u065f\u0670]", "", s)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه"), ("ـ", "")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


CD = re.compile(r"^[خمدتسقعهأبج\s]+[:：]")
NUM = re.compile(r"^[\d\s٠-٩\-–:،.]*")


def core(h):
    h = CD.sub("", NUM.sub("", norm(h))).strip()
    h = re.split(r"[،(\[]", h)[0].strip()
    return " ".join(t.replace("ابن", "بن") for t in h.split())


def main():
    rows = [json.loads(l) for l in (CANON / "tahdhib_merged_v49ks.jsonl").open(encoding="utf-8")]
    nbrs = defaultdict(set)
    for l in (CANON / "graph_v49g2.jsonl").open(encoding="utf-8"):
        g = json.loads(l)
        for x in g["teachers"] + g["students"]:
            nbrs[g["row"]].add(x)
            nbrs[x].add(g["row"])
    deg = {k: len(v) for k, v in nbrs.items()}
    cores = [core(r.get("header") or "") for r in rows]
    live = [not r.get("merged_into") for r in rows]

    def tab(r):
        return (r.get("taqrib") or {}).get("tabaqa") or r.get("tabaqa_imputed")

    def gate(a, b):
        da, db = rows[a].get("med_death"), rows[b].get("med_death")
        if da and db:
            return "death" if abs(da - db) <= 10 else None
        ta, tb = tab(rows[a]), tab(rows[b])
        return "tabaqa" if ta and tb and abs(ta - tb) <= 1 else None

    by_set, by_prefix = defaultdict(list), defaultdict(list)
    for i in range(FIRST_SYNTH):
        t = cores[i].split()
        if t and live[i]:
            by_set[frozenset(t)].append(i)
            by_prefix[" ".join(t[:3])].append(i)

    counts, pairs = Counter(), []
    for s in range(FIRST_SYNTH, len(rows)):
        if not live[s]:
            counts["already_tombstoned"] += 1
            continue
        toks = cores[s].split()
        cands = {}
        for i in by_set.get(frozenset(toks), []) if toks else []:
            cands[i] = ("set_equal", len(toks))
        for i in by_prefix.get(" ".join(toks[:3]), []) if toks else []:
            ct = cores[i].split()
            pfx = 0
            for a, b in zip(toks, ct):
                if a != b:
                    break
                pfx += 1
            jac = len(set(toks) & set(ct)) / max(len(set(toks) | set(ct)), 1)
            if pfx >= 8 or jac >= 0.55:
                cands.setdefault(i, ("prefix" if pfx >= 8 else "jaccard", pfx))
        if not cands:
            counts["no_name_match"] += 1
            continue
        gated = [(i, k, gate(s, i)) for i, k in cands.items()]
        gated = [x for x in gated if x[2]]
        if not gated:
            counts["name_match_date_gate_fails"] += 1
            continue
        best = None
        for i, (kind, pfx), g in gated:
            shared = (nbrs[s] & nbrs[i]) - {s, i}
            rare = sorted(x for x in shared if deg.get(x, 0) < RARE)
            ok = len(shared) >= 2 or bool(rare)
            rec = {"synth": s, "synth_name": cores[s][:70], "target": i, "target_name": cores[i][:70], "name_match": kind,
                   "name_tokens": len(toks), "date_gate": g, "synth_death": rows[s].get("med_death"), "target_death": rows[i].get("med_death"),
                   "synth_degree": deg.get(s, 0), "target_degree": deg.get(i, 0), "shared": len(shared), "shared_rare": len(rare),
                   "shared_examples": [{"uid": x, "degree": deg.get(x, 0), "name": cores[x][:40]} for x in sorted(shared, key=lambda x: deg.get(x, 0))[:4]],
                   "synth_groups": len(rows[s].get("groups") or []), "target_groups": len(rows[i].get("groups") or []),
                   "n_targets_passing_gate": len(gated), "passes_rule": ok}
            if best is None or (rec["passes_rule"], rec["shared_rare"], rec["shared"]) > (best["passes_rule"], best["shared_rare"], best["shared"]):
                best = rec
        n_ok = sum(1 for i, _, _ in gated if len((nbrs[s] & nbrs[i]) - {s, i}) >= 2 or any(deg.get(x, 0) < RARE for x in (nbrs[s] & nbrs[i]) - {s, i}))
        best["n_targets_passing_rule"] = n_ok
        if n_ok == 1:
            cls = "CANDIDATE"
        elif n_ok > 1:
            cls = "AMBIGUOUS_several_targets_pass"
        elif deg.get(s, 0) == 0:
            cls = "UNTESTABLE_synthesis_row_has_no_graph_edges"
        else:
            cls = "HELD_rule_fails"
        best["class"] = cls
        counts[cls] += 1
        pairs.append(best)

    order = {"CANDIDATE": 0, "AMBIGUOUS_several_targets_pass": 1, "HELD_rule_fails": 2, "UNTESTABLE_synthesis_row_has_no_graph_edges": 3}
    pairs.sort(key=lambda r: (order[r["class"]], -r["shared_rare"], -r["shared"]))
    cand = [p for p in pairs if p["class"] == "CANDIDATE"]
    rep = {"status": "PROPOSAL - nothing merged; Pax and Gemini adopt or reject each row",
           "synthesis_rows": len(rows) - FIRST_SYNTH, "counts": dict(counts),
           "candidates": len(cand), "candidates_by_name_match": dict(Counter(p["name_match"] for p in cand)),
           "candidates_short_name_under_4_tokens": sum(p["name_tokens"] < 4 for p in cand),
           "candidates_passing_only_by_two_common_neighbours": sum(p["shared_rare"] == 0 for p in cand),
           "verdict_groups_on_candidate_synthesis_rows": sum(p["synth_groups"] for p in cand),
           "pairs": pairs}
    OUT.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k != "pairs"}, ensure_ascii=False, indent=1))
    for p in cand[:12]:
        print(f"  {p['synth']} -> {p['target']} | {p['name_match']:9s} shared {p['shared']} rare {p['shared_rare']} | {p['synth_name'][:40]} || {p['target_name'][:40]}")


if __name__ == "__main__":
    main()
