# Ruling 148: Decision 135 (Narrators Skipped or Lost at Chain End)

Reviewed: `collaboration/decisions/135-skipped-narrators.md` + `collaboration/claude_inbox/round-148/` on `claude/134-section-labels` @ `e8f9f37`
Build checked: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\b133b` (read-only)
Scratch: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev148` (zero tracked files changed)
Permission block: no network in sandbox, so `compare_editions.js` fetch against `cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1` did not run. All local corpus, build, parser, and planted-error checks ran without blocks.

## Verdict

- **Counts/causes in Decision 135:** partially right, **incomplete and misdiagnosed** on major bugs. `skipped` in Six Books + Musnad is **67.6% real (`25/37`)**, not mostly noise; `شبابة` was killed by a **substring bug (`'باب' in name`)**, not full stops (`616` units lost across `باب`/`كتاب`/`النبي`); `len>=3` kills `زر`/`ذر` (`151` units); comma-before-`و` kills `903` units; `_prophet_next` kills `91` explicit `أن X حدثه/أخبره`; `skipped.py` ran Ibn Hibban on the **stale pre-132 file** (`data/units/`) and misses **49.5%** of planted end losses and **100%** of planted swaps.
- **«أن X» rule:** pure form-word rule only — capture ONLY explicit transmission, plain speech (`قال/يقول`), habitual speech (`كان يقول/يحدث`), passive `سئل/سئلت`, and `سمع <person>`; **abstain** on all action/petition/motion/perception-non-audition/official-act verbs, `قال: يا رسول الله`, `قال لـ...`, `بلغني/بلغه/حدثت`, re-attribution, bare kin, and anonymous/collective heads. Do NOT copy Item-6's unrestricted `أن X <any verb>` rule (it leaks story heroes in Ibn Hibban).
- **Prior decision:** `أن X قال` was **never banned on principle** — adopted in Item-6/F1 (Convention A, rounds 11–13b) and merely deferred as logged residual in `fusion_v49e12` (Decision 123 Q5). The deferral reason dies under the tight form-word rule; it still holds for action verbs.
- **Work order:** **Decision 134 first** (parser heading-strip already ruled on this branch), then **Decision 135** in `fusion_v49e20.py` + `musnad_fusion15.py` (Wave 1 zero-ambiguity extractor bugs + Wave 2 strict `أن X` source rule, ablated separately, one canonical rebuild). Item-6 parser fixes wait for a separate Wave 3.

---

## 1. Counts, Fresh Hand Samples (`55 + 55`), and Real Causes

### Count verification & `skipped.py` defects

- **Raw `b133b/skipped_*.jsonl` reproduces exact:** `3,002` `end lost` (`bukhari 418, muslim 300, abudawud 265, tirmidhi 94, nasai 284, ibnmajah 132, ahmad 1,162, muwatta 16, darimi 52, ibn_khuzayma 78, ibn_hibban 201`) and `3,716` `skipped` (`138 / 471 / 206 / 164 / 167 / 273 / 967 / 40 / 202 / 492 / 596`).
- **`diag.py` reproduces exact:** Bukhari + Muslim `end lost` = `718` rows (`715` units), `409` rows (`408` units) `scored + not_comp + UNRESOLVED` (all Six Books: `1,493` rows / `1,488` units, `807` rows / `805` units `scored + not_comp + UNRESOLVED`). Bukhari `3670`: `0.3511`, `UNRESOLVED`, ends `8870` Sa'id b. al-Musayyab.
- **External table unit counts:** `33,528` (`6,984 / 5,539 / 5,037 / 4,154 / 5,617 / 4,304 / 1,893`) match `b133b`; `429` units (`6 / 53 / 2 / 147 / 77 / 4 / 140`) are unprinted `unmatched`/`no chain`. External fetch unverified (no network).
- **Four measurement defects in `skipped.py`:**
  1. **Stale pre-132 Ibn Hibban:** `skipped.py:15` reads `data/units/item6_units_ibn_hibban_prod.jsonl` (`646AAD3F6CB4FA0B`, pre-132), not canonical `b133b/item6_units_ibn_hibban_prod.jsonl` (`4A3FC693984EB19D`, `ordered_132`). On canonical `b133b`, Ibn Hibban is **`230` `end lost` / `810` `skipped`** (true `skipped.py` totals: **`3,031` / `3,930`**).
  2. **Severe `end lost` undercount:** `skipped.py:32-35` requires `PROPHET` within `<90` chars AND a kunya/nasab regex (`ابي|ابا|ابن|بن|ام|عبد|\S+ بن`). Full scan of Six Books + Musnad finds `583` `أن X قال` + `50` `أن X كان يقول/يحدث`, of which **`179/583` (30.7%)** are single-word Companions invisible to `skipped.py` (`عائشة 86, عليا 15, عمر 11, عثمان 5, أنسا 4...`).
  3. **Massive Item-6 `skipped` false alarms (`1,330` hits):** `T.find(' '+x+' ')` breaks whenever Item-6 parsers normalize `أبي->أبو`, `أبي->أبيه`, `مالكا->مالك`, `يعني`, or split `و`-conjoined names (`وام سلمه`, `والحجاج`, `والحوضي`), jumping into matn/comments or across `ح` routes (`7,023` `name not located` in post-132 IH).
  4. **Scope omissions:** skips Muslim's `1,470` attached chains (`n_own` slice) and runs Ahmad without `musnad_fusion14.normalize_unit` / continuation skip (Ahmad diff is tiny: `skipped 967 -> 966`, `end lost 1,162` unchanged).

