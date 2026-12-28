# Review of Round F1b (Antigravity, second reader)

- **Branch / commit:** `claude/eager-archimedes-ybwww8`, commit `329ba38` (diff vs `2dd9d9a`)
- **Reviewed files:** `collaboration/claude_inbox/round-F1b/parse_tayalisi.py`, `parse_humaydi.py`, `item6_roundF1b_report.md`, `item6_roundF1b_changes.jsonl`, `engine/f1_gate.py`, `docs/design-record/GOAL.md` (round 117)

---

## 1. Gate Measurements (Acceptance + Dev, F1 vs F1b)

Run with `PYTHONIOENCODING=utf-8` using `engine/f1_gate.py`:

| Set | F1 (baseline) | F1b | Delta |
|---|---:|---:|---|
| Tayalisi dev (25) | 23/25 | **25/25** | +2 (T1, T2) |
| Humaydi dev (25 + 3 traps) | 25/28 | **28/28** | +3 (H1, H4, H5) |
| **Dev total (53)** | **48/53** | **53/53** | **+5** |
| Tayalisi acceptance (25) | 17/25 | **18/25** | +1 (fixed T22) |
| Humaydi acceptance (25 + 2 traps) | 20/27 | **20/27** | **0 net** (fixed H160, **regressed H150**) |
| **Acceptance total (52)** | **37/52** | **38/52** | **+1 net** (+2 fixes, −1 regression) |

- **Note on 37/52 vs Pax's 39/52 in round 115:** `golden/golden_f1_humaydi_acceptance.jsonl` has `"section": ""` on H1250 (`num ١٢٣٠`) and H1350 (`num ١٣٣٠`), whereas `humaydi_raw.txt` has active section `'بَابُ الْجِهَادِ'` (the same section issue Pax verified and corrected on H1200/H1300 in dev in round 115). Crediting those two section-only mismatches reproduces Pax's **39/52** baseline and puts F1b at **40/52**.
- **Remaining acceptance fails (14 on `f1_gate.py`, 12 excluding H1250/H1350 section):**
  - Tayalisi (7): T16, T17 (`an_subject`), T18 (participant ruling, not attempted), T21 (`an_subject`), T25, T1650 (appositive, not attempted), T1850 (author-voice second route, not attempted).
  - Humaydi (7): H18 (dropped `مالك بن أنس`, still misses `عمر بن الخطاب` + `an_subject`), H22 (aside `حفظناه منه` missed), H50 (still truncated at `يزيد بن أبي زياد`), **H150 (NEW REGRESSION: appended `عمار`)**, H1250/H1350 (golden `section`), TRAP H250 (now emits `[['ابن جريج', 'الزهري']]`, was `[['ابن جريج']]`).
- **Held-out discipline:** Confirmed clean. The author's caveat in `item6_roundF1b_report.md` is transparent and accurate; the failures on H22, H50, H18, and the regression on H150 confirm no fitting to acceptance labels occurred.

---

## 2. Numbered Findings

### 1. [blocker] New `speaker_link` fallback causes acceptance regression (H150), mis-appends questioner (H142), and emits 4 truncated chains (H107/H548/H972/H1249)
- **Code:** `parse_tayalisi.py` / `parse_humaydi.py`, `speaker_link()` lines 1897–1902:
  ```python
  if q <= start + 4 and tok(toks, je) == ':' and akey(tok(toks, q - 1)) != 'ثم' \
          and strip_h(tok(toks, n0)) != 'على' and ' '.join(akey(x) for x in nm.split()) not in F1_AUTHORS \
          and any(is_prophet(toks, r) for r in range(je + 1, min(len(toks), je + 41))):
      return [c + [nm] for c in chains], nm
  ```
