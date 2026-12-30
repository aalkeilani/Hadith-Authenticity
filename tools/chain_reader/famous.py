"""B24: famous Companions at the end of a chain.  Why does the binder miss them, and what does a table of their rows change?

    python tools/chain_reader/famous.py [--names DIR/written_names.jsonl] [--workers 12] [--write] [--heldout]      (about a minute; numpy, scipy)

Works on the chains that B20 published (docs/proposals/chain_reader/<book>.jsonl), so nothing is read or bound again.  First every
chain is scored as it is: the scores must be B20's, or the tool stops.  Read-only over data/ and engine/.

The table is docs/proposals/chain_reader/famous_companions.tsv:
    name       the last name of a chain, spelling folded, «a|b» for several ways to write it
    row        his row              heading    words that the heading of this row must hold (checked at every run)
    after      only behind these men («his father» behind Salim)          not_after  never behind these men (Hafsa behind Ayyub is Bint Sirin)
It is used for the last man of a chain of three names or more, and never behind a man of `LATE`, who met no Companion: there the
name is another man's («شعبة عن جابر»), or somebody is missing.  A name that several Companions fit («عبد الله», «سعد») is not in it.

--names    also counts the wrong last links of the stored chains, and how many of them the audits B10 to B23 mark
--write    fills famous.json and famous_scores.jsonl: {"book", "pos", "score", "last": [[chain, row], ...]} for every hadith that changes"""
import argparse
import inspect
import json
import statistics
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT / "tools" / "audits"), str(ROOT / "explorer")]
import short_chains as sc  # noqa: E402
import written_names as wn  # noqa: E402
from no_name import DOCS  # noqa: E402
from provenance_replay import prepare  # noqa: E402
from wrong_bindings import CANON, scored_part  # noqa: E402
from wrong_panel import FOLD, MARKS  # noqa: E402

OUT = DOCS / "chain_reader"
TABLE = OUT / "famous_companions.tsv"
FIELDS = ("name", "row", "after", "not_after", "heading")
FATHER = "ابيه"
SAME = {"ابي": FATHER, "اباه": FATHER}
LATE = frozenset(("شعبه|سفيان|وكيع|شريك|حماد|الاعمش|ابن جريج|مسعر|شيبان|ابو عوانه|ابن وهب|عبد الله بن مسلمه|ابو اسامه|عبد الرزاق|هشيم|معمر|مالك|الليث|زهير|"
                  "عثمان بن عمر|عبيد الله بن موسي|مروان بن محمد|شعيب بن ابي حمزه|يحيي بن سعيد القطان|عبد الرحمن بن مهدي|جرير بن عبد الحميد").split("|"))
IBN_UMAR, HIS_DEATH = 3482, 73              # the row holds the year 224 of another man; his heading's man died in 73 or 74
SEEN = []


# ---------------------------------------------------------------- the table

def plain(name):
    return " ".join(sc.fold(name.split()))


def headings():
    text = (CANON / "tahdhib_merged_v49ks.jsonl").read_text(encoding="utf-8")
    return [" ".join(MARKS.sub("", json.loads(line).get("header") or "").translate(FOLD).split()) for line in text.splitlines()]


