"""Hadith Explorer — local demo server (stdlib only, read-only).

    python explorer/serve.py [--port 8765] [--db explorer/explorer.db]

Builds the index on first run if it is missing, then serves the UI at
http://127.0.0.1:8765 . Nothing here writes to data/: the explorer only
presents the frozen canonical stack.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import threading
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_index import DEFAULT_DB, ar_norm, build, norm_num  # noqa: E402
from companion_panel import IS_COMPANION  # noqa: E402

STATIC = HERE / "static"
_local = threading.local()
DB_PATH = DEFAULT_DB


def db() -> sqlite3.Connection:
    con = getattr(_local, "con", None)
    if con is None:
        con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, check_same_thread=False)
        con.row_factory = sqlite3.Row
        _local.con = con
    return con


def rowdict(r) -> dict:
    return {k: r[k] for k in r.keys()} if r is not None else None


JSON_COLS = {"names", "chain_check", "groups", "comparatives", "sama_notes", "cross_book_refs", "canonical_usage",
             "city_tags", "death_candidates", "chains", "summary", "books", "book_scores"}


def decode(d: dict | None) -> dict | None:
    if d is None:
        return None
    for k in list(d):
        if k in JSON_COLS and isinstance(d[k], str):
            try:
                d[k] = json.loads(d[k])
            except ValueError:
                pass
    return d


def short_name(header: str) -> str:
    """Display name: header minus the leading entry number / sigla."""
    h = header or ""
    if ":" in h[:40]:
        h = h.split(":", 1)[1]
    return h.strip(" -،.")[:90]


def narrator_brief(uid) -> dict | None:
    if uid is None:
        return None
    r = db().execute(
        "SELECT uid, header, death, is_sahabi, companion_status, hon_mean, hon_sd, mem_mean, mem_sd, n_obs, "
        "taqrib_grade, post_key_ambiguous, uid > 9830 AS synthesis, n_units FROM narrators WHERE uid=?", (uid,)
    ).fetchone()
    d = rowdict(r)
    if d:
        d["name"] = short_name(d["header"])
    return d


# ----------------------------------------------------------------- API ---

def api_overview(_q):
    con = db()
    books = [decode(rowdict(r)) for r in con.execute("SELECT * FROM books")]
    meta = {r["k"]: r["v"] for r in con.execute("SELECT * FROM meta")}
    hist = {}
    for b in books:
        bins = [0] * 10
        for (f,) in con.execute("SELECT fused FROM units WHERE book=? AND fused IS NOT NULL", (b["book"],)):
            bins[min(int(f * 10), 9)] += 1
        hist[b["book"]] = bins
    return {"books": books, "meta": meta, "hist": hist}


def api_unit(q):
    """Look up by printed number (num) or by position in the book (pos).

    Printed numbers are not unique (Muslim restarts per kitab), so a num
    lookup returns the first match plus the list of all matches.
    """
    book = q.get("book", [""])[0]
    con = db()
    matches = []
    if "pos" in q:
        r = con.execute("SELECT * FROM units WHERE book=? AND pos=?", (book, int(q["pos"][0]))).fetchone()
    else:
        num = norm_num(q.get("num", [""])[0])
        rows = con.execute("SELECT * FROM units WHERE book=? AND num_ascii=? ORDER BY pos", (book, num)).fetchall()
        r = rows[0] if rows else None
        if len(rows) > 1:
            matches = [{"pos": x["pos"], "fused": x["fused"], "snippet": (x["body"] or "")[:80]} for x in rows]
    if r is None:
        return {"error": f"no unit {book} {q.get('num', q.get('pos', ['?']))[0]}"}
    u = decode(rowdict(r))
    u["matches"] = matches
    u["book_size"] = con.execute("SELECT COUNT(*) FROM units WHERE book=?", (book,)).fetchone()[0]
    u["chains_resolved"] = [[narrator_brief(x) if isinstance(x, int) else None for x in ch] for ch in u["chains"]]
    u["hops"] = [hops_of(ch) for ch in u["chains"]]
    u["cluster"] = cluster_for(u["id"])
    u["proposed_cluster"] = proposed_cluster_for(u["id"])
    u["bottleneck_narrator"] = narrator_brief(u["bottleneck"])
    u["candidate"] = candidate_for(book, u["num_ascii"], u["pos"])
    u["recut"] = recut_for(book, u["pos"])
    u["chapter"] = chapter_for(book, u["pos"])
    u["wrong_links"] = wrong_links_for(book, u["pos"])
    u["row_notes"] = row_notes_for(book, u["pos"])
    u["short_chains"] = short_chains_for(book, u["pos"])
    u["chain_faults"] = chain_faults_for(book, u["pos"])
    if u["fused"] is not None:
        below = con.execute("SELECT COUNT(*) FROM units WHERE book=? AND fused < ?", (book, u["fused"])).fetchone()[0]
        total = con.execute("SELECT COUNT(*) FROM units WHERE book=? AND fused IS NOT NULL", (book,)).fetchone()[0]
        u["book_percentile"] = round(100 * below / max(total, 1), 1)
    return u


def recut_for(book, pos):
    """R7: the corrected text (proposal, not canonical), or None if unchanged."""
    try:
        r = db().execute("SELECT kinds, segs, names, scores, sections FROM recut WHERE book=? AND pos=?", (book, pos)).fetchone()
    except sqlite3.OperationalError:   # index built before R15
        return None
    return dict(zip(("kinds", "segs", "names", "scores", "sections"), map(json.loads, r))) if r else None


def chapter_for(book, pos):
    """R16: the right chapter (R14 proposal, not canonical), or None for the other books."""
    try:
        r = db().execute("SELECT state, chapter, sure FROM chapter WHERE book=? AND pos=?", (book, pos)).fetchone()
    except sqlite3.OperationalError:   # index built before R16
        return None
    return {"state": r["state"], "chapter": r["chapter"], "sure": bool(r["sure"])} if r else None


def wrong_links_for(book, pos):
    """A10: the links of this hadith that go to the wrong man (B10, B11, D6, B13, B14 and B15 audits, not canonical); None in an older index."""
    try:
        rows = db().execute("SELECT w.chain, w.link, w.uid, w.written, w.likely AS likely_uid, w.kind, w.newer, w.newer_date, n.header FROM wrong_links w "
                            "LEFT JOIN narrators n ON n.uid = w.likely WHERE w.book=? AND w.pos=? ORDER BY w.chain, w.link",
                            (book, pos)).fetchall()
        if not rows and db().execute("SELECT 1 FROM wrong_links LIMIT 1").fetchone() is None:
            return None                # built without the audit: nothing was checked
    except sqlite3.OperationalError:   # index built before A28
        return None
    return [{k: r[k] for k in ("chain", "link", "uid", "written", "likely_uid", "kind", "newer", "newer_date")} |
            {"likely_name": short_name(r["header"]) if r["header"] else None} for r in rows]


def row_notes_for(book, pos):
    """B22: the unmarked links of this hadith to an entry for unnamed people (not canonical); None in an older index."""
    try:
        rows = db().execute("SELECT r.chain, r.link, r.uid, r.written, r.kind, r.own AS own_uid, n.header FROM row_notes r "
                            "LEFT JOIN narrators n ON n.uid = r.own WHERE r.book=? AND r.pos=? ORDER BY r.chain, r.link", (book, pos)).fetchall()
    except sqlite3.OperationalError:   # index built before B22
        return None
    return [{k: r[k] for k in ("chain", "link", "uid", "written", "kind", "own_uid")} |
            {"own_name": short_name(r["header"]) if r["header"] else None} for r in rows]


def short_chains_for(book, pos):
    """A14: the stored chains that end before the isnad of the text does (B16 audit, not canonical); None in an older index."""
    try:
        rows = db().execute("SELECT chain, names, heading FROM short_chains WHERE book=? AND pos=? ORDER BY chain", (book, pos)).fetchall()
        if not rows and db().execute("SELECT 1 FROM short_chains LIMIT 1").fetchone() is None:
            return None                # built without the audit: nothing was checked
    except sqlite3.OperationalError:   # index built before A14
        return None
    return [{"chain": r["chain"], "names": json.loads(r["names"]), "from_heading": bool(r["heading"])} for r in rows]


def chain_faults_for(book, pos):
    """A21: the places where a stored chain leaves the text, at its start or inside (B19 audit, not canonical); None in an older index."""
    try:
        rows = db().execute("SELECT chain, link, kind, names FROM middle_names WHERE book=? AND pos=? ORDER BY chain, link", (book, pos)).fetchall()
        if not rows and db().execute("SELECT 1 FROM middle_names LIMIT 1").fetchone() is None:
            return None                # built without the audit: nothing was checked
    except sqlite3.OperationalError:   # index built before A21
        return None
    return [{"chain": r["chain"], "link": r["link"], "kind": r["kind"], "names": json.loads(r["names"])} for r in rows]


def misread_of(uid):
    """A23: the critics' words in this row that the source does not say of him (B21 audit, not canonical); None in an older index."""
    try:
        rows = db().execute("SELECT verdict, word, kind, source, meant, effect, book, made FROM misread WHERE uid=? ORDER BY verdict, rowid", (uid,)).fetchall()
        if not rows and db().execute("SELECT 1 FROM misread LIMIT 1").fetchone() is None:
            return None                # built without the audit: nothing was checked
    except sqlite3.OperationalError:   # index built before A23
        return None
    return [rowdict(r) for r in rows]


