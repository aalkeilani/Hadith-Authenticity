"""B14: which rows do «جده» and «جدته» go to?  All eleven books, read-only over data/ and engine/.

The binder (fusion_v49e10.py, end of `bind_chain`) resolves «جده», «جدي», «جدته», «جدها» with `resolve_father` on the link
before.  Behind «أبيه» that is the grandfather.  Behind anyone else it is that man's father, and never a woman.

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/grandfather_links.py DIR/written_names.jsonl [--write] [--texts DIR]

--write fills docs/proposals/grandfather_links.json and grandfather_links_units.jsonl, one line per hadith as in
wrong_bindings_units.jsonl: {"book", "pos", "wrong": [[chain, link, written, likely row or null, [check]], ...]}.  The check is
«grandfather» for the word itself and «chain» for the men before it, where they are wrong too.  No link of B10 to B13 is in it.
--texts reads the engine's texts from the folder that written_names.py made, and counts the hadiths whose chain stops at «أبيه»
although the text goes on with «عن جده» (a few seconds more; without it --write would lose these counts, so it asks for it).

Every bound link that is not behind «أبيه» was read by hand (`HAND`).  If the data change so that a link is missing there, the
tool stops."""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from no_name import DOCS, ROOT, marked_before as marked_by_three, words  # noqa: E402

FATHER = {"ابي", "ابيه", "اباه"}                                 # KIN_FATHER in the engine
GRAND = {"جدي", "جده", "جدته", "جدها"}                           # KIN_GRAND
SPEECH = {"قال", "يقول", "حدثنا", "اخبرنا"}                       # one of these may follow the word
AMR, SHUAYB, MUHAMMAD, ABDALLAH = 4196, 8991, 5001, 9717        # ʿAmr b. Shuʿayb, his father, grandfather, great-grandfather

# (book, pos, chain, link) of a link that is not behind «أبيه» -> (row that is meant or None, why).  All of them are wrong.
HAND = {
    ("bukhari", 4889, 0, 4): (3603, "another isnad begins here: Hajjaj b. Abi Mani' from his grandfather; read as if 'Urwa said it"),
    ("muslim", 1186, 0, 2): (3401, "'Abd Allah b. 'Isa's grandfather 'Abd al-Rahman b. Abi Layla; the row is his father"),
    ("nasai", 4843, 0, 4): (None, "the text has «عن أبيه. عن جده»; the reader lost «أبيه», so the row is the father (see ʿAmr b. Shuʿayb)"),
    ("ibnmajah", 961, 0, 5): (None, "the text has «عن أبيه … عن جده»; the reader lost «أبيه»; the row is another Thabit; critics differ on the name"),
    ("ibnmajah", 1634, 0, 3): (9327, "'Abd Allah b. Sa'id al-Maqburi's grandfather Abu Sa'id; the man before is wrong too"),
    ("ibnmajah", 2430, 0, 3): (9327, "as 1634"),
    ("ibnmajah", 3298, 0, 3): (9327, "as 1634"),
    ("muwatta", 398, 0, 3): (8489, "Ibn Bujayd's grandmother Umm Bujayd; the row is a man"),
    ("ibn_hibban", 386, 0, 2): (3921, "the mother's father, 'Ali b. al-Husayn b. Waqid"),
    ("ibn_hibban", 5496, 0, 5): (None, "«جدة له يقال لها كبشة», a woman; the row is a man"),
    ("ahmad", 4468, 0, 3): (3482, "Abu Bakr b. 'Ubayd Allah's grandfather Ibn 'Umar; the row is his father"),
    ("ahmad", 15375, 0, 4): (5669, "Zayd b. Sallam's grandfather Abu Sallam Mamtur; the row is his father"),
    ("ahmad", 19113, 0, 3): (None, "al-Rabi' b. Anas's two grandfathers Zayd and Ziyad (rows 1961, 1914); the row is Anas b. Malik"),
    ("ahmad", 20348, 1, 4): (834, "Jabir b. Samura, named in the text; the engine looked the word up as a name (B10 marks it)"),
}
# «عن أبيه عن جده» with the wrong man at its head, so all three rows are wrong: the text means Ibn 'Abbas's grandson.
IBN_ABBAS = {("nasai", 1696, 0): 4, ("ahmad", 3211, 0): 3}       # -> link of «محمد بن علي»
IBN_ABBAS_ROWS = (5099, 3961, 9106)
MAQBURI = {("ibnmajah", 1634, 0, 2), ("ibnmajah", 2430, 0, 2), ("ibnmajah", 3298, 0, 2)}        # bound to 'Abd Allah b. Sa'id b. Abi Hind
MAQBURI_ROW = 2891


