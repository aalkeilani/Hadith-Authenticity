# Ruling 147: Decision 134 (Chapter Headings of Muwatta, Darimi, Ibn Khuzayma)

Reviewed: `collaboration/decisions/134-section-labels.md` on `claude/134-section-labels` @ `3a1bf95`
Brief: `collaboration/claude_inbox/round-147/BRIEF.md`
Scratch: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev147` (zero tracked files changed; no permission blocked any check)

## Verdict

**RULING: BETTER (split A+ — strip headings from `body` in place, keep `seq` and raw unit order untouched; do NOT run `page_order_hibban.py`; defer or isolate `section` in a read-only sidecar under corrected B rules). Reject C and reject full-rebuild B.**

- `section` has **zero** downstream readers for these 3 books. Not worth a stack rebuild for `section`.
- Headings left inside **`body`** DO reach A2 and clusters (`1,413` polluted units -> `4` wrong A2 labels, `937` polluted signatures, **`+305` rescued pairs** [`20/20` sampled real matches], **`+30` net fused clusters**, **`+51` net new-books-delta clusters**, `0` new negative gains). Worth a **narrow rebuild of 3 canonical files only** (`a2_labels`, `clusters_stem`, `clusters_fused`) — `0` chain/score diffs, `0` `seq` shifts, `item6_books_fused_v9` / `itemD` / `itemG` untouched.
- Never use lexical word overlap to place headings: fails silently on `5/16` sampled Muwatta headings and `5/25` sampled Ibn Khuzayma headings.

---

## 1. Fact Check (`trial.py`, `inpage.py`, 45+45 Hand-Read Pages)

Reproduced `trial.py` (all 3 books) and `inpage.py` from `rev147`: every number in `134-section-labels.md`'s table reproduces exact. Read `15` random pages with `>=2` hadiths and `>=1` heading per book (`45` pages, seed `14701`, `rev147/pages_*.txt`) plus `15` random `1-hadith + 1-heading` pages per book (`45` pages, seed `14702`, `rev147/sample_1ha_1hd.txt`).

**Five defects in `134-section-labels.md` / `trial.py` / `inpage.py`:**

1. **`inpage.py` misclassifies headings in all 3 books:**
   - **Darimi:** `HEAD` requires `باب[\s ]`, dumping **`554` `باب:` headings** (colon after `باب`) into `other`; and `N` classifies **`20` `N - (و)من كتاب ...` book headings** as `number` (causing `20/22` reported falling numbers). True counts: `3,383` hadith pieces, `1,396` headings, `61` other; **`1,118`** mixed pages (`1,114` all-hadiths-before-headings, `2` all-headings-before-hadiths, only `2` intra-page falls: `(1,659)` and `(3,1497)`).
   - **Ibn Khuzayma:** `len(q) < 400` dumps **`69` real `باب` headings `>= 400` chars** into `other`; `48` pieces combine heading + numbered hadith in one piece. True counts: `2,802` hadith, `2,194` heading, `48` combined, `73` other; **`1,250`** mixed pages (**`1,250/1,250` = 100%** all-hadiths-before-headings, `0` falls).
   - **Muwatta:** `len(q) < 400` dumps `66` long pieces (`34` combined `باب + hadith` pieces + unnumbered `باب ... قال مالك` chapters) into `other`. True counts: `1,784` hadith, `717` heading, `34` combined, `108` other; **`567`** mixed pages (`559` all-hadiths-before-headings, `1` all-headings-before-hadiths `(1,3)`).
2. **Muwatta numbers reset per `كتاب` ONLY, NOT per `باب`:** `134-section-labels.md` claims "each book or chapter". Measured: `61` `كتاب` headings, **`60`** `num == 1` hadiths, vs **`688`** `باب` headings (`num == 1` marks `3.3%` of hadiths, never chapter-only starts).
3. **Headings stay inside `body` because of `HDR_RE` + `SECTION_MAXLEN = 86`, NOT page order:** `parse_{muwatta,darimi,ibn_khuzayma}.py:29-30` strips only `^(?:بَابُ|باب)\s` with `len(s) <= 86` (including harakat). It leaves **`1,413` unit bodies** (`2,508` lines) carrying headings:
   - Muwatta: `19` units (`24` lines: `22` long `باب`, `1` `باب:`, `1` `بَابٌ`).
   - Darimi: **`488` units** (`857` lines: `554` `باب:`, `291` `بَابٌ`, `11` long `باب`, `1` `جماع`).
   - Ibn Khuzayma: **`906` units** (`1,627` lines: `1,528` long `باب`, `71` `جماع أبواب`, `20` `بَابٌ`, `8` `كتاب`), including **`703` headings dumped at EOF into unit `seq=4559`** (`177,073 -> 10,471` chars).
4. **`page_order_hibban.py` corrupts bodies on all 3 books when run unchanged:**
   - Unlike Ibn Hibban, these 3 exports print whole hadiths with inline `⦗N⦘` page markers (`421` Muwatta, `973` Darimi, `118` IK) and dump headings/unnumbered pieces after numbered hadiths (Muwatta is sorted by `hno`: all `#1`s first -> `291` hadith page regressions; Darimi `7`; IK `0`).
   - `page_order_hibban.py` treats `131` Muwatta / `641` Darimi / `1,228` IK pieces as `carry` (`not OPENS`) and fires `cut_last` `9 / 4 / 44` times, causing **`161` Muwatta / `93` Darimi / `110` IK non-heading body diffs** after stripping headings:
     - Muwatta `(1,245)`: rips `قال القاسم بن محمد` off hadith `4` (`667 -> 330` chars) and glues it onto fake unit `١٧ - كتاب الزكاة`.
     - Darimi `(1,178)`: glues `فزعم ابن بريدة` onto `31` (Ibn Umar) instead of `32` (Ibn Burayda); non-consecutive jumps worsen `62 -> 83`.
     - Ibn Khuzayma `(1,51)`: glues unrelated `شسع` quote onto `95` (dog-licking); `(1,25)` glues unnumbered `ثنا أبو هاشم` onto `36 - قال الأعظمي` instead of `37`; non-consecutive jumps worsen `1,540 -> 1,732`.
