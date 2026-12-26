"""D2: run an A2 terminal classifier over the four Item-6 books, or score it on the dev sample.

    python tools/a2/run_a2.py corpus CLASSIFIER.py OUT.jsonl [STATUS]
    python tools/a2/run_a2.py dev CLASSIFIER.py SAMPLE.json TRUTH.json [STATUS]
    python tools/a2/run_a2.py diff OLD.jsonl NEW.jsonl
    python tools/a2/run_a2.py status CLASSIFIER.py OUT.jsonl      (every unit whose label depends on STATUS)
    python tools/a2/run_a2.py names OLD.py NEW.py OUT.jsonl PAIRS.tsv
                      (D4: every unit whose label the name check of round A2d changes, with the verdicts;
                       PAIRS: every written name bound to a man it cannot be, with the number of chains)
    python tools/a2/run_a2.py changes OLD.py NEW.py OUT.jsonl [STATUS]
                      (D5: every unit whose label differs, with the new reason)

STATUS says what the classifier is told about the last man of a chain (D3):
    death        only his death year (what D2's corpus run did, by mistake: it looked for the
                 generation in the wrong field and always got None)
    generation   also his Taqrib generation, as in the round-A2 dev sample (default)
    verdicts     also B7's judgement whether he was a Companion (needs data/artifacts, engine/)
    links        also the links before him, whether the biographies know him as the teacher of the man
                 before him, and a Companion of the same name (D5; the default of `changes`)

SAMPLE and TRUTH are data/artifacts/a2_dev_{sample,truth}.json (`git show HEAD:<path>`).
Chains, bindings and texts are the stored ones; nothing is bound or parsed again.  The A2 golden
set (golden/golden_a2_labels.jsonl) is Pax's gate: this script never reads it.  Stdlib only."""
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATUS = ("death", "generation", "verdicts")
CHOICES = (*STATUS, "links")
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
    if row.get("header"):
        t["header"] = row["header"]          # the bound man's own heading, for round A2d's name check
    if status != "verdicts":
        return t
    if verdict in ("companion", "not"):
        return {**t, "companion": verdict == "companion"}
    if verdict == "no narrator":
        return {**t, "tabaqa": None, "med_death": None}
    return {**t, "med_death": None} if verdict == "disputed" else t


class Links:
    """What round A2e is told about a chain's last man beyond his own row."""

    def __init__(self, rows, verdicts):
        sys.path.insert(0, str(ROOT / "tools" / "audits"))
        import wrong_bindings                  # imports this module, so not at the top
        self.rows, self.table = rows, wrong_bindings.load_table()
        self.teachers = wrong_bindings.neighbours()[0]
        self.companions = {uid for uid, v in enumerate(verdicts) if v == "companion"}

    def link(self, written, uid):
        row = self.rows[uid] if uid is not None else {}
        return {"surface": written, "header": row.get("header"), "med_death": row.get("med_death"),
                "tabaqa": (row.get("taqrib") or {}).get("tabaqa")}

    def add(self, terminal, chain, names):
        """-> the terminal's record with `before`, `known_teacher` and `namesake`."""
        if terminal is None or len(chain) != len(names):
            return terminal
        student = chain[-2] if len(chain) > 1 else None
        same = sorted((self.table.fitting(names[-1]) & self.companions) - {chain[-1]})
        return {**terminal, "before": [self.link(n, u) for n, u in list(zip(names, chain))[-2::-1][:3]],
                "known_teacher": None if student is None else chain[-1] in self.teachers[student],
                "namesake": self.rows[same[0]]["header"] if same else None}


