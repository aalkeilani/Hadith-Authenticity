# Review 142 — Decision 132: page order of Ibn Hibban

Reviewed: `claude/132-page-order` @ `5c03085` (base `a77b5ad`)
Reviewer: Antigravity
Decision: `collaboration/decisions/132-page-order-ibn-hibban.md`
Brief: `collaboration/claude_inbox/round-142/BRIEF.md`
Build checked: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\b132` (read only)
Scratch: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev142` (zero tracked files changed; no permission blocked any check)

## Verdict

**PROMOTE.**

Core rule is sound and clean. Zero new wrong joins in 40/40 sampled joins (seed `14201`), 6/6 special pages right, 25/25 sampled changed chains right (seed `14202`), 42/42 lost scores honest, 18/18 rises right, zero false clusters, all Decision 132 table counts verified exact on `b132`, and acceptance goldens show zero real regressions.

Fold three bounded fixes into the promotion PR (no redesign):

1. **Rebuild `a2_labels` at promotion (`build_132.py` skipped `a2_run6.py`).** Running `a2_run6.py` on `b132` shifts **809** Ibn Hibban A2 labels and adds **+2** rows (`73,136 -> 73,138`; `MARFU_MUSNAD +632`, `UNRESOLVED −603`; `0` diffs on other 10 books). `b132/a2_labels_v6.jsonl` is stale canonical with old `seq`s.
2. **Fix bare `\r` in `engine/page_order_hibban.py:53`.** `data/texts/ibn_hibban_raw.txt` has **15,232** bare `\r` bytes (`0` `\r\n`). CLI universal newlines hides it (`2a9fb3226ce4c998` byte-exact), but direct `order(raw_bytes.decode())` leaves bare `\r` and breaks `HEADED` on `7/481` (`3205`/`3206`, `cut_then_opening 149 -> 145`). Fix: `.replace('\r\n', '\n').replace('\r', '\n')`. Zero change to CLI output.
3. **Fix Decision 132 text (`collaboration/decisions/132-page-order-ibn-hibban.md`).**
   - 9-case split (`5c03085`): of the `4` non-comma cases, only **2** lack their end in the export (`1764` on `5/61->5/62`, `7414` on `16/429->16/431`). The other **2** have their ends on the next page behind a same-page duplicate (`6847` on `15/260 -> 15/261`, `6870` on `15/287 -> 15/288`).
   - Rule 3 wording: `«ذكرالإخبار»` (`5/505`) matches `OPENS` (`ذكر(?=[\s٠-٩]|ال)`), not `HEADED`. Only **4** pages reach `len(carry) > 1` (`1/151`, `1/166`, `7/481`, `10/149`), and `HEADED` fires on **2** (`7/481`, `10/149`).
   - Costs additions: `4` un-rescued multi-opening pages (`5/135`, `10/491`, `14/14`, `15/260`; `6847` and `6146` stay truncated), `5` exposed parser `أنّ`-subject leaks + `2` mubham in the `42` lost scores, `809` A2 label shifts, `3` opening units (`seq 1–3`) inheriting last TOC `باب` (down from `48` in raw), and `118` header words = `[ء-ي]+` fragments (`116` whitespace words, `106` harakat-stripped Arabic words).

Optional backlog (non-blocking): on `5/135`, `10/491`, `15/260`, a cut earlier opening piece precedes a complete opening piece on the same page while `p+1` carries on (pre-existing export order; moving a cut opening last rescues `6847` and fixes `1828`/`4634` matns without reading hadith numbers).

---

## 1. Rule Structure Audit (BRIEF item 1) — PASS

Read `engine/page_order_hibban.py` (92 lines) line by line.
- Pure structure: volume/page marks (`MARK`), letter presence (`LETTER`), opening pattern (`OPENS` / `HEADED`), line-end punctuation (`ENDS` / `BROKEN`).
- Zero hadith numbers read or compared (`[٠-٩\d]+` only tests structural opening syntax).
- Zero text edited inside kept pieces. Every kept piece `(v, p, t)` transfers verbatim.
- Zero fitted constants or benchmark tuning.
- Volume marks written only at volume changes (`5,038` raw switches -> `15` ordered switches across vols `1..16`). Zero real hadiths cross a volume boundary (`14` carried-classified pieces at vol boundaries are all `المجلد N` volume-start headers, cleanly separated by `########## الجزء N ##########`).
- `1` piece has `صفحة None` -> page `0` (book title card in vol `1`), followed cleanly by `1/95`.

