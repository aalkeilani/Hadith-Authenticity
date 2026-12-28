# Review 140 — Page order, Musnad sections, and clamp revised (Decision 131)

**Reviewed:** `claude/131-page-order` @ `5febbea` (base `9ebe038`)
**Reviewer:** Antigravity
**Decision:** `collaboration/decisions/131-page-order.md`
**Brief:** `collaboration/claude_inbox/round-140/BRIEF.md`
**Scratch:** `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev140` (no tracked file changed; no permission blocked any check)

## Verdict

**PROMOTE.** Promote decisions 130 and 131 to `data/canonical/` together.

All three blocking defects of review 139 are fixed with no new Bukhārī, page-order, or self-loop breakage. Across the whole corpus, **`340/345` (`98.6%`)** resolved sections name the right Companion (`4` newly found wrong/corrupt rows cause `0` clamps; only known mixed row `969` causes `1`), and **`494/501` (`98.6%`)** accepted clamps are exact right row and person (`59/60 = 98.3%` in independent sample `seed=14001`; defect rate cut `13×` from `19.0%` in review 139 to `1.4%`, with `0/501` self-loops and `0/501` pointer/fragment rows). Independent refused sample (`seed=14002`, `n=50`) is **`45/50` (`90.0%`)** right refusals (`5` conservative refusals). Every figure in Decision 131 matches independently, and the reviewer-run blind A2 acceptance gate holds with `0` shifts and `0` regressions.

Non-blocking doc fixes for the promotion PR (no rebuild needed):
- Fix two count typos in `collaboration/decisions/131-page-order.md`: `501` is clamped *chains* across `474` distinct units (not `501` units), and `51 of 501` (not `502`).
- Clarify `«بشر الخثعمي»`: `SECT` *does* match `[حديث] بشر الخثعمي` (`1,333 → 1,337` headings), but `#18957` starts with `* 18957 -`, so `UNIT` leaves it inside `#18956` (unchanged from `musnad_segment.py`).
- Log in Costs/backlog: `6` in-scope wrong clamps (`3` bare `عمه`, `2` `waw`-split inside `- ... -` gloss, `1` `CLIENT` strip on `#11554`), `4` zero-clamp wrong/corrupt resolved sections (`9806`, `8508`, `8534`, `585`), and `39` valid `e19` units lost to precision tightening (zero wrong bindings introduced).

---

## 1. Review 139 Blocking Defects & Staging Parity (BRIEF item 1)

**Staging parity:** `e19b/fusion_v49e17.py` == `engine/fusion_v49e18.py` (`8f2b62828019a6af`, byte-exact). `e19b/musnad_fusion13.py` differs from `engine/musnad_fusion14.py` only in docstring, `'fusion_v49e17.py'` vs `'fusion_v49e18.py'`, and output filename (`v10` vs `v11`). Fresh `engine/page_order.py` matches `e19b/<book>.txt` byte-exact on all 5 Six Books (other 4 books byte-exact same as `e19`); fresh `page_order.py` + `musnad_segment2.py` matches `e19b/musnad_units.jsonl` byte-exact. CR/LF vs LF determinism holds on **all 6/6 books**.

1. **Defect 1 — Bukhārī preface + vol 6 p.5 (`engine/page_order.py`): FIXED.**
   - Vol 1 front cut now drops `152` pages (`126 → 152`: `+27` preface pages `v1p151..p177` dropped, `−1` `v6p5` restored). Only `v1p151` and `v1p153` had `مثل:\n• [` in the dropped range.
   - `e19b/bukhari.txt` opens at `--- [صفحة 179] ---` (`١ - كيف كان بدء الوحي ... • [١] حدثنا الحميدي`).
   - `six_books_fused_v67.json` Bukhārī units: `6,986 → 6,984`; first unit is `'١'` (`bound_chains [[2863, 8883, 10949, 4732, 3895, 9186]]`, `fused 0.2096`); `e19[2:] == e19b` byte-exact. Fake `pos 0` (`٦٢`) and `pos 1` (`٢٨`) are gone from `six_books_fused_v67.json`, `a2_labels_v5.jsonl` (`6,984` rows, `pos 0 = '١'`), and `item7_cluster_units_v7.jsonl` (`pos 0 = '١'`).
   - Vol 6 page 5 (`٦٢ - كتاب التفسير`, `باب ما جاء في فاتحة الكتاب`) is restored (`in e19: False`, `in e19b: True`).
   - Audited opening pages of Bukhārī vols 2–9: all 8 start on p.5 directly on genuine Kitāb/Bāb text (`0` preface/title leaks, `0` drops).

