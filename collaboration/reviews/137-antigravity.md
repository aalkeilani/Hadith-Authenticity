# Review 137 — Binder `e18`, Rule D (Decision 130)

**Reviewed:** `claude/130-that-is-names` @ `b49f358` (base `claude/promote-e17`)
**Reviewer:** Antigravity
**Decision:** `collaboration/decisions/130-binder-e18-explained-names.md`
**Brief:** `collaboration/claude_inbox/round-137/BRIEF.md`
**Scratch:** `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev137` (no tracked file changed; no permission blocked any check)

## Verdict

**REVISE before promotion.**

Core rule is high-value and safe on all hard gates: net `+494` scored units (`61,390 → 61,884`, exact `+517/−23`), all `23/23` lost scored units are right losses (including all `7/7` untraced + `1` hidden Muslim loss), `0/255` D1 matches eat matn text or hit non-isnad `هو`/`يعني`, Six Books sample clears `95.0%` (`38/40` exact row, `0` wrong person, `0` right bindings lost), and blind A2 acceptance holds (`59/83` exact, `55/56` decided, `40/40` headline, `0` regressions).

Three small, bounded code defects block immediate promotion (~5 lines total to fix; zero constant tuning):
1. **Blocking (scoring integrity):** Rank-5 conjunction expansion (`fusion_v49e18.py:482-488`) splits `وهو` on `' و'` into 3 fake parallel chains on `303` units (`277` Six Books + `26` Musnad; `242` Six Books units hit by D2). Because D2 now binds the original chain while leaving the two fake chains alive, `30` Six Books D2 units get brand-new (`2`) or inflated (`28`) fake multi-chain corroboration gains (up to `+0.112` on `nasai #629`, `+0.048` on `tirmidhi #1644`).
2. **Blocking (D1 chain corruption):** D1 `m[3]` (`[^،.؛:]{1,45}?`) swallows `(ح)` and appends `، ` after it on `abudawud #72`, breaking the hawala split and fusing two parallel chains into one impossible 6-man serial chain (`0.371 → 0.171`). Also swallows trailing `)` on 4 Muslim units (`#80, #106, #108, #9`), crosses two transmission verbs on 3 units (`bukhari #2509`, `muslim #232, #17`), and double-dashes inside `- ... -` on 2 units (`ahmad #5664, #14534`).
3. **Blocking (D1/D2 dash-branch precision gap):** `60/255` D1 matches take the dash branch (`f'{m[1]} - {m[2]} {m[3]} - '`), leaving literal `هو`/`وهو`/`يعني` tokens unstripped by D2 (not in `STOP`). Measured across all `54` changed dash-branch units in Bukhārī/Tirmidhī/Ibn Mājah/Aḥmad: **`14/54 (25.9%)` bind to the wrong man** (e.g. `bukhari #1339, #6420, #6463, #6486, #6512`; `muslim #136`; 9 Aḥmad units incl. `ahmad #25245 → 516` on literal `يعني`). Musnad sample exact-row precision is `31/40 (77.5%)`; combined `80`-hop sample is `69/80 (86.3%)` exact row (`89.2%` pop.-weighted).

---

## 1. Code Audit (BRIEF item 1)

**Scope & staging parity:**
- `engine/fusion_v49e17.py` (`0C2C496A14781758`) == `SCRATCH/e18/fusion_e17_final.py` byte-exact.
- `engine/fusion_v49e18.py` (`ECBB4A154027F7F8`) vs `SCRATCH/e18/fusion_v49e17.py` (`58082F96F418593D`): differs only in output filename (`six_books_fused_v68.json` vs `v67.json`) and docstring line.
- Only Rule D (`_THAT_COMMA`, `_that_comma`, `_THAT_NAME`, `_NASAB_WORD`, `_that_name`, 1 call in `extract_all_chains`, 1 call in `bind_chain`) was added; zero constants or rows edited.