def other_men_of(uid):
    """A26: the men whose biographies this row holds besides its own man's (B26 audit, not canonical)."""
    try:
        rows = db().execute("SELECT name, row, companion FROM other_men WHERE uid=? ORDER BY rowid", (uid,)).fetchall()
    except sqlite3.OperationalError:   # index built before A26
        return []
    return [rowdict(r) for r in rows]


def critic_names_of(uid):
    """A30: who is meant by the critics' names on this row (B35 audit, not canonical); None in an older index or one without the audit."""
    try:
        rows = db().execute("SELECT verdict, words, kind, men FROM critic_names WHERE uid=? ORDER BY verdict, rowid", (uid,)).fetchall()
        if not rows and db().execute("SELECT 1 FROM critic_names LIMIT 1").fetchone() is None:
            return None
    except sqlite3.OperationalError:   # index built before A30
        return None
    return [rowdict(r) | {"words": json.loads(r["words"]) if r["words"] else None} for r in rows]


def counted_twice_of(uid):
    """A30: the critics whom the model counts more than once on this row, with the names they stand under."""
    try:
        rows = db().execute("SELECT man, names FROM critic_twice WHERE uid=? ORDER BY rowid", (uid,)).fetchall()
    except sqlite3.OperationalError:   # index built before A30
        return []
    return [{"man": r["man"], "names": json.loads(r["names"])} for r in rows]


