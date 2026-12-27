"""D6: which rows do «عمه», «أمه», «أخيه» … go to?  All eleven books, read-only over data/ and engine/.

The binder (fusion_v49e10.py) resolves only the words for a father or grandfather as relations.  Every other
word of kinship is looked up like a name, and with the final letters levelled «عمه» (his uncle) is the same
word as «عمة» (aunt) in the heading «أم فروة عمة القاسم».

    python tools/audits/kin_words.py --work DIR [--workers 8] [--out FILE.json] [--units FILE.jsonl]

--units writes one line per hadith, as in wrong_bindings_units.jsonl: {"book", "pos", "wrong": [[chain, link,
written word, null, ["kin"]], ...]}, only for words that got a row (A12; no likely man is known).

As in written_names.py the engine's own code is run on the stored texts, here only for the units with such a
word, and a unit counts only when the binder gives exactly the stored chains.  Needs numpy and scipy."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import written_names as wn  # noqa: E402

# the word alone; «ابيه», «جده» and their kind are resolved by the engine
KIN = {"عمه", "عمها", "عمي", "عمته", "عمتها", "عمتي", "خاله", "خالها", "خالي", "خالته", "خالتها", "خالتي", "امه", "امها", "امي",
       "اخيه", "اخيها", "اخي", "اخته", "اختها", "اختي", "جدتي", "جدتها", "زوجها", "زوجته", "مولاه", "مولاته", "مولاها", "مولاي"}
FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"})


def kin_word(written):
    """The kinship word a written name consists of, or None."""
    word = "".join(c for c in written if not "ً" <= c <= "ْ" and c != "ـ").translate(FOLD).strip(" ،,.:")
    return word if word in KIN else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", type=lambda p: Path(p).resolve())       # now: the engine changes the folder
    ap.add_argument("--units", type=lambda p: Path(p).resolve())
    args = ap.parse_args()
    from wrong_bindings import scored_part                 # not at the top: every worker would load its tables
    sys.stdout.reconfigure(encoding="utf-8")
    folder, _ = wn.prepare(args.work.resolve(), "fusion_v49e10.py", [])
    saved = {}
    for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
        saved.update(wn.stored_json(name)["units"])
    with ProcessPoolExecutor(args.workers, initializer=wn.load_engine, initargs=(folder,)) as pool:
        books = dict(pool.map(wn.book_chains, saved))
        wanted = [(book, pos) for book, units in books.items() for pos, (chains, _) in enumerate(units)
                  if any(kin_word(n) for c in chains for n in c)]
        distinct = sorted({tuple(c) for book, pos in wanted for c in books[book][pos][0]})
        parts = [distinct[i:i + 100] for i in range(0, len(distinct), 100)]
        bound = dict(zip(distinct, (b for part in pool.map(wn.bind, parts) for b in part)))
        sections = sorted({books["ahmad"][pos][1] for book, pos in wanted if book == "ahmad" and books["ahmad"][pos][1]})
        companion = dict(zip(sections, pool.submit(wn.section_rows, sections).result()))
    wn.load_engine(folder)
    rows = defaultdict(Counter)
    count = defaultdict(Counter)
    lines = []
    for book, pos in wanted:
        chains, section = books[book][pos]
        clamp_with = (lambda b, c=companion.get(section): wn.clamp(b, c)) if book == "ahmad" else None
        links = wn.unit_links(chains, [bound[tuple(c)] for c in chains], clamp_with)
        if [[uid for _, uid, _ in chain] for chain in links] != saved[book][pos]["bound_chains"]:
            count[book]["not reproduced"] += 1
            continue
        marks, scored = [], False
        for c, chain in enumerate(links):
            used = scored_part(chain) if saved[book][pos]["fused"] is not None else ()
            for i, (written, uid, clamped) in enumerate(chain):
                word = kin_word(written)
                if word and not clamped:
                    rows[word][uid] += 1
                    count[book]["links"] += 1
                    count[book]["unbound" if uid is None else "bound"] += 1
                    count[book]["to 8538"] += uid == 8538
                    if uid is not None:
                        marks.append([c, i, " ".join(written.split()), None, ["kin"]])
                        scored |= i in used
        if marks:
            lines.append({"book": book, "pos": pos, "wrong": marks})
            count[book]["units"] += 1
            count[book]["units scored"] += scored
    uses = Counter()                                       # every stored link to 8538, whatever was written
    for book, units in saved.items():
        uses[book] = sum(8538 in chain for u in units for chain in u["bound_chains"])
    headers = [json.loads(line).get("header") or "" for line in
               (wn.stored("tahdhib_merged_v49ks.jsonl")).read_text(encoding="utf-8").splitlines()]
    result = {"books": {b: dict(c) for b, c in count.items()}, "chains_with_8538": dict(uses),
              "words": {w: {"links": sum(c.values()), "unbound": c[None],
                            "rows": [[u, n, " ".join(headers[u].split())[:70]] for u, n in c.most_common() if u is not None][:5]}
                        for w, c in sorted(rows.items(), key=lambda kv: -sum(kv[1].values()))}}
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8", newline="\n")
    if args.units:
        args.units.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