- **Evidence:**
  - **H150 (`num ١٤٤`) — ACCEPTANCE REGRESSION:**
    `... عَنْ أَبِي خِفَافٍ نَاجِيَةَ بْنِ كَعْبٍ قَالَ ⦗٢٣٣⦘: قَالَ عَمَّارٌ لِعُمَرَ: أَمَا تَذْكُرُ إِذْ كُنْتُ أَنَا وَأَنْتَ فِي الْإِبِلِ ... ثُمَّ أَتَيْتُ النَّبِيَّ ﷺ ...`
    F1 passed with `['سفيان', 'أبو إسحاق', 'أبو خفاف ناجية بن كعب']`. F1b fails by appending `'عمار'`. Root cause: `read_name()` consumes `['عمار', 'لعمر']`, `trim_terminal()` strips `'لعمر'`, leaving `nm = 'عمار'` while `tok(toks, je)` is `':'` after `لعمر` — turning a dialogue (`قال X لـY:`) into a source attribution.
  - **H142 (`num ١٣٦`) — question-scene mis-append:**
    `... ابْنُ الْحَوْتَكِيَّةِ قَالَ: قَالَ عُمَرُ بْنُ الْخَطَّابِ: مَنْ حَاضَرَنَا يَوْمَ الْقَاحَةِ إِذْ أُتِيَ النَّبِيُّ ﷺ بِأَرْنَبٍ فَقَالَ أَبُو ذَرٍّ: أَنَا ...`
    Umar only asks a question; Abu Dharr narrates the Prophetic hadith. Appending `'عمر بن الخطاب'` as the terminal source misattributes the report.
  - **H107 (`num ١٠٢`), H548 (`num ٥٣٨`), H1249 (`num ١٢٢٩`), H972 (`num ٩٥٥`) — truncated partial chains:**
    In H107 (`قَالَ: سُفْيَانُ: قَالَ الْمَسْعُودِيُّ: وَحَدَّثَنَا جَعْفَرُ ...`), H548 (`قَالَ عَمْرٌو: عَنْ سَعِيدِ بْنِ جُبَيْرٍ`), and H1249 (`قَالَ يَحْيَى بْنُ سَعِيدٍ: سَمِعَهُ مِنْ أَنَسِ بْنِ مَالِكٍ`, where `سمعه من` → `عن`), line 1888 (`if akey(tok(toks, j2)) in SPEAKER_FRAMES:`) misses `وحدثنا` and `عن`, so execution falls through to lines 1899–1902 and stops after appending only 1 link (`['سفيان', 'المسعودي']`, etc.).
- **Corpus precision of this new branch:** Only **2 of 8** units where it fired are clean and complete (H64, H65).
- **Fix:**
  1. Never allow `speaker_link` lines 1899–1902 to fire when `read_name` consumed a `لـY` addressee token (check `len(w) == len(nm.split())` or ensure the token immediately preceding `':'` is not a `لـ...` addressee).
  2. Do not fire on interrogative openings (`من ...`, `هل ...`, `أ...`) or when another speaker answers before the Prophet's saying.
  3. Extend `SPEAKER_FRAMES` (line 1837) / line 1888 to handle `عن` and `و`-prefixed frames (`وحدثنا`, `وأخبرنا`, `وحدثني`, `وأخبرني`) so H107, H548, and H1249 continue through `parse_isnad` into complete chains instead of falling through.

### 2. [blocker] Rule-ordering bug in `f1_clean()` breaks the H50 (`أنه سمع ... يحدث، عن`) fix
- **Code:** `parse_tayalisi.py` / `parse_humaydi.py`, `f1_clean()` lines 1753 vs 1768.
- **Evidence:**
  - **H50 (`num ٤٦`) — ACCEPTANCE FAIL:**
    `... ثنا يَزِيدُ بْنُ أَبِي زِيَادٍ أَنَّهُ سَمِعَ الْقَاسِمَ بْنَ مُخَيْمِرَةَ يُحَدِّثُ، عَنْ شُرَيْحِ بْنِ هَانِئٍ ...`
    Line 1753 (`سمع X، (?=عن )` → `عن X ، `) runs **before** line 1768 (`(أنه|...) سمع` → `_audition`). On H50, line 1753 matches `سمع القاسم بن مخيمرة يحدث، ` and rewrites the string to:
    `ثنا يزيد بن أبي زياد أنه عن القاسم بن مخيمرة يحدث عن شريح بن هانئ`
    Because `سمع` was replaced by `عن`, line 1768 can no longer fire, leaving an orphaned `أنه عن` that truncates the chain at `يزيد بن أبي زياد`.