### Fresh uniform random hand samples (all 11 books, `rev148/sample_*_55.txt`)

| sample (seed) | n | real | false | real share | split / notes |
|---|---:|---:|---:|---:|---|
| `end lost` (`14801`) | 55 | **38** *(39 w/ borderline `#24`)* | **16** *(incl. 1 stale IH)* | **69.1%** *(70.9%)* | `12` hero/matn after complete Companion chain; `2` scene hero where another narrator continues (`#18, #52`); `1` `بلغني` interruption (`#37` `muslim 3232`); `1` stale pre-132 IH (`#42`, fixed in `b133b`) |
| `skipped` (`14802`) | 55 | **25** | **30** | **45.5%** | **Six Books + Musnad: `25/37` (67.6% real)** (`bukhari 3/3, abudawud 3/4, tirmidhi 2/2, ibnmajah 4/6, ahmad 11/16, muslim 2/6`); **Item-6: `0/18` (0% real)** — 100% detector artifacts |
| Post-132 IH `end lost` (`14808`) | 15 | **11** | **4** | **73.3%** | `0/11` `أن X قال`; all `11` are parser punctuation/aside/frame/glued-`ذكر` drops |

### Real root causes (measured corpus-wide on Six Books + Musnad)

1. **`fusion_v49e19.py:519` substring bug (`any(w in name for w in ('رسول','النبي','باب','كتاب',...))`) — `616` units:**
   - **Refutes Decision 135's full-stop diagnosis for `شبابة`:** `حدثنا شبابه، حدثني ورقاء` (with commas!) STILL drops `شبابه`.
   - Exact affected units: **`585` `'باب'`** (`خباب`, `شبابه`, `لبابه`, `حباب`, `ذباب` — Khabbab b. al-Aratt, Abu Lubaba, Shababa b. Sawwar, Zayd b. al-Hubab, Ibn Abi Dhubab, Yunus b. Khabbab), **`23` `'كتاب'`** (`... من كتابه`), **`8` `'النبي'`** (`أبو عاصم النبيل`!). Accounts for **`6/25` (24%)** of real `skipped` + `#30` `end lost` (`ابي لبابه`).
2. **`fusion_v49e19.py:519` `len(name) >= 3` bug — `151` real 2-letter narrators:**
   - Drops **`زر` (`101` units)** and **`ذر` (`50` units)** (plus stopwords `من 64, عن 3, ما 2, ان 1`). Seen in `skipped #17` (`ahmad 3843`).
3. **Comma before `و` in joint mentions (`حدثنا/عن A، وB، عن/حدثنا`) — `903` units (`90.8%` of `994` matches drop `A` & `B`):**
   - `ibnmajah 389, ahmad 340, tirmidhi 81, abudawud 36, bukhari 28, nasai 23, muslim 6`. Accounts for **`5/25` (20%)** of real `skipped` (`#05, #16, #33, #35, #41`).
