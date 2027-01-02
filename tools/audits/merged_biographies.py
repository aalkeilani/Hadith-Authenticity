"""B26: rows that hold two men's biographies: which verdicts belong to whom, and what that does to the scores.  Read-only.

The Tahdhib was cut into entries at the titles of its table of contents.  Two faults put a second man into an entry:
  same page  two titles on one page: `load_book_hybrid` in engine/extract13.py then takes the page to its end for the first entry
             and once more from its top, so the neighbours' words stand in it too;
  no title   the next man has a printed heading but no title in the table of contents.
This tool runs that function again, with one line changed so that it also says where each entry was cut (the texts must come out as
the engine's), finds the printed headings («٢١٤٣ - بخ ت: …», «- ق: …», «• …»), and gives every sentence of a critic to the man under
whose heading it stands.  A verdict of the narrator table is another man's if every sentence behind it is.

  python tools/audits/merged_biographies.py [--write] [--no-scores]      (about 1 minute; scores need numpy, scipy)
"""
from __future__ import annotations

import argparse
import bisect
import inspect
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "explorer"))
import misread_panel  # noqa: E402
import negated_readings as neg  # noqa: E402

OUT = neg.ROOT / "docs" / "proposals" / "merged_biographies.json"
OUT_ROWS = neg.ROOT / "docs" / "proposals" / "merged_biographies_rows.jsonl"
OUT_COMPANIONS = neg.ROOT / "docs" / "proposals" / "merged_biographies_companions.jsonl"
BODY = "١- دفق: أحمد بن إبراهيم بن خالد الموصلي"          # the first biography; before it stands the editor's introduction
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
SIGLA = r"[(\[]?(?:تمييز|[خمدتسقبصفلعزيرنهجكو٤٦() ]{1,28})[)\]]? ?:"
LINE = re.compile(r"^[ \t]*(?:\(?([٠-٩]{1,4}) ?:? ?- ?\)? ?|([٠-٩]{1,4}) ?:? (?=" + SIGLA + r")|(•) ?-? ?|- ?(?=" + SIGLA + "))(" + SIGLA + ")?", re.M)
NUMBER = re.compile(r"(?:^|(?<=[\s.])|(?<=\n\())([٠-٩]{1,4}) ?-(?!\d)", re.M)
SECTION = re.compile(r"^(?:باب|من اسمه|ومن الأوهام|وممن يسمى|ومنهم|ولهم شيخ آخر)[^.]{0,190}$|^[ء-ي]{2,12}(?: و[ء-ي ]{2,14})*$")     # a title over several men
LEAST = 40                                                   # fewer letters than this under a heading are not a biography


# ---------------------------------------------------------------- the book

def cut_places() -> tuple:
    """The engine's own cutting -> ([(title, text, page, start, last page, end)], pages)."""
    x = neg.extractor()
    source = inspect.getsource(x.load_book_hybrid)
    line, last = "entries.append((no, title, text, footnotes[pi], False))", "    return entries"
    if source.count(line) != 1 or source.count(last) != 1:
        raise SystemExit("load_book_hybrid has changed")
    more = "k + 1 < len(marks)"
    source = source.replace(line, f"entries.append((title, text, pi, start_off or 0, npi if {more} else len(bodies), end_off if {more} else None))")
    space = dict(vars(x))
    exec(source.replace(last, "    return entries, bodies"), space)     # our own checkout's engine code, one line longer
    files = [str(neg.ART / f) for f in ("tahdhib_pages.jsonl", "tahdhib_toc.jsonl")]
    entries, bodies = space["load_book_hybrid"](*files)
    if [e[1] for e in entries] != [e[2] for e in x.load_book_hybrid(*files)]:
        raise SystemExit("the entries differ from the engine's")
    return entries, bodies


def rising(found: list) -> set:
    """The places in the longest run of rising numbers: the edition counts its biographies from 1 to 8045."""
    tails, at, before = [], [], []
    for i, (_, n) in enumerate(found):
        j = bisect.bisect_left(tails, n)
        before.append(at[j - 1] if j else None)
        tails[j:j + 1], at[j:j + 1] = [n], [i]
    out, i = set(), at[-1] if at else None
    while i is not None:
        out.add(found[i][0])
        i = before[i]
    return out