**Full-corpus D1 census (`255/255` matches read individually across Six Books + Musnad):**
- Breakdown: `195` join-branch (`105` Aḥmad, `62` Bukhārī, `16` Muslim, `9` Nasāʾī, `1` Abū Dāwūd, `1` Tirmidhī, `1` Ibn Mājah) + `60` dash-branch (`38` Aḥmad, `14` Bukhārī, `4` Muslim, `3` Tirmidhī, `1` Ibn Mājah); `242` change extracted chains (`13` no-op).
- **Matn eating / false `هو` or `يعني` hits:** **`0/255`**. Zero matn clauses, zero age phrases (`وهو ابن عشر سنين`), zero editorial glosses. All `255` matches are genuine narrator explanations.
- **Concrete D1 defects found:**
  1. **Hawala corruption (`abudawud #72`):** `حدثنا المعتمر، يعني ابن سليمان (ح) ` → `حدثنا المعتمر بن سليمان (ح)، `. Appending `، ` after `(ح)` turns `(ح)` into ` ح ، `, stopping `re.split(r'\sح\.?\s+...')` and fusing `مسدد > معتمر` + `محمد بن المثنى > حماد بن زيد > أيوب > الزهري` into one serial chain `[9492, 5591, 4890, 1375, 9823, 9437]` (`fused 0.371 → 0.171`). Four Muslim units (`#80, #106, #108, #9`) also trap `)` inside `m[3]` (`اسماعيل بن جعفر)، `).
  2. **Two-verb `m[1]` (`3` units):** `bukhari #2509`, `muslim #232`, `muslim #17`. `[^\s،.؛:]+` allows a second `_THAT_V` inside `m[1]` (`حدثنا معاويه بن صالح عن ربيعه، يعني ابن يزيد، `); on `muslim #17`, `معاويه بن صالح`'s `بن` tripped `_NASAB_WORD(m[1])` and forced dash-branch (saved by D2).
  3. **Double-dash garble (`2` units):** `ahmad #5664` (`عن عثمان - يعني ابن المغيره، وهو الاعشي -، `) and `ahmad #14534` (`حدثنا القاسم - يعني ابن الفضل، وهو الحداني -، `) produce `... - وهو ... - - `, though both still happened to bind right (`9802`, `4551`).
  4. **Joint `و` mentions (`2` D1 + `9` D2 hits):** D1 `ahmad #19107` (`وكيع ويعلي بن عبيد`, valid joint Arabic, `chg=False`) and `ahmad #19252` (`وكيع وابو معاويه - وهو الضرير -`, binds `9362` for second man); D2 `9` hits across `7` joint mentions (`شعبه وروح - يعني ابن القاسم -` ×3, `يونس ومنصور`, `سفيان ويزيد`, `حجاج وروح`, `الحكم وحبيب`, `قتاده وعبد العزيز`, `وهيب ويزيد`), all already extracted as joint mentions in `e17` (and expanded by Rank-5). D1 never joined two different men's ism + nasab into a nonexistent person; its only two-man merge is `abudawud #72` via `(ح)`.
  5. **Dash-branch precision (`14/54 = 25.9%` wrong):** D1 writes `- هو/وهو/يعني X -` for kunyas, nisbas, and nasab-bearing names (`60` hits), while D2 only cleans `(?:ابن|بن)` when `_NASAB_WORD` is absent. Because `STOP = {'بن', 'ابن', 'ابو', 'ابي', 'ام', 'ال'}` omits `هو`/`وهو`/`يعني`, those tokens act as name words. Wrong binds in the `54` changed Bukhārī/Tirmidhī/Ibn Mājah/Aḥmad dash units: `bukhari #1339 → 3584`, `#6420 → 2891/2072`, `#6463 → 259`, `#6486 → 3034`, `#6512 → 3089`; `ahmad #11575 → 2573`, `#15536 → 5724`, `#15570 → 5123`, `#17558 → 426`, `#19507 → 2573`, `#19731 → 3141`, `#19739 → 1892`, `#25245 → 516`, `#27115 → 9380`.