def corpus_records(status="generation"):
    """Unit records in the shape of the round-A2 sample, for every unit of the four books."""
    rows = read_jsonl(ROOT / "data" / "canonical" / "tahdhib_merged_v49ks.jsonl")
    fused = json.loads((ROOT / "data" / "canonical" / "item6_books_fused.json").read_text(encoding="utf-8"))
    parsed = parsed_units()
    verdicts = b7_verdicts(rows) if status in ("verdicts", "links") else None
    links = Links(rows, verdicts) if status == "links" else None

    def terminal(chain, names):
        uid = chain[-1]
        t = None if uid is None else terminal_record(uid, rows[uid], "verdicts" if links else status, verdicts and verdicts[uid])
        return links.add(t, chain, names) if links else t

    for book in BOOKS:
        for f in fused["units"][book]:
            u = parsed[book, f["seq"]]
            yield {"book": book, "seq": f["seq"], "num": f["num"], "balagha": f["balagha"],
                   "bound_chains": f["bound_chains"], "terminals": [terminal(c, n) for c, n in zip(f["bound_chains"], u["chains"]) if c],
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
    verdicts = b7_verdicts(rows) if status in ("verdicts", "links") else None
    links = Links(rows, verdicts) if status == "links" else None
    exact = decided = right = 0
    misses = []
    for rec in json.loads(Path(sample).read_text(encoding="utf-8")):
        u = parsed[rec["book"], rec["seq"]]
        if status:
            uids = [t["uid"] if t else None for t in rec["terminals"]]
            terminals = [terminal_record(i, rows[i], "verdicts" if links else status, verdicts and verdicts[i])
                         if i is not None else None for i in uids]
            if links:
                terminals = [links.add(t, c, n) for t, c, n in zip(terminals, rec["bound_chains"], u["chains"])]
            rec = {**rec, "terminals": terminals}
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


def changes(old, new, out, status="links"):
    """Label every unit with both classifiers and write the units whose label differs."""
    before, after = load(old), load(new)
    table, why = Counter(), Counter()
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        for rec in corpus_records(status):
            a, b = before.classify(rec), after.classify(rec)
            table[a["label"], b["label"]] += 1
            if a["label"] == b["label"]:
                continue
            ev, reason = a["evidence"], b["evidence"]["reasons"][-1]
            kind = reason.split(":")[0] if re.match(r"[a-z ]{3,12}: ", reason) else "another chain of the unit"
            why[a["label"], kind] += 1
            bound = next((t for t in rec["terminals"] if t and t["uid"] == ev["terminal_uid"]), {})
            handle.write(json.dumps({
                "book": rec["book"], "seq": rec["seq"], "num": rec["num"], "before": a["label"], "now": b["label"],
                "check": kind, "reason": reason, "written": ev["terminal_surface"], "bound_uid": ev["terminal_uid"],
                "bound": " ".join((bound.get("header") or "").split())[:90],
                "opening": " ".join(rec["text"].split())[:220]}, ensure_ascii=False) + "\n")
    for side in (0, 1):
        print(("before:", "now:   ")[side], dict(sum((Counter({k[side]: n}) for k, n in table.items()), Counter())))
    for (a, b), n in table.most_common():
        if a != b:
            print(f"  {a} -> {b}: {n}")
    for (label, kind), n in why.most_common():
        print(f"  {label}, {kind}: {n}")


def names_effect(old, new, out, pairs_out):
    """Label every unit with both classifiers; write the units where they differ and count the checks."""
    before, after = load(old), load(new)
    table, checks, wrong, wrong_units, chain_ends = Counter(), Counter(), {}, 0, 0
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        for rec in corpus_records("verdicts"):
            hit = False
            for t, names in zip(rec["terminals"], rec["surface_chains"]):
                chain_ends += 1
                if t and names:
                    found = after.name_check(names[-1], t.get("header"))
                    checks[found] += 1
                    if found == "other":
                        key = names[-1], t["uid"], " ".join(t["header"].split())[:90]
                        wrong.setdefault(key, Counter())[rec["book"]] += 1
                        hit = True
            wrong_units += hit
            a, b = before.classify(rec), after.classify(rec)
            table[a["label"], b["label"]] += 1
            if a["label"] != b["label"]:
                ev = a["evidence"]
                bound = next(t for t in rec["terminals"] if t and t["uid"] == ev["terminal_uid"])
                handle.write(json.dumps({
                    "book": rec["book"], "seq": rec["seq"], "num": rec["num"], "before": a["label"], "now": b["label"],
                    "written": ev["terminal_surface"], "bound_uid": ev["terminal_uid"],
                    "bound": " ".join(bound["header"].split())[:90],
                    "opening": " ".join(rec["text"].split())[:220]}, ensure_ascii=False) + "\n")
    with open(pairs_out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\t".join(("chains", *BOOKS, "written", "bound_uid", "bound")) + "\n")
        for key, books in sorted(wrong.items(), key=lambda kv: (-sum(kv[1].values()), kv[0])):
            handle.write("\t".join(map(str, (sum(books.values()), *(books[b] for b in BOOKS), *key))) + "\n")
    print("chain ends:", chain_ends, "name check:", dict(checks), "units with a wrong man:", wrong_units)
    for side in (0, 1):
        print(("before:", "now:   ")[side], dict(sum((Counter({k[side]: n}) for k, n in table.items()), Counter())))
    for (a, b), n in table.most_common():
        if a != b:
            print(f"  {a} -> {b}: {n}")


def main(argv):
    if argv[0] in ("corpus", "dev") and argv[3 if argv[0] == "corpus" else 4:] not in ([], *([s] for s in CHOICES)):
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
    elif argv[0] == "names":
        names_effect(*argv[1:5])
    elif argv[0] == "changes":
        changes(*argv[1:5])
    elif argv[0] == "diff":
        diff(argv[1], argv[2])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
