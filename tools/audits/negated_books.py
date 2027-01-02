"""B25: words of the critics misread in the seven other books of criticism and in Tahdhib al-Tahdhib.  Read-only.

`map_phrase` in the books' extractors takes the first phrase of its list that occurs anywhere in the window.  Two faults follow:
  denied   «ليس بثقة» gives «ثقة» (B21 found this in the Tahdhib);
  piece    «رواه» gives «واه» (feeble), «علينا» gives «لين» (soft): the letters stand inside another word.
This tool runs each extractor again on its stored entries (the output must be the stored file), keeps the window behind each
verdict, finds the verdict group of the fit's input, and works out the right value.  Then the narrators and the hadiths are
computed again as in B21, for the books alone and together with B21's cases.

It also lists clauses of the Tahdhib that name another critic than the one they are stored under («وقال النسائي: ضعيف» under
al-Tirmidhi), from the same rerun as B21.

  python tools/audits/negated_books.py [--write] [--no-scores]      (about 1 minute; scores need numpy, scipy)
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import importlib.util
import io
import json
import re
import sys
import types
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import negated_readings as neg  # noqa: E402

ART, ENGINE = neg.ART, neg.ENGINE
OUT = neg.ROOT / "docs" / "proposals" / "negated_books.json"
OUT_ROWS = neg.ROOT / "docs" / "proposals" / "negated_books_rows.jsonl"
OUT_MOVED = neg.ROOT / "docs" / "proposals" / "other_critic_rows.jsonl"
ABOUT = neg.ROOT / "docs" / "proposals" / "negated_readings_about.tsv"
# extractor -> (book, stored file, file of the links)
BOOKS = {"jarh_extract": ("jarh", "jarh_verdicts.jsonl", "jarh_links_strict.jsonl"),
         "mizan_extract": ("mizan", "mizan_verdicts.jsonl", "mizan_links_strict.jsonl"),
         "lisan_extract": ("lisan", "lisan_verdicts.jsonl", "lisan_links_clean.jsonl"),
         "kamil_extract": ("kamil", "kamil_verdicts.jsonl", "kamil_links_strict.jsonl"),
         "kamil_extract2": ("kamil", "kamil_verdicts2.jsonl", "kamil_links_strict.jsonl"),
         "majruhin_extract": ("majruhin", "majruhin_verdicts.jsonl", "majruhin_links_strict.jsonl"),
         "uqayli_extract": ("uqayli", "uqayli_verdicts.jsonl", "uqayli_links_strict.jsonl"),
         "tarikh_extract": ("tarikh", "tarikh_verdicts.jsonl", "tarikh_links_strict.jsonl")}
THINNED = {"majruhin_extract": "شيخ"}             # the stored file lacks 104 of these («he is a shaykh who narrates …»); nothing else differs
VOWELS = re.compile(r"[ً-ْٰ]")
# the forms in which these two words really are the critic's word; every other word that holds the letters is another word
WORD = {"واه": re.compile(r"[وف]?(?:ال)?واه(?:[يى]|يا|ية|يات|يان)?"), "لين": re.compile(r"[وف]?(?:ال|لل)?ي?لين(?:ا|ة|ه|اه)?")}
# (book, entry): the word the extractor would find next was read there and is not said of the narrator («اما من ثقة فلا», «لا يعرف له سماع»)
NOT_OF_HIM = {("mizan", 5618), ("uqayli", 1866), ("mizan", 4796), ("mizan", 6019), ("lisan", 11544), ("mizan", 4292), ("mizan", 4198), ("mizan", 9292)}
VERB_DENIED = re.compile(r"(?:^|[\s،.:])[وف]?(?:لم|ما|لا|ولا)\s+(?:[يت])?$")


class Said(str):
    """A phrase that remembers where the extractor found it."""
    window = None
    again = None          # what the extractor finds when the false phrases are taken out
    left = None           # for the verbs («وثقه فلان»): the text before


# ---------------------------------------------------------------- the extractors, run again

def load(name: str):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(f"ro_{name}", ENGINE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def remember_window(module) -> None:
    plain = module.map_phrase

    def map_phrase(window, *table):
        phrase, obs = plain(window, *table)
        if phrase is None:
            return phrase, obs
        said = Said(phrase)
        said.window, said.again = window, lambda text: plain(text, *table)[0]
        return said, obs
    module.map_phrase = map_phrase


class Verb:
    """Stands in for the pattern of a verb and keeps the text before each hit with the name of the critic."""

    def __init__(self, pattern):
        self.pattern = pattern

    def finditer(self, body):
        for m in self.pattern.finditer(body):
            name = Said(m.group(1).strip())
            name.left = body[max(0, m.start() - 30):m.start()]
            yield types.SimpleNamespace(start=m.start, end=m.end, group=lambda _n, name=name: types.SimpleNamespace(strip=lambda: name))


def run(name: str) -> list:
    """The verdicts of one extractor; stops unless they are the stored ones."""
    module, got = load(name), []
    if hasattr(module, "map_phrase"):
        remember_window(module)
    if hasattr(module, "VERBS"):
        module.VERBS = [(Verb(p), obs, phrase) for p, obs, phrase in module.VERBS]
    module.json = types.SimpleNamespace(loads=json.loads, load=json.load, dumps=lambda v, **k: got.append(v) or json.dumps(v, **k))
    module.open = lambda path, mode="r", **k: io.StringIO() if "w" in mode else open(ART / path, mode, **k)
    with contextlib.redirect_stdout(io.StringIO()):
        module.main()
    stored = neg.flag.read_jsonl(ART / BOOKS[name][1])
    if name in THINNED:
        got = [v for v in got if v["phrase"] != THINNED[name] or v in stored]
    if got != stored:
        raise SystemExit(f"{name} does not give the stored verdicts")
    return got


# ---------------------------------------------------------------- how a word stands there

def words_with(phrase: str, window: str) -> list:
    return [w for w in re.findall(r"[ء-ي]+", VOWELS.sub("", window)) if phrase in w]


def fault(phrase: str, window: str) -> str | None:
    """None if the critic says the word; else denied / inside / others / doubted (B21), or piece."""
    plain = window.replace("ثقه", neg.TRUST) if phrase == "ثقه" else window
    how = neg.reading(neg.TRUST if phrase == "ثقه" else phrase, plain)
    if how is None and phrase in WORD and not any(WORD[phrase].fullmatch(w) for w in words_with(phrase, window)):
        return "piece"
    return how


def next_phrase(said: Said, window: str) -> str | None:
    """What the extractor would have found had it not taken the false words."""
    phrase, text = str(said), window
    for _ in range(12):
        how = fault(phrase, text)
        if how is None:
            return phrase
        text = text.replace(phrase, "#")
        phrase = said.again(text)
        if phrase is None:
            return None
    return None


def body_of(name: str, entry: dict, module) -> str:
    return module.clean(entry["body"]) if hasattr(module, "clean") else entry["body"]


def window_of(name: str, v: dict, entry: dict, module) -> str:
    """The text a verdict without `map_phrase` was read from."""
    phrase, body = str(v["phrase"]), body_of(name, entry, module)
    if name == "kamil_extract2":
        return body[max(0, v["pos"] - 60):v["pos"] + len(phrase)]
    if name == "kamil_extract":                       # Ibn ʿAdi's closing word: its last place in the entry
        at = body.rfind(phrase)
        return body[max(0, at - 60):at + len(phrase)]
    if name == "majruhin_extract":
        head = re.sub(r"\([^)]{0,14}\)", " ", body)
        cuts = [j for j in map(head.find, ("أخبرنا", "حدثنا", "سمعت جعفر", "قال أبو حاتم")) if j >= 0]
        return head[:min([len(head), 400, *cuts])]
    return body                                       # the author's own words anywhere in the entry


def judged(name: str) -> list:
    """Every stored verdict of one book with its fault, the window, and the phrase that should stand there."""
    book, _file, _links = BOOKS[name]
    module, entries = load(name), {e["idx"]: e for e in neg.flag.read_jsonl(ART / f"{book}_entries.jsonl")}
    out = []
    for v in run(name):
        phrase, critic = v["phrase"], v["critic"]
        right = None
        if getattr(critic, "left", None) is not None:
            window, how = critic.left, "denied" if VERB_DENIED.search(critic.left) else None
        else:
            window = getattr(phrase, "window", None) or window_of(name, v, entries[v["entry_idx"]], module)
            how = fault(str(phrase), window)
            if how and hasattr(phrase, "window") and phrase.window is not None:
                right = next_phrase(phrase, window) if (book, v["entry_idx"]) not in NOT_OF_HIM else None
        if how == "denied" and phrase in (neg.TRUST, "ثقه") and getattr(critic, "left", None) is None:
            right = neg.NOT_TRUST
        out.append({"book": book, "entry": v["entry_idx"], "critic": str(critic), "phrase": str(phrase), "how": how, "right": right,
                    "window": " ".join(window.split())[:110] if how else None})
    return out


def judged_tt() -> list:
    """Tahdhib al-Tahdhib: the stored window is enough, and the narrator's row is stored with it."""
    rejected = {int(k) for k in json.loads((ART / "tt_bind_rejected.json").read_text(encoding="utf-8"))}
    out = []
    for v in neg.flag.read_jsonl(ART / "tt_verdicts_clean.jsonl"):
        how = fault(v["phrase"], v["window"]) if v["phrase"] in v["window"] else None
        out.append({"book": "tt", "entry": v["tt_idx"], "critic": v["critic"], "phrase": v["phrase"], "how": how,
                    "right": neg.NOT_TRUST if how == "denied" and v["phrase"] == neg.TRUST else None,
                    "window": " ".join(v["window"].split())[:110] if how else None,
                    "uid": None if v["tt_idx"] in rejected else v["entity"]})
    for v in neg.flag.read_jsonl(ART / "tt_stage2_verdicts.jsonl"):          # read by a person or a model: the phrase is a quotation
        how = fault(v["phrase"], v["segment"]) if v["phrase"] in v["segment"] else None
        out.append({"book": "tt", "entry": v["tt_idx"], "critic": v["critic_raw"], "phrase": v["phrase"], "how": how,
                    "right": neg.NOT_TRUST if how == "denied" and v["phrase"] == neg.TRUST else None,
                    "window": " ".join(v["segment"].split())[:110] if how else None,
                    "uid": None if v["tt_idx"] in rejected else v["entity"]})
    return out