2. **Defect 2 — Clamp self-loops (`engine/musnad_fusion14.py`): FIXED.**
   - `section_comp in bound` blocks all **`33`** self-loop candidates (`10` `ابي سعيد الخدري`, `5` `انس بن مالك`, `3` `عبد الله بن عمر`, `2` `ابن عباس`, `2` `ابي هريره`, `2` `سبره بن معبد`, `9` singletons — including all `8` twin loops `8826→6850` and `#27182` `6787→6787`).
   - Clamped chains naming the same man twice: **`0/501`**.
   - Single-chain (`n_used == 1`, `best_single != None`) units scoring above `best_single`: `e18b 104` (Ahmad `43`) → `e19 119` (Ahmad `58`) → **`e19b 104` (Ahmad `43`)**. All clamp-caused phantom inflations are gone; only the known pre-existing `104` remain.

3. **Defect 3 — `resolve_section`, `_unit`, and `musnad_segment2.py`: FIXED.**
   - Every Review 139 wrong section is fixed except known mixed row `969`: `6850→8826` (`ابي سعيد الخدري`), `8167→10120` (`رافع بن خديج`), `8322→8321` (`اسماء بنت يزيد`), `8496→8374` (`ام حبيبه`), `4190→9219` (`عمرو بن سلمه`), `5614→5615` (`معمر بن عبد الله`), `9051→2592` (`طارق بن عبد الله`), `6695→6698`, `6903→6902`, `7007→7013`, `2358→2357`, `3327→9757`, and `6727/981/8509/8298/6577 → None`.
   - Keeping `'الله'` resolves all `عبد الله بن ...` sections (`345` sections, `19,644` units, `95.3%` Companion agreement on `14,824` chains).
   - `_unit` adding `'عبيد'` and `['ام']` recovers all `11` valid kin clamps cited in review 139 (`6` `عبيد الله بن جرير`, `4` `عبيد الله بن ابي رافع`, `1` `#26566` `زينب بنت ام سلمه → 8511`).
   - `musnad_segment2.py`: `27,028` units, `0` body/num/continuation diffs vs `e19`; headings `1,333 → 1,337` (`+4`, `0` false positives, `0` removed): `حكيم بن حزام` (`17` units `#15311..15328`), `عباده بن الصامت` (`1` unit `#17797`), `امراه يقال لها` (`2` units `#20782..20783`), and `[حديث] بشر الخثعمي` (matched at pos `5,743,484`; `0` units assigned only because `* 18957 -` does not match `UNIT` and stays inside `#18956`).

---

## 2. Full Audit of All `345` Resolved Sections & Generation-5 Limit (BRIEF item 2)

Audited all `345/345` resolved sections (`335` single-candidate + `10` of `20` multi-candidate settled by votes; `19,644` units), checking all `47` zero-agreement sections, all `13` kunya/alias matches, all `4` `is_sahabi=False` matches (`8511, 10120, 5894, 11027`), all `5` `tabaqa in {2,3,4}` matches, and all suspect headers against Tahdhīb rows and Musnad unit texts.

- **Exact right Companion row:** **`340/345` (`98.6%`)**.
- **Wrong or corrupt rows (`5/345`, `1.4%`) — causing `1` clamp total:**