**Full-corpus D2 census (`2,937` hits, `141` skipped by `_NASAB_WORD`, `1,155` unique forms):**
- By book: `ahmad 1,381`, `muslim 696`, `nasai 452`, `abudawud 375`, `tirmidhi 24`, `ibnmajah 5`, `bukhari 4`, `item6 0` (`14` Item 6 mentions contain substring `هو` inside names like `الهوزني`/`هوذة`/`الأهوازي`, `0` D2 matches).
- **Rank-5 `وهو` fake multi-chain corroboration (`303` units: `277` Six Books + `26` Musnad):**
  - `fusion_v49e18.py:482-488` splits any mention containing `' و'` with `'بن'/'ابن'` on side 2 into 3 chains (`original`, `s1`, `s2`). Every `- وهو ابن Y -` mention (e.g. `عمرو - وهو ابن دينار -` in `abudawud #1115`, `بريد - وهو ابن عبد الله بن أبي بردة -` in `tirmidhi #1644`, `أبي بكر - وهو ابن عياش -` in `nasai #2490`) becomes 3 chains: `[..., right_man, ...]`, `[..., 'X -' → wrong_man1, ...]`, `[..., 'هو ابن Y -' → 3584/3034, ...]`.
  - Measured on Six Books (`277` split units; `242` hit by D2): **`229` get `fused > best_single`**, of which **`30` are directly created (`2`) or inflated (`28`) by Rule D2 in `e18`**:
    - Brand-new fake corroboration (`n_used 1 → 2`): `tirmidhi #1644` (`0.092 → 0.169`, `single 0.122`, fake gain `+0.048`), `nasai #1443` (`0.124 → 0.219`, `single 0.175`, fake gain `+0.044`).
    - Largest D2-inflated fake gains: `nasai #629` (`n_used 2 → 3`, fake gain `+0.044 → +0.156`, `Δ +0.112`), `nasai #5126` (`+0.051 → +0.110`), `nasai #3046` (`+0.088 → +0.144`), `nasai #3859` (`+0.111 → +0.162`), `nasai #4124` (`+0.125 → +0.171`).
  - Musnad: `26` split units, `13` with fake `fused > best_single` (`ahmad #1739` `0.567` vs `0.358`, `#20889` `0.500` vs `0.259`).

---

## 2. Own Samples (BRIEF item 2)

Copied `SCRATCH/e18` to `rev137/work` and ran `smp_that.py fusion_e17_final.py fusion_v49e17.py` with independent seeds `13711` (`six`, pool `1,463` new bindings across `1,024` units) and `13712` (`rest`, pool `719` new bindings across `497` units). Verified every hop against full Tahdhīb rows and raw unit text.

| Sample (seed) | Pool | `n` | Exact row right | Right person / abstention | Wrong person | Unsure | Right bindings lost |
|---|---:|---:|---:|---:|---:|---:|---:|
| Six Books (`13711`) | 1,463 | 40 | **38/40 (95.0%)** | **40/40 (100%)** (`+1` `440` split tail, `+1` `1786→∅`) | **0/40 (0.0%)** | 0 | **0** |
| Musnad (`13712`) | 719 | 40 | **31/40 (77.5%)** | **31/40 (77.5%)** | **8/40 (20.0%)** | 1 | **1** (`ahmad #24414`) |
| **Combined** | **2,182** | **80** | **69/80 (86.3%)** | **71/80 (88.8%)** | **8/80 (10.0%)** | **1** | **1** |
| **Pop.-weighted** | **2,182** | **80** | **89.2%** | **92.6%** | **6.6%** | **0.8%** | **~0.4%** |

**Sample diagnostics:**
- **Six Books (`13711`) non-exact-row hops (`2`):**
  - `S12 nasai #1240` (`مفضل - وهو ابن مهلهل -`): `1786` (Rushdayn, wrong) → `∅`. Verified zero Tahdhīb rows contain `مهلهل`; right abstention.
  - `S13 muslim #7` (`اسماعيل (وهو ابن جعفر)`): `∅ → 440` (`mem=+0.905`, split-off tail chunk of backbone `439` `mem=+1.460`). Right person, split-off row (`440` grows `+32` corpus-wide, `185 → 217`).
  - Note also `S34 muslim #231` (`محمد بن عباد`): `5118` (wrong) → `10735` (right person, synthesis twin of `9388`; `10735` grows `+8` corpus-wide).