# ---------------------------------------------------------------- from a verdict to the narrator's row

def canon_names() -> dict:
    """The names the merge scripts give the critics."""
    out = defaultdict(set)
    for script in ("jarh_merge3", "mizan_merge2", "lisan_merge2", "kamil_merge3", "uqayli_merge", "majruhin_merge", "tarikh_merge", "tt_merge"):
        for node in ast.parse((ENGINE / f"{script}.py").read_text(encoding="utf-8")).body:
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in ("CANON", "CANON1"):
                for k, v in ast.literal_eval(node.value).items():
                    out[k].add(v)
    return out


def rows_of(table: list) -> dict:
    """(book, entry) -> rows of the narrator table: the strict links, those settled later, and the synthesised rows."""
    out = defaultdict(set)
    for book, _file, links in BOOKS.values():
        for d in neg.flag.read_jsonl(ART / links):
            if d["status"] == "LINKED":
                out[(book, d["entry_idx"])].add(d["entity"])
    for key, uid in json.loads((ART / "ambig_resolved.json").read_text(encoding="utf-8")).items():
        book, entry = key.split("|")
        out[(book, int(entry))].add(uid)
    by_no = {str(r["taqrib"]["no"]): u for u, r in enumerate(table) if r.get("recovery_source") == "taqrib_crossbook_recovery" and r.get("taqrib")}
    for no, t in json.loads((ART / "classb_trigger2.json").read_text(encoding="utf-8")).items():
        for hit in t["hits"]:
            if no in by_no:
                out[(hit["pool"], hit["entry_idx"])].add(by_no[no])
    return out