4. **Explicit `أن X حدثه/أخبره` still missed by `e19` — `~186` units:**
   - **`91` units:** `_prophet_next`'s `_INTRO` (`fusion_v49e19.py:347`) omits `_CONT_ANNA`, breaking the loop `<30` chars before `رسول الله`/`النبي` on `عن عروة أن عائشة أخبرته` / `عن قتادة أن أنسا حدثهم`!
   - **`59` units:** `_ANNA` (`line 310`) omits dual `حدثاه / أخبراه` (`end lost #47`).
   - **`36` units:** verb-subject `أنه أخبره / حدثه <Name>` (`skipped #24`, `end lost #26`).
5. **Unparsed `أن X` speech/source links — `~530` strict units** (`515` `قال/كان يقول/كان يحدث` + `15` `سئل/سئلت` + `7` `سمع`). Only **`17/38` (45%)** of real `end lost` hits.
6. **Mid-chain asides, wording variants, and remarks — `10/25` (40%) of real `skipped` + `10/38` (26%) of real `end lost`:**
   - `- قال <shaykh>: أخبرنا/عن X -` (`end lost #03, #17, #33, #41, #53`), `، فيما قرئ عليه،` (`skipped #21`), `، اسمه: ...،` (`#29`), `، هو: <ism>` missed by e18 D1 (`#42`), `(قال مسلم: ...)` (`#46`), `، وليس ب...،` (`#08`), `، لا أعلمه إلا` (`#03`), `، أو ...` doubt (`#11`), `، هو من آل ...` (`#30`), `جميعا -المعني-` reversed order (`#48`, `1×`).
   - Decision 135's `عبد الوهاب بن عطاء، الخفاف` (`1×` Muslim) and edition misprint `مالك بن نافع` (`1×` Muslim) are real 1-unit cases.
7. **Missing `_TERM` boundaries (`line 338`) — `122` `رفعه/يرفعه/يبلغ به/ينميه` + `:` / `، <matn>` / `، - قال:` (`4/38` of real `end lost`):** `#07, #08, #36, #46, #50`.
8. **Item-6 parser drops (`5/38` of `end lost`, `11/15` post-132 IH):** `. عن`, `،١` footnote digits, `[...، عن]`, undashed `وهو`, comma in `- ...، -`, `أنه سمع X أن Y`, `أنهما سمعا`, glued `ذكر` headings (`0/11` are `أن X قال`).

---

## 2. Form-Word Rule for «أن X» (Source vs Hero, Plus Abstentions)

Measured over all `4,427` post-chain `أن X` in Six Books + Musnad (`rev148/anna_classes_sample.txt`, `q2_edge_audit.txt`) and `839` Item-6 `athar_source` (`item6_athar_nonqala_30.txt`).

**Empirical warning from Item-6:** Item-6's unrestricted `أن X <any verb>` appends `395/839` non-speech subjects (`226` action, `116` `كان`, `53` `سأل/جاء/أتى`), leaking story heroes heavily in Ibn Hibban (`~14/30` wrong in non-speech sample: e.g. `IH 4253` appends ex-husband `أبو عمرو بن حفص` over Fatima bint Qays turning `MUSNAD -> MAWQUF`; `IH 4284` `عويمر العجلاني`; `IH 1390` `سويد بن طارق`; `IH 3902` `صفية بنت حيي`; `Muwatta 1` `عمر بن عبد العزيز`). **Never use an unrestricted verb rule.**

### Pure form-word rule (zero Companion/biographical lookups)

**Capture `X` as a chain link ONLY when ALL 3 positive tests pass AND NONE of the 7 abstain rules fire:**

