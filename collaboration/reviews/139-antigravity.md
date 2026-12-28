# Review 139 — Page order, Musnad sections, and clamp (Decision 131)

**Reviewed:** `claude/131-page-order` @ `d9df2b5`
**Reviewer:** Antigravity
**Decision:** `collaboration/decisions/131-page-order.md`
**Brief:** `collaboration/claude_inbox/round-139/BRIEF.md`
**Scratch:** `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev139` (no tracked file changed; no permission blocked any check)

## Verdict

**REVISE.** Do not promote decisions 130 + 131 to `data/canonical/` yet.

Core page reordering, `musnad_segment2.py`, and `clamp_fits`'s rejection guard work well: all `107/107` sampled/audited changed & lost Six Books + Musnad texts are right (`0` page-order corruptions in `160` sampled units; `47/47` paired lost Six Books units and `30/30` sampled lost Musnad units are right losses). Three bounded, high-impact defects block promotion:

1. **`engine/page_order.py` (Bukhārī preface leak + vol 6 drop):** `BULLET` misses `مثل:\n• [٦٢]` (v1 p151) and `مثل:\n• [٢٨]` (v1 p153). `27` preface pages (`v1p151..p177`) stay in `bukhari.txt`, injecting `2` fake duplicate scored units at `pos 0` (`٦٢`) and `pos 1` (`٢٨`) into `six_books_fused_v67.json`, `a2_labels_v5.jsonl`, and `item7_cluster_units_v7.jsonl`, with `24` preface pages swallowed into fake unit `٢٨`. Applying `BULLET` to vols 2–9 drops genuine Bukhārī text on `v6p5` (`٦٢ - كتاب التفسير`, `باب ما جاء في فاتحة الكتاب`).
2. **`engine/musnad_fusion14.py` (`clamp_chain` self-loops → `+75%` phantom score inflation):** dropping the `bb[-1]` guard without forbidding `section_comp in bound` creates **`15` exact self-loops** (`13` `هلب الطائي 9598→9598`, `1` `ابي رافع 6787→6787`, `1` unscored `رباح بن الربيع 1725→1725`). All **`14/14` scored self-loops** corrupt `fuse_unit` to `fused ≈ 1.75 × best_single` on a single chain (`n_chains=1, n_used=1`, `+0.023` to `+0.123`, e.g. `#21965` `0.1525→0.2669`, `#27182` `0.1812→0.3039`).
3. **`engine/musnad_fusion14.py` (`resolve_section` corrupts `72/458` clamps + strips `'الله'`):** at `309` resolved sections (`13,787` units), `resolve_section` routes **`50`** clamps (`10.9%`) to dead kunya pointer row `6850` instead of backbone `8826` (incl. `8` twin self-loops `8826→6850`), **`10`** clamps (`2.2%`) to banned Mubhamāt fragments (`9` `رافع بن خديج→8167`, `1` `ابي تميمه→8298`), and **`12`** clamps (`2.6%`) to wrong-person namesakes/Tābiʿīn across `7` sections. Together with Defect 2, **`87/458` (`19.0%`)** of accepted clamps are defective. Meanwhile `'الله'` in `STOPW_S` also breaks `73` `'عبد الله'` sections (`5,714` units) and turns `'طارق بن عبد الله'` into `9051` (`طارق بن عبد الرحمن`).

All three fixes are small and surgical. Non-blocking fixes to fold in at the same time: `_unit` missing `'عبيد'` and `['ام']` (`11` valid kin clamps wrongly refused), `4` missed Musnad headings (`(مسند) حكيم بن حزام`, `[بقيه حديث عباده بن الصامت]`, `[حديث] بشر الخثعمي`, `حديث امراه يقال لها: رجاء`), and Decision 131 text notes (`diff_body`, agreement definition, `#17937`).

---

## 1. Staging Parity & `page_order.py` Audit (BRIEF item 1)