def pure(written, kind):
    """The word of kinship when the written name is only that, by the engine's own rule (`_pure_kin`), or None."""
    ws = words(written)
    return ws[0] if ws and ws[0] in kind and (len(ws) == 1 or len(ws) == 2 and ws[1] in SPEECH) else None


def marked_before():
    lines = (DOCS / "no_name_units.jsonl").read_text(encoding="utf-8").splitlines()
    return marked_by_three() | {(r["book"], r["pos"], w[0], w[1]) for r in map(json.loads, lines) for w in r["wrong"]}


def grandfathers(units):
    """Every link with such a word: (key, chain, link, word, behind «أبيه»)."""
    for r in units:
        for c, chain in enumerate(r["chains"]):
            for i, (written, *_) in enumerate(chain):
                if word := pure(written, GRAND):
                    yield (r["book"], r["pos"], c, i), chain, i, word, bool(i and pure(chain[i - 1][0], FATHER))


def names_abdallah(written):
    """«جده عبد الله بن عمرو …»: the text itself says which grandfather is meant."""
    return re.match("(عن )?جد[هي] عبد الله (ا?بن) عمرو", " ".join(words(written))) is not None


def of_amr(units, scored_part, fused):
    """The chains of ʿAmr b. Shuʿayb -> counts."""
    count, books, named, used_in = Counter(), Counter(), [], set()
    for r in units:
        for c, chain in enumerate(r["chains"]):
            for i, (_, uid, _) in enumerate(chain[:-1]):
                if uid != AMR or not pure(chain[i + 1][0], FATHER) or chain[i + 1][1] != SHUAYB:
                    continue
                count["chains through his father"] += 1
                if i + 2 == len(chain):
                    count["stop at his father"] += 1
                    continue
                written, row, _ = chain[i + 2]
                if pure(written, GRAND):
                    count["«his grandfather», no name"] += 1
                    count["-> his grandfather Muhammad (5001)"] += row == MUHAMMAD
                    count["the chain ends there"] += i + 3 == len(chain)
                    books[r["book"]] += 1
                    if fused[r["book"]][r["pos"]] is not None and i + 2 in scored_part(chain):
                        used_in.add((r["book"], r["pos"]))
                elif names_abdallah(written):
                    named.append([r["book"], r["pos"], " ".join(written.split()), row])
                elif words(written)[:4] == ["عبد", "الله", "بن", "عمرو"]:
                    count["'Abd Allah b. 'Amr named without «his grandfather»"] += 1
    return {**count, "books": dict(books), "scored hadiths that use 5001 for him": len(used_in),
            "text names the grandfather": {"links": len(named), "to 'Abd Allah's row": sum(n[3] == ABDALLAH for n in named), "list": named}}


def ahmad_section():
    """In which musnad the corrected page order (R13) puts the 'Amr hadiths: position -> section."""
    path = DOCS / "ahmad" / "ahmad_recut_units.jsonl"
    return {r["canonical_pos"]: " ".join(re.sub("[^ء-ي ]", " ", r["section_new"] or "").split())
            for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}


SAYS = "(?:عن|حدثني|اخبرني|سمعت)"
GAP = "[^ء-ي]+"


def goes_on(text, before, father):
    """Where the text says «<before> عن أبيه عن جده»: -> does the reader's stop rule explain why it ended at «أبيه»?  None if it does not say so."""
    said = GAP.join(map(re.escape, words(before)))
    found = re.search(f"{said}{GAP}(?:قال{GAP})?({SAYS}{GAP}{father}(?![ء-ي])){GAP}(?:قال{GAP})?{SAYS}{GAP}جد(?:ه|ي|ته|ها)(?![ء-ي])", text)
    if not found:
        return None
    # `extract_all_chains`: stop when «رسول الله» or «ﷺ» comes within 30 characters after a name
    return "رسول الله" in text[found.end(1):found.end(1) + 30] or "ﷺ" in text[found.start(1):found.end(1) + 30]


def stopped_early(job):
    """The hadiths of a book with a chain that ends at «أبيه» although the text goes on with «عن جده» -> [(pos, stop rule?, is it ʿAmr?)]."""
    folder, book, ends = job
    import written_names as wn
    wn.load_engine(folder)
    fus = wn.MUS.fus
    if book in fus.BOOKS:
        texts = [body for _, body in fus.load_units(book) if fus.extract_all_chains(body)]
    else:
        texts = [u["body"] for u in wn.units_of("musnad_units.jsonl" if book == "ahmad" else f"item6_units_{book}_prod.jsonl")]
    out = {}
    for pos, before, father, amr in ends:
        rule = goes_on(fus.norm(texts[pos]), before, father)
        if rule is not None and pos not in out:
            out[pos] = (pos, rule, amr)
    return book, list(out.values())