1. **Clean lead-in** (between previous narrator and `أن`): empty, punctuation (`، : ؛ .`), honorific (`﵁`/`رضي الله عنه`), `أنه/أنها حدثه/أخبره/...`, or `يحدث` (`6/6 = 100%` source).
2. **Named human subject `X`** (`1–6` words, optional inline `زوج النبي ﷺ`/`أم المؤمنين`/`مولى ...` before predicate): no Prophet head (`رسول الله/النبي/نبي الله/أبا القاسم/محمد ﷺ`); no anonymous, collective, non-person, angel, or relative head (`رجل/رجلا/رجلين، امرأة/امرأتين، أعرابي، يهودي/يهوديين/يهود، نصراني/النصارى، غلام، عبد` alone or `عبدا لـ، فتى، شيخ، جارية، قوم، ناس/الناس/أناس، قريش، الأنصار، المهاجرين، أهل، بعض، أحد، جبريل، نوح، الشمس، تلبية، الصلوات، يوم، الذي/التي`); no verb/frame word inside `X`.
3. **Allowed source-marking predicate immediately after `X`** (allowing honorific / comma / dash gloss):
   - **Explicit transmission:** `حدثه / حدثهم / حدثها / حدثته / حدثهما / حدثاه / حدثا / أخبره / أخبرهم / أخبرها / أخبرته / أخبرهما / أخبراه / أنبأه` — **`15/15` (100%) source**; chain continues.
   - **Direct speech:** `قال / قالت / قالا / قالوا / يقول / تقول` — **`18/20` (90%) overall, `23/25` (92%) even when previous link is a Companion** (Companion-to-Companion transmission); chain continues if followed by a transmission verb.
   - **Habitual speech/transmission:** `كان يقول / كانت تقول / كانوا يقولون / كان يحدث / كانت تحدث / كان يخبر / كانت تخبر` — **`8/8` (100%) source** (exclude `كان يخطب`); chain continues on `عن`/`أنه سمع`/`حدثني`.
   - **Passive consultation:** `سئل / سئلت` (`ئ` stays distinct from active `سال/سالت` after `norm()`) — **`15/15` (100%) source** across all Six Books + Musnad.
   - **Audition transmission:** `سمع / سمعت / سمعا` followed by Prophet or named person + `يقول/قال/يحدث` (not `سمع صوت`/`رجلا`) — **100% source**; chain continues.

### Seven mandatory ABSTAIN / BLOCK cases (form words only — stop at preceding narrator)

| # | form-word block | measured error rate if appended | examples |
|---|---|---:|---|
| 1 | **Interruption / balagh / passive lead-in** (`بلغني / بلغه / بلغنا / بلغهم / حدثت / يقال / زعموا / ذكروا / ما نرى إلا`) between last narrator and `أن` | **100% (`10/10`)** | `muslim 3232` `بلغني ان ابن عمر قال`, `ahmad 1651` `بلغني ان لقمان كان يقول` |
| 2 | **Vocative to Prophet** (`قال/قالت ... يا رسول الله / يا نبي الله`) | **80% (`8/10`, `n=41`)** | `muslim 2715` `سعد بن عبادة قال: يا رسول الله` |
| 3 | **Addressee `لـ...` after `قال`** (`قال للنبي/لرسول الله/لعمر/لها/له`) OR `قال في/عند/يوم` + question (`هل/أنشدك`) without `:` | **73% (`11/15`, `n=82`)** | `ahmad 60` `فاطمة قالت لأبي بكر`, `ahmad 7644` `حسان قال في حلقة... هل سمعت` |
| 4 | **Lead `قال:` / `يقول:` directly before `أن`** (`n=14`) | **43% (`3/7` non-`يحدث`)** | `muslim 102`, `ahmad 22583`, `ahmad 19611` |
| 5 | **Onward re-attribution** (`فحدثه / فأخبره <Name>`) before Prophet when initial verb was not transmission | hero by construction | `ibn_hibban 2921` `عمر خرج... فحدثه عبد الرحمن بن عوف` |
| 6 | **Bare / relational kin subject** (`أباه/أبيه/أمه/جده/عمه/خالته/زوجها/امرأته/ابنة لـ`) without appositive proper name *(named appositive `أن أباه كعب بن مالك قال` IS allowed — emit proper name only)* | high hero/kin leak | `nasai 3666` `ان امه ماتت`, `muslim 3917` `ان ابنة لعمر` |
| 7 | **All non-speech / action / petition / visual / official verbs:** petition/visit (`سأل/استفتى/أتى/جاء/دخل/قدم/شكا/استأذن`, **`11/12` = 92% hero**, `n=277`), writing (`كتب/أرسل/بعث`, **`6/10` hero incl. Heraclius**, `n=43`), `رأى/شهد` (**`6/12` = 50% hero**, `n=23`), `كان <non-speech>` (**`10/15` = 67% hero/collective**, `n=213`), `قضى/أمر/نهى` (mixed, `n=12`), and all narrative actions (`حمل/طلق/تزوج/خرج/أسلم/أهدى/...`, `n=1,144`) | **50–92% hero** | `abudawud 4104` `اسماء دخلت`, `bukhari 7` `هرقل أرسل إليه`, `bukhari 896` `عمر رأى حلة`, `nasai 934` `الحارث سأل` |

