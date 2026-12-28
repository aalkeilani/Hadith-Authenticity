# Review 143 — Promotion of Decision 132 (Ibn Hibban page order)

Reviewed: `claude/132-page-order` @ `aacfb69` (base `origin/main` @ `a77b5ad`; prior review 142 @ `5c03085`)
Reviewer: Antigravity
Brief: `collaboration/claude_inbox/round-143/BRIEF.md`
Build checked: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\prom132` (read only)
Scratch: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev143` (zero tracked files changed; no permission blocked any check)

## Verdict

**MERGE** `claude/132-page-order` (`aacfb69`).

All 7 checks pass. Data bytes, archive partition, hashes, bare-CR fix, Rule 5, 7 new scripts, acceptance goldens, `MANIFEST.md`, `docs/BENCHMARKS.md`, and Decision 132 numbers verify exact.

One non-blocking 1-line doc fix (zero rebuild):
- `README.md:31`: `headline 53/53 (review 142)` replaced `headline 40/40 (review 140)` across mismatched denominators. `53/53` (copied from review 142) included `9` provisional `MAWQUF` rows (`44 + 9`). Under review 135/140's `MARFU_MUSNAD + MARFU_HUKMAN` definition it is **`42/42`** (was `40/40`); under Decision 124's headline policy (`+ Item-6 MARFU_MURSAL`) it is **`44/44`** (was `42/42`).

---

## 1. Three Fixes of Review 142 — PASS

- **A2 rebuilt:** `round-143/build_e18_132.py` runs `a2_run7.py`. `data/canonical/a2_labels_v7.jsonl` has `73,138` rows (was `73,136`, `+2`), `0` diffs on the other 10 books, `809` Ibn Hibban shifts (`MARFU_MUSNAD +632`, `UNRESOLVED -603`, `MAQTU -35`, `MARFU_HUKMAN +13`, `MARFU_MURSAL -3`, `MAWQUF -2`). Independent run of `a2_run7.py` in `rev143/stage_canon` reproduces `07E904C298862D56` byte-exact.
- **Bare CR (`engine/page_order_hibban.py:58`):** `.replace('\r\n', '\n').replace('\r', '\n')` added. API raw (`15,232` bare `\r`), API LF, API CR/LF, CLI, and `prom132/ibn_hibban_ordered.txt` all give byte-exact `144BEBE4D00E8F62` and identical stats (`pieces 11223`, `no_letters 975`, `pages 7923`, `carried_after [[5, 501]]`, `cut_last [[5, 135], [10, 491], [15, 260]]`, `cut_then_opening 146`, `broken_then_opening 11`). `parse_ibn_hibban.parse(ord_lf, True) == parse(ord_crlf, True) == data/artifacts/ordered_132/item6_units_ibn_hibban_prod.jsonl` (`4A3FC693984EB19D`) byte-exact.
- **Decision 132 text (`collaboration/decisions/132-page-order-ibn-hibban.md`):** Rule 3 drops `«ذكرالإخبار»`, cites only `7/481` and `10/149`. `broken_then_opening` updated to `11` (`5` stray commas: `5/27, 5/436, 8/228, 8/263, 15/52`; `3` colons: `5/417, 15/324, 15/467`; `2` missing ends: `1764` `5/61->5/62`, `7414` `16/429->16/431`; `1` repeat: `6870` `15/287`) — all `11/11` verified. Costs add the `42` lost-score split (`19` kin, `16` named, `7` story/mubham), `6146`/`6847` status, `809` A2 shifts (`+2` rows), and units `1..3` TOC section (`48 -> 3`).

---

## 2. Rule 5 (`engine/page_order_hibban.py:72-75`) — PASS

