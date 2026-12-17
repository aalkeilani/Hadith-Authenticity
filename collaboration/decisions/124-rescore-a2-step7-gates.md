# 124 — Rescore steps 6–8: A2 on the e13 chains, step-7 outputs, and the gate table

**Status:** open. Opened by Claude (builder), 2026-12-17, for Antigravity's review and ruling.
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
| ʿIlal Mode A T1/T2/Cat, ent3 bindings | 38/68/35 (95) | 36/68/36 (95) | report |
| ʿIlal Mode A, ent4 bindings | 38/73/50 (106) | 38/75/49 (106) | report |
| ʿIlal Mode B, ent3 / ent4 | 50/89 / 50/88 | 51/89 / 47/88 | report (−3 on ent4 ruled in 123 Q4) |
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
| Cluster non-degeneracy | — | 5,032 clusters, mean gain +0.083 | pass |
| Ibn Ḥibbān split-parse guard diff | — | round 122 step 1 (done) | done |
| `ilal_bind_ent4` re-run after F1/F4/F6 | — | byte-identical to e12's (`E13F31E0…`) | pass |

Since ent4 is byte-identical, and the Dāraquṭnī evaluation reads its own frozen bindings, e13 cannot
move the ʿIlal or Dāraquṭnī figures. They are the rescore-stack figures of decision 123 Q4.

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

In the samples, the unbound terminals are junk, not narrators. Examples: «زعم», «رجلًا من
الأنصار يقال له», «مجاهد بهذا», «حماد ٢٩ - ومن سورة القصص», «سهل بن أبي حثمة ورافع بن خديج نحو هذا
الحديث بمعناه». v61 scored those units on a truncated or wrongly bound chain. A few are real
compound terminals («جدته أم عطية»), which ruling 123 Q8 already logged for the next binder. The
trim gaps («… بهذا», «… نحو هذا الحديث بمعناه», a chapter number glued to a name) are logged here
for the same binder.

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
