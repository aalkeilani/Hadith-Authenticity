"""D2: run an A2 terminal classifier over the four Item-6 books, or score it on the dev sample.

    python tools/a2/run_a2.py corpus CLASSIFIER.py OUT.jsonl [STATUS]
    python tools/a2/run_a2.py dev CLASSIFIER.py SAMPLE.json TRUTH.json [STATUS]
    python tools/a2/run_a2.py diff OLD.jsonl NEW.jsonl
    python tools/a2/run_a2.py status CLASSIFIER.py OUT.jsonl      (every unit whose label depends on STATUS)

STATUS says what the classifier is told about the last man of a chain (D3):
    death        only his death year (what D2's corpus run did, by mistake: it looked for the
                 generation in the wrong field and always got None)
    generation   also his Taqrib generation, as in the round-A2 dev sample (default)
    verdicts     also B7's judgement whether he was a Companion (needs data/artifacts, engine/)

SAMPLE and TRUTH are data/artifacts/a2_dev_{sample,truth}.json (`git show HEAD:<path>`).
Chains, bindings and texts are the stored ones; nothing is bound or parsed again.  The A2 golden
set (golden/golden_a2_labels.jsonl) is Pax's gate: this script never reads it.  Stdlib only."""
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATUS = ("death", "generation", "verdicts")
BOOKS = ("muwatta", "darimi", "ibn_khuzayma", "ibn_hibban")