5. **Muwatta's lone chain change (`1,877 -> 1,876`):** Fake unit `٢ - كِتَابُ الطَّهَارَةِ` (`seqA=1184 -> seqB=33`) lost an unnumbered `وحدثني عن مالك...` hadith glued behind it in raw order. Real hadith chains improved: **`0`** across all 3 books.

---

## 2. Downstream Reach & Rebuild Worth

### Does `section` reach downstream? **NO.**

| script | lines | reads `section` for Item-6? | reads `body` for Item-6? |
|---|---|---|---|
| `engine/item6_fusion9.py` | `63-91` | **No** | `len(u['body']) > 20000` (line `69`, sludge gate only) |
| `engine/a2_run8.py` + `a2_classify3.py` | `166-179`; `273, 403, 821-823` | **No** | **Yes** (`text`, `zone`, `wide`, `matn`) |
| `engine/cluster_stem15.py` | `126-147, 205-218` | **No** | **Yes** (`matn_of_v2(body)` -> `signature`) |
| `engine/cluster_fuse23.py` | `72-120` | **No** | Indirectly via `cluster_stem15` membership |
| `engine/itemD_build10.py` | `73-98` | **No** | No |
| `engine/itemG_mc10.py` | `97-115` | **No** | No |

- Sole pipeline consumer of `section` in the repo: `engine/musnad_fusion14.py:208,219` (Musnad Ahmad only).
- Only Item-6 consumers of `section`: parser gate scripts `engine/verify_r13.py:53` and `engine/verify_r13b.py:41` (checking `golden_item6_{dev,acceptance}.jsonl`).

### Does a heading inside `body` reach downstream? **YES — measured.**

Simulating safe standalone-heading strip on `data/units/item6_units_*_prod.jsonl` (no page reorder, `seq` and `chains` unchanged):

- **Unit scores (`item6_fusion9.py:69`):** **`0` diffs.** Only 2 sludge units exist (`muwatta seq=1869` `24,021 -> 22,736`, stays sludge, `chains=[]`; `ibn_khuzayma seq=4559` `177,073 -> 10,471`, leaves sludge, still `chains=[]`). `item6_books_fused_v9`, `itemD`, `itemG` unchanged.
- **A2 (`a2_run8.py:176` -> `a2_classify3.py:821`):** `matn_window` (line `273`) stops at `'باب'`, but `zone` (line `821`) and `attribution_zone` (line `403`) do **not**. Stripping headings fixes **`4` wrong A2 labels** (`0` Muwatta, `1` Darimi, `3` IK), all `4/4` verified real fixes:
  - `darimi seq=498` (`num=497`): `MARFU_MUSNAD -> MAWQUF` (glued `باب ... عن النبي ﷺ` polluted Abu Musa's mawquf report on Banu Isra'il).
  - `ibn_khuzayma seq=524` (`num=367`): `MARFU_MUSNAD -> MAWQUF` (glued foreign `باب ... مسح النبي ﷺ` injected Prophet).
  - `ibn_khuzayma seq=3400` (`num=2279`): `MAWQUF -> MARFU_MUSNAD` (glued heading's `قال أبو بكر:` hijacked `attribution_zone` away from Abu Bakr's zakat letter `فرضها رسول الله ﷺ`).
  - `ibn_khuzayma seq=4439` (`num=2999`): `MARFU_MUSNAD -> UNRESOLVED` (glued unrelated heading injected `لنبيه المصطفى ﷺ` into unvocalized `أمر الناس`).
