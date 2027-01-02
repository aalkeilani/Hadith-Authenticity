"""Export the Explorer index to static JSON files for the browser-only build.

    python explorer/export_static.py      # needs explorer/explorer.db

Writes explorer/web/data/*.json. explorer/web/index.html then runs with no
server: open it through any static host (or the hosted artifact page).
Read-only over the index; never touches data/.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import chapter_panel  # noqa: E402
import recut_panel  # noqa: E402
import short_panel  # noqa: E402
import table_pack  # noqa: E402
import middle_panel  # noqa: E402
import merged_panel  # noqa: E402
import critic_panel  # noqa: E402
import misread_panel  # noqa: E402
import unnamed_panel  # noqa: E402
import wrong_panel  # noqa: E402
from build_index import DEFAULT_DB, build  # noqa: E402

OUT = HERE / "web" / "data"


def dump(name: str, obj) -> int:
    p = OUT / name
    p.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return p.stat().st_size


def r4(x):
    return None if x is None else round(x, 4)


def text_rows(con, book) -> list:
    """[[section, body, note?], ...] in position order; note (R8) says why the text is not the one in matn_units.jsonl."""
    return [[s or "", b or ""] + ([n] if n else []) for s, b, n in
            con.execute("SELECT section, body, text_note FROM units WHERE book=? ORDER BY pos", (book,))]


def verdict_rows(con) -> list:
    """[[[critic, phrases, readings, scope, teacher], ...], ...], one list per narrator, by uid."""
    return [[[g.get("critic"), g.get("phrases") or [], g.get("semantics") or [], g.get("scope_kind"), g.get("scope_teacher")]
             for g in json.loads(groups)] for (groups,) in con.execute("SELECT groups FROM narrators ORDER BY uid")]


def candidate_rows(con) -> dict:
    """{num: [chains, names, fused, bottleneck, chain_check]}: Track K candidate chains (proposal, not canonical)."""
    return {r[0]: [json.loads(r[1]), json.loads(r[2]), r4(r[3]), r[4], json.loads(r[5])] for r in con.execute(
        "SELECT num_ascii, chains, names, fused, bottleneck, chain_check FROM candidate WHERE book='bukhari'")}


def main():
    if not DEFAULT_DB.exists():
        build(DEFAULT_DB)
    OUT.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DEFAULT_DB)
    sizes = {}

    meta = {r[0]: r[1] for r in con.execute("SELECT k, v FROM meta")}
    books = []
    for b in con.execute("SELECT book, name_ar, name_en, units, scored_units, p10, p50, p90 FROM books"):
        hist = [0] * 10
        for (f,) in con.execute("SELECT fused FROM units WHERE book=? AND fused IS NOT NULL", (b[0],)):
            hist[min(int(f * 10), 9)] += 1
        books.append(dict(book=b[0], name_ar=b[1], name_en=b[2], units=b[3], scored_units=b[4],
                          p10=b[5], p50=b[6], p90=b[7], hist=hist))
    sizes["meta.json"] = dump("meta.json", {"meta": meta, "books": books})

    # units_<book>.json: rows = [num, fused, best_single, bottleneck, n_chains, n_used,
    #                            chains, balagha, score_core, hops, s05, s95]
    # texts_<book>.json: `text_rows` in the same position order, packed (A25, table_pack.pack_sections)
    for (book,) in con.execute("SELECT book FROM books").fetchall():
        rows = []
        for u in con.execute(
                "SELECT num, fused, best_single, bottleneck, n_chains, n_used, chains, balagha, "
                "score_core, post_horizon_hops, s05, s95 FROM units WHERE book=? ORDER BY pos",
                (book,)):
            rows.append([u[0], r4(u[1]), r4(u[2]), u[3], u[4], u[5], json.loads(u[6]), u[7],
                         r4(u[8]), u[9], r4(u[10]), r4(u[11])])
        sizes[f"units_{book}.json"] = dump(f"units_{book}.json", rows)
        sizes[f"texts_{book}.json"] = dump(f"texts_{book}.json", table_pack.pack_sections(text_rows(con, book)))

    # narrators.json: [header, death, is_sahabi, hon, hon_sd, mem, mem_sd, n_obs,
    #                  taqrib_grade, post_key_ambiguous, n_units, companion_status?]
    # is_sahabi is the engine's mark; companion_status (B8) is what the biographies say.
    nar = []
    for r in con.execute(
            "SELECT header, death, is_sahabi, hon_mean, hon_sd, mem_mean, mem_sd, n_obs, taqrib_grade, "
            "post_key_ambiguous, n_units, companion_status FROM narrators ORDER BY uid"):
        nar.append([r[0].strip(), r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10]] + ([r[11]] if r[11] else []))
    sizes["narrators.json"] = dump("narrators.json", nar)
    sizes["verdicts.json"] = dump("verdicts.json", table_pack.pack_verdicts(verdict_rows(con)))     # A25

    provs = []
    flat = []
    for s, t, p in con.execute("SELECT student, teacher, prov FROM edges"):
        if p not in provs:
            provs.append(p)
        flat += [s, t, provs.index(p)]
    sizes["edges.json"] = dump("edges.json", {"provs": provs, "flat": flat})

    # cand_bukhari.json: `candidate_rows`, packed (A25, table_pack.pack_candidates); loaded on demand.
    try:
        cand = candidate_rows(con)
    except sqlite3.OperationalError:
        cand = {}
    if cand:
        sizes["cand_bukhari.json"] = dump("cand_bukhari.json", table_pack.pack_candidates(cand))

    # recut_<book>.json (R7): {pos: [kinds, segments, [names before, after] or null, [score before, after]?, [section before, after]?]}
    # Corrected texts (proposals R2-R6, R11, R13 and R14, not canonical); loaded on demand.
    # All are packed (recut_panel.pack_book): segments are places in texts_<book>.json (R12), with a word
    # list "w" for Muslim and the Sunan books (R17); kinds, names and sections are places in the list "t" (R15).
    try:
        recut = {}
        for book, pos, *cols in con.execute("SELECT book, pos, kinds, segs, names, scores, sections FROM recut ORDER BY book, pos"):
            k, s, c, f, e = map(json.loads, cols)
            recut.setdefault(book, {})[pos] = [k, s, c] + ([[r4(x) for x in f]] if f else []) + ([e] if e else [])
        for book, d in recut.items():
            bodies = con.execute("SELECT pos, body FROM units WHERE book=?", (book,))
            sizes[f"recut_{book}.json"] = dump(f"recut_{book}.json", recut_panel.pack_book(book, d, bodies))
    except sqlite3.OperationalError:
        pass

    # chapters.json (R16): {book: the states and right chapters of its units}, see chapter_panel.pack
    try:
        chapters = {}
        for book in chapter_panel.BOOKS:
            got = con.execute("SELECT pos, state, chapter, sure FROM chapter WHERE book=? ORDER BY pos", (book,)).fetchall()
            if got:
                chapters[book] = chapter_panel.pack(got, con.execute(
                    "SELECT section, body FROM units WHERE book=? ORDER BY pos", (book,)).fetchall())
        if chapters:
            sizes["chapters.json"] = dump("chapters.json", chapters)
    except sqlite3.OperationalError:
        pass

    # wrong_links.json (A10): the links that go to the wrong man, see wrong_panel.pack
    (OUT / "wrong_links.json").unlink(missing_ok=True)     # never the marks of an earlier export
    try:
        rows = con.execute("SELECT book, pos, chain, link, written, likely, kind, newer FROM wrong_links ORDER BY book, pos, chain, link").fetchall()
        if rows:
            stored = {(b, p): json.loads(c) for b, p, c in con.execute("SELECT book, pos, chains FROM units")}
            sizes["wrong_links.json"] = dump("wrong_links.json", wrong_panel.pack(rows, stored, con.execute("SELECT MAX(newer_date) FROM wrong_links").fetchone()[0]))
    except sqlite3.OperationalError:
        pass

    # row_notes.json (B22): links to an entry for unnamed people, see unnamed_panel.pack
    (OUT / "row_notes.json").unlink(missing_ok=True)
    try:
        rows = con.execute("SELECT book, pos, chain, link, written, kind, own FROM row_notes ORDER BY book, pos, chain, link").fetchall()
        if rows:
            sizes["row_notes.json"] = dump("row_notes.json", unnamed_panel.pack(rows))
    except sqlite3.OperationalError:
        pass

    # short_chains.json (A14): the chains that end too early, see short_panel.pack
    (OUT / "short_chains.json").unlink(missing_ok=True)
    try:
        rows = con.execute("SELECT book, pos, chain, names, heading FROM short_chains ORDER BY book, pos, chain").fetchall()
        if rows:
            sizes["short_chains.json"] = dump("short_chains.json", short_panel.pack(rows))
    except sqlite3.OperationalError:
        pass

    # middle_names.json (A21): the faults of reading inside the chains, see middle_panel.pack
    (OUT / "middle_names.json").unlink(missing_ok=True)
    try:
        rows = con.execute("SELECT book, pos, chain, link, kind, names FROM middle_names ORDER BY book, pos, chain, link").fetchall()
        if rows:
            sizes["middle_names.json"] = dump("middle_names.json", middle_panel.pack(rows))
    except sqlite3.OperationalError:
        pass

    # misread.json (A23): critics' words that the source does not say of this narrator, see misread_panel.pack
    (OUT / "misread.json").unlink(missing_ok=True)
    try:
        rows = con.execute("SELECT uid, verdict, word, kind, source, meant, effect, book, made FROM misread ORDER BY uid, verdict, rowid").fetchall()
        if rows:
            sizes["misread.json"] = dump("misread.json", misread_panel.pack(rows))
    except sqlite3.OperationalError:
        pass

    # other_men.json (A26): the men whose biographies a row holds besides its own, see merged_panel.pack
    (OUT / "other_men.json").unlink(missing_ok=True)
    try:
        rows = con.execute("SELECT uid, name, row, companion FROM other_men ORDER BY uid, rowid").fetchall()
        if rows:
            sizes["other_men.json"] = dump("other_men.json", merged_panel.pack(rows))
    except sqlite3.OperationalError:
        pass

    # critic_names.json (A30): who is meant by a critic's name, see critic_panel.pack
    (OUT / "critic_names.json").unlink(missing_ok=True)
    try:
        names = con.execute("SELECT uid, verdict, words, kind, men FROM critic_names ORDER BY uid, verdict, rowid").fetchall()
        twice = con.execute("SELECT uid, man, names FROM critic_twice ORDER BY uid, rowid").fetchall()
        if names:
            sizes["critic_names.json"] = dump("critic_names.json", critic_panel.pack(names, twice))
    except sqlite3.OperationalError:
        pass

    # hops_l3.json: Layer-3 parameters for the hops that occur in some chain
    # (canonical or candidate), flat [student, teacher, p_link*1e4, fidelity*1e4, honesty*1e4, ...]
    try:
        used = set()
        for tbl in ("units", "candidate"):
            for (ch,) in con.execute(f"SELECT chains FROM {tbl}"):
                for chain in json.loads(ch):
                    for a, b in zip(chain, chain[1:]):
                        if isinstance(a, int) and isinstance(b, int):
                            used.add((a, b))
        flat = []
        for s_, t_, p_, f_, h_ in con.execute("SELECT student, teacher, p_link, hop_fidelity, honesty FROM layer3"):
            if (s_, t_) in used:
                flat += [s_, t_] + [None if x is None else round(x * 1e4) for x in (p_, f_, h_)]
        sizes["hops_l3.json"] = dump("hops_l3.json", flat)
    except sqlite3.OperationalError:
        pass

    # clusters.json (A2): {"c": [[cluster, fused, best_single, bottleneck, book_scores,
    #   n_units, [[book, num, status, pos], ...]], ...], "u": {"book:pos": [ci, sure]}}
    try:
        cl, uix = [], {}
        meta_c = {r[0]: r[1:] for r in con.execute(
            "SELECT cluster, fused, best_single, bottleneck, book_scores, n_units FROM clusters")}
        members = {}
        for cid, book, num_, status, pos in con.execute(
                "SELECT cm.cluster, cm.book, cm.num, cm.status, u.pos FROM cluster_members cm "
                "LEFT JOIN units u ON u.id = cm.unit_id ORDER BY cm.cluster, cm.book, u.pos"):
            members.setdefault(cid, []).append([book, num_, status, pos])
        for cid, ms in members.items():
            f, bsingle, bn, bs, n_u = meta_c.get(cid, (None, None, None, "{}", None))
            ci = len(cl)
            cl.append([cid, r4(f), r4(bsingle), bn, {k: r4(v) for k, v in json.loads(bs or "{}").items()},
                       n_u or len(ms), ms])
            for book, _n, status, pos in ms:
                if pos is None:
                    continue
                key = f"{book}:{pos}"
                sure = status in ("unique", "exact")
                if sure or key not in uix:
                    uix[key] = [ci, 1 if sure else 0]
        sizes["clusters.json"] = dump("clusters.json", {"c": cl, "u": uix})
    except sqlite3.OperationalError:
        pass

    # clusters_prop.json (R10): the rebuilt clusters (R9 proposal, not canonical).
    # {"books": [...], "c": [[cluster, fused, best_single, {book: score}, [[book index, pos, suspect?], ...]], ...]}
    try:
        names = [b["book"] for b in books]
        members = {}
        for cid, book, pos, bad in con.execute(
                "SELECT m.cluster, u.book, u.pos, m.suspect FROM prop_members m JOIN units u ON u.id = m.unit_id "
                "ORDER BY m.cluster, u.book, u.pos"):
            members.setdefault(cid, []).append([names.index(book), pos] + ([1] if bad else []))
        prop = [[cid, r4(f), r4(bs), {k: r4(v) for k, v in json.loads(sc).items()}, members[cid]]
                for cid, f, bs, sc in con.execute("SELECT * FROM prop_clusters ORDER BY cluster")]
        if prop:
            sizes["clusters_prop.json"] = dump("clusters_prop.json", {"books": names, "c": prop})
    except sqlite3.OperationalError:
        pass

    con.close()
    total = sum(sizes.values())
    for k, v in sorted(sizes.items()):
        print(f"{v / 1e6:8.2f} MB  {k}")
    print(f"{total / 1e6:8.2f} MB  total")


if __name__ == "__main__":
    main()