def headings(text: str, start: int = 0) -> list:
    """[(place, kind, printed number, words after it)] in order; kind: number, dash (no number printed) or bullet («•»)."""
    numbers = [(m.start(), int(m[1].translate(DIGITS))) for m in NUMBER.finditer(text, start)]
    counted, out = rising(numbers), {}
    for m in LINE.finditer(text, start):
        place, number = m.start() + len(m[0]) - len(m[0].lstrip()), m[1] or m[2]
        place += m[0].lstrip().startswith("(") and bool(number)      # «(٦٩٠٨ -) مق د: …» is printed 19 times (B41)
        if number and not (place in counted or m[4]):
            continue
        out[place] = ("number" if number else "bullet" if m[3] else "dash", int(number.translate(DIGITS)) if number else None, m.end())
    for place, n in numbers:
        if place in counted and place not in out:            # a counted heading that does not open a line
            out[place] = ("number", n, re.compile("[٠-٩]{1,4} ?- ?(?:" + SIGLA + ")?").match(text, place).end())
    return [(p, kind, n, " ".join(text[end:end + 130].split())) for p, (kind, n, end) in sorted(out.items())]


class Book:
    def __init__(self, entries: list, bodies: list):
        self.entries, self.text = entries, "\n".join(bodies)
        self.page = [0]
        for b in bodies:
            self.page.append(self.page[-1] + len(b) + 1)
        self.start = max(self.text.find(BODY), 0)
        self.heads = headings(self.text, self.start)
        self.places = [h[0] for h in self.heads]
        self.add_unmarked()

    def add_unmarked(self) -> None:
        """An entry that begins with the name of its title, without a number, sigla or «•» before it, has a heading of its own."""
        new = []
        for k, (title, text, *_) in enumerate(self.entries):
            start = self.pieces(k)[0][0]
            start += len(text) - len(text.lstrip())
            if start >= self.start and self.at_start(k) is None and same_name(title, text.lstrip()[:130]):
                new.append((start, "bare", None, " ".join(text[:130].split())))
        self.heads = sorted(self.heads + list({h[0]: h for h in new}.values()))
        self.places = [h[0] for h in self.heads]
        first = {}                                           # some headings are printed twice: the first stands for both
        self.who = [first.setdefault((n, neg.header_key(words)[:30]) if n else i, i) for i, (_, _, n, words) in enumerate(self.heads)]

    def heading_at(self, place: int) -> int | None:
        """The heading (its index) under which this place of the text stands."""
        i = bisect.bisect_right(self.places, place) - 1
        return i if i >= 0 else None

    def man_at(self, place: int) -> int | None:
        i = self.heading_at(place)
        return None if i is None else self.who[i]

    def pieces(self, k: int) -> list:
        """The stretches of the book of which entry k is made."""
        _, _, first, start, last, end = self.entries[k]
        out = [(self.page[first] + start, self.page[first + 1] - 1)] + [(self.page[p], self.page[p + 1] - 1) for p in range(first + 1, last)]
        return out + ([(self.page[last], self.page[last] + end)] if end else [])

    def own(self, k: int) -> int | None:
        i = self.own_heading(k)
        return None if i is None else self.who[i]

    def own_heading(self, k: int) -> int | None:
        """The man the entry was made for: the heading at which it begins, or, if its title does not name that man, the first
        heading in it that the title names.  None: it begins in the middle of a text and the title names nobody in it."""
        begin, title = self.at_start(k), self.entries[k][0]
        if begin is not None and same_name(title, self.heads[begin][3]):
            return begin
        a, b = self.pieces(k)[0]
        inside = range(bisect.bisect_left(self.places, max(a, self.start)), bisect.bisect_left(self.places, b))
        return next((i for i in inside if same_name(title, self.heads[i][3])), begin)

    def at_start(self, k: int) -> int | None:
        start = self.pieces(k)[0][0]
        i = self.heading_at(start + 3)
        if start < self.start:
            return None
        if i is not None and start - self.places[i] < 60:
            return i
        after = i + 1 if i is not None else 0                # a list of names («من اسمه …») may stand before the first man
        between = " ".join(self.text[start:self.places[after]].split()) if after < len(self.places) else "."
        return after if len(between) < 200 and SECTION.match(between) else None

    def men(self, k: int) -> dict:
        """{heading: letters of his in entry k}"""
        out = Counter()
        for a, b in self.pieces(k):
            while a < b:
                i = self.heading_at(a)
                after = 0 if i is None else i + 1
                end = min(b, self.places[after]) if after < len(self.places) else b
                out[None if i is None else self.who[i]] += end - a
                a = max(end, a + 1)
        return {i: n for i, n in out.items() if i is not None and n >= LEAST}

    def place_in_book(self, k: int, at: int) -> int:
        """From a place in the text of entry k to the place in the book."""
        for a, b in self.pieces(k):
            if at <= b - a:
                return a + at
            at -= b - a + 1
        raise ValueError("outside the entry")


