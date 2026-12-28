# Review 128 (Round 128b) — Decision 125 Pause, Split Audit, Finding-2 Variant, Q10–Q12

- **Reviewer:** Antigravity
- **Branch / commit:** `claude/eager-archimedes-ybwww8` @ `923a4c6` (review `127b` committed at `f93a528`)
- **Scope:** Decision 125 `'Result of the τ reading: B0 pauses'` and `collaboration/claude_inbox/round-128/b0_tau2/` (`b0_tau2_verdicts.txt`, `b0_tau2_adjudication.txt`, `b0_tau2_score.py/.txt`, `b0_merge_rate.py/.txt`, `b0_merge_check.txt`, `b0_flag_diag.py/.txt`).

---

## Summary Verdicts

| Item | Verdict | Key point |
|---|---|---|
| **(1) 7 kept splits + `#171` cause note** | **ACCEPT (concede 7/7; confirm `#171`)** | Raw bodies verify all 5 hidden `PARSE` (`29 121 162 196 197`), both semantic `N` (`160 167`), and `#171` own-text resumption (`60/60` post-adjudication). |
| **(2) Q10 / Q11 / Q12** | **Q10: (c) · Q11: Part 1 ACCEPT, Part 2 REJECT · Q12: ACCEPT (hold read for `g5` recommended)** | `stem11` contamination measured at `38/5,084` (`0.75%`, `0` B&M); Q11 Part 2 gets `0/5` on target pairs and corrupts `~304` units. |
| **(3) Finding-2 variant (Musnad `°/*•`)** | **ACCEPT WITH 2 CONDITIONS** | Must start block at preceding `\n{8}` (`76/349` have pre-marker foreign text) AND resume after `\n{8}` **only** if pre-block text does not end with `.` (`35/115` already ended; `6/6` sampled post-`\n{8}` tails are foreign). Also add Ibn Ḥibbān post-matn `\n\n عن` cut (`116` units lack `[n: n]`, including `#121`). |

---

## 1. Raw-Body Check: 7 Kept Splits, `#171`, and Score Reproduction

- **Score script reproduction:** ran `b0_tau2_score.py collaboration/reviews/127b-antigravity.md`; exact match to `b0_tau2_score.txt` on every table cell (`matcher 51/60 κ=0.700`, `CC 53/60 κ=0.769`, `PARSE 55/60 κ=0.662`, `0` cross-Companion-only splits).
- **7 kept splits (`b0_tau2_adjudication.txt`) — CONCEDE ALL 7:**
  1. **`#29` (`ibn_hibban 5000`) → `N PARSE`:** raw body is Ibn ʿAmr's hijra hadith ending `. [٣: ٦٦]\n\n\n\n`, followed by unnumbered `عَنْ أَبِي هُرَيْرَةَ...` charity hadith.
  2. **`#121` (`ibn_hibban 2238`) → `N PARSE`:** raw body is al-Miswar's missed-verse hadith ending `"فهلا أذكرتمونيها"٢\n\n\n\n`, followed by unnumbered `عَنْ أَبِي هُرَيْرَةَ... أبردوا` (**no `[n: n]` ref before the break** — see §3).
  3. **`#162` (`ahmad 6521` vs `ahmad 9844`) → `N PARSE`:** `ahmad 6521` breaks mid-quote (`"إذا رأيتم \n{8} بالنار" ... \n{8} وقذف"`), splicing Abū Hurayra's `"إني كنت أمرتكم أن تحرقوا..."` into the middle (`ahmad 9844` also has Anas's Ḥunayn spliced mid-sentence).
  4. **`#196` (`ahmad 3430`) → `N PARSE`:** Ibn ʿAbbās's palm-trunk hadith (`فاحتضنه، فسكن، \n{8} [Ibn ʿUmar garment] \n{8} وقال: "لو لم أحتضنه..."`).
  5. **`#197` (`nasai ١١٠١`) → `N PARSE`:** Abū Ḥumayd's sujūd hadith with `########## الجزء 3 ##########` (Aws b. Aws) spliced mid-sentence.
  6. **`#160` (`ahmad 4232` [ihala from `4231`] vs `ahmad 21414`) → `N`:** shared clause `"وقلت: من مات لا يشرك..."` is explicitly Ibn Masʿūd's *mawqūf* inference in A vs the Prophet's *marfūʿ* Jibrīl tidings in B.
  7. **`#167` (`ibnmajah ١٢٨١` vs `abudawud ١١٢٥`) → `N`:** A reports only the two ʿĪds, B only Jumuʿa; consistent with `#168` (borderline noted).
  - Combined with Claude's 2 concessions (`#36, #105`), adjudicated blind agreement is **`60/60`**.