- **Clusters (`cluster_stem15.py:208,212`) & cluster scores (`cluster_fuse23.py`):** `matn_of_v2` slices to end of `body`; `STOPW` drops only bare `باب`/`كتاب`, so heading words bloat `sig`.
  - Signatures changed: **`937` units** (`10` Muwatta, `475` Darimi, `452` IK; IK drops mean `13.1` stems, max `80`).
  - Pairs involving the 3 books: **`+305` gained / `-11` lost** (`4` of `11` lost are 1 unit `ibn_khuzayma seq=476` hitting a pre-existing `_CHAIN_RE9` `$` quirk when trailing heading disappears). Hand-audited **`20/20` (100%)** random gained pairs (seed `14703`): all `20/20` real matches (e.g. IK `seq=795` <-> Muslim `962`: `|sig| 61->17`, `J 0.279->1.000`).
  - Clustered units: Muwatta `284 -> 285` (`+1`), Darimi `302 -> 332` (`+30`, `+9.9%`), Ibn Khuzayma `481 -> 536` (`+55`, `+11.4%`).
  - Clusters: `6,094 -> 6,128` (`+34` net); **fused clusters `+30` net** (`-57/+87`), **`0` new negative gains**, **`+51` net new-books-delta clusters** (`-20/+71`, `34` gained with `delta >= 0.05`).
  - Side check (`cluster_stem15.py:222-254` `ihala` order): only `4` canonical inherited stubs across all 3 books (`1` Muwatta, `1` Darimi, `2` IK) shift parent under page order; `5` more were hidden only by heading words inflating `|sig(core)| >= 8`.

### Worth a rebuild?
- **For `section`: NO.** Do not rebuild canonicals or shift `seq` for `section`.
- **For stripping headings from `body`: YES — narrow rebuild of 3 canonical files only** (`a2_labels`, `eleven_books_clusters_stem`, `item7_cluster_units`, `eleven_books_clusters_fused`). Skip `six_books_fused`, `musnad_ahmad_scored`, `item6_books_fused`, `itemD`, `itemG` (`0` chain/score diffs). (If director prefers fewer canonical bumps, bundle with the next A2/cluster pass.)

---

## 3. Option Ruling (A, B, C, or Better) & Lexical Test

**RULING: BETTER (split A+).**
1. **In `parse_{muwatta,darimi,ibn_khuzayma}.py`:** strip standalone heading lines from `body` (`lines[1:]`) in place — keep raw order, `seq`, `num`, `chains`, `balagha`, `an_subject` **byte-identical**.
2. **For `section`:** stop treating scrambled `section` strings as ground truth. Because `verify_r13b.py:41` asserts `section` against frozen raw-order goldens (`golden_item6_{dev,acceptance}.jsonl`), do not silently break it; either clear `section` explicitly with a gate update, or leave parser `section` frozen and emit a **separate read-only sidecar** `(book, seq) -> {section, certain, candidates}` sorted by `(vol, page)` alone (no `page_order_hibban.py`!).
3. **Reject C** (guessing placement) and **reject full-rebuild B** (reorders `seq`, breaks goldens, uses broken `page_order_hibban.py`, yields `0` score gain).

### Which cases does the text ACTUALLY decide (for any B sidecar)?

