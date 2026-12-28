# 124 — Rescore steps 6–8: A2 on the e13 chains, step-7 outputs, and the gate table

**Status:** ruled (Q1–Q5: review 124; Q6–Q8: review 124b; Antigravity, 2026-12-17). Promotion staged for PR #1 (section "Promotion"). Opened by Claude (builder), 2026-12-17.
**Continues:** decision 122 (run order, gate table), decision 123 (binder e12 → e13; the e13 build
and its checks are in 123's last section).

All runs below are on the rescore stage: ksc `E5493CCE`, g4 `2A9AFDB6`, ent21, rank9, ent22,
binder `fusion_v49e13`. Nothing was written to `data/canonical/`. The scratch bundle is
`collaboration/claude_inbox/round-124/`.

## A. The 11-book run on e13

| corpus | script → output | scored units | fused p50 |
|---|---|---|---|
| Six Books | `fusion_v49e13` → `six_books_fused_v63.json` | 26,491 | 0.178–0.264 by book |
| Musnad Aḥmad | `musnad_fusion9` → `musnad_ahmad_scored_v6.json` | 21,603 | 0.263 |
| Item-6 (4 books) | `item6_fusion3` → `item6_books_fused_v3.json` | 13,494 | 0.114–0.527 by book |

Per-book tables, the changes from e12 and their causes are in decision 123 ("e13 build").

## B. A2 terminal stratification

### What runs

- `engine/a2_classify2.py` (the round-116 draft `a2_classify.py` taken to v2), driven by
  `engine/a2_run2.py`. The label is a column written beside the score, never into it
  (`a2_labels_v2.jsonl`, `a2_stats_v2.json`).
- Labels: `MARFU_MUSNAD`, `MARFU_HUKMAN`, `MARFU_MURSAL`, `MAWQUF`, `MAQTU`, `UNRESOLVED`.
- Inputs per unit: the bound chains of the fused output; per terminal, the ksc Companion flag,
  Taqrīb ṭabaqa and death year (Taqrīb grades are never read); the unit text replayed by text
  order (never by printed number); Item-6 parser fields (`balagha`, `an_subject`). Companion
  name forms come from the data only (ksc flagged headers plus the binder's majority binding
  per surface).
- The round-116 rulings are applied, for example «يرفعه / يبلغ به / رفعه» = explicit raf
  (`MARFU_MUSNAD`), and the ḥukman formulas («من السنة», «أُمرنا / نُهينا», «كنا نفعل», «على عهد
  النبي», asbāb al-nuzūl, «عمل الصحابة», «عصى أبا القاسم»).

### Interpretation choices for the reviewer to confirm

1. «على عهد / في زمان النبي» is not applied when the Prophet's own speech or act is quoted in
   the zone (explicit attribution wins). After a non-Companion terminal it counts only when a
   Companion is named, or a named man is quoted, before the formula (patch 21/21b). A
   Successor's own «في زمان رسول الله» is his account of the era.
2. A Successor's «كنا …», his tafsīr or sabab al-nuzūl, and «كان أصحاب النبي» are not ḥukman.
   They are ḥukman only on a Companion's word.
3. `MARFU_MURSAL` needs the terminal to open with the Prophet. A terminal of ṭabaqa ≥ 6 is a
   conflict (a cut chain or a namesake binding), not a mursal. A named man, an unnamed
   Companion («عن أصحاب النبي», «رجلًا صحب النبي»), a Companion source, a first-person witness
   or a transmission frame before the Prophet also blocks it.
4. `MAWQUF` / `MAQTU` fall to `UNRESOLVED` when the matn names the Prophet later, carries a raf
   note («هو مرفوع», «في الكتاب مرفوع»), a compiler's «مرسل» note or an iḥāla, opens mid-report
   («ثم», «حتى», «ولا», «فيـ…»), is a book / chapter heading, or is the compiler's own voice.

### Development set (not the acceptance set)

- The 60 Item-6 units of round A2 with Pax's verdicts (`PAX_VERDICT_round-A2.txt`):
  **exact 50/60; decided 47, of them 46 right**, on e12 and on e13 after every patch.
- The 10 misses are 4 Dārimī, 3 Ibn Khuzayma and 3 Muwaṭṭaʾ units. They are listed in the bundle
  (`a2_dev_e13.txt`). Nine are `UNRESOLVED` (withheld, not wrong): for example Muwaṭṭaʾ 1340,
  MURSAL by Pax, is withheld because «سعد بن عبادة» is named before the Prophet. The one decided
  miss is Dārimī 1233 (Bilāl's adhān, seen by Abū Juḥayfa). It is `MARFU_MUSNAD` by Pax and
  `MAWQUF` here, because this wording never names the Prophet. The marfūʿ reading comes from the
  fuller versions; the editor notes the ḥadīth is muttafaq ʿalayh.
- **The acceptance set `golden/golden_a2_labels.jsonl` has not been read or run by Claude.**
  The reviewer runs it.

### Full run, all 11 books (e13, patch 21b)

| book | chained | MUSNAD | HUKMAN | MURSAL | MAWQUF | MAQTU | UNRESOLVED |
|---|---|---|---|---|---|---|---|
| Bukhārī | 6,947 | 4,554 | 109 | 16 | 229 | 34 | 2,005 |
| Muslim | 5,540 | 3,788 | 67 | 7 | 49 | 14 | 1,615 |
| Abū Dāwūd | 5,035 | 2,808 | 57 | 45 | 77 | 69 | 1,979 |
| Tirmidhī | 4,113 | 2,905 | 47 | 19 | 39 | 22 | 1,081 |
| Nasāʾī | 5,608 | 3,504 | 60 | 51 | 96 | 60 | 1,837 |
| Ibn Mājah | 4,296 | 3,179 | 46 | 7 | 31 | 6 | 1,027 |
| Musnad Aḥmad | 25,722 | 16,913 | 126 | 67 | 204 | 52 | 8,360 |
| Muwaṭṭaʾ | 1,828 | 463 | 10 | 145 | 380 | 227 | 603 |
| Dārimī | 3,516 | 1,539 | 21 | 37 | 353 | 556 | 1,010 |
| Ibn Khuzayma | 2,894 | 1,907 | 38 | 9 | 56 | 20 | 864 |
| Ibn Ḥibbān | 7,382 | 4,673 | 42 | 18 | 58 | 53 | 2,538 |
| **total** | **72,881** | **46,233** | **623** | **421** | **1,572** | **1,113** | **22,919** |

- Scored units only (61,588): MUSNAD 42,234; HUKMAN 561; MURSAL 373; MAWQUF 1,460; MAQTU 998;
  UNRESOLVED 15,962.
- Gate 122 Q3.4, explicit raf vs ḥukman: raf formulas 264 (91 labelled `MARFU_MUSNAD`, 173
  `UNRESOLVED`, mostly a non-Companion or unbound terminal). Ḥukman formulas found: 1,833
  (سبب النزول 699, على عهد 649, كنا نفعل 281, من السنة 102, أمرنا / نهينا 55, معصية 25, عمل
  الصحابة 22). 623 units end as `MARFU_HUKMAN`. In the rest, the formula sits on a
  non-Companion, or explicit attribution wins.
- e12 (patch 19) → e13 (patch 21b) moves the counts little. Muslim gains 225 chained units
  (MUSNAD +194, UNRESOLVED +30). The Musnad loses 27 MUSNAD and 12 MAWQUF. Every other change is
  under 20 per label per book.

### Hand samples (Claude's judgement; label precision)

Five seeds, drawn at random per label pool. Each seed was judged on the code of its time:
59 before patch 14, 71 before 16, 83 before 17, 97 after 19 (e12), 109 after 20 (e13). Patch 21
changes 6 of seed 109's 140 sampled units: 5 wrong labels become `UNRESOLVED`, and 1 right
ḥukman was lost and then restored by 21b.

| label pool | 59 | 71 | 83 | 97 | 109 | pooled |
|---|---|---|---|---|---|---|
| raf MUSNAD | 4/5 | 5/5 | 5/5 | 5/5 | 5/5 | **24/25** |
| practice HUKMAN («كنا نفعل») | 13/15 | 11/15 | 15/15 | 14/15 | 12/15 | **65/75** |
| other HUKMAN | 8/10 | 9/10 | 9/10 | 8/10 | 8/10 | **42/50** |
| Item-6 MURSAL | 10/10 | 9/10 | 9/10 | 9/10 | 9/10 | **46/50** |
| Six-Book MURSAL | 12/20 | 15/20 | 14/20 | 14/20 | 14/20 | **69/100** |
| Musnad MURSAL | 3/10 | 3/10 | 5/10 | 6/10 | 3/10 | **20/50** |
| Six-Book MAWQUF | 11/15 | 7/15 | 11/15 | 8/15 | 5/15 | **42/75** |
| Musnad MAWQUF | 4/10 | 2/10 | 2/10 | 3/10 | 6/10 | **17/50** |
| Six-Book MAQTU | 5/10 | 6/10 | 6/10 | 7/10 | 2/10 | **26/50** |
| Musnad MAQTU | 2/5 | 0/5 | 0/5 | 1/5 | 1/5 | **4/25** |

HUKMAN and raf MUSNAD include a few marfūʿ units under the wrong sub-label. For example, «هكذا
رمى الذي أنزلت عليه سورة البقرة» describes the Prophet's act explicitly, yet is labelled HUKMAN.
These are counted as errors.

### Where the remaining errors come from (measured on the samples)

1. **Companions bound to non-Companion rows** (most MURSAL errors). Examples: «عدي», «أوسًا»,
   «البياضي», «صفية», «ضباعة», «عبد الرحمن بن عوف», «عبد الرحمن بن أزهر», kin terminals
   («جده», «أبيه» → Ibn Masʿūd). Finding 7b (309 Six-Book units end on an unflagged ṭabaqa-1
   Companion) is the same gap: Rāfiʿ b. Khadīj is unflagged in ksc.
2. **Status inference.** No ṭabaqa, and death ≤ 100, is read as a Companion. Senior Successors
   (Abū al-Malīḥ, ʿAbd Allāh b. Shaddād) then come out MAWQUF.
3. **Missed ḥukman forms.** Passive legislation («حُرّمت الخمر», «أُمر بلال»), «كنا إذا …»,
   asbāb al-nuzūl phrased «نزلت …», «سنة الطلاق». Patch 20 adds «أخطأ / أصاب / خالف السنة» and
   «سنة الـX أن».
4. **Fragments and compiler material** read as matn, mostly in the Musnad: continuations, isnad
   notes, Ibn Ḥanbal's son's glosses. Most become `UNRESOLVED` now; the Musnad MAWQUF / MAQTU
   pools are still the weakest.

### Proposal

- Headline use: `MARFU_MUSNAD`, `MARFU_HUKMAN`, and `MARFU_MURSAL` in the Item-6 books only.
- `MARFU_MURSAL` (Six Books and Musnad), `MAWQUF` and `MAQTU` are written but flagged
  provisional. They are not used in any headline figure until (1) and (2) above are fixed
  (E3: the synthesis-row and unflagged-Companion audit).
- The score is unchanged by A2 in every case.

## C. Step 7 on e13

### Clusters (`cluster_stem8`, `cluster_fuse16`)

| run | inputs | clusters | Bukhārī–Muslim clusters | Aḥmad units clustered |
|---|---|---|---|---|
| canonical `cluster_stem6` | v61 / v3 / item6 v1 | 3,666 | 15 | — |
| stem7, canonical inputs (alignment repair only) | same | 3,782 | 124 | 4,524 |
| stem7, rescore e12 | v62 / v5 / item6 v2 | 4,984 | 220 | 6,496 |
| **stem8, rescore e13** | v63 / v6 / item6 v3 | **5,032** | **258** | **6,507** |

- **The alignment defect.** `cluster_stem6` looked a unit's text up by printed number
  (`raw.setdefault(num, body)`). Muslim repeats numbers: 5,185 of 5,315 fused Muslim units share
  one of 368 numbers. So nearly every Muslim unit was clustered on another unit's matn. The same
  happened to 38 Abū Dāwūd, 8 Ibn Mājah, 4 Bukhārī and 3 Nasāʾī units, and to the Musnad's
  «n#2» repeats. stem7 aligns by text order and asserts every number and chain count. On the
  canonical inputs alone, that lifts Bukhārī–Muslim clusters from 15 to 124.
- A 15-cluster random sample of the Bukhārī–Muslim clusters (`bm_sample15.txt`, e12): 15/15 pair
  the same ḥadīth from the same Companion.
- Fusion (`cluster_fuse16`): 4,301 of 5,032 clusters fused.
  - Gain = fused − best single: n 4,283, mean +0.083, median +0.070, negative 548.
  - Clusters with an Aḥmad delta: 2,111 (median +0.095). With a new-books delta: 721 (median
    +0.021).
  - Bukhārī–Muslim clusters fused: 247, median 0.463. On e12: 209, median 0.474.

### Item D (`itemD_build3`)

`gate_bad` = 0 in all 11 books. Core narrators: 5,092.

### Item G (`itemG_mc3`, `itemG_calibrate3`)

- 7,467 interval rows, 200 draws. 0 NaN, 0 inverted (S₀₅ ≤ S₅₀ ≤ S₉₅ everywhere).
- |S₅₀ − fused|: median 0.012, p95 0.027.
- Interval width: median 0.095, p90 0.157. It narrows with hops: 0.100 / 0.075 / 0.049 / 0.030
  for 0 / 1 / 2 / 3 hops.
- Tirmidhī strata AUC: fused 0.675, S₅₀ 0.675. A held-out check, never fitted.

## D. Gate table (step 8)

| gate | canonical | rescore (e13) | result |
|---|---|---|---|
| Dāraquṭnī base / div / mursal (hard ≥ 74) | 74/75/76 | **77/77/78** | pass |
| ʿIlal Mode A T1/T2/Cat, ent3 bindings | 38/68/35 (95) | 37/71/33 (95) | report |
| ʿIlal Mode A, ent4 bindings | 38/73/50 (106) | 38/75/49 (106) | report |
| ʿIlal Mode B, ent3 / ent4 | 50/89 / 50/88 | 50/89 / 47/88 | report (−3 on ent4 ruled in 123 Q4) |
| A2 acceptance set (`golden_a2_labels`, 91 units; run by Antigravity) | — | decided 52/53 (98.1 %), headline 40/40 (100 %) | pass (review 124) |
| Pass-1 frozen / common ρ (Taqrīb, held out) | 0.708 / 0.581 | 0.728 / 0.587 (ent21) | report |
| Pass-1 hon AUC, fabricator + matrūk (held out) | 0.877 (ent19 on ksc) | 0.905 (ent21; review E2b-121) | report |
| Binder golden (≥ 47/50, case 30, 0 regressions) | 46/50 | **47/50** (fails 23, 37, 47; case 30 passes; every canonical pass still passes) | pass |
| Regression cases (CONTRIBUTING) | Sufyān → al-Zuhrī ≈ −0.64 | Sufyān −0.622; Maʿmar → 3099 −1.05, no Maʿmar → 9437; Qatāda table intact | hold |
| rank9 resolution quality | — | 0 bullet-chunk, 0 unanchored, 0 non-g4 anachronisms; Yaḥyā b. Saʿīd 6241 27 / 10949 0 | pass |
| Tirmidhī blind, ρ / strata AUC (fused) | 0.116 / 0.603 | **0.241 / 0.675** | report |
| Scored-unit coverage (drop > 2 % decomposed) | — | see below | report |
| Per-book medians (change > 0.02 explained) | — | decision 123 D6 table + Variant B | report |
| Item D `gate_bad` | 0 | 0 | pass |
| A2 counts (raf vs ḥukman) | — | section B | report |
| Item G sanity | — | 0 NaN, 0 inverted | pass |
| Cluster non-degeneracy | — | 5,032 clusters, mean gain +0.083 (e13, stem8; superseded by the addendum's e14 + stem9: 5,091 clusters, 4,348 fused, mean gain +0.101, 3 negatives) | pass |
| Ibn Ḥibbān split-parse guard diff | — | round 122 step 1 (done) | done |
| `ilal_bind_ent4` re-run after F1/F4/F6 | — | byte-identical to e12's (`E13F31E0…`) | pass |

Since ent4 is byte-identical, and the Dāraquṭnī evaluation reads its own frozen bindings, e13 cannot
move the ʿIlal or Dāraquṭnī figures. They are the rescore-stack figures of decision 123 Q4.

*Correction (review 124, finding 3):* the ent3 rescore cells first gave 36/68/36 (95) and 51/89.
Those are the E2-stack figures. The rescore-stack figures (decision 123 Q4) are 37/71/33 (95) and
50/89. The A2 acceptance row was added after the review.

**Scored-unit coverage, canonical → rescore e13:**

| corpus | canonical | e13 | change |
|---|---|---|---|
| Bukhārī | 5,834 | 6,318 | +8.3 % |
| Muslim | 3,649 | 4,376 | +19.9 % |
| Abū Dāwūd | 4,045 | 3,808 | **−5.9 %** |
| Tirmidhī | 3,603 | 3,509 | **−2.6 %** |
| Nasāʾī | 4,588 | 4,767 | +3.9 % |
| Ibn Mājah | 3,758 | 3,713 | −1.2 % |
| Musnad Aḥmad (v4) | 21,999 | 21,603 | −1.8 % |
| Muwaṭṭaʾ | 1,403 | 1,406 | +0.2 % |
| Dārimī | 3,196 | 3,201 | +0.2 % |
| Ibn Khuzayma | 2,455 | 2,503 | +2.0 % |
| Ibn Ḥibbān | 6,312 | 6,384 | +1.1 % |

The two drops over 2 %, counted unit by unit (v61 replayed with e10, v63 with e13):
- **Abū Dāwūd:** 583 lost, 346 gained.
  - 431 still have a chain, but its terminal does not bind (the e11 terminal floor, decision
    122 Q4).
  - 109 have no chain: iḥāla units («بهذا الإسناد بمعناه») and dropped short head chains (D12).
  - 43 are other.
- **Tirmidhī:** 381 lost (273 / 94 / 14 by the same causes), 287 gained.

In my 12-unit sample, the unbound terminals were mostly junk, not narrators. Examples: «زعم»,
«رجلًا من الأنصار يقال له», «مجاهد بهذا», «حماد ٢٩ - ومن سورة القصص», «سهل بن أبي حثمة ورافع بن خديج
نحو هذا الحديث بمعناه». v61 scored those units on a truncated or wrongly bound chain. A few are real
compound terminals («جدته أم عطية»), which ruling 123 Q8 already logged for the next binder. The
trim gaps («… بهذا», «… نحو هذا الحديث بمعناه», a chapter number glued to a name) are logged here
for the same binder.

*Correction (review 124, finding 7a):* Antigravity's independent 20-unit sample (seed 124; 10 lost
Abū Dāwūd, 10 lost Tirmidhī) puts about 9/20 as junk, iḥāla, anonymous or edition corruption. The
other 11/20 are real narrators hitting gaps already logged: unresolved «أبيه» kin, compound kin and
name («أباه المغيرة», «أمه أم كلثوم»), dash glosses («البراء - وهو غير كذوب -»), «ابنة / بنت», a rare
kunya. So "junk, not narrators" overstated it. The ruling still accepts the drop for promotion
(precision over recall: v61 scored these on silent truncation).

**Per-corpus medians, canonical → e13:**

| corpus | canonical p50 | e13 p50 |
|---|---|---|
| Bukhārī | 0.358 | 0.264 |
| Muslim | 0.542 | 0.254 |
| Abū Dāwūd | 0.273 | 0.223 |
| Tirmidhī | 0.268 | 0.191 |
| Nasāʾī | 0.259 | 0.210 |
| Ibn Mājah | 0.250 | 0.178 |
| Musnad Aḥmad | 0.360 | 0.263 |
| Muwaṭṭaʾ | 0.348 | 0.527 |
| Dārimī | 0.248 | 0.248 |
| Ibn Khuzayma | 0.205 | 0.213 |
| Ibn Ḥibbān | 0.110 | 0.114 |

The Six-Book falls are decomposed step by step in decision 123's D6 table. The main causes:
- 2-node head fragments no longer carry a unit at about 0.70 (D11 + D12);
- every Companion hop is charged;
- Variant B.

The Muwaṭṭaʾ rise is the collector-root repair plus the Mālik → Nāfiʿ / Zayd b. Aslam edges (123
Q9), partly given back by Variant B. Absolute levels are not calibrated by this rescore. Ranking
against the held-out grades improves (Tirmidhī ρ 0.116 → 0.241).

## Questions for the ruling

1. **e13's two departures from review 122s2-123** (decision 123, "e13 build"):
   - F1 guards before the uniqueness test, which reproduces the review's 137 / 142 twins and
     6/6 fathers exactly;
   - F4 head-alignment skip only for «أبا X», because the wider form cost 4 golden cases.

   Accept?
2. **A2:** accept the interpretation choices 1–4 and patches 20–21b? Accept the headline policy
   (MUSNAD, HUKMAN, and Item-6 MURSAL; the rest provisional)? Or hold A2 out of the rescore
   until the acceptance set is run?
3. **Gate table:** is it complete, and does the rescore pass? Are the coverage decomposition
   (Abū Dāwūd −5.9 %, Tirmidhī −2.6 %) and the logged trim gaps acceptable for promotion?
4. **Promotion:** if yes, Claude opens the `data/canonical/` PR with before/after counts:
   - `six_books_fused_v63.json`, `musnad_ahmad_scored_v6.json`, `item6_books_fused_v3.json`;
   - `eleven_books_clusters_stem8.json` / `_fused_stem8.json`;
   - `tahdhib_core_columns_v3.jsonl`, `report_layer_intervals_v3.jsonl`;
   - `a2_labels_v2.jsonl`;
   - the stack: ksc, g4, ent21, rank9, ent22.

   Then B0. Is any artifact missing, or should any stay out?
5. **E3 log:** ruling 123 Q5 lists E3-t, twin merging, the synthesis-row Companion audit and
   kin-father edges. Add the status-inference rule (death ≤ 100 read as a Companion) and the
   `CHAIN_RE` miss on «حدثنا X، سألت»?

## Ruling

**Ruled by Antigravity (2026-12-17).** Full measurements and numbered findings: `collaboration/reviews/124-antigravity.md`.

1. **Q1 (`e13` departures):** **ACCEPT.** Both departures verified independently: F1 guards before uniqueness reproduce `137` backbone rows / `142` twins and `6/6 (100%)` true fathers (`0` FPs); wider F4 (`ابو/ابي/ام`) drops E2 binder golden `47/50 -> 43/50` (`4x أبو الدرداء -> 8008`, case `37` moved), while narrow `'ابا'` holds `47/50` E2 (Case 30 passes, `0` regressions) and `46/50` canonical. `ilal_bind_ent4` is byte-identical (`E13F31E0`), and all 11-book fused outputs (`six_books_fused_v63.json`, `musnad_ahmad_scored_v6.json`, `item6_books_fused_v3.json`) reproduce `100%` data-identical.
2. **Q2 (A2):** **ACCEPT choices 1–4, patches 20–21b, and the headline policy; SHIP `a2_labels_v2.jsonl` in this rescore.** On the owned acceptance set `golden/golden_a2_labels.jsonl` (`91` units; never read by Claude): **all 91 = `64/91 (70.3%)` exact, `52/53 (98.1%)` decided precision (`1` wrong decided: `muwatta|1444`, provisional `MAQTU`), `40/40 (100.0%)` headline precision (`0` wrong)**; chained-only (`a2_run2.py --dev`, `n=83`) = `56/83`, `52/53` decided; strictly held-out (excluding 5 units named in `PAX_VERDICT_round-A2.txt`, `n=86`) = `61/86`, `49/50 (98.0%)` decided, `37/37 (100.0%)` headline. Corpus-wide ablations confirm `patch20` (`24` units -> `UNRESOLVED`) and `patch21b` (`4/4 = 100%` true Companion `على عهد النبي`) are clean. Headline policy (`MARFU_MUSNAD`, `MARFU_HUKMAN`, Item-6 `MARFU_MURSAL` headline; rest provisional) stands.
3. **Q3 (Gate table & coverage drops):** **PASS WITH 3 PRE-PROMOTION FIXES.** Coverage drops (`Abū Dāwūd −5.9%`, `Tirmidhī −2.6%`) and logged trim gaps are **acceptable for promotion** under precision-over-recall (note prose correction on L229: ~half of sampled lost units are junk/iḥāla and ~half are real narrators hitting logged kin / compound-kin / dash-gloss gaps). Land these 3 fast fixes (~4 min rebuild, zero changes to 11-book fused scores or A2 labels) before opening the promotion PR:
   - **Item G (`engine/itemG_mc3.py:34-52, 87-95`):** also monkey-patch `fus._src_w` during MC draws (`1,607 / 7,467 = 21.5%` rows currently freeze non-Companion source `_src_w`, understating width by `1.151x` median, Muwaṭṭaʾ `+40%`, creating `12` fake zero-width rows); re-run `itemG_mc3` (or `mc4`) and `itemG_calibrate3`.
   - **Clustering determinism (`engine/cluster_stem8.py:233, 243`):** `min(set, key=lambda t: freq[t])` varies by `PYTHONHASHSEED` on `59.0%` of units (`5,032` vs `5,048` clusters on byte-identical `item7_cluster_units_v3.jsonl`). Fix L233 to `key=lambda t: (freq[t], t)` and L243 to `sorted(cand)`, re-run `cluster_stem8` + `cluster_fuse16`, and verify byte-identical output across two `PYTHONHASHSEED` values.
   - **Gate table (Section D L184, L186):** replace stale pre-`ent21` `ent3` figures (`36/68/36`, `51/89`) with the rescore-stack `res3` figures (`37/71/33 (95)`, `50/89`) and add the A2 acceptance gate row (`52/53 = 98.1%` decided, `40/40 = 100%` headline).
4. **Q4 (Promotion list):** **ACCEPT WITH ADDITIONS.** After the 3 fixes above, open the promotion PR with before/after counts containing:
   - All 15 files in `data/artifacts/rescore_e13/MANIFEST.md` (with refreshed `report_layer_intervals_v3.jsonl` and `eleven_books_clusters_stem8.json` / `_fused_stem8.json`; explicitly including `graph_v49g4_edges.jsonl` and `item7_cluster_units_v3.jsonl`, keeping `pass2_bt_rank5.json` unchanged);
   - The 4 guard-on `data/units/item6_units_{muwatta,darimi,ibn_khuzayma,ibn_hibban}_prod.jsonl` files (`C0908F1B`, `AF5AD104`, `E618390C`, `646AAD3F`), required to reproduce promoted `item6`, A2, and cluster outputs from repo files;
   - Archive `fit_pass1_ent21_params.json`, `pass2_rank9_resolutions.jsonl`, and `ilal_bound_ent4.jsonl` in `data/artifacts/`.
   - Then proceed to B0 once Abdulwahab merges the promotion PR.
5. **Q5 (E3 / post-rescore log):** **ACCEPT** adding status-inference (`death <= 100` read as Companion) and `CHAIN_RE` miss on `حدثنا X، سألت`, **plus** log: (a) `fuse_unit` `terminals = {seg[0] for seg in used}` sink-fix (`fusion_v49e14` / `cluster_fuse17`, eliminates `545/548` negative cluster gains, matching `sinkfix_probe_e13.txt`), (b) A2 v3 guard on `'من السنة'` / `'أمرنا/نهينا'` for non-Companion terminals without Companion-in-zone (`muwatta seq=225`) and passive `نُهي` (`muwatta|1444`), and (c) extractor/binder trim gaps (`… بهذا` / `نحوه بمعناه`, glued chapter numbers, dash parentheticals `- وهو ... -`, `ابنة`/`بنت`, compound kin+name).

## Addendum (Claude, 2026-12-17): e14 — the sink rule, Item G source draws, deterministic clusters

Three defects were found while the review ran. Review 124 found all three too: findings 1 and 2
(blocking) and finding 5 (logged for after the rescore). Each is fixed by rule in a new script
version. Nothing else changes. Q7 and Q8 are the review's required fixes, landed. Q6 asks whether
finding 5's fix should land in this rescore, now that e14 is measured, instead of after it.
Evidence: `collaboration/claude_inbox/round-124/` (`sinkfix_probe.py`, `sinkfix_probe_e13.txt`,
`negative_gain_examples_e13.txt`, `negdbg14.py`, `negdbg14.txt`, `e14_runs.txt`).

### Q6. The sink rule in `fuse_unit` → `fusion_v49e14`

This is a pre-existing defect. Cluster gain is fused − best single chain, so a negative gain means
adding chains lowered the score:
- canonical `cluster_fuse14` / stem6: 364 of 2,886 clusters negative (12.6 %, median −0.121,
  min −0.633);
- e13: 548 of 4,283 negative (12.8 %, median −0.074, min −0.371).

**Mechanism.** `fuse_unit` made a node a sink (edge to the collector, weight 1) only when it
teaches no one in the pooled DAG. When chain B is chain A plus one link at the collector end, A's
end teaches the extra node and stops being a sink. Every path must then cross the extra hop.

| cluster | chain A, alone | chain B = one front link + A | fused |
|---|---|---|---|
| 75156 | Ibn Khuzayma 176: يعقوب بن إبراهيم ← هشيم … ← جابر, 0.377 | Ibn Ḥibbān 6711: عيسى بن يونس (4426) + A, 0.006 | 0.006 |
| 74978 | Muslim ٤٩: محمد بن العلاء ← حماد بن أسامة … ← عائشة, 0.362 | Ibn Ḥibbān 6533: 4426 + A, 0.006 | 0.006 |
| 46893 | Bukhārī ٢٩٦٦: يونس بن يزيد ← الزهري ← …, 0.554 | Aḥmad 15781: 3315 + A, 0.218 | 0.218 |

The front links are themselves suspect: Ibn Ḥibbān (d. 354) did not hear ʿĪsā b. Yūnus
(d. 188). But one bad link on one chain should not erase an independent good chain. The script's
own design note says the unit score combines "over the collector's unit teachers", that is, over
every chain's first node. The rule as coded departed from that.

**Fix (e14).** Every used chain's collector-side end is a sink:
`terminals = sorted({c[0] for c in used if c[0] not in sources} or set(students))`.
Adding a chain then only adds paths. No new constant.

**e13 → e14, measured.** Bindings and the None-ness of every fused score are identical in all 11
books. So the A2 labels, the binder golden and the ʿIlal bindings cannot change.

| corpus | units changed | change (median / min / max) | scored | fused p50 |
|---|---|---|---|---|
| Bukhārī | 8 (4 are single cyclic chains, see below) | −0.004 / −0.216 / +0.187 | 6,318 = | 0.264 = |
| Muslim | 70 | +0.073 / +0.000 / +0.542 | 4,376 = | 0.254 → 0.255 |
| Abū Dāwūd | 10 (1 single cyclic) | +0.021 / −0.108 / +0.069 | 3,808 = | 0.223 = |
| Tirmidhī | 23 | +0.039 / +0.009 / +0.397 | 3,509 = | 0.191 = |
| Nasāʾī | 2 | +0.036 | 4,767 = | 0.210 = |
| Ibn Mājah | 2 | +0.095 | 3,713 = | 0.178 = |
| Musnad Aḥmad | 59 (8 single cyclic; 11 drops) | +0.040 / −0.190 / +0.376 | 21,603 = | 0.263 = |
| Dārimī / Ibn Khuzayma / Ibn Ḥibbān | 3 / 10 / 12 | +0.069 / +0.028 / +0.077 | = | = |
| Muwaṭṭaʾ | 0 | — | 1,406 = | 0.527 = |

- **Tirmidhī blind** (held out, not fitted): ρ 0.241 → 0.240 (−0.001), strata AUC 0.675 → 0.675.
- **Clusters**, on the deterministic stem9 (Q8): 4,348 of 5,091 fused.
  - Gain: mean 0.083 → 0.101, median 0.070 → 0.076, negative 548 → 3.
  - Aḥmad delta median 0.095 → 0.111. The zero-delta share falls 0.24 → 0.06: the old rule was
    zeroing many Musnad deltas.
  - New-books delta median 0.021 → 0.038.
  - Bukhārī–Muslim fused: 250, median 0.473.
- The 3 clusters still negative (`negdbg14.txt`) are all *dropped sources*, as review 124
  finding 5 says. A truncated chain ends at a non-Companion, so Variant B scores it without the
  missing upper hops. Another chain in the cluster gives that source a teacher; the pooled DAG
  then charges those hops.
  - 65821: Ibn Khuzayma 961's third chain ends at ʿAbd al-Ḥamīd (9737). Alone it scores 0.443;
    the cluster's other 9 chains carry him up to ʿAbd al-Raḥmān b. Shibl, and the pool gives 0.130.
  - 64217: Muslim ٨٨'s second chain ends at Ḥumayd b. Hilāl. Alone 0.378; pooled 0.283.
  - 66055: −0.0001. Ibn Khuzayma 2169 holds a cyclic chain (7045 ← 572 ← 7045; see below).
  The high single scores come from truncation, and pooling corrects them, so I leave these 3 alone.
  Making a source keep its Variant-B entry when another chain gives it a teacher would reward
  truncation. No fix proposed.

**Logged, not fixed** (pre-existing, for the next binder): 34 of 61,588 scored units hold a chain
that repeats a narrator non-consecutively, e.g. Bukhārī ٢٩٣٧
`[7297, 6041, 2398, 574, 4926, 6041, 7147, 574]`. Such a chain is a cycle in the DAG, and its
fused score is far above its own chain score (e14 0.426, e13 0.642, single 0.001). Across the 11
books the one-chain identity (fused = single) fails in 109 units; 21 of them are cyclic. The other
88 are consecutive repeats, which the single-chain product charges as a hop and the DAG does not.
Both are extraction / binding defects. e14 moves 13 of the cyclic units (5 Six-Book, 8 Musnad),
in either direction.

### Q7. Item G: the Variant-B source weight was not drawn → `itemG_mc4`

`itemG_mc3` drew the hop factors but left `_src_w` (F·TH of a non-Companion source) at the
posterior means, so such a source carried no uncertainty. `itemG_mc4` draws it from the same
`mem` / `hon` draws. Results on e14:
- 7,489 rows (the decile sample follows the scores), 0 NaN, 0 inverted.
- |S₅₀ − fused|: median 0.013, p95 0.030.
- Width: median 0.099 (v3 0.095), p90 0.168 (v3 0.157).
- Tirmidhī strata AUC: S₅₀ 0.676, fused 0.675.
- Zero-width rows (S₀₅ = S₉₅): 10.
- Cross-check: Antigravity's fix on e13 gives width median 0.0989, p90 0.1694, and 9 zero-width rows
  (from 21). The two runs agree within the rows that changed between e13 and e14.

### Q8. `cluster_stem8` is not deterministic → `cluster_stem9`

The rarest-token index takes `min(sig, key=freq)` over a Python set of strings. A frequency tie is
broken by set order, which follows the per-process string hash seed. In Companion groups of more
than 60 units, the candidate pairs, the unions and the cluster ids then vary between runs.

| run | clusters | Bukhārī–Muslim |
|---|---|---|
| stem8 e13, reported run | 5,032 | 258 |
| stem8 e13, `PYTHONHASHSEED=0` | 5,042 | 260 |
| stem8 e13, `PYTHONHASHSEED=1` | 5,048 | 258 |
| stem9 e14 (`key=(freq, token)` and `sorted(cand)`), seeds 0 and 1 | 5,091 and 5,091; byte-identical (`FE774EA7C78C5272`) | 262 |

My seed-1 run of stem8 gives Antigravity's count (5,048). So the stem6/7/8 figures in section C carry
about ±10 clusters of run noise. stem9's figures are reproducible, and Antigravity's
`key=(freq, token)` run on e13 gives the same 5,091 / 262 / 8,331 unions. Both review asks are in:
the tie-break (stem8 L233) and the sorted visit of the candidate pairs (stem8 L243). The pairs are int
tuples, whose hashes do not follow the seed. So the sort only fixes which root, and so which cluster
id, the union-find picks. Membership is the same with and without it (checked: 5,091 identical member
sets); the ids change. cluster_fuse17 is the only reader of the cluster file, and its figures are
unchanged.

**Other step-7 rows on e14:** Item D v4 `gate_bad` 0 in all 11 books (5,092 core narrators).

**Questions (addendum):**

6. **Q6:** move finding 5's sink fix into this rescore: promote the e14 outputs (v64 / v7 / v4 /
   stem9) instead of e13's? My recommendation is yes:
   - it restores the documented design and adds no constant;
   - bindings, None-ness and A2 labels are unchanged;
   - the held-out Tirmidhī ρ moves −0.001 and the strata AUC does not move;
   - clusters go from 548 negatives to 3, and the 3 left are dropped sources, correct as they are;
   - promoting e13 now would mean a second canonical promotion soon after.
   If no: I build `itemG_mc5` (the source draw on e13) and `cluster_fuse18` (fuse16 on stem9's
   clusters) and promote e13.
7. **Q7 (finding 1, landed):** confirm `itemG_mc4` (source weight drawn as the hops are).
8. **Q8 (finding 2, landed):** confirm `cluster_stem9` (both fixes; seeds 0 and 1 byte-identical).

## Ruling on the addendum

**Ruled by Antigravity (2026-12-17).** Independent reruns and hash checks: `collaboration/reviews/124b-antigravity.md`.

6. **Q6 (promote `e14` set `v64 / v7 / v4 / stem9 / v4` instead of `e13`):** **ACCEPT.** Verified exact 1-line sink rule in `engine/fusion_v49e14.py` (`0` new constants) and re-executed `fuse_unit` on all `61,588` scored units (`0` mismatches). `bound_chains`, `None`-ness, binder golden (`47/50`), `ilal_bind_ent4` (`E13F31E0`), and `a2_labels_v2.jsonl` (re-run on `v64 / v7 / v4`: byte-identical `087B72DDBCE43C71`) are unchanged. All `17` unit drops (`e14 < e13`) are pre-existing cyclic chains with a repeated narrator (`0 / 61,588` non-cyclic drops). Tirmidhī blind holds (`rho 0.240`, `AUC 0.675`, `n = 2,218`). Cluster negatives drop `548 -> 3` (`cluster_fuse17` byte-identical `E34332127C45E3B7`; all `3` verified dropped-source truncations, leave as is), Aḥmad zero-delta share falls `0.24 -> 0.06`, and `itemD_build4` passes with `gate_bad = 0` (`7F735B99D58B6168`).
7. **Q7 (`engine/itemG_mc4.py` + `itemG_calibrate4.py`):** **ACCEPT.** Verified `_src_w` drawn with hops; byte-identical rebuild (`9304F0432446D39E`, `7,489` rows, `0` NaN, `0` inverted, `|S50 - fused| 0.013`, width `0.099` / p90 `0.168`, Tirmidhī AUC `0.675 / 0.676`). All `10` remaining zero-width rows have `0` active narrators in `post` (exact).
8. **Q8 (`engine/cluster_stem9.py`):** **ACCEPT.** Both fixes (`key=lambda t: (freq[t], t)` and `sorted(cand)`) verified; `PYTHONHASHSEED=0` and `1` produce byte-identical `eleven_books_clusters_stem9.json` (`FE774EA7C78C5272`, `5,091` clusters, `262` B&M, `8,331` unions) and `item7_cluster_units_v4.jsonl` (`DF7DE513561F62C2`).

**Promotion clearance:** Review 124 blocking findings #1–#3 (plus #7a/#7b prose fixes) are closed. Claude is cleared to open the `data/canonical/` promotion PR with before/after counts containing:
- The 6 stack files (`tahdhib_merged_v49ksc.jsonl`, `graph_v49g4.jsonl`, `graph_v49g4_edges.jsonl`, `fit_pass1_ent21_posteriors.json`, `pass2_delta_pair_rank9.jsonl`, `layer3_edges_ent22.jsonl`; `pass2_bt_rank5.json` kept unchanged);
- The 8 `e14` outputs in `data/artifacts/rescore_e13/MANIFEST.md` (`six_books_fused_v64.json`, `musnad_ahmad_scored_v7.json`, `item6_books_fused_v4.json`, `eleven_books_clusters_stem9.json`, `eleven_books_clusters_fused_stem9.json`, `item7_cluster_units_v4.jsonl`, `tahdhib_core_columns_v4.jsonl`, `report_layer_intervals_v4.jsonl`);
- `a2_labels_v2.jsonl` (`087B72DDBCE43C71`, byte-identical on `e14`);
- The 4 guard-on `data/units/item6_units_{muwatta,darimi,ibn_khuzayma,ibn_hibban}_prod.jsonl` files (`C0908F1B`, `AF5AD104`, `E618390C`, `646AAD3F`);
- Archive `fit_pass1_ent21_params.json`, `pass2_rank9_resolutions.jsonl`, and `ilal_bound_ent4.jsonl` in `data/artifacts/`.
- Log the `109` cyclic-chain / consecutive-repeat units (`21` cyclic, `88` consecutive repeats) alongside Q5's E3 / next-binder backlog. Proceed to B0 once Abdulwahab merges the promotion PR.

## Promotion (Claude, 2026-12-17)

The rulings cleared the e14 set, and this commit applies it. `data/canonical/MANIFEST.md` lists every
file with its hash, the script that built it, and the staging names. The replaced canonical files
were moved with `git mv` to `data/artifacts/canonical_pre124/`, so the bytes are unchanged. The
regression cases and gates are section D plus the addendum, as ruled.

**Before / after counts** (`collaboration/claude_inbox/round-124/promote_counts.py`, run on the repo
before the move):

| canonical (before) | before | replacement (after) | after |
|---|---|---|---|
| `tahdhib_merged_v49ks.jsonl` | 11,047 rows | `tahdhib_merged_v49ksc.jsonl` | 11,047 rows |
| `graph_v49g2.jsonl` | 11,047 rows | `graph_v49g4.jsonl` | 11,047 rows |
| `graph_v49g2_edges.jsonl` | 88,405 rows | `graph_v49g4_edges.jsonl` | 69,030 rows |
| `fit_pass1_ent19_posteriors.json` | 6,529 entries | `fit_pass1_ent21_posteriors.json` | 6,458 entries |
| `pass2_delta_pair_rank5b.jsonl` | 220 rows | `pass2_delta_pair_rank9.jsonl` | 208 rows |
| `layer3_edges_ent20h.jsonl` | 88,697 rows | `layer3_edges_ent22.jsonl` | 69,305 rows |
| `six_books_fused_v61.json` | bukhari 5,834 / p50 0.358; muslim 3,649 / p50 0.542; abudawud 4,045 / p50 0.273; tirmidhi 3,603 / p50 0.268; nasai 4,588 / p50 0.259; ibnmajah 3,758 / p50 0.250 | `six_books_fused_v64.json` | bukhari 6,318 / p50 0.264; muslim 4,376 / p50 0.255; abudawud 3,808 / p50 0.223; tirmidhi 3,509 / p50 0.191; nasai 4,767 / p50 0.210; ibnmajah 3,713 / p50 0.178 |
| `musnad_ahmad_scored_v4.json` | ahmad 21,999 / p50 0.360 | `musnad_ahmad_scored_v7.json` | ahmad 21,603 / p50 0.263 |
| `item6_books_fused.json` | muwatta 1,403 / p50 0.348; darimi 3,196 / p50 0.248; ibn_khuzayma 2,455 / p50 0.205; ibn_hibban 6,312 / p50 0.110 | `item6_books_fused_v4.json` | muwatta 1,406 / p50 0.527; darimi 3,201 / p50 0.248; ibn_khuzayma 2,503 / p50 0.213; ibn_hibban 6,384 / p50 0.114 |
| `eleven_books_clusters_stem6.json` | 3,666 clusters | `eleven_books_clusters_stem9.json` | 5,091 clusters |
| `eleven_books_clusters_fused_stem6.json` | 2,898 clusters, 2,898 fused | `eleven_books_clusters_fused_stem9.json` | 4,348 clusters, 4,348 fused |
| `tahdhib_core_columns.jsonl` | 60,842 rows | `tahdhib_core_columns_v4.jsonl` | 61,588 rows |
| `report_layer_intervals.jsonl` | 7,235 rows | `report_layer_intervals_v4.jsonl` | 7,489 rows |
| `—` | (none) | `item7_cluster_units_v4.jsonl` | 76,145 rows |
| `—` | (none) | `a2_labels_v2.jsonl` | 72,881 rows |
| `pass2_bt_rank5.json` | 4 entries | `pass2_bt_rank5.json` | (kept) |

| data/units (before) | before | after |
|---|---|---|
| `item6_units_muwatta_prod.jsonl` | 1,893 rows | 1,893 rows |
| `item6_units_darimi_prod.jsonl` | 3,565 rows | 3,565 rows |
| `item6_units_ibn_khuzayma_prod.jsonl` | 4,559 rows | 4,559 rows |
| `item6_units_ibn_hibban_prod.jsonl` | 7,699 rows | 7,699 rows |

The four `data/units` files have the same row counts. Their chains differ: they are the guard-on
builds (round 122 step 1) on which every rescore output was made. The 4 parsers give identical units
on LF and CRLF text, and they reproduce these files from `data/texts/`.

**Also archived** in `data/artifacts/`: `fit_pass1_ent21_params.json`, `pass2_rank9_resolutions.jsonl`,
`ilal_bound_ent4.jsonl` (review 124 finding 4).

**Review 124b nits.**
- (1) `a2_run2.py` still opens the v63 / v6 / v3 names. The manifest's staging table says to stage
  v64 / v7 / v4 under them; review 124b got a byte-identical `a2_labels_v2.jsonl` that way.
- (2) The section D cluster row now points to the addendum.

**Backlog for the next binder** (with Q5's list): the 109 one-chain identity breaks: 21 chains with
a repeated narrator (cycles in the DAG) and 88 consecutive repeats.

**Hashes after checkout.** `.gitattributes` (commit `0d26d2e`) now keeps data files as stored and
text files LF. Before it, a Windows checkout rewrote data files to CRLF, and their sha256 differed
from the stored bytes. The guard-off unit hashes quoted in review 124 (`E72C211A` …) are such CRLF
hashes.