# ---------------------------------------------------------------- the critics' sentences

def extractor_with_sentences():
    """extract_entry of the engine; each verdict also carries the sentence (`segment`) it was read in."""
    x = neg.extractor()
    source, line = inspect.getsource(x.extract_entry), "'clause': clause[:130],"
    if source.count(line) != 1:
        raise SystemExit("extract_entry has changed")
    space = dict(vars(x))
    exec(source.replace(line, line + " 'segment': s,"), space)
    return space["extract_entry"]


def spaced(words: str) -> re.Pattern:
    return re.compile(r"\s+".join(map(re.escape, words.split())))


def men_of_sentence(book: Book, k: int, verdict: dict) -> set:
    """The men (headings) under whom the verdict's words stand in entry k."""
    text, found = book.entries[k][1], set()
    segment, clause = verdict.get("segment"), verdict["clause"]
    if segment:
        inside = max(" ".join(segment.split()).find(" ".join(clause.split())), 0)
        head = " ".join(" ".join(segment.split())[:inside + len(clause)].split())
        for m in spaced(head).finditer(text):
            found.add(book.man_at(book.place_in_book(k, m.end() - 1)))
    if not found:
        found = {book.man_at(book.place_in_book(k, m.end() - 1)) for m in spaced(clause).finditer(text)}
    return found


# ---------------------------------------------------------------- names

def name_words(words: str) -> list:
    words = re.split(r"روى عن|روت عن|عن:|[،.]", re.sub(r"\(.*?\)", " ", words))[0]
    words = re.sub(r"[^ء-ي ]", " ", words.translate(str.maketrans("أإآى", "اااي"))).replace("ابن ", "بن ").replace("ابي ", "ابو ")
    return [w for w in words.split() if w not in ("بن", "بنت", "تمييز", "وهم") and len(w) > 1]


def same_name(a: str, b: str) -> bool:
    """Do two headings begin with the same name and father's name (as far as both give one)?"""
    x, y = name_words(a)[:3], name_words(b)[:3]
    return bool(x and y) and all(p == q for p, q in list(zip(x, y))[:2])


# ---------------------------------------------------------------- from entries to rows

SOURCES_OF_TAHDHIB = ("tahdhib", "sweep_r8")


class Rows:
    """Which man (heading) each row of the narrator table is made for, and which entries were joined in it."""

    def __init__(self, book: Book, table: list):
        self.book, self.table = book, table
        self.members = neg.flag.read_jsonl(neg.ART / "tahdhib_stage1_v24_raw.jsonl")     # the entries, then men that a later version split off
        self.by_name, self.by_number = defaultdict(list), defaultdict(list)
        for i, h in enumerate(book.heads):
            if book.who[i] == i:
                self.by_name[neg.header_key(h[3])[:30]].append(i)
                self.by_number[h[2]].append(i)
        self.rows, self.own, self.joined = defaultdict(set), [], []
        for uid, row in enumerate(table):
            own, joined = self.men_of_row(row)
            self.own.append(own)
            self.joined.append(joined)
            for i in own:
                self.rows[i].add(uid)

    def find(self, header: str) -> int | None:
        """The heading a stored header was taken from, if there is one only."""
        m = LINE.match(header.strip())
        words, number = (header.strip()[m.end():], m[1] or m[2]) if m else (header, None)
        found = self.by_name.get(neg.header_key(words)[:30], [])
        exact = [i for i in found if number and self.book.heads[i][2] == int(number.translate(DIGITS))]
        return (exact or found)[0] if len(exact or found) == 1 else None

    def numbered(self, header: str) -> int | None:
        """The heading with the number and the name of a stored header, if there is one only."""
        m = LINE.match(header.strip())
        if not m or not (m[1] or m[2]):
            return None
        n = int((m[1] or m[2]).translate(DIGITS))
        name = neg.header_key(header.strip()[m.end():])[:30].strip()      # a short header is only the beginning of the heading's words
        found = [i for i in self.by_number[n] if name and neg.header_key(self.book.heads[i][3]).startswith(name)]
        return found[0] if len(found) == 1 else None

    def head_of(self, m: int) -> int | None:
        """The man of a member row."""
        return self.book.own(m) if m < len(self.book.entries) else self.find(self.members[m]["header"]) if m < len(self.members) else None

    def men_of_row(self, row: dict) -> tuple:
        """-> (headings of the row's own man, {member: heading} of the members that are other men)"""
        inside = [m for m in row.get("member_rows") or [] if m < len(self.members)]
        first = next((m for m in inside if self.members[m]["header"].strip()[:100] == (row.get("header") or "").strip()[:100]), None)
        main = self.head_of(first) if first is not None else self.find(row.get("header") or "")
        named = self.numbered(row.get("header") or "")       # two titles on one page: the entry can be titled after the second man and
        main = main if named is None else named              # its row headed by the first.  The row's man is the one it is headed by (A26)
        own, joined = {main} - {None}, {}
        for m in inside:
            i = self.head_of(m)
            if i is None or i == main or main is None:
                continue
            a, b = self.book.heads[main], self.book.heads[i]
            if "bullet" in (a[1], b[1]):                    # «• Abu so-and-so, his name is …» is a second entry of one man
                own.add(i) if same_name(a[3], b[3]) else None
            else:                                           # the edition gives each man one number
                joined[m] = i
        return own, joined