def wrong_links_to(uid):
    """A10: how often the text means someone else where the engine links to this row, or None."""
    try:
        rows = db().execute("SELECT book, pos, written, kind FROM wrong_links WHERE uid=? ORDER BY book, pos", (uid,)).fetchall()
    except sqlite3.OperationalError:   # index built before A11
        return None
    if not rows:
        return None
    names, shown = Counter(), {}
    for r in rows:              # spellings of one name are counted together
        k = ar_norm(r["written"])
        names[k] += 1
        shown.setdefault(k, r["written"])
    units = {(r["book"], r["pos"]) for r in rows}
    sure = {(r["book"], r["pos"]) for r in rows if r["kind"] != "probable"}
    return {"links": len(rows), "units": len(units), "probable": len(units - sure),
            "names": [[shown[k], n] for k, n in sorted(names.items(), key=lambda x: (-x[1], x[0]))[:3]]}


def cluster_for(unit_id):
    """A2: the matn cluster this unit belongs to (stem6), with its siblings."""
    con = db()
    try:
        rows = con.execute("SELECT cluster, status FROM cluster_members WHERE unit_id=?", (unit_id,)).fetchall()
    except sqlite3.OperationalError:   # index built before A2
        return None
    sure = [r[0] for r in rows if r[1] in ("unique", "exact")]
    if not sure:
        return {"ambiguous": [r[0] for r in rows]} if rows else None
    cid = sure[0]
    c = decode(rowdict(con.execute("SELECT * FROM clusters WHERE cluster=?", (cid,)).fetchone())) or {"cluster": cid}
    c["members"] = [rowdict(r) for r in con.execute(
        "SELECT cm.book, cm.num, cm.status, u.pos, u.fused, u.id = ? AS is_self FROM cluster_members cm "
        "LEFT JOIN units u ON u.id = cm.unit_id WHERE cm.cluster=? ORDER BY cm.book, u.pos", (unit_id, cid))]
    c["bottleneck_narrator"] = narrator_brief(c.get("bottleneck"))
    return c