- **Fix:** Run the F1b `أنه سمع` (`_audition`) substitution **before** line 1753 (or guard line 1753 with a negative lookbehind for `أنه/أنها/أنهما/أنهم`).

### 3. [should-fix] `ASIDE_RX` misses `حفظناه منه` (H22, explicitly named in round 115)
- **Code:** `parse_tayalisi.py` / `parse_humaydi.py`, `ASIDE_RX` line 1715.
- **Evidence:**
  - **H22 (`num ١٨`) — ACCEPTANCE FAIL:**
    `... ثنا عَبْدَةُ بْنُ أَبِي لُبَابَةَ حَفِظْنَاهُ مِنْهُ غَيْرَ مَرَّةٍ قَالَ: سَمِعْتُ أَبَا وَائِلٍ ...`
    `ASIDE_RX` lists `وحفظته` (1sg with mandatory `و`), so it misses `حفظناه منه` (1pl, no leading `و`), leaving the link corrupted as `'عبدة بن أبي لبابة حفظناه منه'`.
- **Fix:** Generalize `وحفظته` in `ASIDE_RX` to `و?حفظ(?:ت|نا)ه` (and similarly `و?سمع(?:ت|نا)ه` if needed), keeping the existing `RESUME_RX` lookahead guard.

### 4. [should-fix] H389 `قُلْتُ لِأُبَيٍّ` misread as kin `'أبيه'` instead of Ubayy ibn Ka'b
- **Evidence:**
  - **H389 (`num ٣٧٩`):**
    `... أَنَّهُمَا سَمِعَا زِرَّ بْنَ حُبَيْشٍ يَقُولُ: قُلْتُ لِأُبَيٍّ إِنَّ أَخَاكَ ابْنَ مَسْعُودٍ يَقُولَ: ... ثُمَّ حَلَفَ أُبَيٌّ ...`
    F1b emits `['سفيان', 'عبدة بن أبي لبابة', 'زر بن حبيش', 'أبيه']` (and parallel `عاصم ابن بهدلة`).
    The vocalized text explicitly reads `لِأُبَيٍّ` (damma + shadda + tanwin) and `حَلَفَ أُبَيٌّ` — Companion **Ubayy ibn Ka'b** (immediately following H388 `سَأَلْتُ أُبَيَّ بْنَ كَعْبٍ`). Emitting `'أبيه'` creates a false kin link that will misbind downstream.
- **Fix:** Before diacritic-stripping / kin-mapping `لأبي` → `أبيه`, check raw vocalization for `أُبَيّ` (damma on alif or shadda on ya) and preserve `'أبي'` as a proper name rather than converting it to kin `'أبيه'`.

### 5. [nit] `ASK_RX` and H18 acceptance golden discrepancy (`مالك بن أنس`)
- **Code:** `ASK_RX` lines 87–91 (fires on only 2 units corpus-wide: H18 and H884).
- **Evidence:**
  - **H884 (`num ٨٦٧`):** `سمعت عمر بن عبد العزيز، يسأل السائب بن يزيد ... قال: السائب بن يزيد: أخبرني العلاء بن الحضرمي` → dropping asker `عمر بن عبد العزيز` and keeping `السائب بن يزيد > العلاء بن الحضرمي` is **correct**.
  - **H18 (`num ١٥`):** `ثنا سفيان قال: سمعت مالك بن أنس يسأل زيد بن أسلم فقال: سمعت أبي يقول: قال عمر بن الخطاب:` → F1b drops `مالك بن أنس` and emits `['سفيان', 'زيد بن أسلم', 'أبيه']`.
  - **Assessment:** Hadith-scientifically, `ASK_RX`'s semantics is actually right on H18 too (Sufyan heard Zayd answer directly; Malik is only the asker, not an intermediary). However, `golden_f1_humaydi_acceptance.jsonl` seq 18 expects `['سفيان', 'مالك بن أنس', 'زيد بن أسلم', 'أبيه', 'عمر بن الخطاب']` + `an_subject` for `عمر بن الخطاب`. Even if the H18 golden were amended to drop `مالك بن أنس`, H18 still fails because `أبيه` does not anchor the speech scan to append `عمر بن الخطاب`. Flag H18's golden (`مالك بن أنس`) for golden-set adjudication, and consider allowing kin terminals (`أبيه`) to anchor the speech scan when followed immediately by `يقول: قال X:`.