- **Musnad (`13712`) wrong (`8`), unsure (`1`), and lost right (`1`):**
  - `R01 ahmad #20296`: `اسماعيل - يعني ابن ابي خالد -` `488 → 461` (wrong; should be `446`).
  - `R09 ahmad #6593`: `حسين - يعني ابن محمد -` `3164 → 5030` (wrong; should be `1238` `الحسين بن محمد`; `5030` grows `+5`).
  - `R22 ahmad #25609`: `جرير بن حازم` (D1) `omitted → 1375` (wrong, `حماد بن زيد ... مولى آل جرير بن حازم`; should be `8651`).
  - `R26 ahmad #23144`: `يحيي` (cascade) `9645 → 6241` (wrong, al-Anṣārī d. 143H; should be `9637` al-Qaṭṭān).
  - `R30 ahmad #10836`: `محمد - يعني ابن عمرو -` `8870 → 5254` (wrong; should be `9421`).
  - `R32 ahmad #24414`: `عبد الرحمن بن ابي بكر` (cascade after D1 `مسلم بن خالد`) **`3258 → 9762` — LOST RIGHT BINDING** (`3258` al-Mulaykī narrates this hadith from al-Qāsim; `9762` is al-Qāsim's own son).
  - `R34 ahmad #6717`: `محمد` (cascade) `10795 → 4755` (wrong, Abū Ḥātim al-Rāzī d. 277H; should be `9365`).
  - `R38 ahmad #20826`: `ايوب - يعني ابن جابر -` `4799 → 9952` (wrong, `post=False`; should be `9951` `post=True`).
  - `R33 ahmad #8862` (**unsure**): `سليمان` (cascade) `8913 → 8917` (`8913` al-Ṭayālisī wrong; `8917` al-Zahrānī and `2238` al-Hāshimī both narrated from Ismāʿīl b. Jaʿfar; `0` right lost).
- **Corpus-wide right-binding loss check (`6632 → 11002`):** Full UID-delta scan found `6632` (`أبو بكر بن عياش الأسدي`, `post=True`) lost **7 right bindings in Musnad** (`#9190, #17021, #19037, #22027, #22037, #22245, #22399`) directly to unrelated `11002` (`أبو بكر بن عياش السلمي`, `post=False`, `+10` corpus-wide `80 → 90`) when D2 rewrote `ابو بكر - يعني ابن عياش -` → `ابو بكر بن عياش`. (Pre-existing `11002` stub/scoring defect exposed by D2, not a D2 rewrite error; log for backlog.)

---

## 3. Figures & Gate Verification (BRIEF item 3)

Verified `SCRATCH/e16g6Y` matches `data/canonical/` byte-exact (`8/8` outputs), all `6` staged canonical inputs in `SCRATCH/e18` match `data/canonical/`, and `ilalg6E18/fusion_v49e12.py` + `gateg6E18/fusion_v49e11.py` both match `SCRATCH/e18/fusion_v49e17.py` (`58082F96F418593D`).

| Metric | Decision 130 | Independently verified | Status |
|---|---|---|---|
| Six Books scored | `26,435 → 26,904 (+474 / −5)` | `26,435 → 26,904` (**`+475 / −6`**) | **Off by 1** (missed `muslim` idx `4283` `num='١٠'`) |
| Musnad scored | `21,452 → 21,477 (+42 / −17)` | `21,452 → 21,477 (+42 / −17)` | Exact |
| Other four scored | `13,503 → 13,503 (+0 / −0)` | `13,503 → 13,503 (+0 / −0)` | Exact |
| Total scored | `61,390 → 61,884 (+516 / −22)` | `61,390 → 61,884` (**`+517 / −23`**) | **Off by 1** (net `+494` exact) |
| Unbound hops | Muslim `2262→1734`, AD `1618→1395`, Nas `1065→1026`, Buk `802→798`, Musnad `5977→5966`, IM `678→676` | Exact on all 6 books (`Tirmidhi 754→754`, Item 6 unchanged) | Exact |
| Changed units | `1,521` (Six `1,024`, Musnad `497`) | Exact (`smp_that.py`); `bound_chains` diff in JSON is `1,024 + 496` (`1` Musnad dedupes) | Exact |
| Bukhārī 308 | `8834, 4804, 8788, 9269, 8826` | Exact (`fused 0.199 → 0.254`) | Exact |
| Dāraquṭnī (`dqg6E18`) | `79 / 78 / 79` of `92` | `79 / 78 / 79` (`24/25+55/67`, `23/25+55/67`, `23/25+56/67`) | Exact |
| ʿIlal bound (`ilalg6E18`) | `174/269` | `174/269`, SHA `C3DB8C03B2EF3D4E` byte-exact vs `e17` | Exact |
| ʿIlal Mode A / Mode B | `38 / 73 / 52` of `106`; `51/88` | Exact (`dqg6E18/modeA_frozen.json`, `g15.log`) | Exact |
| Binder golden (`gateg6E18`) | `48/50` (`23, 47` fail) | Exact (`0/50` golden mentions contain `هو`/`يعني`) | Exact |
| Tirmidhī blind | `0.285 / 0.706 (n 2,230)` | `ρ_fused 0.2849 (0.285)` (was `0.2851`), `AUC 0.706`, `n 2,230` (`6` scored units changed) | Exact |
| A2 dev | `50/60, 46/47 decided` | Exact (computed directly; note `e18/a2dev.log` on disk is stale Dec 25) | Exact |
| A2 labels | `MARFU_MUSNAD 47398→47421`, `UNRESOLVED 21697→21682` | Exact; **total rows grew `72,881 → 72,893 (+12)`** (`+4` Six + `+8` Musnad newly extracted; `MAQTU +3`, `MAWQUF +1`) | Exact (+12 rows omitted) |
| Clusters / fused / neg | `5,146 / 4,347 / 2` | Exact (`mean_gain 0.0996 → 0.1008`; Muttafaq `245 → 242`, median `0.484 → 0.488` — good: 3 Bukhārī/Muslim chains deduplicated to identical chains after Muslim fixes) | Exact |
| Item D / Item G | not listed | Item D `61,884` rows, `gate_bad 0`; Item G `7,483` rows (was `7,510`, `-27` in Tirmidhī sample overlap), `1` zero-width (was `2`), width median `0.110` | Clean |

---

## 4. Acceptance Goldens (BRIEF item 4, reviewer-run)

- **Blind A2 acceptance (`golden/golden_a2_labels.jsonl`, aggregate counts only):**
  - `e17` canonical: `matched 83/91 | exact 59/83 | decided 55/56 | headline 40/40 | headline+mursal 42/42`.
  - `e18` (`SCRATCH/e18/a2_labels_v5.jsonl`): `matched 83/91 | exact 59/83 | decided 55/56 | headline 40/40 | headline+mursal 42/42`.
  - Diff `e17 → e18`: **`0` shifts, `0` wins, `0` regressions**.
- **Binder golden (`golden/golden_terminal_pairs.jsonl`):** `48/50` (`fail 23, 47`), unchanged; `0/50` mentions hold `هو`/`يعني`.
- **Parser acceptance goldens (`golden_item6_acceptance`, `golden_f1_*_acceptance`):** unaffected (no parser touched).

---

## 5. Lost Units Audit: All 7 Untraced + Hidden 23rd Unit (BRIEF item 5)

**Result: `7/7` untraced lost units are RIGHT LOSSES (`23/23` total lost units across all 11 books are right losses; `0` wrong losses of scored units).**

1. **`nasai #3863`** (`مفضل - وهو ابن مهلهل -`): `e17` bound bogus `1786` (Rushdayn b. Saʿd) → `e18` `∅` (al-Mufaḍḍal b. Muhalhil is absent from Tahdhīb table). **Right loss.**
2. **`ahmad #1600`** (`عبد الله - يعني ابن حبيب بن ابي ثابت - > حمزه بن عبد الله > ابيه > سعد`): `e17` bound bogus `3034` (`عبد الله بن أبي قتادة`) `> 8697` (`حمزة بن عبد الله بن عمر`) `> 3482` (`ابن عمر`)! `e18` fixed **both** `2821` (`عبد الله بن حبيب بن أبي ثابت`) AND `1403` (`١٥٠٨ - ص: حمزة بن عبد الله عن أبيه عن سعد بن أبي وقاص حديث: أما ترضى أن تكون مني بمنزلة هارون من موسى` — literally this hadith!), leaving unnamed father `أبيه → ∅`. **Right loss.**
3. **`ahmad #5112`** (`مرثد - يعني ابن عامر ... الهنائي -`): `e17` bound bogus `1659` (`داود بن عامر`) → `e18` `∅` (Musnad-only narrator absent from Tahdhīb). **Right loss.**
4. **`ahmad #19982`** (`الضحاك - يعني ابن يسار -`): `e17` bound bogus `3797` (`عراك بن خالد`) → `e18` `∅` (absent from Tahdhīb). **Right loss.**
5. **`ahmad #21920`** (`علي - يعني ابن مبارك -`): `e17` bound bogus `3986` (`علي بن مجاهد`) → `e18` `∅` (article-in-patronymic backlog vs `3983` `علي بن المبارك`). **Right loss.**
6. **`ahmad #24698`** (`بشر - يعني ابن مفضل -`): `e17` bound bogus `3197` (`عبد الأعلى بن القاسم`) → `e18` `∅` (article-in-patronymic backlog vs `699` `بشر بن المفضل`). **Right loss.**
7. **`ahmad #25803`** (`علي، يعني ابن مبارك،`): `e17` silently dropped him and falsely scored `[3542, 6241, 6869, 8490, 8417]` → `e18` D1 restored his slot as `∅` (backlog vs `3983`). **Right loss.**
8. **Hidden 23rd lost unit (`muslim` idx `4283`, `num='١٠'`, missed in Decision 130):** `e17` had `[None, None, 9437 (الزهري, wrong for ابن سيرين), 7302]`, falsely scored `0.669` (leading `None`s only). `e18` bound `حماد (يعني ابن زيد)` (to `1364`, leaving internal `None` on `ايوب وهشام`), dropping the bogus `0.669` score. **Right loss.**
9. **Other 15 lost units verified:** all `12` `4160`/`516`/`9277` drops + `3` Bukhārī drops (`#3399, #4609` restoring missing Ibn ʿAbbās slot; `#5143` restoring missing Zakariyyāʾ b. Abī Zāʾidah slot) are **right losses** (`15/15`).

---

## Required Revisions for Re-review

1. **Fix Rank-5 `وهو` fake split (`fusion_v49e18.py:482-488`):** do not split on `' و'` when side 2 starts with `هو ` or `هي ` (eliminates fake 2-/3-chain corroboration across all `303` units, including all `30` D2 units inflated in `e18`).
2. **Tighten D1 (`_THAT_COMMA`):** exclude `()` from `m[3]` (or run `_HAWALA_PAREN` before D1 and block `()` / `\sح\b`), prevent `m[1]` from crossing another `_THAT_V` or `-`. Fixes `abudawud #72` broken hawala, 4 Muslim stray `)`, 3 two-verb `m[1]` hits, and 2 double-dash hits.
3. **Extend D2 (`_that_name`) to strip `- هو/وهو/يعني ... -` and `(وهو/يعني ...)` for kunyas, nisbas, and nasab-bearing names** when the inner text starts with `(?:ابن|بن|ابو|ابي|ابا|ال)`: join with `' بن '` if `m[1]` lacks `بن`/`ابن` and inner starts with `ابن|بن`, else join with `' '` (skipping `ابن عم` or similar non-ism forms if desired). Fixes the `14/54` dash-branch wrong binds and `muslim #136`.
4. **Update Decision 130 figures:** Six Books `+475 / −6`, Total `+517 / −23` (citing `muslim` idx `4283` `num='١٠'`), A2 row growth `72,881 → 72,893 (+12)`, fresh `a2dev.log`, and note the `7` `6632 → 11002` Musnad losses in Costs/Backlog.
5. **Backlog only (non-blocking):** `6632` vs `11002` (`-7` Musnad), `440` split tail of `439` (`+32`), `10949` (`+11`), `10735` (`+8`), `1238` vs `5030`, `9951` vs `9952`, article-in-patronymic (`علي بن مبارك`, `بشر بن مفضل`), and `زكرياء`.

STATUS: DONE