def read_table(path=TABLE, heads=None):
    """name -> [(row, after, not after)].  Stops when a row's heading does not hold the words written beside it."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    if tuple(head.split("\t")) != FIELDS:
        raise ValueError(f"{path.name}: other columns than {FIELDS}")
    heads, out = heads or headings(), defaultdict(list)
    for line in lines:
        names, row, after, not_after, words = line.split("\t")
        if words not in heads[int(row)]:
            raise ValueError(f"row {row} is not «{words}»: {heads[int(row)][:80]}")
        for name in names.split("|"):
            out[name].append((int(row), frozenset(filter(None, after.split("|"))), frozenset(filter(None, not_after.split("|")))))
    return dict(out)


def own_row(names, table):
    """The row of the last of these names, or None where the table does not say."""
    if len(names) < 3 or plain(names[-2]) in LATE:
        return None
    last, before = plain(names[-1]), plain(names[-2])
    return next((row for row, after, never in table.get(SAME.get(last, last), ()) if (before in after if after else before not in never)), None)


def put_right(chain, table):
    """-> (the rows of a chain, the last man from the table; his row if that changes something)"""
    rows = [link[1] for link in chain]
    own = None if len(chain[-1]) > 2 and chain[-1][2] else own_row([link[0] for link in chain], table)
    return ([*rows[:-1], own], own) if own is not None and own != rows[-1] else (rows, None)


# ---------------------------------------------------------------- the engine, in several processes

def start(folder):
    wn.load_engine(folder)
    fus = wn.MUS.fus
    # the engine's own binder, which now also keeps every candidate of a name, not only the best four
    source, cut = inspect.getsource(fus.bind_chain), "cand_lists.append(scored[:4])"
    if source.count(cut) != 1:
        raise ValueError("bind_chain changed")
    space = dict(vars(fus), SEEN=SEEN)
    exec(source.replace(cut, "SEEN.append(scored); " + cut), space)
    fus.candidates = space["bind_chain"]


def fuse_part(job):
    """[(rows of the chains, with Ibn Umar's own death year?)] -> scores"""
    fus, out = wn.MUS.fus, []
    row = fus.rows[IBN_UMAR]
    stored = row.get("death_candidates")
    for chains, own_year in job:
        row["death_candidates"] = [{"value": HIS_DEATH}] if own_year else stored
        out.append(fus.fuse_unit(chains)[0])
    row["death_candidates"] = stored
    return out


def candidates_part(job):
    """[(name, own row)] -> {"stub", "place", "score", "first", "first score"}: where his own row stands among all rows the name fits"""
    fus, out = wn.MUS.fus, []
    for name, own in job:
        SEEN.clear()
        fus.candidates([name])
        scored, r = SEEN[0] if SEEN else [], fus.rows[own]
        place = next((n for n, (_, uid) in enumerate(scored) if uid == own), None)
        out.append({"stub": not ((r.get("teachers_n") or 0) + (r.get("students_n") or 0) or r.get("groups")), "place": None if place is None else place + 1,
                    "score": None if place is None else round(float(scored[place][0]), 2), "first": int(scored[0][1]) if scored else None,
                    "first score": round(float(scored[0][0]), 2) if scored else None})
    return out


def comma_part(job):
    """The binder cuts «.,؛:» off a heading's words, but not the Arabic comma: «الخدري،» is another word than «الخدري» there.
    [(name, own row)] -> how many rows lose a word by it, and whether his row is found with the comma cut off."""
    fus, own = wn.MUS.fus, {row for _, row in job}
    hidden = {i for i, words in enumerate(fus.full_toks) if any(w.endswith("،") and w.strip("،.,؛:") not in words for w in words)}
    before = candidates_part(job)
    fus.tok2ent.clear()
    for i, text in enumerate(fus.fulls):                         # this process ends after this; nothing else is bound in it
        fus.full_toks[i] = {w.strip("،.,؛:") for w in text.split()} - {""}
        for w in fus.full_toks[i]:
            fus.tok2ent[w].add(i)
    after = candidates_part(job)
    count = lambda found: {"first": sum(f["place"] == 1 for f in found), "among the best four": sum(f["place"] is not None and f["place"] <= 4 for f in found),  # noqa: E731
                           "not found": sum(f["place"] is None for f in found)}
    return {"rows": len(fus.rows), "rows with a word hidden by the comma": len(hidden), "men of the table": len(own), "of them with a hidden word": len(own & hidden),
            "names of the table": len(job), "his own row, now": count(before), "his own row, comma cut off": count(after)}


def in_parts(pool, work, items, size):
    return [x for part in pool.map(work, [items[i:i + size] for i in range(0, len(items), size)]) for x in part]


# ---------------------------------------------------------------- the trial again

def load_trial():
    return [{"book": b, **json.loads(line)} for b in sc.BOOKS for line in (OUT / f"{b}.jsonl").read_text(encoding="utf-8").splitlines()]


def distinct(chains):
    return [c for i, c in enumerate(chains) if c not in chains[:i]]


def mid(xs):
    return round(statistics.median(xs), 3) if xs else None


def why_wrong(wrong, found):
    """The three causes, counted in chains.  `wrong`: Counter of (name, own row)."""
    out = Counter()
    for (name, own), n in wrong.items():
        f = found[name, own]
        out["his row is an empty entry (1.2 points less)" if f["stub"] else "the name does not lead to his row" if f["place"] is None else
            "his row is not among the best four" if f["place"] > 4 else "his row is among the best four, another fits the man before better"] += n
    return dict(out.most_common())


def groups(units, scores):
    """What the table changes, over all books or one."""
    b20, table, year = scores
    both = [(b20[i], table[i], year[i]) for i in units if None not in (b20[i], table[i], year[i])]
    return {"hadiths": len(units), "scored: B20": sum(b20[i] is not None for i in units), "scored: table": sum(table[i] is not None for i in units),
            "gain a score": sum(b20[i] is None and table[i] is not None for i in units), "lose the score": sum(b20[i] is not None and table[i] is None for i in units),
            "scored in all": len(both), "median: B20, table, table and his own death year": [mid([x[k] for x in both]) for k in range(3)],
            "up by more than 0.01": sum(t - b > .01 for b, t, _ in both), "down by more than 0.01": sum(t - b < -.01 for b, t, _ in both)}


def gold(units, last, splits):
    """The hand-read chains of Bukhari: B20's rows and the rows with the table, by tools/bukhari/measure.py."""
    sys.path.insert(0, str(ROOT / "tools" / "bukhari"))
    import measure
    read, nums = [g for s in splits for g in measure.load_gold(s)], sc.bukhari_nums()
    b20, table = {}, {}
    for u, rows in zip(units, last):
        if u["book"] == "bukhari":
            b20.setdefault(nums[u["pos"]], [[link[1] for link in c] for c in u["chains"]])
            table.setdefault(nums[u["pos"]], rows)
    hit = lambda chains: sum(any(c and c[-1] == g["uids"][-1] for c in chains.get(g["num"], [])) for g in read if g["uids"][-1] is not None)  # noqa: E731
    return {"last man on the hand-read row": {"of": sum(g["uids"][-1] is not None for g in read), "B20": hit(b20), "table": hit(table)},
            "B20": measure.score(b20, read), "table": measure.score(table, read)}


def men(units, table, heads):
    """Per man of the table: chains that end with him, on his own row, and the most frequent other rows; -> also every wrong (name, row)."""
    count, wrong = defaultdict(Counter), Counter()
    for u in units:
        for c in u["chains"]:
            own = None if len(c[-1]) > 2 and c[-1][2] else own_row([link[0] for link in c], table)
            if own is not None:
                father = plain(c[-1][0]) in SAME or plain(c[-1][0]) == FATHER
                count[own, father][c[-1][1]] += 1
                if c[-1][1] != own and not father:
                    wrong[plain(c[-1][0]), own] += 1
    each = [{"row": own, **({"as": "his father"} if father else {}), "heading": heads[own][:60], "chains": c.total(), "own row": c[own],
             "others": [[uid, n, heads[uid][:50] if uid is not None else "no row"] for uid, n in c.most_common(4) if uid != own][:3]}
            for (own, father), c in sorted(count.items(), key=lambda kv: -kv[1].total())]
    return each, wrong


# ---------------------------------------------------------------- the stored chains

def stored_links(path, table):
    """The wrong last links of the stored chains, and what the earlier audits say of them."""
    from given_names import EARLIER
    from unnamed_rows import marked
    from wrong_bindings import scores
    marks, fused = marked((*EARLIER, "given_names")), scores()
    going_on = {(r["book"], r["pos"], s[0]) for r in map(json.loads, (DOCS / "short_chains_units.jsonl").read_text(encoding="utf-8").splitlines()) for s in r["short"]}
    count, open_, hadiths, scored = Counter(), Counter(), set(), set()
    for r in map(json.loads, path.read_text(encoding="utf-8").splitlines()):
        for c, chain in enumerate(r["chains"]):
            own = None if chain[-1][2] else own_row([link[0] for link in chain], table)
            if own is None:
                continue
            count["chains that end with a man of the table"] += 1
            if (r["book"], r["pos"], c) in going_on:             # «جابر» may be al-Juʿfi there: the text goes on with another man
                count["left out: the text goes on after him"] += 1
            elif chain[-1][1] == own:
                count["on his own row"] += 1
            elif chain[-1][1] is None:
                count["no row"] += 1
            elif (r["book"], r["pos"], c, len(chain) - 1) in marks:
                count["wrong, marked by B10 to B23"] += 1
            else:
                count["wrong, not marked"] += 1
                open_[plain(chain[-1][0]), chain[-1][1], own] += 1
                hadiths.add((r["book"], r["pos"]))
                if fused[r["book"]][r["pos"]] is not None and len(chain) - 1 in scored_part(chain):
                    scored.add((r["book"], r["pos"]))
    return {**count, "not marked: hadiths": len(hadiths), "not marked: scored hadiths": len(scored),
            "not marked, name, row, own row": [[*k, n] for k, n in open_.most_common(40)], "not marked: pairs": len(open_)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--names", type=Path)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--heldout", action="store_true", help="also the held-out hand-read chains; for the final report only")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    names = args.names.resolve() if args.names else None                 # load_engine changes the folder
    heads = headings()
    table, units = read_table(heads=heads), load_trial()
    each, wrong = men(units, table, heads)
    changed = [[put_right(c, table) for c in u["chains"]] for u in units]
    old = [distinct([[link[1] for link in c] for c in u["chains"]]) for u in units]
    new = [distinct([rows for rows, _ in chains]) for chains in changed]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        folder, _ = prepare(Path(tmp), "fusion_v49e10.py", [])
        with ProcessPoolExecutor(args.workers, initializer=start, initargs=(folder,)) as pool:
            n = len(units)
            jobs = [(c, False) for c in old] + [(c, False) for c in new] + [(c, True) for c in new]
            flat = in_parts(pool, fuse_part, jobs, 1000)
            found = dict(zip(wrong, in_parts(pool, candidates_part, list(wrong), 8)))
        with ProcessPoolExecutor(1, initializer=start, initargs=(folder,)) as pool:
            comma = pool.submit(comma_part, [(name, lines[0][0]) for name, lines in table.items() if name != FATHER]).result()
    scores = flat[:n], flat[n:2 * n], flat[2 * n:]
    differ = [(u["book"], u["pos"]) for u, s in zip(units, scores[0]) if (s is None) != (u["score"] is None) or s is not None and abs(s - u["score"]) > 6e-6]
    if differ:
        raise ValueError(f"these are not B20's scores: {len(differ)} hadiths, {differ[:5]}")
    lost = [i for i, u in enumerate(units) if u["stored"] is not None and u["score"] is None]
    his = [i for i, chains in enumerate(new) if any(c[-1] == IBN_UMAR for c in chains)]
    of_men, fathers = [m for m in each if "as" not in m], [m for m in each if "as" in m]
    total = lambda ms: {"chains": sum(m["chains"] for m in ms), "on his own row": sum(m["own row"] for m in ms)}  # noqa: E731
    result = {
        "status": "a trial, not canonical", "men in the table": len({m["row"] for m in of_men}),
        "last man": total(of_men), "last man is «his father»": total(fathers),
        "why the binder misses them, chains": why_wrong(wrong, found),
        "examples": [{"name": name, "own row": own, "chains": k, **found[name, own], "first is": heads[found[name, own]["first"]][:50] if found[name, own]["first"] is not None else None}
                     for (name, own), k in wrong.most_common(25)],
        "all seven": groups(range(n), scores), "books": {b: groups([i for i, u in enumerate(units) if u["book"] == b], scores) for b in sc.BOOKS},
        "hadiths that end with Ibn Umar": groups(his, scores), "the Arabic comma": comma,
        "had a stored score, none in B20": {"hadiths": len(lost), "scored with the table": sum(scores[1][i] is not None for i in lost)},
        "hadiths whose last man changes": sum(any(own is not None for _, own in c) for c in changed),
        "Bukhari, hand-read chains (dev, dev2)": gold(units, new, ("dev", "dev2")), "men": each}
    if args.heldout:
        result["Bukhari, hand-read chains (held out)"] = gold(units, new, ("heldout", "heldout2"))
    if names:
        result["stored chains"] = stored_links(names, table)
    print(json.dumps({k: v for k, v in result.items() if k != "men"}, ensure_ascii=False, indent=1))
    if args.write:
        (OUT / "famous.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        with open(OUT / "famous_scores.jsonl", "w", encoding="utf-8", newline="\n") as handle:
            for u, chains, score in zip(units, changed, scores[1]):
                if last := [[c, own] for c, (_, own) in enumerate(chains) if own is not None]:
                    handle.write(json.dumps({"book": u["book"], "pos": u["pos"], "score": None if score is None else round(score, 5), "last": last}, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