def groups_of(v: dict, uid: int, table: list, canon: dict) -> list:
    """The verdict groups of the row that hold this verdict."""
    names = {v["critic"], *canon.get(v["critic"], ())}
    row, out = table[uid], []
    synthesised = row.get("recovery_source") == "taqrib_crossbook_recovery"
    for i, g in enumerate(row.get("groups") or []):
        sources = g.get("sources") or []
        if g["critic"] in names and v["phrase"] in g["phrases"] and (synthesised or any(s.split("_")[0].rstrip("2") == v["book"] for s in sources)):
            out.append((uid, i))
    return out


def tahdhib_side(entries: list, table: list) -> dict:
    """B21's cases: {(row, group): case}."""
    found, _clauses, _lost = neg.false_groups(entries, table)
    return {(c["uid"], c["group"]): c for c in found if c["false"]}


def last_name(critic: str) -> set:
    return {n.split()[-1] for n in neg.critic_names(critic)}


def other_critic(entries: list, table: list) -> tuple:
    """Clauses of the Tahdhib that open with «وقال النسائي:» and are stored under the critic before him. -> (counts, rows)"""
    named = Counter(g["critic"] for r in table for g in r.get("groups") or [])
    names = sorted({c for c, n in named.items() if n >= 25 and len(c) >= 5 and "[" not in c} | {"ابن معين"}, key=lambda c: (-len(c), c))
    says = re.compile(r"(?:^|\s)و?قال\s+(" + "|".join(map(re.escape, names)) + r")\s*(?:في [^:]{2,25})?:\s*[^:]{0,60}$")
    out, seen, own = [], {}, defaultdict(set)        # own: (row, phrase) -> the critics who say it there in a clause of their own
    for (header, tuples), uids in zip(entries, neg.rows_of_entries(entries, table)):
        for t in tuples:
            for phrase in dict.fromkeys(t["phrases"]):
                m = says.search(t["clause"][:t["clause"].find(phrase)])
                if not m or last_name(m.group(1)) & last_name(t["critic"]):
                    for uid in uids:
                        own[(uid, phrase)] |= neg.critic_names(t["critic"])
                    continue
                places, held = [], False
                for uid in sorted(uids):
                    for i, g in enumerate(table[uid].get("groups") or []):
                        if phrase in g["phrases"]:
                            if neg.critic_names(g["critic"]) & neg.critic_names(t["critic"]):
                                places.append([uid, i])
                            held |= bool(last_name(g["critic"]) & last_name(m.group(1)))
                same = (t["critic"], m.group(1), phrase, " ".join(t["clause"].split()))
                if t.get("again") and same in seen:      # the clause stands in the entry of the man before too: one clause, more places (B41)
                    old = seen[same]
                    old["groups"] += [p for p in places if p not in old["groups"]]
                    old["in_fit"] = any(neg.in_fit(table[u]["groups"][i]) for u, i in old["groups"])
                    old["also_under_the_right_critic"] |= held
                    continue
                out.append({"header": " ".join(header.split())[:60], "stored_under": t["critic"], "said_by": m.group(1), "phrase": phrase,
                            "groups": places, "in_fit": any(neg.in_fit(table[u]["groups"][i]) for u, i in places), "also_under_the_right_critic": held,
                            "clause": " ".join(t["clause"].split())[:110]})
                seen[same] = out[-1]
    for c in out:                                    # one entry per place in "groups" (A24)
        at = [(u, i, table[u]["groups"][i]) for u, i in c["groups"]]
        c["places"] = [{"uid": u, "group": i, "critic": g["critic"], "in_fit": neg.in_fit(g),
                        "he_says_it_too": bool(neg.critic_names(g["critic"]) & own[(u, c["phrase"])])} for u, i, g in at]
    placed = [c for c in out if c["groups"]]
    return {"clauses": len(out), "in_the_table": len(placed), "narrators": len({u for c in placed for u, _ in c["groups"]}), "in_the_fit": sum(c["in_fit"] for c in placed),
            "also_under_the_right_critic": sum(c["also_under_the_right_critic"] for c in placed),
            "most_frequent": [{"stored_under": a, "said_by": b, "clauses": n} for (a, b), n in Counter((c["stored_under"], c["said_by"]) for c in out).most_common(8)]}, out