| Section | Units | Resolved UID | Defect | Clamps |
|---|---:|---:|---|---:|
| `الحارث بن زياد` | 2 | `969` | Known mixed row (`شامي` header, Companion `الساعدي` Taqrīb) | **1** (`#17937`) |
| `ابي طريف` | 1 | `9806` | Wrong man: matches kunya of ʿAdī b. Ḥātim (converted 9/10H), but `#15437` is Abū Ṭarīf at Siege of Ṭāʾif (8H); binder bound `6944` | **0** |
| `ام حكيم` | 1 | `8508` | Wrong woman: `بنت وداع الخزاعية`, but `#27091` explicitly names `ام حكيم بنت الزبير` (`8505`); binder bound `8505` | **0** |
| `ام العلاء الانصاريه` | 3 | `8534` | Wrong woman: `7997` (`عمة حزام بن حكيم`, `د`), whereas `#27457..27459` (ʿUthmān b. Maẓʿūn via Khārija b. Zayd) is `8533` (`7996`, `خ س`), missed because nasab precedes `الأنصارية` | **0** |
| `اوس بن اوس` | 3 | `585` | Corrupt split commentary-fragment row (`أوس بن أوس، وأوس بن أبي أوس، واحد...`) instead of main entry `583` (`أوس - ٤:` unstripped); same Companion | **0** |

**Is generation 5 (`tabaqa > 4`) a sound limit?** **Yes, empirically sound on this table:**
- Whole-table distribution of `is_sahabi=True` (`788` rows): `tab=1: 351`, `tab=2: 8`, `tab=3: 13`, `tab=4: 2`, **`tab=5: 0`**, `tab=6: 4`, `tab=7: 3`, `tab=8: 2`, `tab=10: 1`, `tab=None: 404`.
- **Cut rows (`tab >= 5`, `10` rows):** **`9/10`** are genuine non-Companions (`981, 3909, 4819, 5073, 5373, 6621, 8323, 8496, 8720`, incl. `981` and `8496` from review 139). Only **`1/10`** is a real Companion mis-joined to a namesake Taqrīb row: **`5422`** (`مزيدة بن جابر العبدي`, `وفد على النبي ﷺ`, joined to `مزيدة ابن جابر آخر`, `tab=6`; `0` Musnad sections).
- **Kept generations 2–4 (`tab in {2,3,4}`, `23` rows):** `16/23` are real Companions or mukhaḍramūn/disputed-ṣuḥba (`4274` `tab=3`, `3724` `tab=3`, `9748` `tab=4`, `1073` `tab=3` mis-joined to namesakes; `6844` `tab=3`, `2535` `tab=2`, etc.), while `7/23` are Tābiʿīn (`469` `d=131`, `3039`, `3335`, `4187` `d=70`, `6182`, `6335` `d=103`, `9344`). **`0/7` Tābiʿīn resolve any Musnad section**; all **`5/5`** `tab in {2,3,4}` rows that resolve Musnad sections are real Companions (`4274` `عمران بن حصين`, `9748` `عبد الرحمن بن ابي بكر`, `3724` `عتبه بن غزوان`, `6844` `ابي سعيد بن المعلي`, `2535` `صعصعه بن معاويه`).
- **`is_sahabi=True, tabaqa=None` (`404` rows):** `0` late narrators leak through (the only `med_death > 110` rows are death-year typos on real Companions `5602 d=166`, `4365 d=133`, `5615 d=209`).
- **`SAYS_SO` on `is_sahabi=False` (`16` rows):** **`16/16` (`100%`)** genuine Companions (`0` false positives across all `11,044` rows). Note `106` `is_sahabi=False, tabaqa=1` rows remain excluded by design (precision over recall).

---

## 3. Clamp Audit — Own Samples & 100% Whole-Corpus Census (BRIEF item 3)

**Full corpus census (`1,463` clamp candidates across `345` resolved sections):** **`501` accepted** (`474` distinct units, `147` sections) and **`962` refused** (`929` `clamp_fits_false`, `33` `self_loop`).

**Whole-corpus audit of ALL `501/501` accepted clamps:**

| Outcome | Count / 501 | Share | Exact units / cause |
|---|---:|---:|---|
| **Exact right row & person** | **494** | **98.6%** | All `96/96` bare `ابيه/ابي/ابوه/اباه` right; `0` self-loops; `0` pointer/fragment rows |
| Bare `عمه` kin-only bug | **3** | 0.6% | `#21882, #21883` (`ابن/عماره بن خزيمه < عمه → 1573`), `#23751` (`جبر بن عتيك < عمه → 838`, brother not nephew). All `3/3` bare `عمه` clamps in corpus are wrong. |
| `waw`-split inside `- ... -` gloss | **2** | 0.4% | `#13708` (`النضر بن انس - وانس يومئذ حي - → 574`), `#21885` (`عماره بن خزيمه ... - وخزيمه الذي → 1573`); skips the Tābiʿī son. |
| `CLIENT` strips `مولي` off namesake | **1** | 0.2% | `#11554` (`ابي سعيد مولي المهري → 8826`, Tābiʿī mawlā clamped to Abū Saʿīd al-Khudrī). |
| Known mixed row `969` | **1** | 0.2% | `#17937` (`الحارث بن زياد → 969`, out of scope). |
| **Total wrong clamps** | **7** | **1.4%** | `6` in-scope (`1.2%`) + `1` known row `969` (down from `87/458 = 19.0%` in review 139) |

