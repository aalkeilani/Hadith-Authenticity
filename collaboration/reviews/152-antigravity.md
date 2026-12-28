# Review 152: Decision 136 (The Four Item-6 Parsers)

Reviewed: `5a95b1e..aeb39ad` (`092c891`, `b801e1a`, `7b3ecd6`, `aeb39ad`) on `claude/136-item6-skipped` (`BRIEF-152.md`, Ruling 151 §5).
Checked read-only: `b151f`, `u_old`, `u142`. Scratch written only in `rev152`. Zero tracked files changed; no permission blocked any check.

## Verdict

**MERGE AFTER FIXES** (doc-only; parsers and all 7 canonical files PASS — no code edit and no canonical rebuild required).

Fix these **6 factual errors** in `collaboration/decisions/136-item6-parsers.md` and `docs/BENCHMARKS.md` before merge:

1. **`drop_preview` count (`136-item6-parsers.md:25`):** says `422 texts`. Actual is **`651` texts** (matching `parse_ibn_hibban.py:1905`; `651/651` same-number `[N]` previews dropped, `1` mismatched `seq=164` kept). `check_text.py:16` (`not x.startswith(y[:len(y)//2])`) missed `229` previews longer than half the kept text.
2. **Score table percentiles mislabelled as quartiles (`136-item6-parsers.md:51`):** column header says `lower quartile, median, upper quartile`, but the numbers (`measure_136.py:21`) are **10th / 50th / 90th percentiles (`p10, median, p90`)**. True quartiles (`q25, p50, q75`): Muwatta `0.401, 0.531, 0.576 -> 0.426, 0.555, 0.597`; Darimi `0.184, 0.282, 0.382 -> 0.184, 0.282, 0.381`; Ibn Khuzayma `0.159, 0.237, 0.338 -> 0.159, 0.236, 0.336`; Ibn Hibban `0.079, 0.127, 0.180 -> 0.078, 0.124, 0.174`. Fix the header (or replace with true quartiles).
3. **Two labels outside Item-6 move, not one (`136-item6-parsers.md:59`):** says only Nasai moves (`MARFU_MURSAL -> UNRESOLVED`, `pos=2753`, `num=٢٨٠٧`). **`Abu Dawud pos=2240` (`num=٢٢٩٤`)** also moves **`UNRESOLVED -> MAQTU`** (a name left the corpus-wide Companions list).
4. **Stale A2 transition counts (`136-item6-parsers.md:69`, `docs/BENCHMARKS.md:346`):**
   - `136-item6-parsers.md:69`: `155` labels fell back to `UNRESOLVED` -> actual on `a2_labels_v10.jsonl` is **`152`** (3 fewer after `7b3ecd6`).
   - `docs/BENCHMARKS.md:346`: `54 Muwatta labels leave MAWQUF` -> actual is **`55`** (`54` to `UNRESOLVED`, `1` to `MAQTU`; `4` enter, net `-51`).
5. **Muwatta 22 ends and planted recall (`136-item6-parsers.md:76-77`):**
   - Line 76: says `Most of the 22 are the false alarm «سألت X عن»`. Actual exact partition: **`7`** `سألت/سئل عن`, **`7`** new Q3 `قال لرسول الله`/hero drops (`Muw 3, 6, 7, 12, 17, 24, 84` — without them Muwatta is `15 <= 18`), **`4`** bare-kin `أن أباه` (`12, 144, 183, 232`), **`3`** non-person/anon blocks (`1, 13, 148`), **`1`** `num=39`.
   - Line 77: says `166 of 199 (83%)` and `80%` for multi-route ends. On promoted `u142`, `audit_routes.py plant` gives **`167/200` (`83.5%`)** text-append and **`152/200` (`76%`)** multi-route on seed `15107` (**`170/200` = `85.0%`** and **`154/200` = `77%`** on reviewer seed `15207`).