def about_others() -> set:
    """B21's verdicts that belong to another man whose biography was joined to the row (A23)."""
    lines = ABOUT.read_text(encoding="utf-8").splitlines()[1:]
    return {(int(u), int(g)) for u, g, kind, *_ in (line.split("\t") for line in lines) if kind == "man"}


def gather(verdicts: list, table: list) -> tuple:
    """-> ({group: its false verdicts}, {group: the phrases some book really says}, faulty verdicts without a group)."""
    canon, rows = canon_names(), rows_of(table)
    false, said, lost = defaultdict(list), defaultdict(set), []
    for v in verdicts:
        uids = [v["uid"]] if "uid" in v else rows.get((v["book"], v["entry"]), ())
        keys = [k for uid in uids if uid is not None for k in groups_of(v, uid, table, canon)]
        for k in keys:
            if v["how"]:
                false[k].append(v)
            else:
                said[k].add(v["phrase"])
        if v["how"] and not keys:
            lost.append(v)
    return false, said, lost


def right_words(group: dict, wrong: set, instead: list) -> list:
    out = [p for p in group["phrases"] if p not in wrong]
    return out + [p for p in dict.fromkeys(instead) if p and p not in out]


def book_values() -> dict:
    """The value each phrase has in the lists of the extractors (they agree wherever they share a phrase)."""
    out = {neg.NOT_TRUST: (0, None)}
    for name in BOOKS:
        module = load(name)
        for phrase, obs in [p[:2] for p in module.PHRASES]:
            if out.setdefault(phrase, obs) != obs and phrase != "ليس بثقه":
                raise SystemExit(f"two values for {phrase}")
        out.update({p: obs for p, obs in getattr(module, "ADI_SUMMARIES", [])})
        out.update(getattr(module, "UQAYLI_OWN", {}))
    return out


