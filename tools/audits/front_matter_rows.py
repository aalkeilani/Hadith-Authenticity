"""B3: non-narrator rows in the narrator table, and what binds to them (report only).

    python3 tools/audits/front_matter_rows.py
Reads data/canonical only. Writes docs/proposals/front_matter_rows_audit.json.

tahdhib_merged_v49ks.jsonl holds one row per narrator; the row index (uid) is
what every chain binds to. Some rows are not narrators. They are classified
conservatively, on the header text and on whether the row carries any
biography data (teacher / student lists, critics' verdict groups):

  front_matter   rows before the first biography section («من اسمه أحمد»): the
                 editor's introduction and al-Mizzi's preface, even where a
                 row picked up garbage lists
  alias_list     laqab / kunya lookup lists («بندار، هو: محمد بن بشار. • ...»)
  cross_ref      pointers and mubhamat notes («X. عن: ... في ...», «تقدم», «يأتي»)
  fragment       a header that starts mid-sentence («حنبل: كان من معادن الصدق»)
                 with NO biography data
  fragment_data  the same kind of header, but the row carries lists or
                 verdicts: real narrator data filed under a broken header
An empty `entry` number alone is NOT a signal: 2,106 backbone rows lack one
and most are real narrators.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "data" / "canonical"
OUT = ROOT / "docs" / "proposals" / "front_matter_rows_audit.json"
SYNTH_FROM = 9831
HARAKAT = re.compile("[\u064B-\u0652\u0670\u0640]")
SIGLA = re.compile(r"^\s*[\d٠-٩]*\s*-?\s*\(?(?:تمييز\)?\s*)?(?:[خمدتسقع٤]|بخ|خت|عخ|مد|قد|سي|كن|عس|فق|مق|تم|ص|ل|ر|ي|ز|كد|قر)(?:\s+(?:[خمدتسقع٤]|بخ|خت|عخ|مد|قد|سي|كن|عس|فق|مق|تم|ص|ل|ر|ي|ز|كد|قر))*\s*:")
SENTENCE_START = re.compile(r"^(?:و?قال|و?كان|و?روى|و?رأى|و?رايت|و?ذكر|و?هو|و?قيل|و?يقال|و?له|و?في|و?من|و?عن|و?على|و?الى|و?ثم|و?قد|و?لم|و?ان|و?كذا|و?هذا|و?اخرجه|و?حدثنا|و?اخبرنا)\s")
EARLY_SAID = re.compile(r"^(?:\S+\s+){0,3}\S*[:.]\s*(?:و?قال|و?كان|رايت|روى له|روي له)\b")


def n(s):
    s = HARAKAT.sub("", s or "")
    return re.sub(r"\s+", " ", s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي")).strip()


def classify(uid, r, first_bio):
    h = n(r.get("header"))
    data = bool(r.get("teachers_n") or r.get("students_n") or r.get("groups"))
    if uid < first_bio:
        return "front_matter"
    if SIGLA.match(h) or str(r.get("entry") or "").strip():
        return None                                    # a numbered / coded biography
    if re.match(r"^(?:من اسمه|باب|حرف|ذكر من)\b", h):
        return None                                    # a biography under its section title
    if re.match(r"^و?من الاوهام", h):
        return "cross_ref"                             # «ومن الأوهام»: a note on a name that is an error
    head = h[:90]
    if "•" in head or re.search(r"،?\s*هو:?\s", head[:40]) and "•" in h:
        return "alias_list" if not data else None
    frag = bool(SENTENCE_START.match(h) or EARLY_SAID.match(h))
    if frag:
        return "fragment_data" if data else "fragment"
    if not data and (re.search(r"\.\s*عن:\s", head) or re.search(r"تقدم في|ياتي في|في ترجمه", head)):
        return "cross_ref"
    return None


def main():
    rows = [json.loads(line) for line in open(CANON / "tahdhib_merged_v49ks.jsonl", encoding="utf-8")]
    # the biographies start at the first «من اسمه ...» section; one earlier row
    # with an entry number (a misplaced kunya entry) is kept as a biography
    first_sec = next(u for u, r in enumerate(rows) if n(r.get("header")).startswith("من اسمه"))
    first_bio = first_sec
    while first_bio > 0 and str(rows[first_bio - 1].get("entry") or "").strip():
        first_bio -= 1
    cls = {}
    for uid, r in enumerate(rows[:SYNTH_FROM]):
        c = classify(uid, r, first_bio)
        if c:
            cls[uid] = c
    post_keys = {f"{p['entry']}|{p['header'][:20]}" for p in
                 json.loads((CANON / "fit_pass1_ent19_posteriors.json").read_text(encoding="utf-8"))}
    deg = Counter()
    for line in open(CANON / "graph_v49g2_edges.jsonl", encoding="utf-8"):
        e = json.loads(line)
        deg[e["student"]] += 1
        deg[e["teacher"]] += 1

    use_units, use_links = defaultdict(Counter), defaultdict(Counter)
    totals = {}
    for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
        for book, us in json.loads((CANON / name).read_text(encoding="utf-8"))["units"].items():
            tl = tu = 0
            for u in us:
                seen = set()
                for ch in u.get("bound_chains") or []:
                    for x in ch:
                        if isinstance(x, int):
                            tl += 1
                            if x in cls:
                                use_links[book][x] += 1
                                seen.add(x)
                for x in seen:
                    use_units[book][x] += 1
                tu += 1
            totals[book] = {"units": tu, "bound_links": tl}

    by_class = Counter(cls.values())
    books = {}
    for book, t in totals.items():
        e = {"units": t["units"], "bound_links": t["bound_links"]}
        for c in by_class:
            e[c] = {"links": sum(v for x, v in use_links[book].items() if cls[x] == c),
                    "units": len({1 for _ in ()})}
        # units touching each class (a unit can touch several rows of a class)
        e["links_to_non_narrator_rows"] = sum(v for x, v in use_links[book].items() if cls[x] != "fragment_data")
        e["links_to_fragment_data_rows"] = sum(v for x, v in use_links[book].items() if cls[x] == "fragment_data")
        books[book] = e
    # units per book touching any strict non-narrator row: recount exactly
    for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
        for book, us in json.loads((CANON / name).read_text(encoding="utf-8"))["units"].items():
            strict = frag = 0
            for u in us:
                xs = {x for ch in u.get("bound_chains") or [] for x in ch if isinstance(x, int) and x in cls}
                strict += any(cls[x] != "fragment_data" for x in xs)
                frag += any(cls[x] == "fragment_data" for x in xs)
            books[book]["units_with_non_narrator_row"] = strict
            books[book]["units_with_fragment_data_row"] = frag
            for c in by_class:
                books[book].pop(c, None)

    tot_links = Counter()
    tot_units = Counter()
    for book in totals:
        tot_links.update(use_links[book])
        tot_units.update(use_units[book])
    table = [{"uid": u, "class": c, "header": rows[u]["header"].strip()[:110], "teachers_n": rows[u].get("teachers_n") or 0,
              "students_n": rows[u].get("students_n") or 0, "verdict_groups": len(rows[u].get("groups") or []),
              "graph_degree": deg[u],
              "has_posterior": f"{rows[u].get('entry')}|{(rows[u].get('header') or '')[:20]}" in post_keys,
              "units_binding": tot_units[u], "links_binding": tot_links[u]} for u, c in sorted(cls.items())]
    rep = {
        "backbone_rows": SYNTH_FROM, "first_biography_row": first_bio,
        "rows_without_entry_number": sum(1 for r in rows[:SYNTH_FROM] if not str(r.get("entry") or "").strip()),
        "rows_by_class": dict(by_class),
        "rows_bound_by_some_chain": {c: sum(1 for t in table if t["class"] == c and t["links_binding"]) for c in by_class},
        "non_narrator_rows_with_graph_edges": sum(1 for t in table if t["class"] != "fragment_data" and t["graph_degree"]),
        "non_narrator_rows_with_posterior": sum(1 for t in table if t["class"] != "fragment_data" and t["has_posterior"]),
        "books": books, "rows": table,
    }
    OUT.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k not in ("rows", "books")}, ensure_ascii=False))
    for b, e in books.items():
        print(f"{b:13s} units {e['units']:6d} | units with a non-narrator row {e['units_with_non_narrator_row']:5d} ({e['links_to_non_narrator_rows']} links)"
              f" | with a fragment-data row {e['units_with_fragment_data_row']:5d} ({e['links_to_fragment_data_rows']} links)")
    return rep


if __name__ == "__main__":
    rep = main()
    for c in rep["rows_by_class"]:
        top = sorted((t for t in rep["rows"] if t["class"] == c), key=lambda t: -t["links_binding"])[:6]
        print("==", c)
        for t in top:
            print("  ", t["uid"], t["links_binding"], "|", t["header"][:80])
