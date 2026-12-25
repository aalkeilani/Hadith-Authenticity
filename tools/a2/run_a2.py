"""D2: run an A2 terminal classifier over the four Item-6 books, or score it on the dev sample.

    python tools/a2/run_a2.py corpus CLASSIFIER.py OUT.jsonl
    python tools/a2/run_a2.py dev CLASSIFIER.py SAMPLE.json TRUTH.json
    python tools/a2/run_a2.py diff OLD.jsonl NEW.jsonl

SAMPLE and TRUTH are data/artifacts/a2_dev_{sample,truth}.json (`git show HEAD:<path>`).
Chains, bindings and texts are the stored ones; nothing is bound or parsed again.  The A2 golden
set (golden/golden_a2_labels.jsonl) is Pax's gate: this script never reads it.  Stdlib only."""
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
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


def corpus_records():
    """Unit records in the shape of the round-A2 sample, for every unit of the four books."""
    rows = read_jsonl(ROOT / "data" / "canonical" / "tahdhib_merged_v49ks.jsonl")
    fused = json.loads((ROOT / "data" / "canonical" / "item6_books_fused.json").read_text(encoding="utf-8"))
    parsed = parsed_units()

    def terminal(uid):
        if uid is None:
            return None
        return {"uid": uid, "tabaqa": rows[uid].get("tabaqa"), "med_death": rows[uid].get("med_death")}

    for book in BOOKS:
        for f in fused["units"][book]:
            u = parsed[book, f["seq"]]
            yield {"book": book, "seq": f["seq"], "num": f["num"], "balagha": f["balagha"],
                   "bound_chains": f["bound_chains"], "terminals": [terminal(c[-1]) for c in f["bound_chains"] if c],
                   "an_subject": None, "speech_frame": None, "text": u["body"], "surface_chains": u["chains"]}


def run_corpus(classifier, out):
    mod = load(classifier)
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        for rec in corpus_records():
            res = mod.classify(rec)
            handle.write(json.dumps({"book": rec["book"], "seq": rec["seq"], "num": rec["num"], **res},
                                    ensure_ascii=False) + "\n")


def score_dev(classifier, sample, truth):
    """-> (exact, decided, decided_right, misses) on the 60 dev units."""
    mod, parsed = load(classifier), parsed_units()
    gold = json.loads(Path(truth).read_text(encoding="utf-8"))
    exact = decided = right = 0
    misses = []
    for rec in json.loads(Path(sample).read_text(encoding="utf-8")):
        u = parsed[rec["book"], rec["seq"]]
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


def main(argv):
    if argv[0] == "corpus":
        run_corpus(argv[1], argv[2])
    elif argv[0] == "dev":
        exact, decided, right, misses = score_dev(*argv[1:4])
        print(f"exact {exact}/60; decided {decided}, right {right}")
        for m in misses:
            print("  ", *m)
    elif argv[0] == "diff":
        diff(argv[1], argv[2])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