def man(book: Book, i: int) -> dict:
    _, kind, number, words = book.heads[i]
    return {"number": number, "name": re.split(r"[.،:]| روى عن", words)[0].strip()[:60]}


# ---------------------------------------------------------------- the verdicts

def said_in(book: Book, k: int, extract) -> list:
    """[(verdict, men under whom it stands)] of entry k"""
    return [(t, men_of_sentence(book, k, t)) for t in extract(book.entries[k][1])[1]]


def said_in_later(book: Book, e, extract) -> list:
    """The same for a later entry (B41), which begins at `e.start` of the book."""
    out = []
    for t in extract(e.text)[1]:
        clause, segment = " ".join(t["clause"].split()), " ".join((t.get("segment") or "").split())
        head = segment[:max(segment.find(clause), 0) + len(clause)] if segment else clause
        places = [m.end() - 1 for m in spaced(head).finditer(e.text)] or [m.end() - 1 for m in spaced(clause).finditer(e.text)]
        out.append((t, {neg.later_entries.man_at(book, e.start + p, e.start) for p in places}))
    return out


def own_texts(book: Book, i: int) -> list:
    """The text under the man's heading (or headings, if it is printed twice)."""
    ends = book.places[1:] + [len(book.text)]
    return [book.text[book.places[j]:ends[j]] for j in range(len(book.heads)) if book.who[j] == i]


def matches(row: dict, t: dict, phrase: str) -> list:
    names = neg.critic_names(t["critic"])
    return [n for n, g in enumerate(row.get("groups") or [])
            if phrase in g["phrases"] and g["scope_kind"] == t["scope_kind"] and neg.critic_names(g["critic"]) & names]


def from_other_books(g: dict) -> bool:
    return any(not s.startswith(SOURCES_OF_TAHDHIB) for s in g.get("sources") or [])


def verdicts_of_others(book: Book, rows: Rows, table: list, extract) -> tuple:
    """-> (the verdicts of the table that hold a word said of another man only, counts)"""
    out, count, pure, later = [], Counter(), {}, defaultdict(list)
    for e in neg.later_entries.entries():
        for uid in e.rows:
            later[uid].append((e.member, e))
    for uid, row in enumerate(table):
        own, joined = rows.own[uid], rows.joined[uid]
        if not own or not row.get("groups"):
            continue
        his, others = defaultdict(list), defaultdict(list)
        texts = [(m, said_in(book, m, extract)) for m in row.get("member_rows") or [] if m < len(book.entries)]
        for m, said in texts + [(m, said_in_later(book, e, extract)) for m, e in later[uid]]:
            for t, men in said:
                for phrase in dict.fromkeys(t["phrases"]):
                    kind = "his" if men & own or not men - {None} else "other"
                    count["sentences: " + (kind if len(men) < 2 or kind == "other" else "his and another's")] += 1
                    found = matches(row, t, phrase)
                    count["other man's words not in the row"] += kind == "other" and not found
                    for n in found:
                        (his if kind == "his" else others)[(n, phrase)].append((t, men, m))
        if not others:
            continue
        for i in own:                                        # what the right cut would have given him
            if i not in pure:
                pure[i] = [t for text in own_texts(book, i) for t in extract(text)[1]]
            for t in pure[i]:
                for phrase in t["phrases"]:
                    for n in matches(row, t, phrase):
                        his[(n, phrase)].append((t, own, None))
        for n in sorted({n for n, _ in others}):
            words = {p: v for (g, p), v in others.items() if g == n and (n, p) not in his}
            if not words:
                count["verdicts that both men have"] += 1
            elif from_other_books(row["groups"][n]):
                count["verdicts also taken from another book (left alone)"] += 1
            else:
                out.append(case(book, rows, table, uid, n, words))
    return out, dict(count)