def lowest(phrases: list, values: dict) -> list:
    known = [values[p] for p in phrases if p in values]
    return [min((v[a] for v in known if v[a] is not None), default=None) for a in (0, 1)]


def right_value(g: dict, phrases: list, reducer, values: dict) -> tuple:
    """-> (value, weight, scale): on the scale the stored value was made with, the lexicon's or the extractors' own."""
    def by_lexicon(words):
        return reducer.value(g["critic"], [p.replace("ثقه", neg.TRUST) for p in words])
    stored, weight = g.get("obs_2d"), round(float(g.get("fit_weight") or 1.0), 4)
    if stored == by_lexicon(g["phrases"])[0]:
        value, new_weight = by_lexicon(phrases)
        return value, round(new_weight, 4), "lexicon"
    value = lowest(phrases, values)
    if stored[0] is None and value[0] == 2:             # a later step took the honesty out of such verdicts
        value[0] = None
    old = lowest(g["phrases"], values)
    return value, weight, "book" if stored in (old, [None, old[1]]) else "other"


def cases_of(false: dict, said: dict, first: dict, table: list, reducer, values: dict) -> tuple:
    """-> (cases of the books, groups kept because another source does say the word)."""
    cases, kept = [], []
    for (uid, i), found in sorted(false.items()):
        g = table[uid]["groups"][i]
        tahdhib = "tahdhib" in (g.get("sources") or [])
        denied_there = {f["phrase"] for f in first.get((uid, i), {}).get("false", [])}
        wrong = {v["phrase"] for v in found} - said[(uid, i)]
        if tahdhib:                                  # the group was the Tahdhib's own; the book's copy was only added to it
            wrong &= denied_there
        if not wrong:
            kept.append({"uid": uid, "group": i, "phrase": found[0]["phrase"], "books": sorted({v["book"] for v in found})})
            continue
        mine = [v for v in found if v["phrase"] in wrong]
        phrases = right_words(g, wrong, [v["right"] for v in mine])
        value, weight, scale = right_value(g, phrases, reducer, values)
        cases.append({"uid": uid, "group": i, "critic": g["critic"], "sources": g.get("sources") or ["cross-book row"], "in_fit": neg.in_fit(g),
                      "phrases": g["phrases"], "right_phrases": phrases, "stored": g.get("obs_2d"), "scale": scale, "right": value,
                      "right_weight": weight, "kinds": sorted({v["how"] for v in mine}),
                      "false": [{k: v[k] for k in ("book", "entry", "phrase", "how", "right", "window")} for v in mine]})
    return cases, kept