def proposed_cluster_for(unit_id):
    """R10: the rebuilt cluster of this unit (R9 proposal, not canonical), or None."""
    con = db()
    try:
        r = con.execute("SELECT c.* FROM prop_members m JOIN prop_clusters c ON c.cluster = m.cluster "
                        "WHERE m.unit_id=?", (unit_id,)).fetchone()
    except sqlite3.OperationalError:   # index built before R10
        return None
    if r is None:
        return None
    c = decode(rowdict(r))
    c["members"] = [rowdict(x) for x in con.execute(
        "SELECT u.book, u.num, u.pos, u.fused, m.suspect, u.id = ? AS is_self FROM prop_members m "
        "JOIN units u ON u.id = m.unit_id WHERE m.cluster=? ORDER BY u.book, u.pos", (unit_id, c["cluster"]))]
    return c


def hops_of(chain):
    """A1: per-hop link panel. chain is collector's shaykh first, so hop i is
    student = chain[i] <- teacher = chain[i+1]. Layer-3 gives the engine's
    p_link / hop fidelity / honesty; the graph gives the edge provenance."""
    con = db()
    out = []
    for s, t in zip(chain, chain[1:]):
        if not isinstance(s, int) or not isinstance(t, int):
            out.append({"student": s, "teacher": t, "unbound": True})
            continue
        try:
            l3 = con.execute("SELECT p_link, hop_fidelity, honesty FROM layer3 WHERE student=? AND teacher=?",
                             (s, t)).fetchone()
        except sqlite3.OperationalError:   # index built before A1
            l3 = None
        prov = [r[0] for r in con.execute("SELECT prov FROM edges WHERE student=? AND teacher=?", (s, t))]
        out.append({"student": s, "teacher": t, "p_link": l3[0] if l3 else None,
                    "hop_fidelity": l3[1] if l3 else None, "honesty": l3[2] if l3 else None,
                    "graph_prov": prov})
    return out


def candidate_for(book, num_ascii, pos):
    """Track K candidate chain (proposal, not canonical), or None. A printed
    number shared by several positions attaches to the first one only."""
    con = db()
    try:
        r = con.execute("SELECT * FROM candidate WHERE book=? AND num_ascii=?", (book, num_ascii)).fetchone()
    except sqlite3.OperationalError:   # index built before K6
        return None
    if r is None:
        return None
    first = con.execute("SELECT MIN(pos) FROM units WHERE book=? AND num_ascii=?", (book, num_ascii)).fetchone()[0]
    if first != pos:
        return None
    c = decode(rowdict(r))
    c["chains_resolved"] = [[narrator_brief(x) if isinstance(x, int) else None for x in ch] for ch in c["chains"]]
    c["hops"] = [hops_of(ch) for ch in c["chains"]]
    return c


CARD_NOTE = ("Research instrument, not a ruling. The score is the engine's estimate that the chain "
             "transmitted the report faithfully under the stated model. It is not a sahih/da'if grade.")