def holds(row: dict, t: dict, phrase: str) -> bool:
    return bool(matches(row, t, phrase))


def case(book, rows, table, uid, n, words) -> dict:
    g, found = table[uid]["groups"][n], []
    for phrase, places in words.items():
        t, men, m = places[0]
        i = min(men - {None})
        his_rows = sorted(rows.rows.get(i, set()) - {uid})
        found.append({"phrase": phrase, "how": "man", "clause": t["clause"], "man": man(book, i), "rows": his_rows,
                      "held_there": any(holds(table[r], t, phrase) for r in his_rows),
                      "why": "joined" if m in rows.joined[uid] else "same page" if m is not None and any(book.own(k) == i for k in range(max(m - 6, 0), min(m + 7, len(book.entries)))) else "no title"})
    return {"uid": uid, "group": n, "false": found, "also_said": []}


# ---------------------------------------------------------------- Companions, teachers and students

def flags_of_others(book: Book, rows: Rows, table: list) -> list:
    """Rows marked as Companions where the words that set the mark stand under another man."""
    x, out = neg.extractor(), []
    for uid, row in enumerate(table):
        if not row.get("is_sahabi") or not rows.own[uid]:
            continue
        places = [(book.man_at(book.place_in_book(m, s.start())), s[0]) for m in row.get("member_rows") or [] if m < len(book.entries)
                  for s in x.SAHABI_RE.finditer(book.entries[m][1][:2000])]
        if places and not any(i in rows.own[uid] for i, _ in places) and not any(x.SAHABI_RE.search(text[:2000]) for i in rows.own[uid] for text in own_texts(book, i)):
            i, words = places[0]
            out.append({"uid": uid, "header": row["header"].strip()[:60], "words": words, "man": man(book, i) if i is not None else None,
                        "rows": sorted(rows.rows.get(i, set()) - {uid})})
    return out


def lists_of_others(book: Book, rows: Rows) -> dict:
    """{row: heading} where the lists of teachers and students that the engine read stand under another man."""
    out = {}
    for uid, own in enumerate(rows.own):
        seen = set()
        for m in rows.table[uid].get("member_rows") or []:
            if own and m < len(book.entries):
                text = book.entries[m][1]
                a, b = re.search(r"روى عن[:\s]", text), re.search(r"روى عنه[:\s]", text)
                if a and b:
                    seen.add(book.man_at(book.place_in_book(m, a.start())))
        if seen and not seen & own:
            out[uid] = min(seen - {None}, default=None)
    return {u: i for u, i in out.items() if i is not None}


def edges_of(lists: dict, rows: Rows) -> dict:
    """The links of those rows in the graph, and how many of them the other man's row has as well."""
    partners = defaultdict(set)
    for e in neg.flag.read_jsonl(neg.ce.CANON / "graph_v49g2_edges.jsonl"):
        partners[e["student"]].add(("teacher", e["teacher"]))
        partners[e["teacher"]].add(("student", e["student"]))
    with_row = {u: rows.rows[i] - {u} for u, i in lists.items() if rows.rows.get(i, set()) - {u}}
    shared = {u: len(partners[u] & set().union(*(partners[r] for r in r_))) for u, r_ in with_row.items()}
    return {"rows": len(lists), "links_of_these_rows": sum(len(partners[u]) for u in lists), "rows_whose_other_man_has_a_row": len(with_row),
            "links_of_those": sum(len(partners[u]) for u in with_row), "of_them_also_links_of_the_other_man": sum(shared.values())}