Two of Decision 134's three proposed rules **FAIL** empirical audit:
- **"A page with one hadith" FAILS:** on a `1-hadith + 1-heading` page, the heading can sit at the foot for the **next** page's first hadith. Verified counterexamples:
  - Muwatta `(2, 516)`: hadith `8` is Umar's *kalala* letter (`باب ميراث الكلالة` from `(2,515)`); `باب ما جاء في العمة` sits below it for hadith `9` (`عجبا للعمة`) on `(2, 517)`.
  - Muwatta `(2, 470)`: hadith `49` is Uhud martyrs; `باب إحراز من أسلم من أهل الذمة أرضه` is a separate unnumbered chapter below it (`2/15` in random sample seed `14702`).
  - Ibn Khuzayma `(1, 274)`: hadith `545` (*musi' salatahu*) belongs to `(1,273)`'s bab; `باب إباحة قراءة بعض السورة... للعلة` belongs to `546` on `(1, 275)`.
- **"A page that carries no hadith" has exceptions:** `37` Muwatta heading-only pages are unnumbered `باب ... قال مالك:` chapters (`(2,505)-(2,507)`) owning their own text, not the next page; Darimi's lone page `(3,1617)` carries `٢٥٣٢ مكرر -`; IK `(2,124)` carries an unnumbered hadith. Valid only when the page has no text/unnumbered hadith of its own AND the next page has `0` headings (subsumed below).
- **Muwatta `num == 1`** resets at `61` `كتاب`s (`60` `num == 1` hadiths), not `688` `باب`s.

**Only 3 cases are truly text-decided (without guessing):**
1. **`0`-heading page** preceded by a heading-bearing page whose last heading is a `باب` (multi-heading pages preserve book order: Muwatta `60/60`, Darimi `4/4`, IK `57` top-before-bab + `21/21` `[old_bab, new_jima, new_bab]`; refuse if previous page ends on bare `جماع أبواب`/`كتاب`).
2. **Combined `heading + hadith` piece** (heading printed directly above hadith in one piece).
3. **Muwatta `num == 1` book reset** (assigns first `باب` on that page; later hadiths on that page remain uncertain when `>=2` `باب`s appear, e.g. `(1,190)`).

| book | hadiths (excl. fake `كتاب` units) | `0`-head page (prev `باب`) | combined piece | `num == 1` reset | **total truly decided** | **uncertain** |
|---|---:|---:|---:|---:|---:|---:|
| Muwatta | 1,818 | 549 | 34 | 60 | **643 (35.4%)** | 1,175 (64.6%) |
| Darimi | 3,383 | 1,475 | 0 | 0 | **1,475 (43.6%)** | 1,908 (56.4%) |
| Ibn Khuzayma | 2,850 | 223 | 48 | 0 | **271 (9.5%)** | 2,579 (90.5%) |

### Can heading words vs hadith words decide more without guessing? **NO.**

Measured stem overlap on all `45` hand-read multi-hadith pages (`seed=14701`, `61` `باب` headings):
- **Muwatta (`16` babs):** **`5/16` WRONG** by max overlap (`(1,150)` `23>22`; `(1,190) H2` `1>0`; `(1,195)` `5>6`; `(1,299)` `34>33`; `(2,621)` `16>15`), `4` ties, `5` all-zero.
- **Ibn Khuzayma (`25` babs):** **`5/25` WRONG** (`(2,41) H0` `869>868`; `(3,177) H0` `1861>1859`; `(3,302) H0` `2127>2128`; `(4,333) H1` `3014>3015`; `(4,349) H0` `3050>3049`), `3` ties, `3` all-zero.
- **Darimi (`20` babs):** `11/20` right, `4` ties, `4` all-zero (`العتمة`/`العشاء`, `البعير`/`الراحلة`, `جرح`/`المجروح`), `1` ambiguous (`(1,635)`).

Three structural failure modes make lexical placement guessing: (a) a later/longer hadith in the same chapter outscores the chapter's first hadith, shifting the boundary late; (b) synoptic fiqh headings miss matn wording while adjacent chapters share generic words (`القبلة`, `الصلاة`, `الشهيد`, `صيام`); (c) foot-of-page headings belong to the next page (`(3,177) H2`, `(4,352) H1`), making page-internal argmax wrong by construction. Never use lexical overlap to claim certainty.

---

## 4. Why 701 Units of Ibn Khuzayma Did Not Pair

**Both the 90-letter key and a real `lines[1:]` heading change — `0` split/lost units.**

- Pairing by `(num, line0)` matches **`701/701`** (`4,559/4,559` total; Muwatta `30/30`, `1,893/1,893`; Darimi `20/20`, `3,565/3,565`), `0` still unmatched, `0` chain diffs in IK and Darimi.
- **`672 / 701` (`95.9%`)** are short **`N - قال الأعظمي/الألباني: إسناده ...` editorial grading units** (`START_RE` parses each as its own unit; `line0` is `25–26` letters), plus `26` short hadiths (`line0 < 90`) and `3` other.
- Because `line0 < 90`, `body[:90]` reads into `lines[1:]`, which genuinely changed on all `701/701` when page sorting moved long headings (`>86`), `جماع أبواب`, and `كتاب` lines behind different units (`651` heading-only diffs, `30` heading + other, `20` non-heading).
- Same cause in Muwatta (`20` short `N - كتاب` fake units + `9` short hadiths + `1` other) and Darimi (`13` short `N - (و)من كتاب` fake units + `7` short `بمثله` hadiths).
- True `body`-diff totals under `trial.py`: Muwatta **`180`** (`150+30`), Darimi **`1,141`** (`1,121+20`), Ibn Khuzayma **`1,617`** (`916+701`).

---

## 5. Acceptance Checks & Limits for the Build

### Required checks
1. **Unit & chain invariance (hard gate):** exact `1,893` / `3,565` / `4,559` units; `seq`, `num`, `chains`, `balagha`, `an_subject` byte-identical on all 3 books (`0` chain diffs, `0` unit-score diffs). Stdlib-only, CR/LF == LF deterministic, raw texts untouched.
2. **Heading-strip precision:**
   - Strip only from `lines[1:]` (never line 0).
   - Match harakat-stripped standalone heading lines: `باب`, `بَابٌ`, `باب:`, `كتاب`, `جماع أبواب`, `أبواب`, `فصل`, `هذا باب` (no 86-char cap; include optional `[N] - (و)من`).
   - Refuse stripping any line containing an embedded numbered hadith (`[٠-٩\d]+\s*-\s*` after char 5).
   - Hand-audit: all `4` Muwatta `باب ... قال مالك/يحيى` single-line chapters (`seq=1831, 1848, 1849, 1869`, confirm each belongs to a later chapter, not the preceding unit's matn), `20` random stripped lines per book (author seed), and `15` IK stripped lines `>= 250` chars (`0` real matn lines stripped).
   - Verify `ibn_khuzayma seq=4559` shrinks `177,073 -> ~10,471` (`703` dumped headings removed) and `0` standalone heading lines remain in `lines[1:]` across all 3 books.
3. **Narrow canonical rebuild & zero-regression parity:**
   - Rebuild only `a2_labels`, `eleven_books_clusters_stem`, `item7_cluster_units`, `eleven_books_clusters_fused`.
   - Zero diffs on `six_books_fused_v69`, `musnad_ahmad_scored_v11`, `item6_books_fused_v9` (note: do not rerun `item6_fusion9` unless explicitly flipping chainless `ibn_khuzayma seq=4559` `sludge: True->False`, which changes `0` scores), `tahdhib_core_columns_v10`, `report_layer_intervals_v10`.
   - Zero A2 label diffs on the other 8 books; hand-audit **every** A2 label flip on the 3 books (expect `~4`).
   - `cluster_fuse`: `0` new negative gains (`<= 5` total), net clusters `>= +25`, net fused clusters `>= +20`; hand-audit **all** lost 3-book pairs (log `ik seq=476` `_CHAIN_RE9` quirk to backlog) + `20` random gained 3-book pairs.
   - All frozen goldens & benchmarks hold: `golden_item6_dev` (`100/100`), `golden_item6_acceptance` (`100/100`), blind A2 acceptance (`59/83`, `57/58`, `42/42` — reviewer runs), Tirmidhi (`ρ 0.288`, `AUC 0.710`), Daraqutni (`79/92`, gate `>= 74/92`), ʿIlal (`39/73/52`, `51/88`).
4. **If optional read-only `section` sidecar is also built:**
   - Sort pieces strictly by `(vol, page)` preserving in-page order; **never** run `page_order_hibban.py`.
   - Mark `certain` ONLY on the 3 proven cases (`0`-heading page after `باب`, combined piece, Muwatta `num == 1` -> first `باب`); mark all else `uncertain` with candidate list. Never use lexical matching. Hand-audit `20` `certain` rows per book (`0` wrong).
5. **Update `collaboration/decisions/134-section-labels.md`:** correct the `5` factual defects from Section 1 and the `701`-unit explanation from Section 4.

### Explicit limits (out of scope)
- Do **not** run `page_order_hibban.py` or reorder `seq` on these 3 books.
- Do **not** touch `a2_classify3.py`, `cluster_stem`'s `matn_of_v2` / `_CHAIN_RE9`, `fusion_v49e19.py`, or `ibn_hibban`.
- Do **not** merge/drop `قال الأعظمي` or `N - كتاب` units (keep unit counts `1,893 / 3,565 / 4,559` fixed).
- Do **not** re-attach the `108 / 61 / 73` unnumbered `other` pieces in this decision.

STATUS: DONE