**Parity:** `e19/fusion_v49e17.py` == `engine/fusion_v49e18.py` (`8F2B62828019A6AF`, byte-exact). `e19/musnad_fusion13.py` differs from `engine/musnad_fusion14.py` only in docstring, `'fusion_v49e17.py'` vs `'fusion_v49e18.py'`, and output filename (`v10` vs `v11`). Running `engine/page_order.py` fresh on all 6 sources matches `e19/<book>.txt` (all 5 Six Books) and `musnad_segment2.py` → `e19/musnad_units.jsonl` **byte-exact**. CR/LF vs LF determinism holds on **all 6/6 books**. Muslim refusal raises `SystemExit` as specified. Consecutive duplicate page marks: `0` across all 6 books.

| Book | Source pages | Kept | No-letter | Intro | Title | Front | Displaced | Hadith in dropped? | Defects found |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| `bukhari` | 4,719 | 4,593 | 0 | 0 | 0 | 126 | 162 | **`v6p5` tarjama dropped** | **27 preface pages leaked (`v1p151..p177`); 2 fake dup units (`pos 0` `٦٢`, `pos 1` `٢٨`); `v6p5` dropped** |
| `abudawud` | 4,434 | 4,278 | 0 | 130 | 26 | 0 | 249 | **0** | Clean (1 unpaired old unit `#٢٩٥٨` was broken-page garbage) |
| `tirmidhi` | 3,485 | 3,290 | 0 | 195 | 0 | 0 | 250 | **0** | Clean (1 unpaired old unit `#٩٤١` was broken-page garbage) |
| `nasai` | 4,032 | 3,923 | 0 | 109 | 0 | 0 | 58 | **0** | Clean (`v7p633` has 2-word `فهرس الموضوعات` header only, harmless) |
| `ibnmajah` | 3,023 | 2,952 | 0 | 59 | 12 | 0 | 57 | **0** | Clean (`v1p1` title page kept — no copyright in `v1p1..6`, harmless) |
| `ahmad` | 23,339 | 21,252 | 1,868 | 0 | 0 | 219 | 229 | **0** (`0` sections lost in all 219 front pages) | Clean |

**Defect 1 detail (`bukhari`):**
- `BULLET = re.compile(r'(?<!مثل:)(?<!مثل: )•\s*\[')` fails when `مثل:` ends a line (`مثل:\n• [٦٢]` on `v1p151`, `مثل:\n• [٢٨]` on `v1p153`). Real Bukhārī begins at `v1p179` (`• [١]`). Keeping `v1p151..p177` injects `2` fake scored units at `pos 0` (`٦٢`, `fused 0.438`, duplicating real `pos 62`) and `pos 1` (`٢٨`, `fused 0.248`, duplicating real `pos 28`), both propagating into `six_books_fused_v67.json`, `a2_labels_v5.jsonl`, and `item7_cluster_units_v7.jsonl` (`0` fake clusters formed). Fake `pos 1` (`٢٨`) also absorbs `24` preface pages (`p153..p177`).
- Running the `BULLET` front cut on vols 2–9 drops genuine Bukhārī text on `v6p5` (`٦٢ - كِتَابُ التَّفْسِير ... بَابُ مَا جَاءَ فِي فَاتِحَةِ الْكِتَابِ`, Mujāhid taʿlīq); vols 2–9 have no preface.
- **Required fix:** restrict Bukhārī front cut to vol `'1'` and exclude `مثل:\s*•\s*\[` (including `\n`).

---

## 2. `musnad_segment2.py` & `resolve_section` Audit (BRIEF item 2)

**Unit parity:** `27,028` units, identical `num` sequence vs `e18b`, `devoc` matches `six_books_fusion10.py` exact. Raw body differences old vs new: `10,888` exact (`6,525` whitespace-normalized; `2,131` in first 150 chars — Decision 131 cites `5,244` cut/foreign).