WRONG_STATUS = ("B10, B11, D6, B13, B14, B15, B18, B22, B23, B28 and B31 checks, not canonical. kind «name»: the written name cannot be the name of the row it is linked to. "
                "«namesake»: it could, but another person is meant. «probable»: the same, less certain. "
                "«kin»: a word such as «his uncle», looked up as a name. «nobody»: the same for words that name nobody, such as «a man», «that» or a piece of a sentence. "
                "«grandfather»: the text says «his grandfather» or «his grandmother», and the row is someone else. "
                "«self»: the row opens with the person in the text, but is about people whom that person does not name. chain and link count from 0. "
                "Links that are not listed can be wrong too; likely_uid is a proposal."
                " «newer»: where the newer data on `main` (commit of newer_date) sends the same name beside the same man: «likely» to likely_uid, «right» to another row that fits, «same» still to this row, «wrong» to another wrong person; null: not compared or not judged.")


ROW_STATUS = ("B17 and B22 audits, not canonical. The row of this link is an entry for people whom a narrator leaves unnamed. kind «entry»: the person in the text is one of them; "
              "own_uid is that person's own row, where there is one. «only»: the row opens with the person in the text, and the table has no row of that person's own. "
              "«open»: not clear. chain and link count from 0. Links that go to such a row wrongly are in wrong_links.")


SHORT_STATUS = ("B16 audit, not canonical. The stored chain stops there; names: the names the text goes on with, found by a program, spelling "
                "simplified. from_heading: the last person of the stored chain comes from the section heading of the Musnad, not from the name read "
                "there, so one of the names may be in the chain after all. chain counts from 0. Where chain_faults has a «run-on» for the chain, "
                "the names stand after the end of the isnad. A chain that is not listed can be too short as well.")


MIDDLE_STATUS = ("B19 audit, not canonical. Places where the stored chain does not follow the text; names: the names left out there, "
                 "found by a program, spelling simplified, not looked up. link: the narrator before the place, -1 before the first; "
                 "chain and link count from 0. kind «start»: the first names are missing. «gap»: a name is left out. «joined»: a new "
                 "route begins there. «run-on»: the isnad is over there at the latest, and the narrators after it are no part of it. "
                 "About one mark in twelve can be wrong, and a chain that is not listed can have a fault as well.")


MISREAD_STATUS = ("B21 and A23 audits, not canonical. misread: a word of this verdict that the source does not say of this narrator; source: the sentence. kind «denied»: the sentence denies the word. «inside»: the word is part of a longer phrase. «doubted»: the critic doubts it. «others»: it is not said of him. «asked»: it stands in a question that was answered otherwise. «named»: it is said of meant. «man»: the sentence stands in the biography of meant, which the engine joined to this row. A24 (B25 audit): «piece»: the letters stand inside another word. A27 (B30 audit): the words are said of him, but by the critic in meant and not by the one they are stored under; source is the passage from the stored critic on. «critic»: another critic is quoted there. «asker»: the stored critic asked or reported, and meant answered. «joined»: the engine joined several names into one critic. In a new sample of 60 (B36) the name in meant was right every time; a few others can still be wrong. A29 (B34 audit): the word is no verdict on him. «month»: it is the month Dhu al-Hijja. «pilgrimage»: it means a pilgrimage or a year. «namesake»: the words introduce another man of the same name. «story»: the word belongs to what is being told. «name»: it is part of a name. «argument»: it means an argument. «hadith»: it is said of a hadith. «sense»: it has another meaning. «open»: it stands in a question that was not answered with yes. Some words of this audit have the kinds «others», «denied» and «piece». book: the book in which the sentence stands, where it is not the Tahdhib. made 1: the row was put together from several books by name, so the verdict may be about another man. also_holds (B26 audit): the men whose biographies the engine joined to this row; uid: the man's own row, where there is one; companion_mark: the engine's Companion mark comes from words about him. The stored values were not changed. A verdict without such a mark can be wrong too.")