# ---------------------------------------------------------------- effect

def without_others(b21: list, others: list, table: list, reducer) -> dict:
    """Three sets of corrected verdicts: B21 again with no value for words about another man; the other men's words taken out; both."""
    foreign = {(c["uid"], c["group"]): {f["phrase"] for f in c["false"]} for c in others}
    hand = {k for k, h in misread_panel.by_hand().items() if h["kind"] in ("man", "named", "others")}
    first = {(c["uid"], c["group"]): c for c in b21}

    def built(uid, n, drop, b21_case):
        g, false = table[uid]["groups"][n], (b21_case or {}).get("false", [])
        wrong = drop | {f["phrase"] for f in false}
        phrases = [p for p in g["phrases"] if p not in wrong]
        said_no = any(f["phrase"] == neg.TRUST and f["how"] == "denied" and neg.TRUST not in drop for f in false)
        if said_no and (uid, n) not in hand and neg.NOT_TRUST not in phrases:
            phrases.append(neg.NOT_TRUST)
        value, weight = reducer.value(g["critic"], phrases)
        return {"uid": uid, "group": n, "critic": g["critic"], "scope": g["scope_kind"], "in_fit": neg.in_fit(g), "phrases": g["phrases"], "right_phrases": phrases,
                "stored": g.get("obs_2d"), "stored_weight": round(float(g.get("fit_weight") or 1.0), 4), "right": value, "right_weight": round(weight, 4)}
    return {"b21_again": [built(*k, foreign.get(k, set()), c) for k, c in first.items()],
            "other_men": [built(*k, drop, None) for k, drop in foreign.items()],
            "both": [built(*k, foreign.get(k, set()), first.get(k)) for k in sorted(foreign.keys() | first.keys())]}


def effect(job: tuple) -> tuple:
    """Narrators and scores for one set of corrected verdicts (run in a process of its own)."""
    name, cases, scores = job
    table = neg.flag.read_jsonl(neg.ce.FIT_INPUT)
    change = neg.narrators(cases, table)
    moved = {u: {a: (v[a]["new"] or 0) - (v[a]["old"] or 0) for a in v} for u, v in change.items()}
    out = {"verdicts": len(cases), "in_the_fit": sum(c["in_fit"] for c in cases), "narrators_whose_value_changes": sum(any(abs(d) > 0.005 for d in m.values()) for m in moved.values()),
           "narrators_left_without_a_verdict": sum(v["mem"]["new"] is None and v["hon"]["new"] is None for v in change.values()),
           **{label: {"falls": sum(m[a] < -0.005 for m in moved.values()), "rises": sum(m[a] > 0.005 for m in moved.values())} for a, label in (("mem", "memory"), ("hon", "honesty"))}}
    if scores:
        out["hadiths"] = {k: v for k, v in neg.hadiths(change, set()).items() if k != "with_a_man_called_not_trustworthy"}
    return name, out


# ---------------------------------------------------------------- report

