"""K7: thin evidence behind Bukhari's chains (report only, read-only).

    K7_DIR=/tmp/k7 python3 tools/bukhari/thin_evidence.py
K7_DIR holds <book>_entries.jsonl and <book>_links_strict.jsonl for
book in jarh, mizan, kamil, tarikh, lisan (`git show HEAD:data/artifacts/<f>`).

1. Rank the rows that Bukhari chains use but that carry thin evidence:
   UNFITTED (no ent19 posterior) and SYNTHESIS (uid > 9830), by the number of
   Bukhari units whose candidate chain (docs/proposals/bukhari, v2.2) uses
   them; v61's count is shown beside. Likely Companions are listed apart:
   the model does not need critics' verdicts for them.
2. Synthesis -> backbone duplicate proposals (round-112 rule as written in
   TASKS B6): same name (the synthesis row's nasab equals the start of the
   backbone row's nasab, at least two name words) AND (>= 2 shared graph
   neighbours OR >= 1 shared neighbour of degree < 20).
3. Verdict-source coverage for the top 100 non-Companion thin rows: entries
   in al-Jarh wa al-Ta'dil, Mizan al-I'tidal, al-Kamil, al-Tarikh al-Kabir and
   Lisan al-Mizan whose nasab agrees with the row's over their common prefix
   (at least «X بن Y»), plus any existing strict link to the row.
Writes docs/proposals/bukhari/thin_evidence.json and thin_evidence.md.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CANON, ROOT, load_rows, norm, parse_header  # noqa: E402

OUT = ROOT / "docs" / "proposals" / "bukhari"
AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
SYNTH_FROM = 9831
BOOKS = {"jarh": "al-Jarh wa al-Ta'dil", "mizan": "Mizan al-I'tidal", "kamil": "al-Kamil",
         "tarikh": "al-Tarikh al-Kabir", "lisan": "Lisan al-Mizan"}
CONNECT = {"بن", "ابن", "بنت"}
COMPANION_LIST = {3482, 9106, 9114, 7302, 8417, 9722, 574, 9186, 879, 2322, 8826, 7146, 9717, 652}


def nasab(text, maxw=7):
    """Leading name words: ism (compound «عبد X», «ابو X») and «بن X» links."""
    w = [("بن" if x == "ابن" and i > 0 else x) for i, x in enumerate(norm(text).lstrip("- ").split())]
    if not w:
        return []
    out = w[:2] if w[0] in ("عبد", "ابو", "ام") and len(w) > 1 else w[:1]
    i = len(out)
    while i + 1 < len(w) and w[i] in CONNECT and len(out) < maxw:
        nxt = w[i + 1: i + 3] if w[i + 1] in ("عبد", "ابي", "ابو", "ام") else w[i + 1: i + 2]
        out += [w[i]] + nxt
        i += 1 + len(nxt)
    return out


def main():
    k7 = Path(os.environ.get("K7_DIR", "/tmp/k7"))
    rows = load_rows()
    core = [parse_header(r["header"])[1] for r in rows]
    names = [nasab(c) for c in core]
    # posteriors keyed entry|header[:20] (never positional)
    keys = {f"{p['entry']}|{p['header'][:20]}" for p in
            json.loads((CANON / "fit_pass1_ent19_posteriors.json").read_text(encoding="utf-8"))}
    fitted = {u for u, r in enumerate(rows) if f"{r['entry']}|{r['header'][:20]}" in keys}

    def companion(u):
        t = rows[u].get("taqrib")
        return bool(rows[u].get("is_sahabi")) or u in COMPANION_LIST or (isinstance(t, dict) and t.get("tabaqa") == 1)

    cand = json.loads((OUT / "bukhari_v2_chains.json").read_text(encoding="utf-8"))
    use_c = Counter(u for chs in cand.values() for u in {x for ch in chs for x in ch if x is not None})
    v61 = json.loads((CANON / "six_books_fused_v61.json").read_text(encoding="utf-8"))
    seen, use_v = set(), Counter()
    for u in v61["units"]["bukhari"]:
        k = u["num"].translate(AR)
        if k in seen:
            continue
        seen.add(k)
        use_v.update({x for ch in u.get("bound_chains") or [] for x in ch if x is not None})

    # the text's name behind each candidate link: a row whose own name does not
    # start like the name the text gives is a suspect binding (a binder error
    # onto a fragment row, e.g. uid 25 «فصل ...» for «الحميدي»), not thin evidence
    cnames = json.loads((OUT / "bukhari_v2_names.json").read_text(encoding="utf-8"))
    said = defaultdict(Counter)
    for k, chs in cand.items():
        for i, ch in enumerate(chs):
            for j, x in enumerate(ch):
                if x is not None and k in cnames and i < len(cnames[k]) and j < len(cnames[k][i]):
                    said[x][cnames[k][i][j]] += 1

    STOPW = {"روي", "عن", "له", "وعنه", "حدث", "قال", "يروي", "روى", "وقال", "في"}
    VERBS = {"رايت", "قال", "قالا", "قالت", "سمعت", "كان", "له", "امها"}

    def own_name_area(u):
        # the row's name area: header core up to the first «روى / عن / له ...»
        words = []
        for w in norm(rows[u]["header"]).lstrip("- ").split():
            if w in STOPW:
                break
            words.append("بن" if w == "ابن" and words else w)
        return " " + " ".join(words) + " "

    def suspect(u):
        """The text's commonest name for this row is not found in the row's
        own name area, as whole words (ibn-X and kunya forms allowed)."""
        m = said[u].most_common(1)
        if not m or m[0][0].startswith("KIN"):
            return False
        w = m[0][0].split()
        if w[0] in VERBS:
            return True
        area = own_name_area(u)
        forms = {" ".join(w), " ".join(w[:2])}
        if w[0] == "ابن":
            forms |= {"بن " + " ".join(w[1:]), "بن " + " ".join(w[1:2])}
        if w[0] in ("ابا", "ابي"):
            forms.add("ابو " + " ".join(w[1:]))
        if len(w) == 1 and w[0].startswith("ال"):
            forms.add(w[0][2:])
        if w[0].endswith("ا") and len(w[0]) > 3:
            forms.add(w[0][:-1])
        return not any(f" {f} " in area for f in forms if f)

    thin = []
    for u, n in use_c.items():
        kinds = [k for k, ok in (("unfitted", u not in fitted), ("synthesis", u >= SYNTH_FROM)) if ok]
        if kinds:
            thin.append({"uid": u, "name": " ".join(names[u]) or core[u][:40], "header": rows[u]["header"].strip()[:120],
                         "bukhari_units_candidate": n, "bukhari_units_v61": use_v.get(u, 0), "thin": kinds,
                         "likely_companion": companion(u), "suspect_binding": suspect(u),
                         "text_names": [m for m, _ in said[u].most_common(3)]})
    thin.sort(key=lambda r: -r["bukhari_units_candidate"])

    # ---- 2. synthesis -> backbone duplicates
    nb = defaultdict(set)
    with open(CANON / "graph_v49g2_edges.jsonl", encoding="utf-8") as fh:
        for line in fh:
            e = json.loads(line)
            nb[e["student"]].add(e["teacher"])
            nb[e["teacher"]].add(e["student"])
    by_prefix = defaultdict(list)
    for u in range(SYNTH_FROM):
        for k in range(2, len(names[u]) + 1):
            by_prefix[" ".join(names[u][:k])].append(u)
    merges = []
    for r in thin:
        s = r["uid"]
        if s < SYNTH_FROM or len(names[s]) < 2:
            continue
        for b in by_prefix.get(" ".join(names[s]), []):
            shared = nb[s] & nb[b]
            rare = [x for x in shared if len(nb[x]) < 20]
            if len(shared) >= 2 or rare:
                merges.append({"synthesis": s, "backbone": b, "synthesis_name": r["name"],
                               "backbone_header": rows[b]["header"].strip()[:100], "shared_neighbours": len(shared),
                               "rare_shared": len(rare), "bukhari_units": r["bukhari_units_candidate"],
                               "rule": ">=2 shared" if len(shared) >= 2 else ">=1 shared of degree<20"})
    by_syn = defaultdict(list)
    for m in merges:
        by_syn[m["synthesis"]].append(m)
    for s, ms in by_syn.items():
        for m in ms:
            m["unique_target"] = len(ms) == 1

    # ---- 3. verdict-source coverage, top 100 non-Companion thin rows
    entries, links = {}, {}
    for b in BOOKS:
        ents = [json.loads(line) for line in open(k7 / f"{b}_entries.jsonl", encoding="utf-8")]
        idx = defaultdict(list)
        for e in ents:
            nm = nasab(re.sub(r"[\[\(].*?[\]\)]", " ", e.get("header_raw") or ""))
            if len(nm) >= 3:
                idx[" ".join(nm[:3])].append((nm, e))
        entries[b] = idx
        links[b] = defaultdict(list)
        for line in open(k7 / f"{b}_links_strict.jsonl", encoding="utf-8"):
            lk = json.loads(line)
            if lk.get("entity") is not None and lk.get("status") == "LINKED":
                links[b][lk["entity"]].append(lk["entry_idx"])
    top = [r for r in thin if not r["likely_companion"] and not r["suspect_binding"]][:100]
    for r in top:
        nm = names[r["uid"]]
        cov = {}
        for b in BOOKS:
            # entry and row agree over their common nasab prefix (>= «X بن Y»)
            hits = [e for enm, e in entries[b].get(" ".join(nm[:3]), [])
                    if enm[:min(len(enm), len(nm))] == nm[:min(len(enm), len(nm))]] if len(nm) >= 3 else []
            cov[b] = {"entries": len(hits), "first": (hits[0].get("header_raw") or "")[:90] if hits else None,
                      "strict_link": bool(links[b].get(r["uid"]))}
        r["coverage"] = cov
        r["sources"] = [b for b in BOOKS if cov[b]["entries"] or cov[b]["strict_link"]]

    summary = {
        "bukhari_units": len(cand),
        "rows_used_by_candidate": len(use_c),
        "thin_rows_used": len(thin),
        "thin_unfitted": sum("unfitted" in r["thin"] for r in thin),
        "thin_synthesis": sum("synthesis" in r["thin"] for r in thin),
        "thin_likely_companions": sum(r["likely_companion"] for r in thin),
        "units_with_a_thin_non_companion_link": sum(
            1 for chs in cand.values() if any(x is not None and x not in fitted and not companion(x) for ch in chs for x in ch)),
        "thin_suspect_bindings": sum(r["suspect_binding"] for r in thin),
        "units_with_suspect_binding": sum(1 for chs in cand.values() if any(
            x is not None and x in {r["uid"] for r in thin if r["suspect_binding"]} for ch in chs for x in ch)),
        "merge_proposals": len(merges), "merge_proposals_unique_target": sum(m["unique_target"] for m in merges),
        "top100_with_any_source": sum(1 for r in top if r["sources"]),
        "top100_by_source": {b: sum(1 for r in top if b in r["sources"]) for b in BOOKS},
        "top100_unique_hit_by_source": {b: sum(1 for r in top if r["coverage"][b]["entries"] == 1) for b in BOOKS},
        "top100_no_name_key": sum(1 for r in top if len(names[r["uid"]]) < 3),
    }
    (OUT / "thin_evidence.json").write_text(json.dumps(
        {"status": "REPORT - proposals only; Pax decides", "summary": summary, "thin_rows": thin,
         "merge_proposals": merges, "top100": top}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return summary, thin, merges, top


if __name__ == "__main__":
    main()