**Independent reviewer samples:**
- **Accepted (`seed=14001`, `n=60` of `501` via `section_stats.py`):** **`59/60` (`98.3%`)** exact right row, **`1/60` (`1.7%`)** wrong (`A35 #21885` `عماره بن خزيمه ... - وخزيمه الذي → 1573`), matching the `98.6%` whole-corpus census.
- **Refused (`seed=14002`, `n=50` of `962`):** **`45/50` (`90.0%`)** right refusals (`43` non-section narrators, mawlās, editorial dashes, or non-names + `2` self-loop blocks `R02 #8823`, `R12 #11046`). **`5/50` (`10.0%`)** right Companion refused: `4` acceptable conservative refusals (`R11 #4312` `ابيه ابن مسعود`, `R13 #2156` `ابن عمر وابن عباس`, `R40 #23761` `جده`, `R41 #1429` `ابيه < جده -`) and `1` (`R23 #27247` `معمر بن عبد الله العدوي`) rejected because `NISBA` now fires against `5615`'s 120-char truncated Tahdhīb header.

---

## 4. Diff `e19 → e19b`: Complete Audit of Changed & Lost Units (BRIEF item 4)

- **Six Books & Item 6:** only Bukhārī changed (`6,986 → 6,984`, removing the `2` fake preface units; `e19[2:] == e19b` byte-exact). All 9 other books identical.
- **Musnad (`254` units changed):** `109` gained, `72` lost, `38` score up, `5` score down, `8` same score diff, `22` both unscored diff.
  - All **`5` score-down units** (`#11251, #11554, #11685, #11743, #11798`) are `ابي سعيد الخدري` switching from dead pointer `6850` to backbone `8826` (`4/5` right; `#11554` is the `CLIENT` defect noted above).
  - **`109` gained units:** clean gains from restoring `'الله'`, kunya matching (`ابي موسي +22`, `ابي جحيفه +12`, `ابي برزه +5`, `ابي بكر الصديق +1`, `ام عامر +1`, `ام حبيبه +1`, `ام عطيه +2`), and `_unit` `'عبيد'/'ام'` (`جرير +6`, `ابي رافع +4`, `ام سلمه +1`).
- **Complete partition of ALL `72/72` lost scored units (`e19 → e19b`):**
  - **`33/72` RIGHT LOSSES** (defective `e19` clamps removed): `13` `هلب الطائي` exact self-loops, `9` `ابي سعيد الخدري` (`8` twin loops `8826→6850` + `#11044` pre-corrupted `8826`), `1` `#27182` `ابي رافع` self-loop, `1` `#13881` `انس` self-loop, `8` wrong-row clamps (`3` `5614`, `1` `#15540` `969`, `1` `8298`, `1` `6727`, `1` `8509`, `1` `1791`), and `1` `#9728` (corrupted merged chain `4891` repeated, `fused 0.300` vs `bs 0.064`, dropped when `- المعني -` hit `NISBA`).
  - **`39/72` VALID `e19` UNITS LOST (precision-over-recall tightening; all become `None`, `0` wrong bindings introduced):**
    1. **`18`** unflagged Companions (`is_sahabi=False, SAYS_SO=False`): `6` `يعلي بن اميه` (`6468`, `tab=1`), `4` `حذيفه بن اليمان` (`1076`, `tab=1`), `2` `اسماء بنت ابي بكر` (`11021`), `2` `ام فروه` (`8538`, blocked by `عم[هت]` in `SAYS_SO`), `1` `الحسين بن علي` (`8676`), `1` `سعد بن عباده` (`8822`), `1` `المهاجر بن قنفذ` (`8066`), `1` `ام المنذر بنت قيس` (`9873`).
    2. **`5`** duplicate-row multi-candidate ties with `0` votes (`resolve_section → None`): `4` valid non-self-loop `هلب الطائي` (`#21968, #21971, #21978, #21979`, `4581→9598`, tied `8074/9598`) and `1` `#17598` `مالك بن ربيعه` (tied `5300/5301`).
    3. **`15`** `NISBA` rejections now active after `_names = _tokens` stripped `ال`: `9` variant/scribal nisbas (`6` `عمرو بن خارجه الثمالي/الخشني`, `1` `#18999`, `1` `#21915`, `1` `#15526`), `3` truncated 120-char Tahdhīb headers (`#20529, #20539` `مالك بن الحويرث الليثي`, `#15849` `مجاشع بن مسعود البهزي`), `2` 2nd-man nisba `الخدري` inside `ابي هريره وابي سعيد الخدري` (`#8027, #8424`), and `1` place name `بذي العواري` (`#15527`).
    4. **`1`** `#27441` (`انيسه بنت خبيب`, `خبيب بن عبد الرحمن < عمته`): `_tokens` turns `الرحمن` into `رحمن`, and `FILL` contains both `'عبد'` and `'رحمن'`, emptying `set(x) - FILL`.