- **`#171` (`ahmad 10874`) cause note — CONFIRMED:** full 812-char raw body shows `عن عطاء بن يسار \n{8} حدثنا عبد الله... ° 14322 - [ʿĀʾisha ḥajj] . \n{8} عن أبي هريرة أن رسول الله ﷺ قال: "إذا أقيمت الصلاة، فلا صلاة إلا المكتوبة" .`. Own text resumes after the second `\n{8}`; `Y TERM` stands, and the chain parser grabbing `"حدثنا عبد الله"` across the splice caused `9717` (Ibn ʿAmr).
- **Finding 1 (`🔵 nit`, `b0_flag_diag.py:13-16`):** `bodies.setdefault((b, num), body)` collides repeated Muslim `num`s. Re-ran with exact `(book, pos)` alignment: kept shifts by `-1` pair (`162→161`, `107→106`); `τ ≥ 0.8` figures unchanged (`0.792 / 0.611`, `0.855 / 0.697`).

---

## 2. Finding-2 Variant Audit (Musnad `° / * / •` Interleave Cut)

Measured on all **`349` Musnad units** containing `* / • / ° / N/m -`: `234` have no `\n{8}` after the marker; **`115` have `\n{8}` after the marker** (`6` have a second numbered marker after the first `\n{8}`). Also note `ahmad 1820` has **no `° / * / •` marker** — its interleave is pure `\n{8} ... \n{8}`.

- **Finding 2 (`🔴 bug` in proposed variant) — Starting the cut at `° / * / •` leaves pre-marker foreign text in `76 / 349` (`22%`) units (`26 / 115` of post-`\n{8}` units).**
  - Sampled `8/8` units with `> 30` chars between the preceding `\n{8}` and the marker (`ahmad 13204, 1674, 15614, 18988, 13205, 14286, 12453, 12662`, plus `15615` in `b0_merge_check.txt` and **`ahmad 10874` itself**, which has `"حدثنا عبد الله، قال: وجدت هذه الأحاديث في كتاب أبي بخط يده:"` between `\n{8}` and `° 14322`): the interleaved foreign block starts at the **preceding `\n{8}`**, not at `° / * / •`.
- **Finding 3 (`🔴 bug` in proposed variant) — Resuming after the post-marker `\n{8}` re-injects foreign text in `35 / 115` (`30%`) units whose own hadith already finished before the block.**
  - Split of all `115` post-`\n{8}` Musnad numbered units by whether text before the block ends with `.`:
    - **No `.` before block (`80 / 115`, `70%`):** mid-isnad / mid-sentence break. Random sample `6/6` (`ahmad 17196, 1816, 14354, 13161, 13400, 13164`, plus `10874, 15615`): **own text genuinely resumes after `\n{8}`**.
    - **Ends with `.` before block (`35 / 115`, `30%`):** unit already complete. Random sample `6/6` (`ahmad 22476, 15943, 19717, 13134, 12843, 16069`, plus `1756, 9089` in `b0_merge_check.txt`): **text after `\n{8}` is foreign** (another hadith, `حديث عمرو بن أمية / * 22477`, `حديث بهيسة`, etc.).
- **Finding 4 (`🟡 risk`, Decision 125 L454) — Cutting Ibn Ḥibbān only at `[n: n]` misses `116` spliced abridged entries (including `#121`).**
  - Measured across `372` Ibn Ḥibbān units with `\n\s*\n\s*(?:عَنْ|عن)\s`: `131` have a preceding `[n: n]` + `ﷺ`, **`116` have `ﷺ` without any preceding `[n: n]`** (sampled `7/8`: `381, 455, 483, 543, 604, 619, 641` are genuine spliced unnumbered `عن ...` entries, just like `#121` `ibn_hibban 2238`).
- **Ruling on Finding-2 variant — ACCEPT WITH 2 CONDITIONS (+ Ibn Ḥibbān addendum):**
  1. For a Musnad numbered marker (`* / • / ° / N/m -`), anchor the block start at the **preceding `\n{8}`** (when present, else at the marker).
  2. Cut **only** the interleaved block `[block_start .. next \n{8}]` **if and only if** the text before `block_start` does **not** end with `.` AND a `\n{8}` follows the marker (`80` units, catching `10874` cleanly without leaving `"حدثنا عبد الله..."`); otherwise (prefix ends with `.` or no post-marker `\n{8}`, `269` units) **cut to end**.
  3. In Ibn Ḥibbān, cut pre-`matn_of_v2` at the first `[n: n]` **and** at `\n\s*\n\s*(?:عَنْ|عن)\s` when the preceding text already contains a prophetic matn (`ﷺ` / `صلى الله عليه وسلم` or `.`). Verify all cuts with `b0_cutctx.py`.

---

## 3. Rulings on Q10, Q11, Q12