### 6. [nit] Pre-existing `امرأة من أزواج` truncation exposed in T1694
- **Evidence:** **T1694 (`num ١٦٩٤`):** `عَنِ امْرَأَةٍ مِنْ أَزْوَاجِ النَّبِيِّ ﷺ` → F1b emits `'امرأة من أزواج'` (cut at `النبي`). Pre-existing name-reader behavior now reachable because `تحدث عن` works; acceptable for now, log for later cleanup.

---

## 3. Spot-Check of `item6_roundF1b_changes.jsonl` (24 Rows vs Raw Text)

Stratified across both books and all new rule classes (18 right, 1 partial-acceptable, 5 wrong/problematic):

| # | Unit | F1 → F1b | Verdict vs Raw Text |
|---|---|---|---|
| 1 | **T1** (`num ١`) | `+ أبو بكر` (+ `an_subject`) | **Right.** `سمعت عليا يقول: ... وحدثني أبو بكر، وصدق أبو بكر، أن رسول الله ﷺ` — matches Pax's round-115 ruling. |
| 2 | **T39** (`num ٣٩`) | `+ عمر بن الخطاب` (both routes) | **Right.** `عن المسور بن مخرمة القرشي، وابن عبد القاري، أنهما سمعا عمر بن الخطاب` — conjunction preserved, shared link added. |
| 3 | **T97** (`num ٩٧`) | `+ علي بن أبي طالب` | **Right.** Aside `ويكنونه أهل البصرة أبا المورع ... وكان من هذيل` cleanly dropped before `عن علي بن أبي طالب`. |
| 4 | **T753** (`num ٧٥٣`) | `+ البراء بن عازب` (+ `an_subject`) | **Right.** `سمعت عبد الله بن يزيد الأنصاري يخطب وهو يقول: حدثني البراء بن عازب ... أنهم كانوا إذا صلوا مع رسول الله ﷺ`. |
| 5 | **T1694** (`num ١٦٩٤`) | `+ أم سلمة > امرأة من أزواج` | **Mostly right (nit).** `تحدث عن أم سلمة، عن امرأة من أزواج النبي ﷺ` — real links recovered, though `امرأة من أزواج` is truncated before `النبي` (pre-existing). |
| 6 | **T2373** (`num ٢٣٧٣`) | drops junk route `يكنى أبو هبيرة` | **Right.** `خليفة الخياط ويكنى أبا هبيرة، عن عمرو بن شعيب` — aside cleanly stripped. |
| 7 | **T2396** (`num ٢٣٩٦`) | `المغيرة بن مسلم` → `+ أبو إسحاق > وهب بن جابر > عبد الله بن عمرو` | **Right.** `وكان صدوقا مسلما` aside stripped, full chain recovered. |
| 8 | **T2720** (`num ٢٧٢٠`) | `+ حليف بني زهرة > أبو هريرة` | **Right.** `وكان من أصحاب أبي هريرة` aside stripped; full chain recovered. |
| 9 | **H18** (`num ١٥`) | `سفيان > مالك بن أنس` → `سفيان > زيد بن أسلم > أبيه` | **Incomplete (golden conflict).** Dropping asker `مالك` is substantively defensible, but fails golden (`مالك` expected) and misses `عمر بن الخطاب` + `an_subject`. |
| 10 | **H64** (`num ٦٠`) | `+ الزبير` | **Right.** `عن عبد الله بن الزبير قال: قال الزبير: لما نزلت ... يا رسول الله`. |
| 11 | **H108** (`num ١٠٣`) | `أبو الطاهر ...` → `سفيان > شيخ من النخع > أبو عمرو الشيباني > عبد الله بن مسعود` | **Right.** Volume-opening `أبو الطاهر ... بشر بن موسى ... الحميدى` recension frame cleanly stripped; full chain recovered. |
| 12 | **H142** (`num ١٣٦`) | `+ موسى بن طلحة > ابن الحوتكية > عمر بن الخطاب` (2 routes) | **Wrong terminal.** Parallel `سمعاه من موسى بن طلحة أنه سمع ... ابن الحوتكية` is **right**, but appending `عمر بن الخطاب` is **wrong** — Umar only asks `من حاضرنا ...؟` and Abu Dharr narrates the hadith. |
| 13 | **H150** (`num ١٤٤`) | `+ عمار` | **Wrong (acceptance regression).** `قال عمار لعمر:` is a witnessed dialogue; F1's `['سفيان', 'أبو إسحاق', 'أبو خفاف ناجية بن كعب']` was right. |
| 14 | **H160** (`num ١٥٤`) | `+ خباب` | **Right.** `ثنا قيس قال: عدنا خبابا ... فقال لولا أن رسول الله ﷺ`. Fixes acceptance H160. |
| 15 | **H301** (`num ٢٩٢`) | cleans `عمار الدهني لم نجده عند غيره`, `+ أم سلمة` | **Right.** Aside stripped + `أنه سمع ... يحدث عن أم سلمة` recovered. |
| 16 | **H320** (`num ٣١٠`) | `الزهري` → `+ 5 links to زينب بنت جحش` | **Right.** `لا نحتاج فيه إلى أحد` aside stripped; full 7-link chain recovered. |
| 17 | **H389** (`num ٣٧٩`) | `+ زر بن حبيش > أبيه` (2 routes) | **Wrong terminal.** `زر بن حبيش` recovery is right, but `قلت لأبي` (`لِأُبَيٍّ`) is Ubayy ibn Ka'b, not `أبيه` (Finding 4). |
| 18 | **H475** (`num ٤٦٤`) | `أبو طاهر ...` → `الزهري > كثير بن عباس > أبيه` | **Right.** Recension preface stripped; printed text goes directly `الحميدي > الزهري > كثير بن عباس > أبيه`. |
| 19 | **H612** (`num ٦٠٢`) | `+ مولى عبد الله بن عمرو > عبد الله بن عمرو` | **Right.** `أنه سمع عبد الله بن عمرو` recovered. |
| 20 | **H661** (`num ٦٥٠`) | `سفيان` → `سفيان > زيد بن أسلم` | **Right (partial in text).** `ثنى زيد بن أسلم` recovered (`بعثني أبي إلى عبد الله بن عمر فدخلت عليه ...` is an encounter not yet parsed, but `زيد بن أسلم` is a real gain). |
| 21 | **H675** (`num ٦٦٤`) | inserts `موسى بن عقبة` | **Right.** `ثنى موسى بن عقبة` recovered (`ثنى` = `حدثني`). |
| 22 | **H884** (`num ٨٦٧`) | `عمر بن عبد العزيز` → `السائب بن يزيد > العلاء بن الحضرمي` | **Right.** `سمعت عمر بن عبد العزيز يسأل السائب بن يزيد ... قال السائب بن يزيد: أخبرني العلاء بن الحضرمي`. |
| 23 | **H980** (`num ٩٦٣`) | drops junk route `حفظته منه` | **Right.** `سمعت الزهري وحفظته منه، عن سعيد بن المسيب` — aside stripped cleanly. |
| 24 | **H1323** (`num ١٣٠٣`) | `سفيان` → `سفيان > عبد الله بن محمد بن عقيل > جابر بن عبد الله` | **Right.** `ثنى` + `أنه سمع` both fire cleanly. |