NAMES_STATUS = ("B35 audit, not canonical. critic_is: who is meant by the name a verdict stands under, where that is not one critic's usual name; men: his usual name; words: null, or the words it holds for. kind «spelling»: another name of the critic. «pupil»: a pupil is named before his teacher, whose words these are. «several»: several critics in one name. «second»: two names run together, and the words are the second man's. «father»: «his father», quoted by his son. «passage»: only the passage shows who it is. «speaker»: the passage shows that the man in men says it. «unnamed»: the source names nobody. «unclear»: not settled. «unknown»: somebody the table of critics does not know. «none»: no verdict of a critic. counted_twice: critics whom the model counts more than once on this narrator, with the names they stand under. One reader settled the names, and a few can be wrong. The stored values were not changed.")


def card_verdicts(uid, groups):
    """The critics' words of a row; A23: with the sentence of the source where a word was misread."""
    marks, who = misread_of(uid) or [], critic_names_of(uid) or []
    out = []
    for i, g in enumerate(groups):
        v = {"critic": g.get("critic"), "words": g.get("phrases") or [], "reading": g.get("semantics") or [], "scope": g.get("scope_kind")}
        mine = [{k: m[k] for k in ("word", "kind", "source", "meant", "book", "made")} for m in marks if m["verdict"] == i]
        meant = [{k: m[k] for k in ("words", "kind", "men")} for m in who if m["verdict"] == i]
        out.append(v | ({"misread": mine} if mine else {}) | ({"critic_is": meant} if meant else {}))
    return out


def also_holds(uid):
    men = [{"name": m["name"], "uid": m["row"], "companion_mark": bool(m["companion"])} for m in other_men_of(uid)]
    return {"also_holds": men} if men else {}


def counted_twice(uid):
    twice = counted_twice_of(uid)
    return {"counted_twice": twice} if twice else {}


def card_narrator(uid):
    """Narrator as shown on an evidence card: identity, posteriors, critics' words."""
    if not isinstance(uid, int):
        return None
    r = db().execute("SELECT uid, header, death, is_sahabi, companion_status, hon_mean, hon_sd, mem_mean, mem_sd, n_obs, groups "
                     "FROM narrators WHERE uid=?", (uid,)).fetchone()
    if r is None:
        return None
    return {"uid": r["uid"], "name": short_name(r["header"]), "death_ah": r["death"],
            # B8: what the biographies say; the stored scores used the engine's mark
            "companion": r["companion_status"] in IS_COMPANION, "companion_status": r["companion_status"],
            "companion_engine_mark": bool(r["is_sahabi"]),
            "synthesis_row": uid > 9830, "memory": [r["mem_mean"], r["mem_sd"]], "honesty": [r["hon_mean"], r["hon_sd"]],
            "critic_observations": r["n_obs"] or 0,
            **also_holds(uid), **counted_twice(uid),
            "verdicts": card_verdicts(uid, json.loads(r["groups"] or "[]"))}