---

## 2. Own Ordering, Determinism & Word Loss (BRIEF item 2) — PASS WITH 1 API BUG

Ran `engine/page_order_hibban.py` independently on `data/texts/ibn_hibban_raw.txt` (`11,620,725` B: `0` `\r\n`, `15,232` bare `\r`, `48,796` `\n`).
- **CLI parity:** fresh CLI output matches `b132/ibn_hibban_ordered.txt` byte-exact (`SHA256[:16] = 2a9fb3226ce4c998`).
- **CLI determinism (LF vs CR/LF vs raw):** all three produce identical `2a9fb3226ce4c998`. `parse_ibn_hibban.parse(ord_lf, True) == parse(ord_crlf, True) == b132/item6_units_ibn_hibban_prod.jsonl` exact (`7,699` units). `parse(raw, True) == data/units/item6_units_ibn_hibban_prod.jsonl` exact (`7,699` units).
- **API bare-`\r` defect (Fix 2):** `order()` line 53 calls `txt.replace('\r\n', '\n')` without `.replace('\r', '\n')`. Calling `order(open(..., 'rb').read().decode('utf-8'))` produces `ce83c28751a03eca` (`cut_then_opening 145` vs `149`), breaking `HEADED` on `7/481` (`3205`/`3206`).
- **Piece & word conservation:** `11,223` printed pieces = `10,248` kept + `975` dropped (`no_letters`). Exact `(v, p, t)` multiset of ordered output == `10,248` kept pieces (`2` exact duplicate pieces on `5/135` and `5/568` both kept as stated).
- **Dropped `no_letters` (`975` pieces):** only `.` (`32,219`), `*` (`9`, on `10/123`, `11/181`, `12/435`), and `٠` (`146`, dot-substitute zeros on `12/131–133`); `0` letters.
- **Words lost = title header only:** whitespace tokens lost beyond `975` no-letter pieces = exact preamble before `الجزء 1` (`116` whitespace words; `118` raw `[ء-ي]+` fragments; `106` harakat-stripped `[ء-ي]+` words; `0` extra lost, `0` added).

---

## 3. Joins, `5/501`, Multi-Carry & Multi-Opening Pages (BRIEF item 3) — PASS (4 PRE-EXISTING MULTI-OPENINGS LOGGED)

- **Own random sample (seed `14201`, `n=40` of `3,843` carried pieces):** **40/40 (100%) right** (`38` exact continuations of the prior hadith/commentary, `2` clean volume/chapter starts `J03 3/5`, `J18 7/476` sitting alone on their page). Zero wrong joins.
- **`5/501` (sole Rule 4 page):** **RIGHT.** `5/500` ends cleanly; `5/501` opens hadith `2127` (`...عن أوس بن ضمعج،`), carried piece is `عن أبي مسعود الأنصاري... "يؤم القوم أقرؤهم..."`; `5/502` carries nothing. Putting `opens + carry` completes `2127`. Checked sole other near-miss (`12/54`, `not before_cut` & `not goes_on` & `cut` but not `broken`): carry `الشك من أحمد` belongs to `12/53` (`الطبيخ أو البطيخ`), so Rule 4 rightly refused it.
- **Multi-carry / misprint pages (`5/505`, `7/481`, `10/149`, `1/151`, `1/166`):** **5/5 right.**
  - `5/505`: `ذكرالإخبار` (`2133`) matched directly by `OPENS` (1 carry only); `5/504` (`2132`) gets its carry `عن أبي سعيد الخدري...`, then `2133` opens cleanly.
  - `7/481`: `HEADED` rescues `كر وصف القدر... ٣٢٠٦`; `7/480` (`3205`) gets its Abu Hatim commentary carry, then `3206` opens.
  - `10/149`: `HEADED` rescues duplicate `عتق العبد... ٤٣١١`; `10/148` (`4310`) gets its carry `حدثنا ابن وهب...`, then duplicate `4311` opens (both raw and ordered emit 2 copies of `4311`).
  - `1/151`, `1/166`: front-matter introduction pages, `2` carries each (`HEADED` does not fire), kept in printed order; both read on cleanly from `1/150` and `1/165`.