**Headings (`1,333` matched, `1,009` distinct):**
- **Wrong headings (`SECT` false positives):** clean on matn (`0` mid-matn prose matches; all `41` headings not directly followed by `N -` are genuine headings before `. . . / N -` appendix units, chain preambles, or editor notes). `1` topic heading (`حديث السقيفه`, `#391..398`, `8` units) closes `عمر بن الخطاب` (`None`, safe).
- **Missed headings (`4` real headings missed by `SECT`):**
  1. `(مسند) حكيم بن حزام عن النبي صلي الله عليه وسلم` (before `#15311`; leaves `#15311..15316+` in `صفوان بن اميه الجمحي`, `None`)
  2. `[بقيه حديث عباده بن الصامت]` (before `#17797`; leaves `#17797` in `عقبه بن عامر الجهني`, `None`)
  3. `[حديث] بشر الخثعمي` (before `#18957`)
  4. `حديث امراه يقال لها: رجاء` (before `#20782`; leaves `#20782..20783` in `عبد الله بن سرجس`, `None`)
  (Note also `2` `استدراك` notes at `#22319` and `#24003`, both under unresolved sections.)
- **Sections resolving to wrong rows / namesakes (Defect 3):** of `309` resolved sections (`13,787` units), **`46` (`827` units) have `is_sahabi=False`**, and **`18+` sections resolve to a wrong person, pointer row, or list fragment**:
  - **Kunya pointer row (`1` section, `915` units, `50` clamps):** `ابي سعيد الخدري → 6850` (`deg=3`, banned by Decision 126) instead of backbone `8826` (`deg=141`, bound in `679/775` of its own hadiths).
  - **Mubhamāt list fragments (`2` sections, `62` units, `10` clamps):** `رافع بن خديج → 8167` (`61` units, `9` clamps; `10120` missed because header uses `ابن` not `بن`) and `ابي تميمه الهجيمي → 8298` (`1` clamp `#15955`).
  - **Wrong-person namesakes / Tābiʿīn (`15+` sections, `12` clamps):**
    - `اسماء بنت يزيد` (`54` units, `1` clamp `#27561`): `8322` (`القيسية البصرية`, `sah=False`) instead of `8321` (`بنت السكن`, `47/47` hadiths; missed due to unstripped `بخ ٤:` in `cores`).
    - `ام حبيبه` (`18` units, `2` clamps `#27403` ×2): `8496` (`بنت ذؤيب المزنية`) instead of `8374` (`رملة بنت أبي سفيان`).
    - `معمر بن عبد الله` (`9` units, `3` clamps `#15759, #15761, #27247`): `5614` (`بن حنظلة`, Tābiʿī) instead of Companion `بن نضلة العدوي` (caused by `'الله'` in `STOPW_S`).
    - `عمرو بن سلمه` (`7` units, `1` clamp `#20686`): `4190` (`الهمداني`, `d=85, sah=False`) instead of `9219` (`الجرمي`, `sah=True`).
    - `الحارث بن زياد` (`2` clamps `#15540, #17937`): `969` (`شامي`) instead of `الساعدي الأنصاري` (Decision 131 listed `#15540` only).
    - `ابي الحكم` (`2` units, `1` clamp `#17853`): `6727` (`البجلي`, `sah=False`) instead of `1326` (`الحكم بن سفيان الثقفي`).
    - `ام حميد` (`1` unit, `1` clamp `#27090`): `8509` (`بنت عبد الرحمن`, `sah=False`) instead of `امراه ابي حميد الساعدي`.
    - `الحارث بن عمرو` (`1` clamp `#15972`): `981` (`الثقفي`) instead of `السهمي`.
    - Sections resolving wrong with `0` clamps so far: `طارق بن عبد الله → 9051` (`طارق بن عبد الرحمن البجلي` instead of `2592`, caused by `'الله'` in `STOPW_S` + unstripped `عخ ٤:`), `ابي حازم → 6695` (instead of `6698`), `ابي شهم → 6903` (`sah=False`, instead of `6902`), `ابي عبيد → 7007` (`أبو عبيد الله سعيد...`, instead of `7013`), `سويد بن قيس → 2358` (`sah=False`, instead of `2357`), `ام حكيم → 8507` (`sah=False`, instead of `8508`), `ابي اميه → 6577` (`sah=False`, instead of `6578`), `ام الدرداء → 9871` (al-Ṣughrā), `عبد الرحمن بن صفوان → 3327` (3/4 hadiths bind `9757`), `مالك بن الحارث → 5296` (`d=94, sah=False`).
  - **Unresolved `'عبد الله'` sections (`73` sections, `5,714` units):** `STOPW_S` contains bare `'الله'`, turning `'عبد الله بن عمر'` (`1,976`), `'عبد الله بن العباس'` (`1,673`), `'عبد الله بن مسعود'` (`892`), `'عبد الله بن عمرو بن العاص'` (`622`), etc. into `['عبد', 'بن', ...]` → `None`. Similarly `وائل بن حجر` fails due to `رم ٤:` in `fus.cores[6104]`.