def load(path):
    spec = importlib.util.spec_from_file_location("a2_" + str(abs(hash(str(path)))), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_jsonl(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle]


def parsed_units():
    """(book, seq) -> the parsers' unit: body and surface chains."""
    return {(book, u["seq"]): u for book in BOOKS
            for u in read_jsonl(ROOT / "data" / "units" / f"item6_units_{book}_prod.jsonl")}


def b7_verdicts(rows=None):
    """uid -> B7's verdict for every row.  docs/proposals/companion_flag_rows.jsonl is not enough: it
    leaves out the men judged «not» who have no flag, such as al-Zuhri."""
    sys.path.insert(0, str(ROOT / "tools" / "audits"))
    import companion_flag
    return [r["verdict"] for r in companion_flag.rows_judged(rows)]


def terminal_record(uid, row, status="generation", verdict=None):
    """What the classifier is told about the last man of a chain.
      companion / not          passed on as `companion`
      no narrator              nothing is passed: the row is a list or a preface, not a person
      disputed                 only the Taqrib generation decides; an early death proves nothing
      unknown                  generation, then death year, as without the verdicts"""
    if uid is None:
        return None
    t = {"uid": uid, "tabaqa": None if status == "death" else (row.get("taqrib") or {}).get("tabaqa"),
         "med_death": row.get("med_death")}
    if status != "verdicts":
        return t
    if verdict in ("companion", "not"):
        return {**t, "companion": verdict == "companion"}
    if verdict == "no narrator":
        return {**t, "tabaqa": None, "med_death": None}
    return {**t, "med_death": None} if verdict == "disputed" else t


def corpus_records(status="generation"):
    """Unit records in the shape of the round-A2 sample, for every unit of the four books."""
    rows = read_jsonl(ROOT / "data" / "canonical" / "tahdhib_merged_v49ks.jsonl")
    fused = json.loads((ROOT / "data" / "canonical" / "item6_books_fused.json").read_text(encoding="utf-8"))
    parsed = parsed_units()
    verdicts = b7_verdicts(rows) if status == "verdicts" else None

    def terminal(uid):
        return None if uid is None else terminal_record(uid, rows[uid], status, verdicts and verdicts[uid])

    for book in BOOKS:
        for f in fused["units"][book]:
            u = parsed[book, f["seq"]]
            yield {"book": book, "seq": f["seq"], "num": f["num"], "balagha": f["balagha"],
                   "bound_chains": f["bound_chains"], "terminals": [terminal(c[-1]) for c in f["bound_chains"] if c],
                   "an_subject": None, "speech_frame": None, "text": u["body"], "surface_chains": u["chains"]}


def run_corpus(classifier, out, status="generation"):
    mod = load(classifier)
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        for rec in corpus_records(status):
            res = mod.classify(rec)
            handle.write(json.dumps({"book": rec["book"], "seq": rec["seq"], "num": rec["num"], **res},
                                    ensure_ascii=False) + "\n")


def score_dev(classifier, sample, truth, status=None):
    """-> (exact, decided, decided_right, misses) on the 60 dev units.  Without `status` the terminals
    are the ones printed in the sample."""
    mod, parsed = load(classifier), parsed_units()
    gold = json.loads(Path(truth).read_text(encoding="utf-8"))
    rows = read_jsonl(ROOT / "data" / "canonical" / "tahdhib_merged_v49ks.jsonl") if status else None
    verdicts = b7_verdicts(rows) if status == "verdicts" else None
    exact = decided = right = 0
    misses = []
    for rec in json.loads(Path(sample).read_text(encoding="utf-8")):
        u = parsed[rec["book"], rec["seq"]]
        if status:
            uids = [t["uid"] if t else None for t in rec["terminals"]]
            rec = {**rec, "terminals": [terminal_record(i, rows[i], status, verdicts and verdicts[i])
                                        if i is not None else None for i in uids]}
        label = mod.classify({**rec, "text": u["body"], "surface_chains": u["chains"]})["label"]
        want = gold[f"{rec['book']}|{rec['seq']}"]
        exact += label == want
        decided += label != "UNRESOLVED"
        right += label == want != "UNRESOLVED"
        if label != want:
            misses.append((rec["book"], rec["seq"], label, want))
    return exact, decided, right, misses


def diff(old, new):
    pairs = list(zip(read_jsonl(old), read_jsonl(new)))
    print("labels before:", dict(Counter(a["label"] for a, _ in pairs)))
    print("labels now:   ", dict(Counter(b["label"] for _, b in pairs)))
    moved = Counter((a["label"], b["label"]) for a, b in pairs if a["label"] != b["label"])
    print("changed:", sum(moved.values()), "of", len(pairs))
    for (a, b), n in moved.most_common():
        print(f"  {a} -> {b}: {n}")


def status_effect(classifier, out):
    """Label every unit under the three STATUS values and write the units where they differ."""
    mod = load(classifier)
    steps = Counter()
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        for recs in zip(*(corpus_records(s) for s in STATUS)):
            res = [mod.classify(r) for r in recs]
            labels = [r["label"] for r in res]
            steps.update({"generation": labels[0] != labels[1], "verdicts": labels[1] != labels[2]})
            if len(set(labels)) > 1:
                rec, ev = recs[0], res[2]["evidence"]
                handle.write(json.dumps({
                    "book": rec["book"], "seq": rec["seq"], "num": rec["num"], **dict(zip(STATUS, labels)),
                    "terminal_uid": ev["terminal_uid"], "terminal_surface": ev["terminal_surface"],
                    "reasons": ev["reasons"], "opening": " ".join(rec["text"].split())[:160]}, ensure_ascii=False) + "\n")
    print("changed by step:", dict(steps))


def main(argv):
    if argv[0] in ("corpus", "dev") and argv[3 if argv[0] == "corpus" else 4:] not in ([], *([s] for s in STATUS)):
        raise SystemExit(__doc__)
    if argv[0] == "corpus":
        run_corpus(*argv[1:4])
    elif argv[0] == "dev":
        exact, decided, right, misses = score_dev(*argv[1:5])
        print(f"exact {exact}/60; decided {decided}, right {right}")
        for m in misses:
            print("  ", *m)
    elif argv[0] == "status":
        status_effect(argv[1], argv[2])
    elif argv[0] == "diff":
        diff(argv[1], argv[2])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