- **Gap carries (`73` total):** `61/73` cross footnote-only dot pages; `12/73` cross pages absent from `ibn_hibban_raw.txt` (`1/0->1/95`, `2/17,59,66,80,217,272,276,280,291`, `10/100`, `13/303`).
- **Whole-corpus multi-opening audit (`2,230` multi-piece pages; `95` 3-piece):** **4 pages** have an earlier opening piece that continues onto `p+1` followed on the same page by a complete opening piece (all 4 pre-existing in raw; `0` newly broken, `0` false clusters):
  - `15/260 -> 15/261`: `[6846, 6847 (cut «حدثنا عثمان بن»), 6846 (dup)]`. `15/261` (`أبي شيبة...`) attaches to dup `6846`; `6847` stays truncated at 2 names (`0.3576`).
  - `14/14 -> 14/15`: `[6146 (cut «عن أبي عثمان (٢) .»), 6143]`. `14/15` (`عن سلمان...`) attaches to `6143`; `6146` stays truncated at `أبو عثمان` (`0.1287`).
  - `5/135 -> 5/136`: `[1827, 1828 (cut «في الركعتين»), 1827 (dup)]`. `5/136` (`الأوليين...`) attaches to dup `1827` (matn only; chains unaffected).
  - `10/491 -> 10/492`: `[4634 (cut «حرمة نساء»), 4633]`. `10/492` (`المجاهدين...`) attaches to `4633` (matn only; chains unaffected).
- **All `12` `broken_then_opening` cases:** `5` stray commas after finished text (`5/27`, `5/436`, `8/228`, `8/263`, `15/52`); `3` colons (`5/417`, `15/324` `[٣:`, `15/467` `[٣:`); `2` truly missing ends in raw (`1764` at `5/61->5/62`, `7414` at `16/429->16/431` where `16/430` absent); `2` blocked by same-page duplicates (`6847` at `15/260`, `6870` at `15/287`).

---

## 4. Changed Chains (BRIEF item 4) — PASS

- **Own random sample (seed `14202`, `n=25` of `715`):** **25/25 (100%) right text, right men, right order.** Zero chains run into matn or another hadith (`C15` `2929` shows a minor pre-existing hamza dedup quirk `ابراهيم السكسكي / إبراهيم السكسكي` in `parse_ibn_hibban.py`, not page order).
- **2 equal-length changed chains (`715 = 713 longer + 0 shorter + 2 equal`):** both right. `118` replaces foreign-page `عائشة` with true `عثمان` (`0.0591 -> 0.1103`). `7149` completes mid-name `خزيمة بن ثابت بن` to `خزيمة بن ثابت بن خزيمة بن ثابت` (`0.1025 -> 0.1420`).
- **Whole-715 programmatic scan:** `0` chains >= 12 links; `6` names > 45 chars (all genuine full nasabs/places); `0` chains running into another hadith; `5` pre-existing parser `أنّ`-subject leaks found among the `42` lost scores (below, all `None` in binder).
- **4 former >20k sludge units (`50`, `6143`, `6846`, `3`):** all 4 cleared (`len` drops from `79k–175k` to `68–1,014` chars; `6143` gains valid score `0.1271`).

---

## 5. All 42 Lost Scores (BRIEF item 5) — PASS