def b21_cases(first: dict, books: list, said: dict, table: list, reducer) -> list:
    """B21's cases with A23's correction, without the groups the books already settle."""
    others, done, out = about_others(), {(c["uid"], c["group"]) for c in books}, []
    for c in neg.corrected([c for k, c in first.items() if k not in done], table, reducer):
        key = (c["uid"], c["group"])
        g = table[c["uid"]]["groups"][c["group"]]
        if g.get("sources") and "tahdhib" not in g["sources"] and {f["phrase"] for f in c["false"]} & said[key]:
            continue                                 # another book's own verdict, really said there
        if key in others:
            phrases = [p for p in g["phrases"] if p not in {f["phrase"] for f in c["false"]}]
            value, weight = reducer.value(g["critic"], phrases)
            c = {**c, "right_phrases": phrases, "right": value, "right_weight": round(weight, 4)}
        out.append(c)
    return out


# ---------------------------------------------------------------- report

def narrators_moved(change: dict) -> dict:
    out = {"narrators": sum(any(abs((v[a]["new"] or 0) - (v[a]["old"] or 0)) > 0.005 for a in v) for v in change.values())}
    for axis, label in (("mem", "memory"), ("hon", "honesty")):
        moves = [(v[axis]["new"] or 0) - (v[axis]["old"] or 0) for v in change.values()]
        out[label] = {"falls": sum(m < -0.005 for m in moves), "rises": sum(m > 0.005 for m in moves)}
    return out


def effect(cases: list, table: list | None, scores: bool) -> dict:
    table = table or neg.flag.read_jsonl(neg.ce.FIT_INPUT)
    change = neg.narrators(cases, table)
    out = narrators_moved(change)
    by_size = sorted(change, key=lambda u: (change[u]["mem"]["new"] or 0) - (change[u]["mem"]["old"] or 0))
    for label, uids in (("largest_falls_of_memory", by_size[:8]), ("largest_rises_of_memory", by_size[::-1][:8])):
        out[label] = [{"uid": u, "header": table[u]["header"].strip()[:60], **{a: [round(change[u][a][k] or 0, 2) for k in ("old", "new")]
                                                                                 for a in ("mem", "hon")}} for u in uids]
    if scores:
        out["hadiths"] = neg.hadiths(change, {c["uid"] for c in cases if c["in_fit"] and neg.NOT_TRUST in c["right_phrases"]})
        out["hadiths"]["with_a_man_called_not_trustworthy"]["note"] = "among the narrators of this count"
    return out


def per_book(verdicts: list) -> dict:
    out = {}
    for book in dict.fromkeys(v["book"] for v in verdicts):
        mine = [v for v in verdicts if v["book"] == book]
        trusted = [v for v in mine if v["phrase"] in (neg.TRUST, "ثقه")]
        out[book] = {"verdicts": len(mine), "faults": dict(Counter(v["how"] for v in mine if v["how"]).most_common()),
                     "read_as_trustworthy": len(trusted), "of_these_denied": sum(v["how"] == "denied" for v in trusted),
                     "words": [{"phrase": p, "how": h, "verdicts": n} for (p, h), n in
                               Counter((v["phrase"], v["how"]) for v in mine if v["how"]).most_common()]}
    return out


CROSS = ["cross-book row"]                        # rows made from the Taqrib with every book entry whose name fits (engine/classb_build.py)