---

## 5. Figures & Blind A2 Acceptance Gate (BRIEF items 5–6)

Ran `round-139/count_units.py e18b e19b` and `round-140/section_stats.py e18b e19b 14001` from `rev140/`.

| Metric | Decision 131 | Independently verified (`e18b → e19b`) | Status |
|---|---|---|---|
| Scored units (11 books) | `61,954 → 62,637 (+895 / −212)` | Exact on all 11 books (`bukhari 6,260→6,304 +51/−7`, `ahmad 21,481→22,009 +657/−129`, all others exact) | **Exact** |
| Changed units & unbound hops | `2,080`; all 6 book counts | Exact (`95+214+116+96+93+1466 = 2,080`; Ahmad `above best single 786→812`, `n_used==1` above best `43→43`) | **Exact** |
| Musnad cause split (`section_stats.py`) | `922` text / `544` clamp (`+380/−86`) | Exact (`text +277/−43/602`, `clamp +380/−86/78`) | **Exact** |
| Sections & Companion agreement | `345` (`19,644`), old `14` (`4,733`); `95.3%` of `14,824` (old `38.8%` of `3,125`), `10` by votes | Exact (`clamped chains 501`, `with the man twice 0`; `474` distinct units — fix doc typo `units`/`502`) | **Exact** |
| Tirmidhī blind | `ρ 0.288 → 0.288`, `AUC 0.709 → 0.710` (`n 2,233 → 2,263`) | Exact (`ρ 0.2882 → 0.2875`, `AUC 0.7090 → 0.7100`, strictly monotonic `0..5`) | **Exact** |
| A2 dev & labels | `50/60, 46/47`; `72,893 → 73,136` | Exact (`MARFU_MUSNAD 47,428→48,848`, `UNRESOLVED 21,675→20,592`, `MAWQUF 1,600→1,543`, `MAQTU 1,122→1,074`, `HUKMAN 654→665`, `MURSAL 414→414`) | **Exact** |
| Clusters, Item D, Item G | `5,146→5,809`, fused `4,342→4,881`, neg `3→3`, mean `0.1001→0.0996`, agreed `240→239` | Exact (`r17_fuse20.log`, `r17_itemD.log`: `62,637` rows `gate_bad 0`; `r17_itemGcal.log`: `7,557` rows, `|S50−fused|` med `0.0149`, width `0.110`, Tir AUC `0.710`) | **Exact** |

**Blind A2 acceptance (`golden/golden_a2_labels.jsonl`, reviewer-run, aggregate counts only):**
- `e18b`: `matched 83/91 | exact 59/83 | decided 55/56 | headline 40/40 | +mursal 42/43`.
- `e19b`: `matched 83/91 | exact 59/83 | decided 55/56 | headline 40/40 | +mursal 42/43`.
- Diff `e18b → e19b` and `e19 → e19b`: **`0` shifts, `0` wins, `0` regressions**.

STATUS: DONE