---

## 3. Earlier Decisions on «أن X قال» — Does the Reason Still Hold?

**No earlier decision banned «أن X قال» on principle.** The record has two separate tracks:

1. **Item-6 & F1 parsers (`GOAL.md:1597-1635`, `docs/claude_item6_round11.md`, `round12.md`, `round-13b/item6_round13_report.md`):** Convention A explicitly **adopted** `أن X قال` (Pax flipped his own gold on Muwatta `371` `أن عمر بن الخطاب قال` and `1000` `أن عائشة قالت` in Round 11; Gemini ratified in Rounds 109 and 112; Round 12 added vocative/reattr/kin blocks; Round 13b added `TERMINAL_GUARD`).
2. **Six-Books & Musnad extractor (`fusion_v49e12`, Decision 123 Q5/Q6, `collaboration/decisions/123-binder-e12-twins-comma-and-case-30.md:179-190, 254, 374`, `GOAL.md:1788`):** D11 captured only `أن X حدثه/أخبره` and logged *"Anna-chains without a verb still end on the Successor («عن عروة أن عائشة قالت»: 3,136 first chains)"* under **`Residual, logged`**. It was a pre-rescore scoping deferral, not a rejection. Decision 123 Q6(b) (Variant B `_src_w`) and `a2_classify3.py:34-39` (forcing `UNRESOLVED` when a Companion appears after a Successor terminal) were interim workarounds for that known gap.

**Does the reason still hold?**
- For **strict speech/consultation (`أن X قال / كان يقول / كان يحدث / سئل / سمع`)**: **NO.** Precision is `>92–96%` with pure form words, and leaving it out strands `805` Six-Book units (`408` in Bukhari+Muslim) in `UNRESOLVED` with inflated/miscalibrated scores and missing Companion cluster anchors.
- For **unrestricted action verbs (`أن X حمل/دخل/أتى/سأل/طلق`)**: **YES — holds stronger than ever**, proven by Item-6's hero-of-story leaks.

---

## 4. Order of Work and Where Each Fix Belongs