def ends_at_father(units):
    """book -> [(pos, the man before, «أبيه» or «أبي», is he ʿAmr b. Shuʿayb)] for every chain that ends at «his father»."""
    ends = defaultdict(list)
    for r in units:
        for chain in r["chains"]:
            if len(chain) > 1 and (father := pure(chain[-1][0], FATHER)):
                ends[r["book"]].append((r["pos"], chain[-2][0], father, chain[-2][1] == AMR))
    return ends


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--texts", type=lambda p: Path(p).resolve())
    args = ap.parse_args()
    if args.write and not args.texts:
        ap.error("--write needs --texts")
    sys.stdout.reconfigure(encoding="utf-8")
    from wrong_bindings import scored_part, scores
    units = [json.loads(line) for line in args.names.open(encoding="utf-8")]
    by_key, fused, before = {(r["book"], r["pos"]): r["chains"] for r in units}, scores(), marked_before()
    count, behind, clamped, wrong, seen = Counter(), Counter(), [], defaultdict(list), set()
    for key, chain, i, word, after_father in grandfathers(units):
        written, uid, by_section = chain[i]
        place = "behind «his father»" if after_father else "behind anyone else"
        count[f"{place}, {'unbound' if uid is None else 'chosen by the section' if by_section else 'bound'}"] += 1
        if uid is None:
            continue
        if by_section:
            clamped.append([*key, word, uid])
        elif after_father:
            behind[uid] += 1
        else:
            seen.add(key)
            wrong[key] = [HAND[key][0], "grandfather"]             # KeyError: a link nobody has read
    if seen != set(HAND):
        raise ValueError(f"not in the data any more: {set(HAND) - seen}")
    for (book, pos, c), i in IBN_ABBAS.items():
        for k, row in enumerate(IBN_ABBAS_ROWS):
            wrong[book, pos, c, i + k] = [row, "grandfather" if k == 2 else "chain"]
    for key in MAQBURI:
        wrong[key] = [MAQBURI_ROW, "chain"]
    lines, scored = defaultdict(list), set()
    for (book, pos, c, i), (likely, check) in sorted(wrong.items()):
        chain = by_key[book, pos][c]
        if fused[book][pos] is not None and i in scored_part(chain):
            scored.add((book, pos))
        if (book, pos, c, i) not in before:
            lines[book, pos].append([c, i, " ".join(chain[i][0].split()), likely, [check]])
    amr = of_amr(units, scored_part, fused)
    sections = ahmad_section()
    amr["Ahmad: section after R13"] = dict(Counter(
        sections.get(key[1], "not changed by R13") for key, chain, i, _, _ in grandfathers(units) if key[0] == "ahmad" and chain[i][1] == MUHAMMAD))
    lost = {}
    if args.texts:
        ends = ends_at_father(units)
        folder = next(p.parent for p in args.texts.rglob("musnad_fusion7.py"))
        with ProcessPoolExecutor(len(ends)) as pool:
            for book, found in pool.map(stopped_early, [(folder, b, e) for b, e in ends.items()]):
                lost[book] = {"hadiths": len(found), "by the 30-letter rule": sum(f[1] for f in found), "'Amr b. Shu'ayb": sum(f[2] for f in found),
                              "scored": sum(fused[book][f[0]] is not None for f in found)}
        lost["total"] = dict(sum(map(Counter, lost.values()), Counter()))
    result = {"links": dict(count), "behind «his father»: rows": behind.most_common(),
              "wrong": {"links": len(wrong), "words": sum(w[1] == "grandfather" for w in wrong.values()), "hadiths": len({k[:2] for k in wrong}),
                        "scored hadiths that use one": len(scored), "marked by B10 to B13 already": sum(k in before for k in wrong)},
              "read by hand": [[*k, by_key[k[:2]][k[2]][k[3]][1], *v] for k, v in HAND.items()],
              "chosen by the section": clamped, "'Amr b. Shu'ayb": amr, "text goes on with «his grandfather», chain does not": lost}
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.write:
        (DOCS / "grandfather_links.json").write_text(text + "\n", encoding="utf-8", newline="\n")
        (DOCS / "grandfather_links_units.jsonl").write_text("".join(
            json.dumps({"book": b, "pos": p, "wrong": w}, ensure_ascii=False) + "\n" for (b, p), w in lines.items()), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