- **Scope:** fires on **`5/135`, `10/491`, `15/260` only** (`3/7,923` pages). Zero pages have `goes_on and not opens[-1][1] and len(cut) > 1`. Mutually exclusive with Rule 4 (`goes_on` vs `not goes_on`); `len(cut) == 1` guards `opens[-1]`. `14/14` (`6146`) ends in `.` (`cut=False`), untouched as stated.
- **Order on all three — RIGHT:**
  - `5/135 -> 5/136`: `[1827, 1827 (dup), 1828]` — `5/136` (`الأوليين...`) now completes `1828` instead of `1827 (dup)`.
  - `10/491 -> 10/492`: `[4633, 4634]` — `10/492` (`المجاهدين...`) now completes `4634` cleanly without `4633` spliced mid-sentence (`4633` lacks a line-initial `4633 -`, so the unchanged parser keeps it on `4632`'s tail instead of inside `4634`).
  - `15/260 -> 15/261`: `[6846, 6846 (dup), 6847]` — `15/261` (`أبي شيبة...`) now completes `6847` instead of `6846 (dup)`.
- **Chain, score, cluster, A2 delta (Rule 4 vs Rule 5 measured in `rev143/stage_r4` vs `stage_canon`):**
  - **Chains changed: `0/7,699`** (`0` section diffs, `4` `seq` swaps `1832<->1833` and `7048<->7049`, `8` body diffs `1827×2, 1828, 4632, 4634, 6846×2, 6847`; vs raw, `body_changed 4,428 -> 4,429`). `6847` stays `['عمران بن موسى بن مجاشع', 'عثمان']` because the raw piece runs `عثمان بنذكر البيان... [٦٨٤٧]... عثمان بن` together, exactly as Decision 132 states.
  - **Clusters: `5,900 -> 5,902` (`+2`), fused `4,960 -> 4,961` (`+1`), `0` lost.** Both new clusters are genuine: `(ibn_hibban 7047, 7048)` (the `6846` duplicate pair, unscored) and `(ibnmajah ١٣٦٢, muslim ١٩٥)` (Zayd b. Khālid `1931` night-prayer hadith unlocked by rare-token `freq` shift in bucket `1931`, fused). Zero false clusters.
  - **A2: `2` offsetting changes** (`seq 4759` / `4634` `UNRESOLVED -> MARFU_MUSNAD` win; `seq 7047` / `6846` occ 1 `MARFU_MUSNAD -> UNRESOLVED` due to trailing `(عن أبي هريرة)` heading of `6846` dup), leaving class totals and `809` shifts unchanged.

---

## 3. Seven New Files, `ordered_132/`, `MANIFEST.md` & `prom132` — PASS

- **Hashes vs `MANIFEST.md`: `22/22` exact (`0` mismatches)** — all `17` canonical table rows + `ordered_132/item6_units_ibn_hibban_prod.jsonl` (`4A3FC693984EB19D`) + `ordered_131/musnad_units.jsonl` (`B3079D650E63600F`) + `3` provenance files.
- **Bytes vs `prom132`: `8/8` byte-exact** (`7` new canonical files + `ordered_132/item6_units_ibn_hibban_prod.jsonl`).
- **`prom132` staging hygiene:** `39/39` staged inputs and scripts match repo byte-exact (`0` diffs); `7/7` `*.err` logs are `0` B.
- **Independent strict-`MANIFEST.md` reproduction (`rev143/stage_canon`):** fresh `page_order_hibban.py` + `parse_ibn_hibban.py` reproduces `ordered_132/item6_units_ibn_hibban_prod.jsonl` (`4A3FC693984EB19D`) byte-exact; fresh `a2_run7.py`, `cluster_stem14.py`, `cluster_fuse22.py`, `itemD_build9.py` reproduce all `5` downstream canonical files byte-exact (`07E904C298862D56`, `66BE5B25FCAA2FB3`, `06F5BE1F7DE5501D`, `AA9C34635E6FB130`, `ADAE6D05389FCBEB`); `itemG_calibrate9.py` matches `prom132/itemG_calibrate9.log` verbatim. Full 20-minute `build_e18_132.py` rebuild not needed given full staging parity and downstream byte-exactness.

---

## 4. Archive `canonical_pre143/` & Unchanged Canonical — PASS

- Compared against `origin/main` (`a77b5ad`, PR #3 merge base; local `refs/heads/main` lags at `be57cd0`).
- **Exact partition:** `origin/main:data/canonical/` (`18` files) = `10` unchanged in `data/canonical/` + `7` replaced in `canonical_pre143/` + `MANIFEST.md`. Zero extra or missing files.
- **`canonical_pre143/`: `8/8` byte-exact** vs `origin/main:data/canonical/*` (`MANIFEST.md` `660B5B080A536E2F` + all `7` replaced files).
- **Nothing else changed:** all `10/10` unchanged files in `data/canonical/` (table, headers, graph `g6` + edges, Pass-1 `ent21`, Pass-2 `rank10`/`rank5`, Layer-3 `ent23`, Six Books `v68`, Musnad `v11`) and `data/units/item6_units_ibn_hibban_prod.jsonl` are byte-exact vs `origin/main`. All upstream frozen benchmarks (Taqrīb `0.728`, Dāraquṭnī `79/92`, ʿIlal Mode A/B, Sufyān Δ `−0.622`, Tirmidhī blind `ρ 0.288` / `AUC 0.710`) hold verbatim.

---

## 5. Seven New Scripts — PASS

Stripped-docstring diff against each predecessor confirms only the 4-line prepended header and active versioned filenames changed (`0` logic/constant edits, `0` stale active `v8`/`v6`/`stem13` paths):
- `item6_fusion8 -> 9` (`2` lines), `a2_run6 -> 7` (`3`), `cluster_stem13 -> 14` (`3`), `cluster_fuse21 -> 22` (`3`), `itemD_build8 -> 9` (`3`), `itemG_mc8 -> 9` (`2`), `itemG_calibrate8 -> 9` (`2`).

---

## 6. Acceptance Goldens on Final Files (aggregate counts only) — PASS

- **`golden/golden_item6_acceptance.jsonl` (Ibn Hibban `25` rows, matched via `(num, first_line, occ)`):** `matched 25/25 | exact 20 -> 19 | chains 23 -> 22 | section 22 -> 22 | balagha 25 -> 25 | body_diff 10 | ch_diff 1 | sec_diff 0` (identical on `split_undashed=False` and `True`). Exact match to review 142.
  - `golden_item6_dev.jsonl` (`25` rows): `25/25 | exact 25 -> 23 | chains 25 -> 24 | section 25 -> 24 | balagha 25 -> 25`. Exact match to review 142.
  - `golden_terminal_pairs.jsonl` (`21` IH rows): `5` extended (`4` same interior, `1` shifted interior), `0` non-extended diffs. Exact match to review 142.
- **`golden/golden_a2_labels.jsonl` (`91` total, `22` Ibn Hibban):** `matched 83/91 | exact 59/83 -> 59/83 | both-decided 55/56 -> 57/58 | IH 4 shifts (decided 12/12 -> 14/14, +2 wins, +2 previously UNRESOLVED gold rows now decided, 0 regressions)`. Exact match to review 142.
  - Headline breakdown: `MARFU_MUSNAD + MARFU_HUKMAN`: **`40/40 -> 42/42`**; `+ Item-6 MARFU_MURSAL` (Decision 124 policy): **`42/42 -> 44/44`**; `+ MAWQUF` (provisional, reported in review 142): `51/51 -> 53/53`.

---

## 7. Numbers in `docs/BENCHMARKS.md`, `README.md`, `MANIFEST.md`, Decision 132 — PASS WITH 1 DOC NIT

Every number verified directly on `data/canonical/` vs `data/artifacts/canonical_pre143/`:
- **Scored corpora:** `62,637 -> 62,671` (`+34`); Ibn Hibban `6,416 / 0.1334 -> 6,450 / 0.1272` (`+76 / -42`; `549` changed: `531` down, `18` up, `202` by `> 0.1`, `0` without chain change; changed `> 0.5`: `58 -> 2`; largest fall `2986` `0.8266 -> 0.0044`); Muwaṭṭaʾ, Dārimī, Ibn Khuzayma units exact-equal `v8 == v9`.
- **Units:** `7,699 / 7,699` matched, `body_changed 4,429`, `chains_changed 715` (`713` longer, `0` shorter, `2` equal), `> 20,000` chars unscored `4 -> 0`, TOC section `48 -> 3` (`seq 1..3`), header preamble `118` `[ء-ي]+` tokens (`116` whitespace words).
- **A2 (`73,138`):** `MARFU_MUSNAD 49,480`, `MARFU_HUKMAN 678`, `MARFU_MURSAL 411`, `MAWQUF 1,541`, `MAQTU 1,039`, `UNRESOLVED 19,989` — exact.
- **Clusters (`stem14`):** `5,902` (`4,961` fused), mean gain `0.0989` (`+0.099`), `3` negative gains (`46127, 65920, 47065`), Muttafaq `239` (fused median `0.4936` -> `0.494`) — exact.
- **Item D (`v9`):** `62,671` rows, `gate_bad 0`, non-IH rows equal `v8` — exact.
- **Item G (`v9`):** `7,557` rows, `0` NaN, `0` inverted, `1` zero-width (was `3`; only `darimi 968` remains), median width `0.1094` (`0.109`), p90 `0.1717` (`0.172`), `|S50 - fused|` med `0.0149`, non-IH rows equal `v8` — exact.
- **Doc nit:** `README.md:31` `headline 53/53 (review 142)` should read `headline 42/42` (to match review 140's `40/40` `MARFU_MUSNAD + MARFU_HUKMAN` basis) or `headline 44/44` (Decision 124 policy with Item-6 `MARFU_MURSAL`). `docs/BENCHMARKS.md`, `MANIFEST.md`, `AGENTS.md`, and Decision 132 have zero errors.

STATUS: DONE