*(In addition, H107, H548, H972, H1249 were checked against raw text and are truncated partial chains — see Finding 1 and Ruling 3 below.)*

---

## 4. Rulings on Open Questions (from `item6_roundF1b_report.md`)

1. **H389 (`زر بن حبيش يقول: قلت لأبي` → `أبيه`):**
   **Ruling: It is Ubayy ibn Ka'b (`أُبَيّ`), NOT kin (`أبيه`).** The vocalized text reads `قُلْتُ لِأُبَيٍّ` and later `حَلَفَ أُبَيٌّ`, directly after H388 (`سَأَلْتُ أُبَيَّ بْنَ كَعْبٍ`). Fix by rule (check raw vocalization for `أُبَيّ` before mapping `لأبي` → `أبيه`).

2. **Name forms — T724 (`الأنصاري` vs `- يعني زيد بن أرقم -`) and T2720 (`عمير بن أسيد بن جارية حليف بني زهرة`):**
   - **T724:** **Keep `الأنصاري`.** Per `docs/claude_F1_spec.md`, `chains` stores harakat-stripped surface name strings from the isnad; do not substitute editorial/parenthetical glosses into the surface chain.
   - **T2720:** **Keep `عمير بن أسيد بن جارية حليف بني زهرة`.** Retaining `حليف بني ...` is consistent with retaining `مولى ...` relational epithets (T600, H612).

