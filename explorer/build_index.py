"""Build the read-only SQLite index used by the Hadith Explorer demo.

Reads ONLY the frozen canonical stack (data/canonical/) plus the parsed unit
texts (data/units/). It never writes to either: the explorer is a
presentation layer, in keeping with the single-writer rule (Pax owns the
canonical datasets).

Usage:
    python explorer/build_index.py            # writes explorer/explorer.db

Stdlib only (sqlite3 + json). Typical runtime: under a minute.
"""
from __future__ import annotations

import json
import re
import sqlite3
from collections import Counter
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
CANON = ROOT / "data" / "canonical"
UNITS = ROOT / "data" / "units"
PROPOSALS = ROOT / "docs" / "proposals" / "bukhari"   # candidate (non-canonical) Bukhari chains
UNIT_TEXTS = ROOT / "docs" / "proposals" / "unit_texts" / "unit_texts.jsonl"   # R8, not canonical
DEFAULT_DB = Path(__file__).resolve().parent / "explorer.db"

AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

# A3: search normalisation, identical to the browser build's `norm` in
# explorer/web/app.js: drop harakat and tatweel, unify alef / ya / ta marbuta.
HARAKAT = re.compile("[\u064B-\u0670\u06D6-\u06ED\u0640]")
AR_FOLD = str.maketrans({"إ": "ا", "أ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})


def ar_norm(s) -> str:
    """Normalised form for search only (never for linking narrators)."""
    return HARAKAT.sub("", str(s or "")).translate(AR_FOLD)

BOOK_LABELS = {
    "bukhari": ("صحيح البخاري", "Sahih al-Bukhari"),
    "muslim": ("صحيح مسلم", "Sahih Muslim"),
    "abudawud": ("سنن أبي داود", "Sunan Abi Dawud"),
    "tirmidhi": ("جامع الترمذي", "Jami' al-Tirmidhi"),
    "nasai": ("سنن النسائي", "Sunan al-Nasa'i"),
    "ibnmajah": ("سنن ابن ماجه", "Sunan Ibn Majah"),
    "ahmad": ("مسند أحمد", "Musnad Ahmad"),
    "muwatta": ("موطأ مالك", "Muwatta Malik"),
    "darimi": ("سنن الدارمي", "Sunan al-Darimi"),
    "ibn_khuzayma": ("صحيح ابن خزيمة", "Sahih Ibn Khuzayma"),
    "ibn_hibban": ("صحيح ابن حبان", "Sahih Ibn Hibban"),
}


def norm_num(s) -> str:
    """Printed hadith number -> ASCII digits string (display key only)."""
    return str(s).translate(AR_DIGITS).strip()


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield json.loads(line)


SCHEMA = """
CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE books (book TEXT PRIMARY KEY, name_ar TEXT, name_en TEXT,
    units INTEGER, scored_units INTEGER, p10 REAL, p50 REAL, p90 REAL, summary TEXT);
CREATE TABLE narrators (uid INTEGER PRIMARY KEY, entry TEXT, header TEXT,
    is_sahabi INTEGER, death INTEGER, death_candidates TEXT, teachers_n INTEGER,
    students_n INTEGER, groups TEXT, comparatives TEXT, sama_notes TEXT,
    cross_book_refs TEXT, canonical_usage TEXT, city_tags TEXT,
    taqrib_grade TEXT, taqrib_tabaqa INTEGER,
    hon_mean REAL, hon_sd REAL, mem_mean REAL, mem_sd REAL, n_obs INTEGER,
    post_key_ambiguous INTEGER, n_units INTEGER DEFAULT 0, header_norm TEXT,
    companion_status TEXT);
CREATE TABLE edges (student INTEGER, teacher INTEGER, prov TEXT);
CREATE TABLE layer3 (student INTEGER, teacher INTEGER, p_link REAL, hop_fidelity REAL, honesty REAL);
CREATE TABLE units (id INTEGER PRIMARY KEY, book TEXT, pos INTEGER, num TEXT, num_ascii TEXT,
    seq INTEGER, fused REAL, best_single REAL, bottleneck INTEGER,
    n_chains INTEGER, n_used INTEGER, chains TEXT, balagha INTEGER,
    score_core REAL, post_horizon_hops INTEGER,
    s05 REAL, s50 REAL, s95 REAL, section TEXT, body TEXT, body_norm TEXT, text_note TEXT);
CREATE TABLE unit_narrators (unit_id INTEGER, uid INTEGER);
CREATE TABLE candidate (book TEXT, num_ascii TEXT, chains TEXT, names TEXT, fused REAL,
    best_single REAL, bottleneck INTEGER, chain_check TEXT, PRIMARY KEY (book, num_ascii));
CREATE TABLE recut (book TEXT, pos INTEGER, kinds TEXT, segs TEXT, names TEXT, scores TEXT, sections TEXT, PRIMARY KEY (book, pos));
CREATE TABLE chapter (book TEXT, pos INTEGER, state TEXT, chapter TEXT, sure INTEGER, PRIMARY KEY (book, pos));
CREATE TABLE wrong_links (book TEXT, pos INTEGER, chain INTEGER, link INTEGER, uid INTEGER, written TEXT, likely INTEGER, kind TEXT, newer TEXT, newer_date TEXT);
CREATE TABLE short_chains (book TEXT, pos INTEGER, chain INTEGER, names TEXT, heading INTEGER, PRIMARY KEY (book, pos, chain));
CREATE TABLE row_notes (book TEXT, pos INTEGER, chain INTEGER, link INTEGER, uid INTEGER, written TEXT, kind TEXT, own INTEGER, PRIMARY KEY (book, pos, chain, link));
CREATE TABLE middle_names (book TEXT, pos INTEGER, chain INTEGER, link INTEGER, kind TEXT, names TEXT, PRIMARY KEY (book, pos, chain, link));
CREATE TABLE misread (uid INTEGER, verdict INTEGER, word TEXT, kind TEXT, source TEXT, meant TEXT, effect INTEGER, book TEXT, made INTEGER);
CREATE INDEX misread_uid ON misread(uid);
CREATE TABLE other_men (uid INTEGER, name TEXT, row INTEGER, companion INTEGER);
CREATE INDEX other_men_uid ON other_men(uid);
CREATE TABLE critic_names (uid INTEGER, verdict INTEGER, words TEXT, kind TEXT, men TEXT);
CREATE INDEX critic_names_uid ON critic_names(uid);
CREATE TABLE critic_twice (uid INTEGER, man TEXT, names TEXT);
CREATE INDEX critic_twice_uid ON critic_twice(uid);
CREATE TABLE cluster_members (cluster INTEGER, unit_id INTEGER, book TEXT, num TEXT, status TEXT);
CREATE TABLE clusters (cluster INTEGER PRIMARY KEY, books TEXT, n_units INTEGER,
    fused REAL, best_single REAL, bottleneck INTEGER, book_scores TEXT);
CREATE TABLE prop_clusters (cluster INTEGER PRIMARY KEY, fused REAL, best_single REAL, book_scores TEXT);
CREATE TABLE prop_members (cluster INTEGER, unit_id INTEGER, suspect INTEGER);
"""

INDEXES = """
CREATE INDEX ix_units_book_num ON units(book, num_ascii);
CREATE INDEX ix_units_book_pos ON units(book, pos);
CREATE INDEX ix_edges_s ON edges(student);
CREATE INDEX ix_edges_t ON edges(teacher);
CREATE INDEX ix_edges_st ON edges(student, teacher);
CREATE INDEX ix_layer3_st ON layer3(student, teacher);
CREATE INDEX ix_un_uid ON unit_narrators(uid);
CREATE INDEX ix_un_unit ON unit_narrators(unit_id);
CREATE INDEX ix_wl_unit ON wrong_links(book, pos);
CREATE INDEX ix_wl_uid ON wrong_links(uid);
CREATE INDEX ix_cm_unit ON cluster_members(unit_id);
CREATE INDEX ix_cm_cluster ON cluster_members(cluster);
CREATE INDEX ix_pm_unit ON prop_members(unit_id);
CREATE INDEX ix_pm_cluster ON prop_members(cluster);
"""


def jdump(x) -> str:
    return json.dumps(x, ensure_ascii=False)


ITEM6_BOOKS = ("muwatta", "darimi", "ibn_khuzayma", "ibn_hibban")


def add_cluster_members(con) -> dict:
    """A2: which units share a report (matn cluster, stem6).

    eleven_books_clusters_stem6.json lists each cluster's members as
    (book, num, companion); the cluster id is the union-find root, an index
    into the unit list that data/units/item7_cluster_units.jsonl preserves.
    item7 rows map to explorer units by (verified 2026-12-21):
      Six Books   the k-th item7 row of a book = explorer position k
                  (num and fused agree on all 31,063 units);
      Item-6      item7 num = explorer seq;
      Ahmad       item7 num = explorer num (unique in Ahmad).
    A member whose (book, num, companion) matches several item7 rows (mostly
    Muslim, whose numbers restart per kitab) is stored once per candidate unit
    with status 'ambiguous'; it is never silently resolved.
    """
    f_members = CANON / "eleven_books_clusters_stem6.json"
    f_item7 = UNITS / "item7_cluster_units.jsonl"
    if not (f_members.exists() and f_item7.exists()):
        return {"cluster_members": 0}
    item7 = list(read_jsonl(f_item7))
    pos_of = {}
    for (book,) in con.execute("SELECT DISTINCT book FROM units"):
        rows = con.execute("SELECT id, pos, num, seq FROM units WHERE book=? ORDER BY pos", (book,)).fetchall()
        pos_of[book] = {"pos": {r[1]: r[0] for r in rows}, "seq": {str(r[3]): r[0] for r in rows if r[3] is not None},
                        "num": {str(r[2]): r[0] for r in rows}}
    unit_of, k_in_book = [], {}
    for x in item7:
        b = x["book"]
        k = k_in_book.get(b, 0)
        k_in_book[b] = k + 1
        if b in ITEM6_BOOKS:
            unit_of.append(pos_of.get(b, {}).get("seq", {}).get(str(x["num"])))
        elif b == "ahmad":
            unit_of.append(pos_of.get(b, {}).get("num", {}).get(str(x["num"])))
        else:
            unit_of.append(pos_of.get(b, {}).get("pos", {}).get(k))
    by_key = {}
    for i, x in enumerate(item7):
        by_key.setdefault((x["book"], str(x["num"]), x["companion"]), []).append(i)
    n = Counter()
    for c in json.loads(f_members.read_text(encoding="utf-8"))["clusters"]:
        cid = int(c["cluster"])
        for m in c["members"]:
            hits = by_key.get((m["book"], str(m["num"]), m["companion"]), [])
            if cid < len(item7) and cid in hits:      # the root is itself a member: exact
                hits_status = [(cid, "exact")] if len(hits) > 1 and item7[cid]["book"] == m["book"] else None
            else:
                hits_status = None
            if hits_status is None:
                status = "unique" if len(hits) == 1 else ("missing" if not hits else "ambiguous")
                hits_status = [(h, status) for h in hits] or [(None, "missing")]
            for h, st in hits_status:
                con.execute("INSERT INTO cluster_members VALUES (?,?,?,?,?)",
                            (cid, unit_of[h] if h is not None else None, m["book"], str(m["num"]), st))
                n[st] += 1
    return {f"cluster_members_{k}": v for k, v in n.items()}


def chain_check(cand_chains, cand_names, canon_chains) -> dict:
    """Compare the names the text gives with both chains.

    The main candidate route is the one with most bound links; its extracted
    names are aligned with its links. Reported:
      text_names      names the extractor read in that route (after the matn cut)
      missing_canon   names whose candidate row is in no canonical chain
      unbound_cand    names the candidate binder could not resolve
    """
    if not cand_chains:
        return {"text_names": 0, "missing_canon": [], "unbound_cand": []}
    i = max(range(len(cand_chains)), key=lambda j: sum(x is not None for x in cand_chains[j]))
    chain, names = cand_chains[i], (cand_names[i] if i < len(cand_names) else [])
    canon = {x for ch in canon_chains for x in ch if isinstance(x, int)}
    return {
        "text_names": len(chain),
        "missing_canon": [n for n, u in zip(names, chain) if u is not None and u not in canon],
        "unbound_cand": [n for n, u in zip(names, chain) if u is None],
    }


def add_candidates(con) -> dict:
    """Candidate Bukhari chains (Track K proposal) beside the canonical ones.

    Read from docs/proposals/bukhari/; skipped quietly if the files are absent.
    Keyed by printed number: Bukhari numbers are unique in the candidate file
    (the K4 re-cut removed the duplicate bullets 28 and 62).
    """
    chains_f = PROPOSALS / "bukhari_v2_chains.json"
    if not chains_f.exists():
        return {"candidate_units": 0}
    chains = json.loads(chains_f.read_text(encoding="utf-8"))
    names_f, scores_f = PROPOSALS / "bukhari_v2_names.json", PROPOSALS / "bukhari_candidate_scores.json"
    names = json.loads(names_f.read_text(encoding="utf-8")) if names_f.exists() else {}
    scores = json.loads(scores_f.read_text(encoding="utf-8"))["units"] if scores_f.exists() else {}
    canon = {}
    for num, ch in con.execute("SELECT num_ascii, chains FROM units WHERE book='bukhari' ORDER BY pos"):
        canon.setdefault(num, json.loads(ch))
    n = 0
    for num, cch in chains.items():
        sc = scores.get(num, {})
        nm = names.get(num, [])
        con.execute("INSERT INTO candidate VALUES (?,?,?,?,?,?,?,?)", (
            "bukhari", num, jdump(cch), jdump(nm), sc.get("fused"), sc.get("best_single"),
            sc.get("bottleneck"), jdump(chain_check(cch, nm, canon.get(num, [])))))
        n += 1
    return {"candidate_units": n}


def own_texts() -> dict:
    """R8: {(book, position): (text, why)} where matn_units.jsonl holds another
    hadith's text (looked up by printed number) or text that runs on into one."""
    if not UNIT_TEXTS.exists():
        return {}
    return {(r["book"], r["pos"]): (r["text"], r["why"]) for r in read_jsonl(UNIT_TEXTS)}


def build(db_path: Path = DEFAULT_DB) -> dict:
    t0 = time.time()
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    con.executescript(SCHEMA)
    stats: dict = {}

    # --- narrators: row index in tahdhib_merged == uid used by every chain ---
    rows = list(read_jsonl(CANON / "tahdhib_merged_v49ks.jsonl"))
    # Posteriors are a LIST keyed by entry|header[:20] -- never positional
    # (ONBOARDING.md, round-76 lesson).
    key_to_uids: dict[str, list[int]] = {}
    for uid, r in enumerate(rows):
        key_to_uids.setdefault(f"{r['entry']}|{r['header'][:20]}", []).append(uid)
    post_by_uid: dict[int, dict] = {}
    ambiguous: set[int] = set()
    for p in json.loads((CANON / "fit_pass1_ent19_posteriors.json").read_text(encoding="utf-8")):
        uids = key_to_uids.get(f"{p['entry']}|{p['header'][:20]}", [])
        if len(uids) > 1:
            # Key collides across rows: attach to each candidate, flag it.
            # Exact-header tiebreak first (identity over metrics).
            exact = [u for u in uids if rows[u]["header"] == p["header"]]
            if len(exact) == 1:
                uids = exact
            else:
                ambiguous.update(uids)
        for u in uids:
            post_by_uid[u] = p
    stats["narrators"] = len(rows)
    stats["posteriors_attached"] = len(post_by_uid)
    stats["posterior_key_ambiguous_rows"] = len(ambiguous)

    for uid, r in enumerate(rows):
        p = post_by_uid.get(uid, {})
        tq = r.get("taqrib") or {}
        con.execute(
            "INSERT INTO narrators VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0,?,NULL)",
            (
                uid, r["entry"], r["header"], int(bool(r.get("is_sahabi"))),
                r.get("med_death") or r.get("death"), jdump(r.get("death_candidates") or []),
                r.get("teachers_n") or 0, r.get("students_n") or 0,
                jdump(r.get("groups") or []), jdump(r.get("comparatives") or []),
                jdump(r.get("sama_notes") or []), jdump(r.get("cross_book_refs") or []),
                jdump(r.get("canonical_usage") or []), jdump(r.get("city_tags") or []),
                tq.get("grade_raw"), tq.get("tabaqa"),
                p.get("hon_mean"), p.get("hon_sd"), p.get("mem_mean"), p.get("mem_sd"),
                p.get("n_obs"), int(uid in ambiguous), ar_norm(r["header"]),
            ),
        )

    import companion_panel   # B8: who the biographies call a Companion (B7 audit, not canonical)
    stats.update(companion_panel.add(con))
    import misread_panel   # A23: critics' words read against their sentence (B21 audit, not canonical)
    import merged_panel   # A26: verdicts about another man whose biography was joined to the row (B26 audit, not canonical)
    import no_verdict_panel   # A29: words that are no verdict at all (B34 audit, not canonical)
    stats.update(misread_panel.add(con) | misread_panel.add_books(con) | merged_panel.add(con)
                 | no_verdict_panel.add(con) | misread_panel.add_critics(con, skip=no_verdict_panel.words()))   # A24: the other books; A27: the wrong critics
    import critic_panel   # A30: who is meant by a critic's name (B35 audit, not canonical); after all marks of misread
    stats.update(critic_panel.add(con))

    con.executemany(
        "INSERT INTO edges VALUES (?,?,?)",
        ((e["student"], e["teacher"], e.get("prov")) for e in read_jsonl(CANON / "graph_v49g2_edges.jsonl")),
    )

    # --- Layer-3 per-hop link parameters (A1 hop panel) ---
    con.executemany(
        "INSERT INTO layer3 VALUES (?,?,?,?,?)",
        ((e["student_uid"], e["teacher_uid"], e.get("p_link"), e.get("hop_fidelity"), e.get("honesty"))
         for e in read_jsonl(CANON / "layer3_edges_ent20h.jsonl")),
    )
    stats["layer3_edges"] = con.execute("SELECT COUNT(*) FROM layer3").fetchone()[0]

    # --- side columns: Item D (tahdhib-core) and Item G (MC intervals) ---
    # (book, key) is NOT unique: Muslim restarts its numbering per kitab
    # (4,147 repeated numbers). So:
    #  - Item D rows are joined positionally over the book's scored units, and
    #    each join is verified on (num, fused) before use;
    #  - Item G rows are joined on (book, key, fused) -- exact float identity.
    core_seq: dict[str, list[dict]] = {}
    for c in read_jsonl(CANON / "tahdhib_core_columns.jsonl"):
        core_seq.setdefault(c["book"], []).append(c)
    intervals: dict[tuple, list[dict]] = {}
    for c in read_jsonl(CANON / "report_layer_intervals.jsonl"):
        intervals.setdefault((c["book"], c["key"], c["fused"]), []).append(c)
    join = {"core_joined": 0, "core_mismatch": 0, "interval_joined": 0, "interval_ambiguous": 0}

    # --- texts ---
    texts: dict[tuple[str, str], tuple[str, str]] = {}
    for u in read_jsonl(UNITS / "matn_units.jsonl"):
        # matn_units.idx == position in the fused book list (verified: 0 num
        # mismatches over 31,063 units); key on it, not on the printed number.
        texts[(u["book"], f"idx:{u['idx']}")] = ("", u.get("matn") or "")
    for b in ("muwatta", "darimi", "ibn_khuzayma", "ibn_hibban"):
        f = UNITS / f"item6_units_{b}_prod.jsonl"
        if f.exists():
            for u in read_jsonl(f):
                texts[(b, f"seq:{u['seq']}")] = (u.get("section") or "", u.get("body") or "")
    replaced = own_texts()
    stats["texts_replaced"] = len(replaced)
    musnad_seq = []
    if (UNITS / "musnad_units.jsonl").exists():
        musnad_seq = list(read_jsonl(UNITS / "musnad_units.jsonl"))

    def add_units(book: str, units: list, summary: dict | None):
        n = 0
        core_iter = iter(core_seq.get(book, []))
        for i, u in enumerate(units):
            num = str(u.get("num"))
            seq = u.get("seq")
            key = (book, num)
            if book in ("muwatta", "darimi", "ibn_khuzayma", "ibn_hibban"):
                section, body = texts.get((book, f"seq:{seq}"), ("", ""))
            elif book == "ahmad":
                # a continuation row repeats its number; the scores file writes it «13349#2»
                mu = musnad_seq[i] if i < len(musnad_seq) and str(musnad_seq[i].get("num")) == num.split("#")[0] else None
                section, body = ((mu.get("section") or ""), (mu.get("body") or "")) if mu else ("", "")
            else:
                section, body = texts.get((book, f"idx:{i}"), ("", ""))
            body, text_note = replaced.get((book, i), (body, None))
            c = {}
            if u.get("fused") is not None:
                c = next(core_iter, {}) or {}
                # Item D keys Six Books/Ahmad by printed num (str) but the
                # Item-6 books by seq (int): accept either, verify fused.
                if c and (c["key"] not in (num, seq) or c["fused"] != u["fused"]):
                    join["core_mismatch"] += 1
                    c = {}
                elif c:
                    join["core_joined"] += 1
            iv = {}
            cands = intervals.get((book, num, u.get("fused")), []) or (
                intervals.get((book, str(seq), u.get("fused")), []) if seq is not None else [])
            if len(cands) == 1:
                iv = cands[0]
                join["interval_joined"] += 1
            elif len(cands) > 1:
                join["interval_ambiguous"] += 1
            chains = u.get("bound_chains") or []
            cur = con.execute(
                "INSERT INTO units (book,pos,num,num_ascii,seq,fused,best_single,bottleneck,n_chains,n_used,chains,"
                "balagha,score_core,post_horizon_hops,s05,s50,s95,section,body,body_norm,text_note) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    book, i, num, norm_num(num), seq, u.get("fused"), u.get("best_single"), u.get("bottleneck"),
                    u.get("n_chains"), u.get("n_used"), jdump(chains), int(bool(u.get("balagha"))),
                    c.get("score_tahdhib_core"), c.get("n_post_horizon_hops"),
                    iv.get("S_05"), iv.get("S_50"), iv.get("S_95"), section, body, ar_norm(body), text_note,
                ),
            )
            uid_set = {x for ch in chains for x in ch if isinstance(x, int)}
            con.executemany("INSERT INTO unit_narrators VALUES (?,?)", ((cur.lastrowid, x) for x in uid_set))
            n += 1
        s = summary or {}
        ar, en = BOOK_LABELS.get(book, (book, book))
        con.execute(
            "INSERT INTO books VALUES (?,?,?,?,?,?,?,?,?)",
            (book, ar, en, s.get("units", n), s.get("scored_units"), s.get("fused_p10"),
             s.get("fused_p50"), s.get("fused_p90"), jdump(s)),
        )
        return n

    for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
        d = json.loads((CANON / name).read_text(encoding="utf-8"))
        sums = {s["book"]: s for s in d.get("summaries", [])}
        for book, units in d["units"].items():
            stats[f"units_{book}"] = add_units(book, units, sums.get(book))
    stats.update(join)

    for c in json.loads((CANON / "eleven_books_clusters_fused_stem6.json").read_text(encoding="utf-8"))["clusters"]:
        con.execute(
            "INSERT OR REPLACE INTO clusters VALUES (?,?,?,?,?,?,?)",
            (c["cluster"], jdump(c.get("books")), c.get("n_units"), c.get("fused"),
             c.get("best_single"), c.get("bottleneck"), jdump(c.get("book_scores") or {})),
        )

    stats.update(add_candidates(con))

    stats.update(add_cluster_members(con))

    import cluster_panel   # R10: rebuilt clusters (R9 proposal, not canonical)
    stats.update(cluster_panel.add(con))

    import recut_panel   # R7: corrected texts (proposals R2-R6, R11, R13 and R14, not canonical)
    for b in recut_panel.BOOKS:
        got = [(b, pos, jdump(k), jdump(s), jdump(c), jdump(f), jdump(e)) for pos, k, s, c, f, e in recut_panel.rows(b)]
        con.executemany("INSERT INTO recut VALUES (?,?,?,?,?,?,?)", got)
        stats[f"recut_{b}"] = len(got)

    import chapter_panel   # R16: the right chapter (R14 proposal, not canonical)
    for b in chapter_panel.BOOKS:
        units = con.execute("SELECT section, body FROM units WHERE book=? ORDER BY pos", (b,)).fetchall()
        got = [(b, *r) for r in chapter_panel.rows(b, units)]
        con.executemany("INSERT INTO chapter VALUES (?,?,?,?,?)", got)
        stats[f"chapter_wrong_{b}"] = sum(r[3] is not None for r in got)

    import wrong_panel   # A10: links that go to the wrong man (B10, B11, D6, B13 and B14 audits, not canonical)
    stats.update(wrong_panel.add(con))
    import unnamed_panel   # B22: notes on links to an entry for unnamed people (not canonical)
    stats.update(unnamed_panel.add(con))
    import short_panel   # A14: chains that end before the isnad does (B16 audit, not canonical)
    stats.update(short_panel.add(con))
    import middle_panel   # A21: faults at the start of a chain or inside it (B19 audit, not canonical)
    stats.update(middle_panel.add(con))

    con.executescript(INDEXES)
    con.execute(
        "UPDATE narrators SET n_units = (SELECT COUNT(*) FROM unit_narrators un WHERE un.uid = narrators.uid)"
    )
    from calibration import summarise   # A5 (display only; Taqrib held out)
    stats["calibration"] = json.dumps(summarise(con), ensure_ascii=False)
    stats["build_seconds"] = round(time.time() - t0, 1)
    con.executemany("INSERT INTO meta VALUES (?,?)", [(k, str(v)) for k, v in stats.items()])
    con.execute("INSERT INTO meta VALUES ('canonical_stack', ?)", (
        "tahdhib_merged_v49ks + graph_v49g2 + fit_pass1_ent19 + six_books_fused_v61 + "
        "item6_books_fused + musnad_ahmad_scored_v4 + eleven_books_clusters_fused_stem6 + "
        "tahdhib_core_columns (Item D) + report_layer_intervals (Item G) + layer3_edges_ent20h; "
        "Bukhari candidate chains from docs/proposals/bukhari (NOT canonical); "
        "unit texts matched by position from docs/proposals/unit_texts (NOT canonical); "
        "rebuilt clusters from docs/proposals/clusters (NOT canonical); "
        "Companion badge from docs/proposals/companion_flag_rows.jsonl (NOT canonical); "
        "wrong links marked from docs/proposals/wrong_bindings_units.jsonl, namesake_bindings_units.jsonl, kin_words_units.jsonl, no_name_units.jsonl, grandfather_links_units.jsonl, phrase_links_units.jsonl, by_name_links_units.jsonl, unnamed_rows_units.jsonl, given_names_units.jsonl, famous_links_units.jsonl, two_man_links_units.jsonl and skipped_father_units.jsonl (NOT canonical); "
        "what the newer data on main makes of these marks from docs/proposals/namesakes_main_marks.jsonl (NOT canonical); "
        "entries for unnamed people noted from docs/proposals/unnamed_rows_notes.jsonl (NOT canonical); "
        "chains that end too early marked from docs/proposals/short_chains_units.jsonl (NOT canonical); "
        "faults inside chains marked from docs/proposals/middle_names_units.jsonl (NOT canonical); "
        "misread words of critics marked from docs/proposals/negated_readings_rows.jsonl, negated_readings_about.tsv, negated_books_rows.jsonl, wrong_critic_rows.jsonl and no_verdict_words_rows.jsonl (NOT canonical); "
        "verdicts about another man marked from docs/proposals/merged_biographies_rows.jsonl, merged_biographies_companions.jsonl and merged_biographies_no_verdict.tsv (NOT canonical); "
        "critics' names explained from docs/proposals/critic_names_rows.jsonl (NOT canonical)",))
    con.commit()
    con.close()
    return stats


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DB
    for k, v in build(out).items():
        print(f"{k}: {v}")
    print(f"wrote {out}")