def entries_count(book: Book, rows: Rows) -> dict:
    """Part (a): how many entries hold another man, and why."""
    own = [book.own(k) for k in range(len(book.entries))]
    made = {i for i in own if i is not None}
    body = [k for k in range(len(own)) if book.pieces(k)[0][0] >= book.start]
    others = {k: [i for i in book.men(k) if i != own[k]] for k in body if own[k] is not None}
    full = {k: [i for i in o if book.heads[i][1] != "bullet"] for k, o in others.items()}
    lost = {i for o in full.values() for i in o} - made
    printed = defaultdict(set)
    for i, h in enumerate(book.heads):
        if h[2]:
            printed[h[2]].add(book.who[i])
    twice = sorted(n for n, men in printed.items() if len(men) > 1)
    return {"entries": len(own), "in_the_book_itself": len(body), "begin_in_the_middle_of_a_text": sum(own[k] is None for k in body),
            "with_another_man": sum(map(bool, others.values())), "with_another_biography_of_its_own_number_or_sigla": sum(map(bool, full.values())),
            "of_these_two_titles_on_one_page": sum(bool(full[k]) and book.entries[k][2] == book.entries[k][4] for k in full),
            "of_these_a_man_without_an_entry": sum(any(i not in made for i in o) for o in full.values()),
            "men_with_a_heading_but_no_entry": len(lost), "of_them_with_a_row_in_the_table": sum(bool(rows.rows.get(i)) for i in lost),
            "numbers_printed_for_two_men": {"numbers": len(twice), "most_between": [twice[len(twice) // 20], twice[-len(twice) // 20]]}}


def other_table(path: Path, others: list, table: list) -> dict:
    """Do the same verdicts stand on the same rows of another version of the table?"""
    rows, found, used = neg.flag.read_jsonl(path), 0, 0
    for c in others:
        g = table[c["uid"]]["groups"][c["group"]]
        twins = [h for h in rows[c["uid"]].get("groups") or [] if h["critic"] == g["critic"] and h["phrases"] == g["phrases"]]
        found += bool(twins)
        used += any(map(neg.in_fit, twins))
    return {"verdicts": len(others), "same_words_there": found, "used_by_the_fit_there": used}


def find_all(table: list) -> tuple:
    book = Book(*cut_places())
    rows = Rows(book, table)
    others, counts = verdicts_of_others(book, rows, table, extractor_with_sentences())
    return book, rows, others, counts


def measure(table: list, scores: bool, other: Path | None) -> tuple:
    book, rows, others, counts = find_all(table)
    lists, flags = lists_of_others(book, rows), flags_of_others(book, rows, table)
    judged = {r["uid"]: r["verdict"] for r in neg.flag.read_jsonl(neg.ROOT / "docs" / "proposals" / "companion_flag_rows.jsonl")}
    words = [f for c in others for f in c["false"]]
    sets = without_others(neg.flag.read_jsonl(neg.OUT_ROWS), others, table, neg.Reducer())
    with ProcessPoolExecutor(3) as pool:
        effects = dict(pool.map(effect, [(name, cases, scores) for name, cases in sets.items()]))
    after = {(c["uid"], c["group"]): c for c in sets["other_men"]}
    result = {
        "entries": entries_count(book, rows),
        "rows": {"rows": len(table), "without_a_man_of_their_own": sum(not o and bool(r.get("member_rows")) for o, r in zip(rows.own, table)),
                 "that_join_two_numbered_men": sum(map(bool, rows.joined)),
                 "of_these_the_same_printed_number": sum(any(book.heads[i][2] == book.heads[o][2] is not None for i in j.values() for o in own) for own, j in zip(rows.own, rows.joined))},
        "verdicts": {"of_another_man": len(others), "rows": len({c["uid"] for c in others}), "in_the_fit": sum(c["in_fit"] for c in after.values()),
                     "rows_in_the_fit": len({c["uid"] for c in after.values() if c["in_fit"]}),
                     "nothing_left_of_the_verdict": sum(not c["right_phrases"] for c in after.values()),
                     "words": len(words), "words_by_cause": dict(Counter(f["why"] for f in words)), "words_of_a_man_with_a_row": sum(bool(f["rows"]) for f in words),
                     "words_his_row_holds_too": sum(f["held_there"] for f in words), "men_without_a_row": len({(f["man"]["number"], f["man"]["name"]) for f in words if not f["rows"]}), **counts},
        "companions": {"flags_set_by_words_about_another_man": len(flags), "verdict_of_B9": dict(Counter(judged.get(f["uid"], "not judged") for f in flags)),
                       "rows_of_companions_with_verdicts_of_others": sum(judged.get(u) == "companion" for u in {c["uid"] for c in others})},
        "graph": edges_of(lists, rows), "effect": effects}
    if other:
        result["other_table"] = other_table(other, others, table)
    lines = [{"uid": c["uid"], "header": table[c["uid"]]["header"].strip()[:60], "group": c["group"], **{k: after[(c["uid"], c["group"])][k] for k in
              ("critic", "scope", "in_fit", "phrases", "right_phrases", "stored", "stored_weight", "right", "right_weight")}, "others": c["false"]} for c in others]
    return result, lines, flags


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="write the three files in docs/proposals")
    ap.add_argument("--no-scores", action="store_true")
    ap.add_argument("--other-table", type=Path, help="another version of the narrator table, same row numbers")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    result, lines, flags = measure(neg.flag.read_jsonl(neg.ce.FIT_INPUT), not args.no_scores, args.other_table)
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.write:
        OUT.write_text(text + "\n", encoding="utf-8", newline="\n")
        OUT_ROWS.write_text("".join(json.dumps(line, ensure_ascii=False) + "\n" for line in lines), encoding="utf-8", newline="\n")
        OUT_COMPANIONS.write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in flags), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