def api_card(q):
    """A6: self-contained evidence card for one unit (JSON; the page renders Markdown from it)."""
    u = api_unit(q)
    if "error" in u:
        return u
    con = db()
    b = con.execute("SELECT name_ar, name_en FROM books WHERE book=?", (u["book"],)).fetchone()
    meta = {r["k"]: r["v"] for r in con.execute("SELECT * FROM meta WHERE k='canonical_stack'")}
    card = {
        "schema": "hadith-explorer-card/2", "note": CARD_NOTE, "canonical_stack": meta.get("canonical_stack"),
        "book": u["book"], "book_name": b["name_en"] if b else u["book"], "book_name_ar": b["name_ar"] if b else "",
        "printed_number": u["num"], "position": u["pos"], "permalink": f"#/hadith/{u['book']}/@{u['pos']}",
        "score": {"fused": u["fused"], "best_single_route": u["best_single"], "chains_found": u["n_chains"],
                  "chains_used": u["n_used"], "percentile_in_book": u.get("book_percentile")},
        "interval_90": {"s05": u["s05"], "s50": u["s50"], "s95": u["s95"]} if u["s05"] is not None else None,
        "tahdhib_core": {"score": u["score_core"], "post_horizon_hops": u["post_horizon_hops"]}
        if u["score_core"] is not None else None,
        "weakest_link": card_narrator(u["bottleneck"]),
        "chains": [[card_narrator(x) for x in ch] for ch in u["chains"]],
        "hops": u.get("hops"),
        "text": {"section": u["section"], "body": u["body"], "note": u["text_note"]},
    }
    ch = u.get("chapter")
    if ch:
        card["chapter_proposal"] = {"status": "R14 proposal, not canonical", "stored_chapter": ch["state"],
                                    "chapter": ch["chapter"], "place_inferred": ch["chapter"] is not None and not ch["sure"]}
    if u.get("wrong_links"):
        card["wrong_links"] = {"status": WRONG_STATUS, "links": u["wrong_links"]}
    if u.get("row_notes"):
        card["row_notes"] = {"status": ROW_STATUS, "links": u["row_notes"]}
    if u.get("short_chains"):
        card["short_chains"] = {"status": SHORT_STATUS, "chains": u["short_chains"]}
    if u.get("chain_faults"):
        card["chain_faults"] = {"status": MIDDLE_STATUS, "faults": u["chain_faults"]}
    if any("also_holds" in n or any("misread" in v for v in n["verdicts"]) for ch in card["chains"] for n in ch if n):
        card["misread_status"] = MISREAD_STATUS
    if any("counted_twice" in n or any("critic_is" in v for v in n["verdicts"]) for ch in card["chains"] for n in ch if n):
        card["critic_names_status"] = NAMES_STATUS
    cl = u.get("cluster")
    if cl and not cl.get("ambiguous"):
        card["corroboration"] = {"cluster": cl["cluster"], "cluster_score": cl.get("fused"),
                                 "best_single_book": cl.get("best_single"),
                                 "members": [{"book": m["book"], "printed_number": m["num"], "score": m["fused"],
                                              "status": m["status"]} for m in cl["members"]]}
    pc = u.get("proposed_cluster")
    if pc:
        card["corroboration_proposal"] = {
            "status": "R9 proposal, not canonical", "cluster_score": pc["fused"], "best_single_book": pc["best_single"],
            "members": [{"book": m["book"], "printed_number": m["num"], "position": m["pos"], "score": m["fused"],
                         "chains_suspect": bool(m["suspect"])} for m in pc["members"]]}
    c = u.get("candidate")
    if c:
        card["candidate_chain_proposal"] = {
            "status": "Track K proposal, not canonical", "score": c["fused"], "chain_check": c["chain_check"],
            "chains": [[{"uid": x, "name": (n or {}).get("name"), "text_name": nm}
                        for x, n, nm in zip(ch, res, names + [None] * len(ch))]
                       for ch, res, names in zip(c["chains"], c["chains_resolved"], c["names"])]}
    return card


def api_narrator(q):
    uid = int(q.get("uid", ["-1"])[0])
    con = db()
    n = decode(rowdict(con.execute("SELECT * FROM narrators WHERE uid=?", (uid,)).fetchone()))
    if n is None:
        return {"error": f"no narrator {uid}"}
    n["name"] = short_name(n["header"])
    n["synthesis"] = uid > 9830
    n["teachers"] = [narrator_brief(r[0]) | {"prov": r[1]} for r in
                     con.execute("SELECT teacher, prov FROM edges WHERE student=? LIMIT 400", (uid,))]
    n["students"] = [narrator_brief(r[0]) | {"prov": r[1]} for r in
                     con.execute("SELECT student, prov FROM edges WHERE teacher=? LIMIT 400", (uid,))]
    n["units"] = [rowdict(r) for r in con.execute(
        "SELECT u.book, u.num, u.pos, u.fused, u.bottleneck = ? AS is_bottleneck FROM unit_narrators un "
        "JOIN units u ON u.id = un.unit_id WHERE un.uid=? ORDER BY u.bottleneck = ? DESC, u.fused LIMIT 60",
        (uid, uid, uid))]
    n["misread"] = misread_of(uid)
    n["other_men"] = other_men_of(uid)
    n["critic_names"], n["counted_twice"] = critic_names_of(uid), counted_twice_of(uid)
    n["wrong_links"] = wrong_links_to(uid)
    if n["wrong_links"]:
        marked = {(b, p): "probable" if probable else "sure" for b, p, probable in con.execute(
            "SELECT book, pos, MIN(kind = 'probable') FROM wrong_links WHERE uid=? GROUP BY book, pos", (uid,))}
        n["units"] = [x | {"is_wrong": marked.get((x["book"], x["pos"]))} for x in n["units"]]
    n["bottleneck_count"] = con.execute("SELECT COUNT(*) FROM units WHERE bottleneck=?", (uid,)).fetchone()[0]
    return n