3. **Partial author-voice chains H107 (`سفيان > المسعودي`), H548 (`سفيان > عمرو`), H972 (`سفيان > أبو حازم`), H1249 (`سفيان > يحيى بن سعيد`):**
   **Ruling: Not acceptable as truncated 2-link stubs.** Three of the four (H107, H548, H1249) are not true author-voice second-route cases — they are complete chains in the text (`وحدثنا جعفر ...`, `عن سعيد بن جبير`, `سمعه من أنس بن مالك`) that only truncated because `SPEAKER_FRAMES` in `speaker_link()` omits `وحدثنا` and `عن`. Extending `SPEAKER_FRAMES` fixes H107, H548, and H1249 into full chains; tightening the over-broad fallback (Finding 1) removes the misleading partial stub on H972.

---

## 5. Verdict

**Verdict: `accept with fixes`**

The F1b direction and most new rules (`relay_link`, `ENC_ILA`/`ENC_VISIT`, `ROOT_RX`, `أنهما سمعا`, `سمعاه من`, `ثنى`, `يحدث عن`, and `ASIDE_RX` where it matches) are clean, stdlib-only, deterministic, and deliver solid corpus-wide improvements (dev 48/53 → 53/53; Humaydi ≤2-link chains 127 → 90; 18/24 spot-checked changes clearly right). However, before merging to `main`, Claude Code must fix:
1. **Blocker 1:** Tighten `speaker_link()` lines 1899–1902 (reversing the H150 acceptance regression and H142 mis-append) and add `عن` + `و`-prefixed frames to `SPEAKER_FRAMES` (completing H107, H548, H1249).
2. **Blocker 2:** Move `_audition` (`أنه سمع`) before line 1753 in `f1_clean()` so H50 is fixed instead of corrupted to `أنه عن`.
3. **Should-fix 3:** Add `و?حفظ(?:ت|نا)ه` to `ASIDE_RX` so H22 (`حفظناه منه`) is fixed.
4. **Should-fix 4:** Guard `لِأُبَيٍّ` against kin-mapping to `'أبيه'` in H389.