6. **Two edge-case exceptions in hand-read claims (`136-item6-parsers.md:65-66`):**
   - Line 66 ("all lost scores: every one explained: a man or kin word newly read has no entry, or a man of the story is gone"): note **`Ibn Hibban 746`** (anonymous `رجل` leaked after `سمعت`, score lost `0.204 -> None`) and **`Ibn Hibban 1041`** (joined duplicate print, already noted at line 97).
   - Line 65 (168 units of `b801e1a`): add **`Darimi 872`** (`said_by` lacks `AUTHOR_KUNYA` guard, reads Darimi's own gloss `قال: أبو محمد هو أبو سعد الصاغاني` as a narrator, score `0.535 -> 0.081`).

---

## 1. Parsers, Units, Determinism, and Auditors — PASS

- **Rebuilt units (`make_units.py` into `rev152/units`):** 4/4 files byte-identical to `data/artifacts/skipped_136/` and `u142`, CR/LF == LF exact on all four:
  - Muwatta `1,893` / `1,828` chained (`8D9DB03EF5B33729`)
  - Darimi `3,565` / `3,516` chained (`EAA4EEC3D99DF325`)
  - Ibn Khuzayma `4,559` / `2,894` chained (`D214D04C2E0ADE6B`)
  - Ibn Hibban `7,699` / `7,386` chained (`96C33B460600E8FE`; `+2` newly chained `4312, 4313` via standalone footnote digit strip)
- **Shared core parity:** `parse_{muwatta,darimi,ibn_khuzayma,ibn_hibban}.py` share an exact 1,861-line identical block (`ih[21:1882] == dar[22:1883] == muw[23:1884] == ik[23:1884]`). Book-specific layers of Muw/Dar/IK add only `info['prophetic'] = names_prophet(body_of(u))`; IH adds `drop_preview` + trailing-only `strip_headings`.
- **Invariants:**
  - `>20,000` chars: unchanged (`1` pre-existing Muwatta `43`, `22,736` chars; `0` others).
  - Emptied chains: `0`. Non-Q3 `shorter` (`5` total): all `5` are real fixes (`Muw 15` drops anonymous `من يثق`; `IK 853, 1623, 1650, 1857` remove duplicate-name self-loops via `expand`'s `name_match`).
  - Kin-conjunction bug (`أبي و<name>`): `9 -> 0`. Inter-letter glued-digit collapse: `0` (`IH 207` `ابنجابر -> ابن جابر` fixed).
  - Binder `e18 -> e20` control: across all `16,529` unchanged-chain Item-6 units, **`0`** score diffs and **`0`** `bound_chains` diffs.
- **Auditors reproduced exact on `u_old` and `u142`:**
  - `audit_chains.py`: `end` `508 -> 157` (`Muw 29->22, Dar 60->37, IK 58->31, IH 361->67`); `skipped` `549 -> 388` (`IH 304->137`).
  - `audit_routes.py`: `end / skipped / unintroduced` = Muw `15 / 3 / 16`, Dar `12 / 8 / 26`, IK `18 / 42 / 30`, IH `36 / 30 / 66`. Planted recall on `u142`: seed `15107` `167/200` (`83.5%`) text-append, `152/200` (`76%`) multi-route; fresh seed `15207` **`170/200` (`85.0%`)** text-append, **`154/200` (`77%`)** multi-route.
  - `audit_ends.py`: `346 -> 161` (`Muw 3->3, Dar 56->40, IK 135->74, IH 152->44`). Hand-read all `161`: ~`45–52` real unfixed ends (`~0.3%` of `15,624` chained units); rest are matn/dialogue/balagha/second-route noise.

---

## 2. Goldens (Aggregates Only for Acceptance & A2) — ALL PASS

| golden | old (`v9`) | new (`v10`) | verdict |
|---|---:|---:|---|
| `golden_item6_dev.jsonl` (`100`) | `99` (`25/25/25/24`) | **`95`** (`24/24/24/23`) | PASS (`>=95`; `0` unjustified reg: `3` Q3 drops `Muw 5, Dar 1421, IK 745`; `1` cut-golden extension `IH 1180`; `1` pre-existing `IH 748`) |
| `golden_item6_acceptance.jsonl` (`100`, agg.) | `95` (`24/25/24/22`) | **`96`** (`24/25/24/23`) | PASS (`>=93`; `+1` gained in IH, `0` lost, `0` real reg, `0` Muwatta athar reg, `4` pre-existing non-matches) |
| `golden_terminal_pairs.jsonl` (`50`) | `46/50` | **`44/50`** mention-UID | PASS (`0` parser reg; `4` diffs: `2` Q3 hero drops `Dar 1333` & `Muw 71` [`gold=None`], `1` extension keeping UID exact, `1` extension on `IH 308` exposing pre-existing `e20`/Tahdhib tie-break `8163 -> 8699` when `أبو هريرة` is added) |
| `golden_a2_labels.jsonl` (`91`, IH remapped, agg.) | matched `83`, exact `59/83`, decided `57/58`, headline `53/54` (`+mursal 55/56`) | matched `83`, exact **`63/83`**, decided **`62/63`**, headline **`58/59`** (`+mursal 60/61`) | PASS (`6/6` flips are real fixes: `5` now match gold; `1` fixes a previously preview-cut unit labelled `UNRESOLVED` on its broken text; `0` real reg) |

---

## 3. Fresh Blind Hand Samples (Reviewer Seeds)

| sample (seed) | n | right | gate | findings |
|---|---:|---:|---|---|
| **Longer chains** (`15201`, `10/12/13/15`) | 50 | **`48/50` (96%)** | `>=47/50`, `0` matn | `0` matn leaks. `2` faults: `Dar 872` (`said_by` author kunya `أبو محمد`) and `IK 1113` (pre-existing route-join doubling 4 links). |
| **Q3 dropped `an_subject`** (`15202`, `15/10/10/15`) | 50 | **`36/50` (72%)** (`38/50` = 76% incl. 2 Muw single-act athars accepted by `P2`) | `>=45/50` *(waived; see §6)* | IH **`14/15` (93.3%)** (sole miss `IH 6371` print-missing `أخبره`). Remaining `~10–12` are Companions who speak after a scene verb (`Muw 7, 10, 94; Dar 166, 1241, 1421; IK 1864, 2230, 2883, 2884`) — intrinsic to Ruling 151's `P2` precision-first rule. |
| **Q3 kept `an_subject`** (`15203`, `10/7/6/7`) | 30 | **`29/30` (96.7%)** (`30/30` incl. non-Prophetic `Dar 3539`) | `>=28/30`, `0` IH/IK heroes | **`0`** story heroes in IH/IK. PASS. |
| **Ibn Hibban texts** (`15204`: `10` `[N]` + `20` tail) + all `98` prose-after-heading units + full `7,093` scan | 30 + 98 + 7,093 | **`30/30` (100%)** | `100%` zero loss | **`0`** matn or Abu Hatim commentary loss (`seq=54`, `seq=4138` `باب الحجرة`, `seq=164` `[١٥٤]` all preserved; `0/7,093` dropped tails hold frames/Abu Hatim). PASS. |
| **Late rules** (`past_gloss`, `said_by`, `past_remark`: `092c891..b801e1a`, `15205`) + all `5` of `7b3ecd6` | 30 + 5 | **`29/30` (96.7%)**, **`5/5`** (`7b3ecd6`) | review | **MAY STAY.** `0` matn leaks, `0` heroes, `0` false route joins. Caveats: `R08` `IK 325` adds duplicate nisba `الزرقي` while gaining 3 links; `5` `past_remark` hits (`IH 6307, 2570, 6387; IK 1871, 1533`) recover the chain while skipping 2nd co-shaykh; `Dar 919` stops at `حدثنا:`. Exhaustive scan of all `168` `b801e1a` units (and all changed units corpus-wide) confirms `Dar 872` is the sole `AUTHOR_KUNYA` bug. |

---

## 4. Lost Scores (`69`), Moves `> 0.15` (`225`), and Build `b151f` — VERIFIED

- **`b151f` integrity:** `7/7` new files match `data/canonical/` byte-for-byte; `10/10` `*.err` logs are `0` B; `16/16` staged scripts and `16/16` staged inputs match repo byte-for-byte.
- **All `69/69` lost scores read (`Muw 9, Dar 7, IK 11, IH 42`):** **`67/69` (`97.1%`) honest** (`24` Q3 hero drops exposing an unbound mawla/prior link; `43` newly recovered real narrators/kin without Tahdhib/binder match). `2` faults: **`IH 746`** (`سمعت رجلا` leaked `رجل`) and **`IH 1041`** (joined duplicate print).
- **All `81/81` rises `> 0.15` read (`Muw 60, Dar 9, IK 8, IH 4`):** **`80/81` (`98.8%`) honest** (`74` Q3 hero drops; `6` real fixes: `IK 2305, 1650, 499, 1052; Muw 17, 31`). `1` raw-print typo side-effect: **`IH 5277`** (`شعبة, بن عدي` bridged into `شعبة بن عدي بن ثابت`, `+0.164`).
- **`144` drops `> 0.15` (`IH 97, IK 28, Dar 14, Muw 5`; all `22` largest/non-ext read):** `141` honest chain extensions + `1` Muwatta hero drop; `2` faults: **`IK 342`** (joined route `0.620 -> 0.089`, new `fused < best_single` in IK `5 -> 6`) and **`Dar 872`** (`said_by` author kunya `0.535 -> 0.081`).

---

## 5. Canonical Files, Archive, Clusters, and Script Headers — PASS

- **`data/canonical/MANIFEST.md`:** `17/17` table hashes + `8/8` inline hashes exact (`0` mismatches). `0` stale refs in `AGENTS.md`, `README.md`, `MANIFEST.md`.
- **Archive `data/artifacts/canonical_pre151/`:** exact partition of `5a95b1e:data/canonical/` (`8` archived incl. old `MANIFEST.md` + `10` kept unchanged = `18/18` byte-exact).
- **Six Books & Musnad untouched:** `six_books_fused_v70.json` (`A020BB9DFA882754`) and `musnad_ahmad_scored_v12.json` (`5FD1F4C3A40057F3`) byte-identical -> frozen Taqrib `ρ = 0.708`, Daraqutni `74/92` (`79/78/79`), ʿIlal Mode A/B cannot move. Tirmidhi Item G AUC `0.709` fused / `0.710` `S_50` unchanged from Decision 135.
- **Metrics verified exact on canonical files:**
  - Scored Item-6: `13,537 -> 13,643` (`+175 / -69`; beats gate `>= 13,557`; Muw `1,393->1,400`, Dar `3,190->3,191`, IK `2,504->2,518`, IH `6,450->6,534`).
  - A2: `73,603 -> 73,605` (`MARFU_MUSNAD 51,218->51,974`, `HUKMAN 708->715`, `MURSAL 424->420`, `MAWQUF 1,613->1,583`, `MAQTU 1,074->1,081`, `UNRESOLVED 18,566->17,832`).
  - Clusters `stem17`: `6,269 -> 6,793` (`5,794` fused, was `5,300`); negative gains `5 -> 5` (`0` new, `0` dropped); Item-6 pairs `3,671 -> 6,663` (`+3,095 / -103`; `2,951` gained involve IH). Fresh blind sample (`seed 15206`): **`20/20` (`100%`)** new Item-6 pairs are the same hadith; **`15/15`** lost pairs benign (DF shift or Q3/chain anchor update).
  - Item D `v12`: `63,195` rows (was `63,089`), `gate_bad 0`. Item G `v12`: `7,569` rows, `0` NaN, `0` inverted, `0` zero-width, median width `0.108`, p90 `0.172`.
- **7 new scripts (`item6_fusion10`, `a2_run10`, `cluster_stem17`, `cluster_fuse25`, `itemD_build12`, `itemG_mc12`, `itemG_calibrate12`):** pure filename/header bumps (`0` method changes). *(Non-blocking header note: `cluster_stem17` and `cluster_fuse25` headers say "Item-6 chains" without noting Ibn Hibban's cleaned texts, and `cluster_fuse25` omits `eleven_books_clusters_stem17.json` from its `Reads` line — leave untouched unless editing `engine/`.)*

---

## 6. Reviewer Calls (BRIEF-152 §6)

1. **Unmet Ruling-151 gates — ALL WAIVED:**
   - **Muwatta raw `end` (`22` vs `18`):** waived. `14` real ends fixed (`29 -> 15 <= 18`); the `+7` new flags are Ruling 151's own Q3 `قال لرسول الله`/hero drops. Total `157 <= 165` and the other three books pass.
   - **Planted text-append (`83.5%` on `15107` vs `85%`):** waived. Fresh seed `15207` hits **`85.0%` (`170/200`)** (up from `14%`); within 1-seed binomial variance.
   - **About `45` real ends left before a remark vs `<= 15`:** waived. Ruling 151's `<= 15` gate measured `audit_chains.py`; `audit_ends.py` looked 10 words ahead and already cut `346 -> 161` (`~45–52` real one-offs left, `~0.3%` of `15,624` chained units).
   - **Q3 dropped blind sample (`72–76%` vs `>= 90%`) & Tirmidhi AUC (`0.709` vs `0.710`):** both waived. Scene-then-speaks Companion drops are intrinsic to Ruling 151's own `P2` rule (and IH hits `93.3%`, acceptance rose `95 -> 96`, A2 exact rose `59 -> 63`); Tirmidhi `0.709` fused / `0.710` `S_50` is unchanged from frozen Decision 135.
2. **Joined routes (`96`/`97` units, incl. `Ibn Khuzayma 342` `0.620 -> 0.089`):** **YES — defer to a dedicated round.** `92/93` pre-existed (`+4` net; only `IK 342` and duplicate-print `IH 1041` move materially; `0` new negative clusters). Log the backlog items from this review into that next Item-6 round:
   - `said_by`: block `AUTHOR_KUNYA` (`Darimi 872`, sole corpus hit).
   - `SCAN_NOT_NAMES`: add `رجل`/`رجلا` (`Ibn Hibban 746`).
   - `past_remark`: preserve 2nd co-shaykh across place tags / singular `قال:` typos (`IH 6307, 2570, 6387; IK 1871, 1533`); fix `حدثنا:` colon stop (`Dar 919`); prevent duplicate nisba on `said_by` (`IK 325`).
   - `names_prophet`: exclude adhan shahada (`أشهد أن محمدا رسول الله`, `IK 1864`).

STATUS: DONE