def api_search(q):
    term = q.get("q", [""])[0].strip()
    if len(term) < 2:
        return {"results": []}
    # Display search only (substring is fine for a UI; NEVER for linking).
    rows = db().execute(
        "SELECT uid, header, death, n_units, mem_mean, hon_mean FROM narrators "
        "WHERE header_norm LIKE ? ORDER BY n_units DESC LIMIT 40", (f"%{ar_norm(term)}%",)).fetchall()
    return {"results": [rowdict(r) | {"name": short_name(r["header"])} for r in rows]}


def api_text_search(q):
    term = q.get("q", [""])[0].strip()
    book = q.get("book", [""])[0]
    if len(term) < 3:
        return {"results": []}
    # A3: both sides normalised (harakat, tatweel, alef / ya / ta marbuta)
    sql = "SELECT book, num, pos, fused, substr(body, 1, 220) AS snippet FROM units WHERE body_norm LIKE ?"
    args = [f"%{ar_norm(term)}%"]
    if book:
        sql += " AND book=?"
        args.append(book)
    rows = db().execute(sql + " LIMIT 50", args).fetchall()
    return {"results": [rowdict(r) for r in rows]}


def api_bottlenecks(q):
    book = q.get("book", [""])[0]
    sql = ("SELECT bottleneck AS uid, COUNT(*) AS n, AVG(fused) AS mean_fused FROM units "
           "WHERE bottleneck IS NOT NULL {} GROUP BY bottleneck ORDER BY n DESC LIMIT 25")
    rows = db().execute(sql.format("AND book=?" if book else ""), (book,) if book else ()).fetchall()
    return {"results": [rowdict(r) | {"narrator": narrator_brief(r["uid"])} for r in rows]}


ROUTES = {
    "/api/overview": api_overview,
    "/api/unit": api_unit,
    "/api/narrator": api_narrator,
    "/api/search": api_search,
    "/api/text_search": api_text_search,
    "/api/bottlenecks": api_bottlenecks,
    "/api/card": api_card,
}

CTYPES = {".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
          ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # quieter console
        pass

    def _send(self, code, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ROUTES:
            try:
                out = ROUTES[url.path](parse_qs(url.query))
                code = 404 if isinstance(out, dict) and "error" in out else 200
            except Exception as e:  # report, don't crash the demo
                out, code = {"error": repr(e)}, 500
            return self._send(code, json.dumps(out, ensure_ascii=False).encode(), "application/json; charset=utf-8")
        rel = "index.html" if url.path in ("/", "") else url.path.lstrip("/")
        f = (STATIC / rel).resolve()
        if STATIC.resolve() not in f.parents or not f.is_file():
            return self._send(404, b"not found", "text/plain")
        return self._send(200, f.read_bytes(), CTYPES.get(f.suffix, "application/octet-stream"))


def main():
    global DB_PATH
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    ap.add_argument("--rebuild", action="store_true", help="rebuild the index first")
    a = ap.parse_args()
    DB_PATH = a.db
    if a.rebuild or not DB_PATH.exists():
        print("building index from data/canonical ...")
        build(DB_PATH)
    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    print(f"Hadith Explorer running at http://{a.host}:{a.port}  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