**Companion agreement check:** raw UID equality where both resolve and `is_sahabi=True` gives `1,033/1,638 (63.1%) → 8,967/10,077 (89.0%)` (below Decision 131's `72.2% → 94.9%`, largely because `6850 ≠ 8826` accounts for `679` mismatches on Abū Saʿīd alone).

---

## 3. `clamp_fits` & `clamp_chain` Audit (BRIEF item 3)

**Full corpus census (`27,028` Musnad units):** `1,096` clamp candidates (`scomp != None` and `bound[-1] is None`) → **`458` accepted**, **`638` refused**.
Branches of the `458` accepted clamps: `named` `263`, `kin_plus_name` `84`, `kin_only(ابيه/ابي/اباه/...)` `86`, `named_wawsplit` `24`, `kin_plus_name_wawsplit` `1`.

**Exact whole-corpus defect census across all `458` accepted clamps:**

| Defect class | Count / 458 | Share | Score impact / examples |
|---|---:|---:|---|
| Dead kunya pointer `6850` (instead of `8826`) | **50** | 10.9% | `#11644` `0.323→0.262` (`−0.061`); includes `8` twin self-loops `8826→6850` (`#11046` `0.367→0.210`, `−0.157`) |
| Exact self-loops (`section_comp in bound`) | **15** | 3.3% | **`14/14` scored inflate `fused ≈ 1.75× best_single`** (`13` `هلب الطائي 9598→9598`, `1` `#27182` `6787→6787`; `#21965` `0.153→0.267`, `#27182` `0.181→0.304`); `1` unscored (`#15994`) |
| Wrong-person namesake / Tābiʿī | **12** | 2.6% | `5614` ×3, `969` ×2, `8496` ×2, `6727` ×1, `4190` ×1, `8322` ×1, `8509` ×1, `981` ×1 |
| Mubhamāt list-fragment row | **10** | 2.2% | `9` `رافع بن خديج→8167` (instead of `10120`), `1` `#15955` `ابي تميمه→8298` |
| **Total defective clamps** | **87** | **19.0%** | All caused by Defects 2 & 3 in `musnad_fusion14.py` |

**Own random sample — Accepted clamps (`seed 13911`, `n=40` of `458`):**
- **`34/40` (`85.0%`)** exact right row (incl. `#17668` `عمرو الثمالي→4173` verified via `#17667`; `#26624` `ام سلمه→8511`).
- **`4/40` (`10.0%`)** wrong pointer row `6850` (`#11644, #11394, #11908, #11685`).
- **`1/40` (`2.5%`)** exact self-loop (`#21972` `9598→9598`, `fused 0.128` vs `best_single 0.073`).
- **`1/40` (`2.5%`)** wrong person (`#17853` `ابي الحكم او الحكم بن سفيان الثقفي → 6727 أبو الحكم البجلي`).
- Total wrong/defective in sample: **`6/40` (`15.0%`)**, matching corpus census (`19.0%`).

**Own random sample — Refused clamps (`seed 13912`, `n=40` of `638`):**
- **`33/40` (`82.5%`)** right refusals: last mention is not the section's Companion (e.g. `#8552` `خثيم بن عراك < ابيه`, `#647` `عبد الله بن نجي < ابيه`, `#26749` `ناعم مولي ام سلمه`, `#18139` `ورادا مولي المغيره`, `#821` `امه` in ʿAlī's section, `#26669` `ابيه` in Umm Salama's section, `#18948` `ابي العشراء < ابيه`).
- **`7/40` (`17.5%`)** right Companion refused:
  - `2/40` from a concrete bug in `_unit` (`#23876` `عبيد الله بن ابي رافع < ابيه`, `#19253` `عبيد الله بن جرير < ابيه`): `'عبيد'` is missing from `('ابو', 'ام', 'عبد', 'ابن')`, so `عبيد الله بن X` returns `line=[]`. Across all `638` refusals, this breaks **`10`** valid `ابيه` clamps (`6` `عبيد الله بن جرير`, `4` `عبيد الله بن ابي رافع`). Likewise `_unit` omits `['ام']` after `بن/بنت`, breaking `#26566` (`زينب بنت ام سلمه < امي`).
  - `2/40` saved by `clamp_fits`'s ancestry check from wrong-namesake sections (`#27590` `اسماء بنت يزيد→8322`, `#15758` `معمر بن عبد الله→5614`).
  - `3/40` acceptable conservative refusals (`#27211` `ابو مالك < ابي`, `#22610` `من هو خير مني ابو قتاده`, `#605` `محمد ابن الحنفيه < ابيه`).

**Required fixes for Defects 2 & 3 (`engine/musnad_fusion14.py`):**
1. In `clamp_chain`: forbid `section_comp in bound` (eliminates all `15` exact self-loops + `8` twin loops once `6850→8826`, without blocking valid clamps after senior Tābiʿīn with `d <= 110`).
2. In `section_tokens_seq` / `core_seqs` / `resolve_section`:
   - Strip `رضي الله عنه/عنها/عنهما/عنهم/تعالى` as a phrase, NOT bare `'الله'`.
   - Strip Tahdhīb sigla (`fus._strip_sigla`) and fold `ابن→بن` in `core_seqs` and `section_tokens_seq`.
   - Apply Decision 126's guards: exclude Mubhamāt list-fragment rows (`8167, 8298, ...`) and redirect kunya pointer rows (`6850→8826`) to their backbone owner.
   - Require Companion signal (prefer `is_sahabi=True` over `False`; reject `تابعي` / `tabaqa > 1` / non-Companion rows where `med_death is None`; require exact token boundary so `ابو عبيد` never matches `ابو عبيد الله`; refuse unresolved ambiguous 2-token headings like `ام حبيبه` or `ابي الحكم` when the true Companion isn't uniquely identified or check conflicting nisbas in `clamp_fits`).
3. Recommended in `_unit`: include `'عبيد'` in compound-name starters and `['ام']`, `['عبيد']` in patronymic pairs (`+11` valid kin clamps).

---

## 4. Own Samples of Changed & Lost Units (BRIEF item 4)

Copied `sample_changed.py` to `rev139/` and ran with `python -B` in `e19` using independent seeds (`13901–13906`) plus full audit of all `47/47` paired lost Six Books units:

| Sample | Seed | Pool | `n` | New text right | Outcome |
|---|---:|---:|---:|---:|---|
| `six` (changed) | 13901 | 614 | 30 | **30/30** | `30/30` genuine continuations restored; `0` page-order errors (`tirmidhi 17`, `bukhari 4721, 3723`, `nasai 4296` expose older binder defects) |
| `sixlost` (all paired) | 13903 + rem | 47 | **47/47** | **47/47** | **`47/47` right losses** (cut at page break or foreign-page chains in `e18b`; `0` complete valid chains lost). Both unpaired old-only units (`abudawud #٢٩٥٨`, `tirmidhi #٩٤١`) are also right losses. |
| `mus` (changed) | 13902 | 1,416 | 30 | **30/30** | `30/30` right texts; `27/30` clean improvements/fake-chain removals; `3/30` older binder defects on newly exposed text (`#4256, #23177, #6518/#7076`) |
| `muslost` | 13904 | 129 | 30 | **30/30** | **`30/30` right losses** (`22` old blind clamps skipping unbound narrators; `8` broken/foreign pages; `0` complete valid chains lost) |
| `sixdown` (`Δ<−0.1`) | 13905 | 166 | 30 | **30/30** | `30/30` right texts; drops are real added hops (`abudawud 1353` binder issue) |
| `musdown` (`Δ<−0.1`) | 13906 | 162 | 30 | **30/30** | `30/30` right texts; drops are real added hops (`#16280, #1762, #11369` older binder issues) |

---

## 5. Figures, Regression Checks & Blind A2 Acceptance (BRIEF items 5–6)

Ran `count_units.py` from `rev139/` (`changed_units.json` SHA `F97B28836BC9F8C0`, byte-exact vs `e19/`) and `attribute_musnad.py` read-only.

| Metric | Decision 131 | Independently verified | Status |
|---|---|---|---|
| Scored units (11 books) | `61,954 → 62,602 (+860 / −212)` | Exact on all 11 books (`bukhari 6,306` includes **2 fake preface dups**) | Exact (fix Bukhārī −2) |
| Changed units / unbound hops | `2,030` / all 6 book counts | Exact (`95+214+116+96+93+1416 = 2,030`; Musnad `above best single 786→826` includes **+14 self-loop inflations**) | Exact (fix self-loops) |
| Abū Dāwūd unpaired (`39`) | `39` moved | `38` moved in both + `1` old-only (`#٢٩٥٨`) + `3` new-only (`#٦٢٣, #٢٨٢٩, #٤٥٩٥`) | Exact |
| Musnad attribution | `922` text / `494` clamp (`+339/−85`) | Exact (`text +281/−44/597`, `clamp +339/−85/70`; sections `9→309`, units `2,331→13,787`, clamps `165→458`) | Exact |
| Tirmidhī blind | `ρ 0.288→0.288`, `AUC 0.709→0.710` (`n 2,233→2,263`) | Exact (`ρ 0.2882→0.2875`, `AUC 0.709→0.710`, strictly monotonic `0..5`) | Exact |
| A2 dev & labels | `50/60, 46/47`; `72,893→73,138` | Exact (`MARFU_MUSNAD 47,428→48,799`, `UNRESOLVED 21,675→20,644`) | Exact |
| Clusters | `5,146→5,820`, fused `4,342→4,888`, neg `3→3`, mean `0.1001→0.0995`, Muttafaq `240→239` | Exact (all `3` neg clusters identical to `e18b`; `0` new negative clusters) | Exact |
| Item D / Item G | Item D no gate failure | Item D `62,602` rows `gate_bad 0`; Item G `7,557` rows `|S50−fused|` med `0.0149`, width med `0.110`, Tir AUC `0.710` | Clean |
| Dāraquṭnī & ʿIlal Mode A (refreshed `e19` `peer_tab`) | Frozen unchanged | Independently re-run with `e19` `six_books_fused_v67` + `musnad_ahmad_scored_v10`: Dāraquṭnī **`79/78/79`** (`24/25+55/67`, `23/25+55/67`, `23/25+56/67`), ʿIlal Mode A (`tau=0, lam=1`) **`39/73/52`** (identical to `e18b` refreshed) | Holds |

**Blind A2 acceptance (`golden/golden_a2_labels.jsonl`, reviewer-run, aggregate counts only):**
- `e18b`: `matched 83/91 | exact 59/83 | decided 55/56 | headline 40/40 | +mursal 42/43`.
- `e19`: `matched 83/91 | exact 59/83 | decided 55/56 | headline 40/40 | +mursal 42/43`.
- Diff `e18b → e19`: **`0` shifts, `0` wins, `0` regressions** (note: all `91` golden rows lie in the four Item-6 books, unchanged in decision 131).

STATUS: DONE