Once patched, Antigravity will re-run the acceptance gates to verify H150 returns to pass and H50/H22 flip to pass (expected acceptance: **41/52** on `f1_gate.py`, or **43/52** crediting H1250/H1350's golden `section`).

---

## 6. Re-Review of Fixes (`b8f6ab1`, Antigravity)

### Gate Measurements (post-fix)

| Set | F1 | F1b (cut 1, `329ba38`) | F1b (post-fix, `b8f6ab1`) |
|---|---:|---:|---:|
| Tayalisi dev (25) | 23/25 | 25/25 | **25/25** |
| Humaydi dev (25 + 3 traps) | 25/28 | 28/28 | **28/28** |
| **Dev total (53)** | **48/53** | **53/53** | **53/53** |
| Tayalisi acceptance (25) | 17/25 | 18/25 | **18/25** |
| Humaydi acceptance (25 + 2 traps) | 20/27 | 20/27 | **21/27** |
| **Acceptance total (52)** | **37/52** | **38/52** | **39/52** *(41/52 crediting H1250/H1350 `section`)* |

- **Held-out caveat acknowledged:** As noted in `item6_roundF1b_report.md`, the acceptance set is no longer blind after the first review; **38/52** (40/52 with section credit) remains the honest first-cut held-out score, and a fresh acceptance sample should be drawn before F1 is promoted to canonical.

### Verification of All 4 Review Findings + Spot-Check of Diff Units (17 chain/an_subject changes, `329ba38..b8f6ab1`)

All 4 findings from the first review are cleanly resolved, with **zero regressions** across the 17 units whose chains changed between `329ba38` and `b8f6ab1`:

1. **Blocker 1 (`speaker_link`) — RESOLVED:**
   - **H150 (`num ١٤٤`)**: acceptance regression reversed (`عمار` dropped; now PASS).
   - **H142 (`num ١٣٦`)**: mis-appended questioner `عمر بن الخطاب` removed (both routes end cleanly at `ابن الحوتكية`).
   - **H107, H548, H1094, H1249**: all 4 now parse to complete chains (`المسعودي > جعفر بن عمرو بن حريث > أبيه > عبد الله`; `عمرو > سعيد بن جبير`; `طعمة بن عمرو الجعفري > يزيد بن الأصم > أبو هريرة`; `يحيى بن سعيد > أنس بن مالك`).
   - **T551, T1284, T1850**: author-voice `قال أبو داود: وحدثنا ...` cleanly emits a separate parallel route (T1850 now recovers `['هشام', 'أبو الزبير', 'جابر']`, and T1284 splits the previously glued 9-link chain into two routes; minor nit: T1284 route 2 skips unnamed `شيخا بمكة`, acceptable).
   - **H972** remains partial (`سفيان > أبو حازم`, plural-asker frame) — noted and acceptable as a documented residual.
2. **Blocker 2 (`f1_clean` ordering) — RESOLVED:**
   - **H50 (`num ٤٦`)**: truncation fixed (`القاسم بن مخيمرة > شريح بن هانئ` recovered). Note: H50 still fails the acceptance golden because the pre-existing `سألت عائشة` encounter rule appends `عائشة`, whereas the golden stops at `شريح بن هانئ` (Aisha referred Shurayh to Ali). That is a pre-existing encounter-rule interaction, not the F1b ordering bug.
   - **Bonus wins (all verified right against raw text):** **H412** (`+ طاوس > حجر المدري > زيد بن ثابت`), **H733** (`+ القاسم بن ربيعة > ابن عمر`), **H883** (`+ الحي > عروة بن أبي الجعد البارقي`), **H1123** (`+ سليمان بن يسار > عراك بن مالك > أبو هريرة`).
3. **Should-fix 3 (`ASIDE_RX` `حفظناه منه`) — RESOLVED:**
   - **H22 (`num ١٨`)**: link cleaned from `عبدة بن أبي لبابة حفظناه منه` to `عبدة بن أبي لبابة` (still fails golden only on the separate `ذهبت أنا ومسروق إلى الصبي بن معبد` encounter, not part of F1b).
4. **Should-fix 4 (`لِأُبَيٍّ` → `أبي`) — RESOLVED:**
   - **H389 (`num ٣٧٩`)** and **T543 (`num ٥٤٣`)**: both cleanly restored from `أبيه` to `أبي` (Ubayy ibn Ka'b); `has_father_word()` preserves true kin `أبيه` (e.g. T548).

### Final Re-Review Verdict

**Verdict: `accept`**

Ready to merge `claude/eager-archimedes-ybwww8` into `main`. Draw a fresh acceptance sample before promoting F1 units to `data/canonical/`.