| wave | files | scope | why here |
|---|---|---|---|
| **Wave 1** | `engine/fusion_v49e20.py` + `musnad_fusion15.py` (import bump) | Zero-ambiguity extractor bug fixes: (1) line 519 whole-word filter + strip `من كتابه` (`616` units); (2) 2-letter stopword filter replacing `len>=3` (`151` `زر`/`ذر`); (3) add `_CONT_ANNA` to `_prophet_next`'s `_INTRO` (`91`) + dual `حدثاه/أخبراه` (`59`) + `أنه أخبره/حدثه <Name>` (`36`); (4) comma-before-`و` joint mentions (`903`); (5) `_TERM` for `رفعه/يرفعه/يبلغ به/ينميه` (`122`), `:`, `، - قال:`; (6) bounded mid-chain asides (`فيما قرئ عليه`, `اسمه:`, `، هو: <ism>`, `(قال مسلم:...)`, `وليس بـ`, `جميعا -المعني-`, bounded `- قال X: <verb> <same> -`) | Fixes **~90% of real errors across 7 books** (Six Books + Muslim attached + Musnad) in one shared `extract_all_chains`. Zero linguistic ambiguity. |
| **Wave 2** | same `fusion_v49e20.py` + `musnad_fusion15.py` (separate ablation!) | Strict form-word `أن X` source rule from §2 (`~530+` units) with all 7 abstain rules | One binder release (`e20`) and one canonical stack rebuild, with **Wave 1 vs Wave 2 measured separately** in Decision 135 so every score/coverage move is attributable. |
| **Wave 3 (separate later PR)** | `engine/parse_{muwatta,darimi,ibn_khuzayma,ibn_hibban}.py` | Parser punctuation/frame fixes (`. عن`, `،١`, `[...، عن]`, undashed `وهو`, comma in `- ...، -`, `أنه سمع X أن Y`, `أنهما سمعا`, IH glued `ذكر`) + hero-verb guard for IH `an_subject` (without breaking Muwatta's golden `كان`/`أراهم` athar units) | Item-6 already parses `أن X قال`, has `0/18` real `skipped` hits, has its own `golden_item6` gate (`200` units), and needs separate IH hero audit. |

**Do NOT touch in Wave 1+2:** `tahdhib_merged_v49ksc`, `graph_v49g6`, Pass-1, Pass-2, Layer-3, `a2_classify3.py`, `musnad_segment2.py`, or raw source texts (do not hand-edit 1-off edition misprints like `مالك بن نافع`).

---

## 5. Acceptance Checks, Planted-Error Calibration, and Limits

### First: replace `skipped.py` with a calibrated auditor (`audit_chains.py`)

Planted-error benchmark on `n=200` clean `>=4`-link Six-Book chains (`seed=14807`, `rev148/audit3_causes_and_planted.py`) proves `skipped.py` is too blind to gate acceptance:

| planted mutation (`n=200` each) | `skipped.py` JSONL catches | why missed | required `audit_chains.py` gate |
|---|---:|---|---:|
| Internal narrator removed (`1..L-2`) | `187/200` (**93.5%**) | `11` in `STOP` (`أبيه/جده`) or `allw`; `2` gap regex | **`>= 95%`** |
| End narrator removed (`L-1`) | `101/200` (**50.5%**) | `54` single-word Companion; `30` no `PROPHET <90c`; `15` `STOP`/`allw` | **`>= 85%`** |
| Internal narrator swapped (wrong man) | `0/200` (**0.0%**) | swaps only bump `name not located` (`200/200`), unlogged & noisy (`7,023` FPs on IH) | **`>= 98%`** via normalized `unlocated_names` |
| End narrator swapped (wrong man) | `0/200` (**0.0%**) | same (`200/200` in `name not located` only) | **`>= 98%`** via normalized `unlocated_names` |
| Hero-insertion negative check (`50` real `ask_visit`/`action` heroes) | — | — | **`0/50` (0%)** appended by `e20` |

`audit_chains.py` must read canonical post-132 `b133b` Item-6 files (never stale `data/units/`), normalized Ahmad (no continuations), and Muslim own + attached routes; normalize `أبي/أبا/أبو`, `و`-prefix, accusative `-ا`, and `يعني` when locating names; drop `skipped.py`'s multi-word nasab filter and 90-char Prophet cap on explicit `عن/حدثني/أخبرني/سمعت/أن <name> قال|كان يقول|سئل`.

### Counts & frozen gates that must hold (`fusion_v49e20` + `musnad_fusion15`)

- **Targeted defect elimination (Six Books + Musnad):**
  - Line 519 substring drops (`باب`/`كتاب`/`النبي`): `616 -> 0`.
  - 2-letter real narrator drops (`زر`/`ذر`): `151 -> 0`.
  - `_prophet_next` `_CONT_ANNA` (`91`) + dual `حدثاه/أخبراه` (`59`): `>= 90%` recovered (`<= 15` residuals, all listed).
  - Comma-before-`و` joint drops (`903`): `>= 85%` recovered.
  - Strict `أن X` source links (`~530`): `>= 90%` recovered; **`0`** linked across `بلغني/بلغه/بلغنا/حدثت/يقال` (`15/15` blocked); **`0`** linked on `قال: يا رسول الله` (`41/41` blocked).
  - `unlocated_names` on Six Books + Musnad: `<=` `e19` baseline (zero newly hallucinated names).
  - Report separate Wave-1 and Wave-2 ablation tables (scored counts, p50, Companion-terminal share, `audit_chains.py` counts, A2 counts). Expect per-unit fused medians to **fall slightly** where a missing hop is added (expected `-0.097`/hop per Decision 123 D6); decompose every unit that loses a score if any book drops `> 1%`.
- **Frozen benchmarks & hard no-regression gates:**
  - **Binder golden (`golden_terminal_pairs.jsonl`):** `>= 48/50`, `0` regressions on passing cases.
  - **ʿIlal binding (`ilal_bind_ent4.py`):** byte-equal `174/269` (`C3DB8C03B2EF3D4E`) if `bind_chain` untouched; else audit every changed case.
  - **Daraqutni (`daraqutni_eval_item5d.py`):** hard gate **`>= 74/92`** (expect hold `79/78/79`).
  - **ʿIlal Mode A (`38/73/52` or `39/73/52` frozen; no suspicious pure-wahm jump) & Mode B (`51/88`):** hold within noise; hand-audit any flip.
  - **Tirmidhi blind (held out, never tuned):** report `n, ρ_fused, ρ_single, AUC` (baseline `2,263 / 0.288 / 0.286 / 0.710`).
  - **Blind A2 acceptance (`golden_a2_labels.jsonl`, reviewer runs):** hold `59/83` exact, `57/58` decided, `42/42` headline (`44/44` +mursal), `0` regressions.
  - **A2 full corpus:** expect Six Books + Musnad `UNRESOLVED` down `>= 500` and `MARFU_MUSNAD` up `>= 500`; hand-audit every `MARFU_MUSNAD -> non-MUSNAD` demotion.
  - **Clusters (`stem16`/`fuse24`), Item D (`gate_bad == 0`), Item G (`0` NaN, `0` inverted, `<= 2` zero-width):** no negative-gain spike (baseline `5` neg, `6,094` clusters, `342` Muttafaq).

### Mandatory hand-read samples (author on own seed; reviewer on fresh blind seed)

1. **Wave 1 changed chains (`50` stratified across all 7 books and all 6 fix classes, min `5`/class):** `>= 94%` (`>= 47/50`) right, `0` matn hops.
2. **Wave 2 `أن X` extended chains (`50` stratified: `25` prev non-Companion + `15` prev Companion + `10` `سئل`/`كان يقول`/`سمع`):** `>= 92%` (`>= 46/50`) right, `<= 2` story heroes.
3. **Lost scores:** read `100%` if `<= 50`, else `30` random — verify genuine newly exposed unbound narrators, not broken chains.
4. **A2 label flips:** `30` random + `100%` of `MARFU_MUSNAD -> non-MUSNAD` (if `<= 30`).
5. **Post-fix residual audit:** `30` random remaining `end lost` + `30` random remaining `skipped` from `audit_chains.py` to measure residual error floor.

### Limits (out of scope)

- No changes to `tahdhib_merged_v49ksc`, `graph_v49g6`, Pass-1, Pass-2, Layer-3, `a2_classify3.py`, or model constants.
- No action-verb `أن X` captures, no `بلغني` links, no `يا رسول الله` / `قال لـ...` captures.
- No Item-6 parser changes in `e20` (Wave 3 only). No hand-editing source texts.

---

## 6. This Round or Decision 134 First?

**Decision 134 FIRST, then Decision 135 — with ONE shared canonical rebuild (or 134's 5-minute 4-file rebuild first if director wants separate attribution).**

- **Why 134 first:** Ruling 147 is already ruled on this branch (`claude/134-section-labels`), needs ~30 lines of heading-strip in `parse_{muwatta,darimi,ibn_khuzayma}.py`, touches `0` chains, `0` `seq`s, and `0` unit scores, and cleans `1,413` polluted Item-6 bodies before 135's cluster rebuild (avoiding a dangling branch and avoiding clustering 135 on heading-polluted Item-6 bodies).
- **Recommended sequence (zero wasted canonical churn):**
  1. Land Ruling 147's heading-strip on `claude/134-section-labels`, regenerate `data/units/item6_units_{muwatta,darimi,ibn_khuzayma}_prod.jsonl` (`0` chain/score diffs, `golden_item6` 100/100, `134-section-labels.md` defects corrected), and merge PR.
  2. Branch `claude/135-skipped-narrators` from `main`: build calibrated `audit_chains.py`, build `fusion_v49e20.py` (Wave 1 + Wave 2 ablated) + `musnad_fusion15.py`, run **one** canonical rebuild (`six_books_fused_v70`, `musnad_ahmad_scored_v12`, `a2_labels_v9`, `clusters_stem16`, `item7_cluster_units_v11`, `clusters_fused_stem16`, `itemD_v11`, `itemG_v11`) capturing both 134's clean bodies and 135's repaired chains in one stack bump. *(If director prefers strict per-decision canonical attribution, promote 134's 4 downstream files first — takes ~5 min — then 135.)*
  3. Open Wave 3 separately for the four Item-6 parsers.

STATUS: DONE