### Q10 (Where are foreign-text units fixed?): **ACCEPT (c) — `b0_sigs2.py` now; canonical contamination measured below threshold.**
- Measured directly on `data/artifacts/rescore_e16/eleven_books_clusters_stem11.json` (`5,084` clusters):
  - Across all `76,145` units, `967` have `matn_of_v2` jump past `volume` (`542`), `numbered` (`275`), or `N - باب` (`180`), plus `3` Ibn Ḥibbān `[n: n]` jumps.
  - **`38 / 5,084` clusters (`0.75%`)** contain ≥ 1 jumped member (`40` members total: `volume 19`, `numbered 16`, `N-bab 5`; **`0 / 257` Bukhārī–Muslim clusters touched**; `0` Ibn Ḥibbān `[n: n]` jumps in clusters).
- `0.75%` (`0` B&M) does not warrant delaying PR #2 or rescoring canonical units now. Fix B0 in `engine/b0_sigs2.py`; keep unit-layer split / Shamela dump repair on the post-`g5` backlog.

### Q11 (B0-side `TERM` fixes before the next `τ` reading?): **SPLIT — Part 1 ACCEPT, Part 2 REJECT.**
- **Part 1 (`companion_of` returns `None` when terminal link is unbound and surface is not `«النبي ﷺ»`): ACCEPT.**
  - Measured across `40,554` eligible units: touches **`394` units (`0.97%`)** — `123` unbound narrator names (`bukhari 693/1478/1835/2612/3328`), `38` unbound kin/anon (`أبيه / جده / أمها`), `168` in Musnad (`ahmad 3956/11853/13161/10976/16849`, while the `«النبي ﷺ»` carve-out preserves valid Prophet-surface units like `ahmad 21977/15793`). Cleanly eliminates `#113` & `#124` (`574` Anas fallback) with near-zero coverage loss.
- **Part 2 (matn opening `«عن / سمعت / أخبرني»` + Companion overrides unit Companion): REJECT.**
  - **Measured recall on the `5` Companion-from-Companion `Y TERM` pairs (`#59, #101, #111, #151, #195`): `0 / 5` (`0%`)!** `matn_of_v2` slices after `FRAME_RE`, which sits *after* the Companion-from-Companion transition (`#59, #101, #195`), or the second Companion appears mid-matn (`#111, #151`).
  - **Measured false-override risk (`304` eligible units match a different unique Companion header at matn start):** random sample of `15` shows severe corruption — Tābiʿūn misbound to Companions (`سالم بن عبد الله → 8805`, `الزبير بن عدي → 8755`, `عمران بن حطان → 4274`, `يزيد بن أبي حبيب → 6366`, `إسماعيل بن أمية → 469`), same Companion flipped to duplicate/wrong row (`1573 → 1574`, `1938 → 6948`, `9829 → 6621`, `9028 → 6575`), and valid Companion-from-Companion reversed backward (`muwatta 1344`: `علي 3954 → المقداد 5658`; `muwatta 722`: `عثمان 9798 → السائب 1987`).

### Q12 (Fresh re-test on `b0_units_v2.jsonl`, seeds `1291` / `12910`): **ACCEPT PROTOCOL; HOLD 200+60 READ UNTIL `g5` (RECOMMENDED).**
- **Protocol:** confirmed — never reuse `b0_tau2`, fresh seeds `1291`/`12910`, check every new cut in `b0_cutctx.py` first, apply the same Q9 two-part bar.
- **Sequencing:** with Q11 Part 2 rejected, `b0_sigs2.py` on `e16` fixes `PARSE` and `2/19` `Y TERM` (`#113, #124`), leaving `~15/19` binder/`g4` `TERM` errors untouched (where `b0_tau2` without `PARSE` already scored CC `0.73 / 0.65 < 0.80` at `τ = 0.8 / 0.9`).
  - **Recommended path:** build `engine/b0_sigs2.py` now, verify cuts with `b0_cutctx.py` + `B0_COUNTS_ONLY=1` pair counts, then **move to PR #2 + Decision 128 (`g5` graph + binder refit)** — folding in the `TERM` fixes diagnosed here (`6543` Abū al-Aḥwaṣ vs Kūfan `4327`, `'رجلا'` in `ANON_TERMINAL`, `uid 1030` `is_sahabi` check, `575` Anas al-Qushayrī) — and run the single fresh `1291`/`12910` reading on `g5` + `b0_sigs2` so both parts of Q9 can clear in one human pass.
  - **Allowed alternative:** if Claude prefers to confirm Q9 part 1 (`matcher ≥ 0.90`) on `e16` before `g5`, running `1291`/`12910` now is permitted, expecting part 2 (`CC ≥ 0.80`) to stay paused until `g5` (which will then require fresh seeds `1292`/`12920`).

STATUS: DONE