Read all **42/42** lost scores against ordered text and `fusion_v49e18` bindings. **42/42 (100%) honest losses** on right page-order continuations (`0/42` caused by wrong order). Every old score rested on a chain cut mid-isnad (15 were 2-link stubs scoring `0.259–0.803`). Exact partition:
- **19/42 unbound kin terms** (pre-existing binder gap): `14` `أبيه` (`1036, 2081, 2229, 2375, 2791, 3185, 3390, 4617, 5574, 6008, 6053, 6520, 7226, 7262`), `2` `عمه` (`1814, 4403`), `1` `عمه + أبيه` (`1601`), `1` `عمته` (`2217`), `1` `جده` (`287`).
- **16/42 unbound named narrators** (real narrator restored, unbound in `e18`): `3` `عبد الله بن بحينة الأسدي` (`1938, 1939, 2678`) + `13` distinct (`81, 748, 1777, 2643, 2768, 3404, 3720, 4399, 4619, 5230, 5600, 7210, 7432`).
- **7/42 pre-existing parser `أنّ`-subject / mubham terminals** (exposed by restored matn opening; all `None` in binder): `5` story subjects (`2951` `الطاعون`, `4488` `هيت`, `5869` `أبو بكر دخل`, `6568` `ضماد`, `7185` `أم سليم خرجت`) + `2` mubham (`2405` `رجل من بني الدئل`, `7353` `رجل`).

---

## 6. All 18 Rises (BRIEF item 6) — PASS

Read all **18/18** rises against old/new text and `fusion_v49e18` bindings. **18/18 (100%) right page-order continuations.** Exact mechanical breakdown:
- **3/18 parallel route unlocked (`n_chains 1 -> 2`):** `4456` (`+0.0856`), `1507` (`+0.0502`), `1631` (`+0.0432`) — restoring the next link after the page break lets `conj_valid` split the second co-narrator.
- **12/18 DP context fix on penultimate narrator after restoring Companion:** `6` `أبو الزبير + جابر` (`5270, 7012, 2087, 5930, 4960, 3096`: pointer `6813` -> backbone `5189`, also fixing `أيوب` in `5270` and `ابن خثيم` in `7012`); `2` `أبو الزناد -> الأعرج + أبو هريرة` (`3138, 5687`: `5949/955` -> `2847/9128`); `1` `الشعبي + أبو هريرة` (`5233`: pointer `7080` -> `2667`); `1` `عمرو بن مالك الجنبي + فضالة` (`4862`: `10621` -> `4235`); `1` `سليمان الشيباني + ابن أبي أوفى` (`5402`: fragment `2296` -> `2250`); `1` `عبد الله بن عبد الرحمن بن رافع + جابر` (`5203`: DP shift `3641 -> 3034`, pre-existing binder mismatch).
- **1/18 foreign-page replacement:** `118` (`+0.0513`: foreign `عائشة` -> true `عثمان`, snapping `أبو عبد الرحمن السلمي` from `3482` to `2822`).
- **2/18 mid-name completion DP shift:** `7149` (`+0.0396`: `1573 -> 9177`), `3246` (`+0.0085`: completes `محمد بن عثمان... وأبوه عثمان`; parser splits 2 routes and drops the first on `None`, pre-existing parser quirk).

---

## 7. `measure_132.py`, Build `b132` Integrity & A2 Gap (BRIEF item 7) — PASS WITH A2 PROMOTION REQUIREMENT