def shared_entries(table: list) -> dict:
    """How many of those rows one book entry was given to."""
    fed = Counter(n for uids in rows_of(table).values() if (n := sum(table[u].get("recovery_source") == "taqrib_crossbook_recovery" for u in uids)))
    return {"entries": sum(fed.values()), "given_to_more_than_one_row": sum(c for n, c in fed.items() if n > 1), "most_rows_for_one_entry": max(fed),
            "entries_given_to_that_many": fed[max(fed)]}


def kind_count(cases: list) -> dict:
    out = {"groups": len(cases), "narrators": len({c["uid"] for c in cases}), "in_the_fit": sum(c["in_fit"] for c in cases),
           "value_or_weight_changes": sum(c["in_fit"] and c["stored"] != c["right"] for c in cases)}
    for label, test in (("denied", lambda k: "piece" not in k), ("piece", lambda k: "piece" in k)):
        mine = [c for c in cases if test(c["kinds"])]
        out[label] = {"groups": len(mine), "narrators": len({c["uid"] for c in mine}), "in_the_fit": sum(c["in_fit"] for c in mine),
                      "stored_values": Counter(str(c["stored"]) for c in mine if c["in_fit"]).most_common(6)}
    out["on_cross_book_rows"] = {"groups": sum(c["sources"] == CROSS for c in cases), "narrators": len({c["uid"] for c in cases if c["sources"] == CROSS})}
    trust = [c for c in cases if neg.NOT_TRUST in c["right_phrases"] and neg.NOT_TRUST not in c["phrases"]]
    out["not_trustworthy_read_as_trustworthy"] = {"groups": len(trust), "narrators": len({c["uid"] for c in trust}), "in_the_fit": sum(c["in_fit"] for c in trust)}
    return out


def measure(scores: bool = True) -> tuple:
    table, reducer = neg.flag.read_jsonl(neg.ce.FIT_INPUT), neg.Reducer()
    verdicts = [v for name in BOOKS for v in judged(name)] + judged_tt()
    entries = neg.replay()
    first = tahdhib_side(entries, table)
    moved, moved_rows = other_critic(entries, table)
    false, said, lost = gather(verdicts, table)
    cases, kept = cases_of(false, said, first, table, reducer, book_values())
    # B21 matched by critic and phrase, whatever the source: groups that no Tahdhib verdict made are listed there too
    already = sum((c["uid"], c["group"]) in first for c in cases)
    b21 = b21_cases(first, cases, said, table, reducer)
    result = {"books": per_book(verdicts), "faulty_verdicts": sum(bool(v["how"]) for v in verdicts),
              "faulty_verdicts_not_in_the_table": len(lost), "groups_kept_because_another_source_says_it": len(kept),
              "groups_with_a_fault": kind_count(cases), "of_these_also_in_b21": already,
              "stored_value_made_with": dict(Counter(c["scale"] for c in cases)), "groups_of_b21_added": len(b21),
              "cross_book_rows": shared_entries(table), "tahdhib_under_another_critic": moved}
    runs = {"books_alone": cases, "denied_alone": [c for c in cases if "piece" not in c["kinds"]],
            "piece_alone": [c for c in cases if "piece" in c["kinds"]], "cross_book_rows_alone": [c for c in cases if c["sources"] == CROSS],
            "with_b21_after_a23": cases + b21}
    if scores:
        with ProcessPoolExecutor(max_workers=len(runs)) as pool:
            jobs = {k: pool.submit(effect, c, None, True) for k, c in runs.items()}
            result.update({k: j.result() for k, j in jobs.items()})
    else:
        result.update({k: effect(c, table, False) for k, c in runs.items()})
    return result, cases, moved_rows, table


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="write the three files in docs/proposals")
    ap.add_argument("--no-scores", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    result, cases, moved, table = measure(not args.no_scores)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if args.write:
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        lines = [json.dumps({"header": table[c["uid"]]["header"].strip()[:60], **c}, ensure_ascii=False) for c in cases]
        OUT_ROWS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        OUT_MOVED.write_text("\n".join(json.dumps(m, ensure_ascii=False) for m in moved) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