- **Staging parity:** all `38/38` staged canonical, artifact, unit, and engine script files in `b132` match repo byte-exact (`0` mismatches). All `6/6` `*.err` logs are `0` B.
- **Other books unchanged:** `muwatta`, `darimi`, `ibn_khuzayma` in `b132/item6_books_fused_v8.json` are exact-equal to `data/canonical/item6_books_fused_v8.json`.
- **Every Decision 132 figure verified exact:** `7,699 / 7,699` units (`0` unmatched); `4,428` body changed; `715` chains changed (`713` longer, `0` shorter, `2` equal); sludge `4 -> 0`; scored `6,416 -> 6,450 (+76 / -42)`; gained breakdown `55` old len-1 + `20` old `None` + `1` former sludge; scores changed `549` (`531` down, `18` up, `202` by `> 0.1`, `0` without chain change); changed `> 0.5` `58 -> 2`; median `0.1334 -> 0.1272`; clusters `5,809 -> 5,900`, fused `4,881 -> 4,960`, negative gain `3 -> 3` (identical clusters `46127, 65920, 47065`, none involving Ibn Hibban); Item D `62,637 -> 62,671` (`+34`, `gate_bad 0`); Item G `7,557 -> 7,557` (`500` IH changed, `0` non-IH changed, Tirmidhi AUC fused `0.710 -> 0.710`, `|S50 - fused|` med `0.0149`, width med `0.109`).
- **Missing stage in `build_132.py` (Fix 1):** `build_132.py` copied `data/canonical/a2_labels_v6.jsonl` unchanged instead of running `a2_run6.py`. Ran `a2_run6.py` in `rev142/stage_a2/` on `b132`: total rows `73,136 -> 73,138` (`ibn_hibban 7,382 -> 7,384`); **809** Ibn Hibban labels shift (`MARFU_MUSNAD 4,787 -> 5,419 (+632)`, `UNRESOLVED 2,427 -> 1,824 (−603)`, `MAQTU 52 -> 17 (−35)`, `MARFU_HUKMAN 43 -> 56 (+13)`, `MARFU_MURSAL 14 -> 11 (−3)`, `MAWQUF 59 -> 57 (−2)`); `0` diffs on the other 10 books. Promotion must rebuild `a2_labels`.

---

## 8. Acceptance Goldens (BRIEF item 8 — numbers only, no labels) — PASS

Matched old and new Ibn Hibban units by `(num, first_line, occ)` to account for `seq` shifts.

- **`golden/golden_item6_acceptance.jsonl` (Ibn Hibban `25` rows, identical on `split_undashed=False` and `True`):**
  - `matched 25/25 | exact 20 -> 19 | chains 23 -> 22 | section 22 -> 22 | balagha 25 -> 25 | body_diff 10 | ch_diff 1 | sec_diff 0`.
  - The single chain diff extends a formerly page-broken truncated chain from `7` to `8` links (old golden was labelled on the broken raw text).
- **`golden/golden_item6_dev.jsonl` (Ibn Hibban `25` rows, identical on `split_undashed=False` and `True`):**
  - `matched 25/25 | exact 25 -> 23 | chains 25 -> 24 | section 25 -> 24 | balagha 25 -> 25 | body_diff 17 | ch_diff 1 | sec_diff 1`.
  - The `1` chain diff extends a formerly page-broken truncated chain from `5` to `6` links; the `1` section diff is `seq 2` (opening unit inheriting the last TOC `باب`, part of `100` section shifts where `48` TOC-polluted raw units drop to `3`).
- **`golden/golden_terminal_pairs.jsonl` (`50` total, `21` Ibn Hibban):**
  - `5/21` Ibn Hibban chains extend past the formerly truncated terminal (`4/5` retain identical `gold_uid` at the interior position, `1/5` shifts at the interior position, `0` non-extended diffs).
- **`golden/golden_a2_labels.jsonl` (`91` total, `22` Ibn Hibban, on `rev142` `a2_run6` build):**
  - All 4 books: `matched 83/91 | exact 59/83 -> 59/83 | both-decided 55/56 -> 57/58 | headline 51/51 -> 53/53`.
  - Ibn Hibban (`22` rows): `4` shifts (all `UNRESOLVED -> decided`): `2` wins on gold-decided rows, `2` previously `UNRESOLVED` gold rows now decided, `0` regressions on gold-decided rows.

---

## 9. Docstrings & Decision Text (BRIEF item 9) — PASS WITH FIXES ABOVE

- `engine/page_order_hibban.py` docstring: accurate on rule, inputs, outputs, and CLI determinism; update code line 53 for bare `\r` (Fix 2) so API matches docstring.
- `collaboration/claude_inbox/round-142/build_132.py` and `measure_132.py` docstrings: accurate for what they run; note `build_132.py` omits `a2_run6.py` (Fix 1).
- `collaboration/decisions/132-page-order-ibn-hibban.md`: all table measurements exact; fix the `9`-case split (`5` stray commas, `2` truly missing ends, `2` behind same-page duplicates), `HEADED` count (`2` pages, not `3`), and add the `Costs` items listed in Fix 3 before/with promotion.

STATUS: DONE
