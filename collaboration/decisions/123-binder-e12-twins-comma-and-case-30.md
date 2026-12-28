# 123 — Binder e12 before the rescore: case 30 (twins), the Arabic-comma token bug, g11, chain extraction, the chain-source rule

Status: **ruled** by Antigravity (design judge), 2026-12-17; review
`collaboration/reviews/122s2-123-antigravity.md`. Raised by Claude Code, 2026-12-17. The ruling
is at the end of this file.
It follows ruling 122 (run order step 3: «e12 + golden ≥ 47 + D6»). Measurements are in
`collaboration/claude_inbox/round-122-step2/`.

## Background

Ruling 122 accepted D3 (pointer-row kunya aliases) and the D8 terminal trim into
`fusion_v49e12`. It tightened the binder golden to ≥ 47/50, with case 30 (Abū Bakra) restored
"under D3" and 0 regressions.

D3 cannot restore case 30. Building e12 also surfaced a large binder defect that every binder
since e10 shares (D10). Ruling 122's unquoted-«قال:» check then found that most Six-Book chains
stop one name before the Companion (D11–D13, Q5). The D6 decomposition that ruling 122 requires
is below, with a scoring rule it exposed (Q6) and the coverage gate (Q7).

`fusion_v49e12` = e11 + D3 + D8 + D9 + D10 + D11 + D12 + D13. Its generator is `mk_e12.py`
(each flag can be switched off for the decomposition runs). The successors `musnad_fusion8` and
`item6_fusion2` import it. Nothing canonical changed.

## Q1. Case 30 is a twin defect, not an alias defect (D9)

**Measured:**
- Golden, e11 on the E2 stack (ksc + g4): 46/50, fails 23, 30, 37, 47.
- e12 with D3 + D8: the same 46/50 and the same fails. D3 changes no golden case on either
  stack, and no Six-Book unit (D8 → D3: 0 bound or score changes). On the canonical stack e11
  and e12 are both 46/50, failing 23, 37, 38, 47.
- `resolve_father(3260)` needs a g4 teacher of 3260 (ʿAbd al-Raḥmān b. Abī Bakra) whose ism is
  «ابو بكره». g4 has none: 3260's teachers are [495, 521].
- The list edge exists, from 5914's student list «ابنه عبد الرحمن ابن ابي بكره». It sits on
  10387, a synthesis row of the same man («عبد الرحمن ابن أبي بكرة نفيع ابن الحارث الثقفي
  البصري»).
- This is "one person on two rows", which ruling 122 deferred to E3.
- g2 had a 3260 → 6650 edge from the old span alignment.

**D9 (built, flagged):** when u's own teachers give no father, `resolve_father(u)` also looks
among the teachers of u's synthesis twins. A twin is a live synthesis row that:
- names no «تمييز»;
- has an ism plus at least two nasab names;
- is nasab-prefix-compatible with exactly one live backbone row with the same ism and first
  patronymic.

The father must match by ism or by any kunya in his full header (D3 aliases included).
- `_TWINS_OF`: 207 backbone rows, 231 twins.
- Golden on the E2 stack: **47/50**, case 30 restored, 0 regressions (fails 23, 37, 47).
- Golden on the canonical stack: 46/50, unchanged.
- ʿIlal ent4: no chain changes.
- Six-Books effect (canonical stack, before D11): 2 Abū Dāwūd units change binding and become
  scored; nothing else moves (`d6_stepdiffs_final.txt`, D3 → D9).

**Alternatives measured and not proposed:**
- g11 = g10 + E3-t: tombstone cores still score in `candidates()` / `kin_bind()`, and the
  edge goes to the live row.
  - Edges: 69,030 → 69,689 (+1,604 / −945). Reciprocal 17,261 → 17,907.
  - Era plausibility: 0.997 → 0.997.
  - Chain-attested edges: 11,363 → 11,409. Hop coverage: 0.4536 → 0.4543. ≥5-hop coverage:
    2,836 → 2,838.
  - It does **not** restore case 30, because 3260's teachers become [495, 521, 3954].
  - Marginal gain, and it breaks the g4 freeze. Recommend: log E3-t for E3.
- Twins in graph space: 370 live synthesis rows have a unique prefix-compatible backbone twin
  under the naive key (ism + first patronymic). 4,370 edges sit on them that the backbone row
  lacks. The naive key also catches «تمييز» rows (9838) and bare two-name nasabs («احمد بن
  خالد»). Merging them is E3 identity work, not a pre-rescore rule.

**Options:**
- (a) Adopt D9 in e12. Gate 1 reads ≥ 47/50, met.
- (b) Drop D9 and amend gate 1 to "≥ 46/50, 0 regressions vs e11 on the same stack". Case 30
  waits for E3.

**Recommendation:** (a). D9 only acts where a man's own row has no father edge. It reads
graph edges, never labels.

## Q2. D10, the Arabic comma in full-header tokens (built, flagged)

e10 and e11 build `tok2ent` / `full_toks` from header tokens stripped of `.,؛:`, but not of
«،». So «… القرشي الزهري، أبو بكر المدني» (9437) indexed «الزهري،», never «الزهري», and a bare
«الزهري» could not reach al-Zuhrī by name. The same comma breaks the own-kunya bigram check
(«أبو محمد،»).

**Measured, Bukhārī, bare mentions on the canonical stack (`zuhri_bind.py`):**

| mention (n) | e10 (v61) | e11 | e12 (D10) |
|---|---|---|---|
| «الزهري» (563) | 6869 Abū Salama ×471 | 2499 Ṣāliḥ b. Kathīr ×361, 6869 ×150 | **9437 ×455**, 2499 ×66 |
| «الأوزاعي» (58) | Nahīk b. Yarīm al-Awzāʿī ×58 | Saʿīd b. ʿAbd al-ʿAzīz ×49 | **9760 ×34**, Saʿīd ×20 |
| «ابن شهاب» (565) | 9437 ×560 | 9437 ×507, Ṭāriq b. Shihāb ×31 | 9437 ×500, Ṭāriq ×35 |

Six-Book totals, canonical and E2 stacks: `bare_nisba_sixbooks_*.txt`.

**Effect elsewhere:**
- Bound occurrences in the chains of scored Six-Book units (`d6_table_final.txt`):

  | run | 9437 al-Zuhrī | 2499 Ṣāliḥ b. Kathīr |
  |---|---|---|
  | C0 e10, canonical stack | 1,866 | 13 |
  | C1 e11, canonical stack | 954 | 864 |
  | e12 D8 + D3 + D9, canonical stack | 1,151 | 1,001 |
  | e12 + D10, canonical stack | 2,450 | 236 |
  | final e12, canonical stack | 2,886 | 199 |
  | final e12, rescore stack | 3,285 | 1 |

- Golden: unchanged (E2 47/50, canonical 46/50).
- ʿIlal ent4: fully bound chains 170 → 177; attested hops 437 → 481. The al-Zuhrī position is
  fixed in 15 chains, al-Awzāʿī in 8, Saʿīd al-Maqburī in 5.
- The hand sample's ent4 precision rose from 74 % to 84 %.
- D10 changes candidate sets everywhere. The full Six-Book before/after is in D6 below.

**The fix:** pad «،» with spaces in `header_full` and strip «،» from tokens. Binding only: no
label, no fitted constant.

**Recommendation:** adopt.

**Residual, logged, not fixed here:**
- «الزهري» → 2499 in 66 Bukhārī chains.
- «الأعمش» → the cross-reference stub 2296 («سليمان الأعمش. هو ابن مهران. تقدم.»).
- «الشعبي» → the list chunk 8200.
- «ابن عمر» → 3623 (golden case 38, canonical stack only).

## Q3. D8 terminal trim: hand check (canonical stack, `audit_d8.py`)

- e12 D8 against e11 on ks + g2: **+4,049 scored units** (20,893 → 24,942; e10's v61 had 25,477).
  - Medians fall back toward v61: Bukhārī 0.391 → 0.350, Nasāʾī 0.306 → 0.269.
- Hand check, 48 newly bound terminals: about 35 right, 12 wrong, 1 undecided.
  - The wrong ones are binder-scoring errors on the trimmed name, not trim errors: bare
    «عبد الله», «ابن عمر» → 3623, «أبا طلحة» → a «يكنى أبا طلحة» row, list chunks 7286 / 8147.
- Hand check, 48 rebound terminals: about 19 clear fixes (chunk / laqab rows → the man), about
  1 possible regression («نافع» → Nāfiʿ b. Jubayr). The rest are wrong in both binders.
- Recommendation: keep D8. The trim recovers e10's coverage. e10 bound the same tails loosely,
  often to the wrong row (Bukhārī 1 → 6436).

## Q4. D4 re-baseline (`gates123.py`, frozen Mode A point (−0.5, 1.0))

| stack | bindings | Daraqutni base/div/mursal | Mode A Top-1/Top-2/Cat (n) | Mode B |
|---|---|---|---|---|
| canonical (dq0) | ent3 | 74/75/76 | 38/68/35 (95) | 50/89 |
| canonical (dq0) | ent4 | 74/75/76 | 38/73/50 (106) | 50/88 |
| rescore (dq6 + ent21 + ent22 + rank9) | ent3 | 77/77/78 | 37/71/33 (95) | 50/89 |
| rescore | ent4 | 77/77/78 | 38/75/49 (106) | 47/88 |

- Mode B canonical → rescore on ent4: −3. Losses 189, 348, 540, 2085; gain 334. The hub and
  challenger are unchanged except 540's challenger (8183 → 8880). *Correction (review
  122s2-123, finding 8):* in case 348 (hub 8788) the internal rival binder of
  `ilal_score_b_ent26.py` also changed the rival (3303 → 2135, W_peers 3.618 → 1.959); both
  rivals are wrong for «عبد الرحمن بن أبي سعيد». The −3 is stack effects plus that rival change.
- On ent3 the same move nets 0: +76, +334, +2067; −1448, −1569, −2085.
- Hand sample (D4 i), 25 changed chains:
  - ent3: 5 of 44 bound changed positions right (11 %).
  - ent4: 69 of 82 right (84 %).
  - Fully correct chains: 13 of 25 (ent3: 0).

**Question:** accept ent4 as the ʿIlal gate binding for the rescore, with ent3 reported
alongside?

## Q5. D11 + D12: chain extraction (ruling 122, the unquoted «قال:» check)

Ruling 122 asked e12 to either stop `CHAIN_RE` cleanly on an unquoted «قال:» / «﵄», or document
and accept the loss. The check found that the loss is the common case, not an edge case.

**Defect, measured** (`stopwhy.py`, e12 without D11/D12, first chains of 31,063 Six-Book units;
`extract_stops_e12_noD11.txt`):
- 21,067 first chains (68 %) end one name before an «عن X» that `CHAIN_RE` never captures. After
  that «عن X» comes:

  | what follows «عن X» | chains |
  |---|---|
  | an unquoted «، قال:» | 12,692 |
  | «أن رسول الله» (the 30-character Prophet test fired early) | 2,784 |
  | «قال: قال رسول الله» | 2,547 |
  | an honorific ligature | 1,806 |
  | the Prophet directly | 1,238 |

- The lost name is usually the Companion. Ruling 122's Anas cases are instances of this.
- Chains also ran on into the matn. In the 25-unit hand sample, 9 of the old chains carry a false
  hop or a matn word.

**D11 (CHAIN_RE replacement):**
- A name continues the chain only when a transmission follows it: a verb, «عن», «أن X حدثه /
  أخبره», «أنه سمع / حدثه», or the Prophet.
- Before that transmission, the name may be followed by a ligature, «رضي الله عنه», «، . ؛»,
  «-المعني-», an unquoted «قال:» or «كلاهما / جميعا».
- A chain-end boundary closes the chain: a ligature, «رضي الله», «. / ؛», or a whole-word «قال /
  يقول / أن / أنه …» that no transmission follows. A lone first mention before a boundary is
  dropped: it is a «.» section separator in Muslim.
- The Prophet test fires only when no other narrator is introduced first. It also sees «النبي».
- «سمع», «قرأت على», «حدثتني / أخبرتني» introduce a name, and «حدث(?!ان)» keeps «ابن الحدثان» a
  name.
- A transmission verb must start a word or follow «و» or punctuation. Before, «حدثنا» matched
  inside «يحدثنا», «سمع» inside «المسمعي» and «وأنا أسمع», and «حدث» inside «يحدث».
- «يحدث / يحدثنا / يحدثه / يخبر …» after a name («سمعت أبا هريرة يحدث عن النبي») lead to the next
  transmission or close the chain, also before Muslim's «؛».
- These word-start fixes came after the hand sample: 837 Six-Book units change, 4 lost, 5 gained,
  no sample unit changes (`extract_d11_wordstart_fixes.txt`). One regression seen: Bukhārī 6007
  («أبي عثمان النهدي - يحدثه أبو عثمان - عن أسامة» now ends at Abū ʿUthmān).
- Matching-only rewrites:
  - page-gap dot runs inside a name are blanked;
  - «(ح)» is read as «ح»;
  - «حدثنا شعبة. وحجاج، أخبرني شعبة» becomes a ḥawāla when everything before the «.» is pure
    isnad. This is Aḥmad's second shaykh, written without «ح».

**D12 (ḥawāla heads):**
- A «ح» segment that holds only an isnad head is joined to the shared tail. It joins by name: the
  first later chain that contains the head's last name. A head of ≤ 3 names whose segment has
  no such name takes the «كلاهما / جميعا / كلهم» marker tail instead.
- Chains of < 3 names are then dropped. A complete Six-Book or Musnad isnad has ≥ 3; Bukhārī's
  and Aḥmad's thulāthiyyāt have exactly 3.
- Before D12, a head chain's last narrator was a DAG source with faithful = 1, so the short head
  path alone could carry the unit (Q6).
- `extract_d12_stats.txt` (Six Books):
  - dropped short 1,555; joined by name 544; joined by marker 516; shares the terminal 181; head
    unjoined 630;
  - units with a ≤ 2-name chain among several: Muslim 571 → 0, Abū Dāwūd 168 → 0, Ibn Mājah
    125 → 0.

**Measured, e12 without D11/D12 → final e12 (`extract_diff_noD11_vs_final.txt`):**

| Six Books | before | after |
|---|---|---|
| units with a chain | 31,063 | 31,373 |
| chains | 32,627 | 34,900 |
| mentions | 143,615 | 178,436 |

- 24,423 units change. The first chain is extended in 15,736 and shorter in 2,195. The shorter
  ones are mostly false hops across «(ح)» or matn tails that are now cut.
- Lost units: 697 (Muslim 255, Bukhārī 139, Abū Dāwūd 111, Nasāʾī 95, Tirmidhī 81, Ibn Mājah
  16). They are mostly ≤ 2-name chains that D12 drops. Gained units: 1,007.
- First chains that drop an «عن X»: 21,067 (68 %) → 2,912 (9 %), and that count includes «عن
  النبي». Most first chains now stop at an unquoted «قال / يقول» (38 %), a ligature (10 %) or an
  anna-clause (10 %) after the last name (`extract_stops_e12_final.txt`). Who that last name is
  (Companion or not): D6 and Q6.
- Hand sample, 25 changed Six-Book units, judged before the «يحدث» fix
  (`extract_d11_sample25_judged.md`):

  | | before | final |
  |---|---|---|
  | complete and correct | 1 | 22 (+1 with a name tail) |
  | correct but incomplete | 14 | 2 |
  | wrong | 9 | 0 |

- Musnad Aḥmad (`musnad_fusion8` uses this extractor; `musnad_d11_sample30.txt`):
  - 26,890 units. Units with a chain 26,125 → 25,783; mentions 102,564 → 123,056; first chains
    extended 16,505.
  - The 539 lost units are mostly 2-name chains and false hops (354 of the 536 lost before the
    word-start fixes were 2-name chains). Gained: 197.
  - Sample of 30: complete and correct 0 → 25.
- Unchanged:
  - binder golden: E2 47/50, canonical 46/50;
  - ʿIlal `ilal_bound_ent4`: byte-identical (D11/D12 touch only `extract_all_chains`);
  - Item-6 books: their chains come from the parsers.

**Residual, logged:**
- Anna-chains without a verb still end on the Successor («عن عروة أن عائشة قالت»: 3,136 first
  chains).
- Muslim's post-matn chains («وحدثنا … بهذا الإسناد») are still not extracted. Extracting them
  would add many corroborating paths, so it changes scores and is not a pre-rescore fix.
- Consecutive mentions are not required to be adjacent, so a promised continuation can still
  reach a matn «عن».

**D13 (accusative mention forms, binder):** D11 now captures the Companion after «سمعت», where he
stands in the accusative («سمعت أبا هريرة», «سمعت أنسًا», «سمعت جابرًا»). The binder read «ابا»,
«انسا», «جابرا» as unknown tokens. The terminal stayed unbound, and `bound_suffix` then drops the
whole chain. `_acc_fold` (matching only) reads «ابا» as «ابو», and reads an alif-final token that
no row's name core contains as its stem when the stem is indexed («جابرا» → «جابر», «عمرا» →
«عمرو»). The core test matters: «جابرا» also sits in the prose of one row (1088), so a test on
the whole index skipped it.
- Chain level (`d13_effect.txt`, all Six-Book chains bound with and without D13 on the rescore
  stack):
  - 1,313 of 34,900 chains change; 597 terminals go from unbound to bound, and 1 the other way.
  - 739 chains become usable; 11 stop.
  - Hand check of the 40 sampled changed positions (`d13_effect_judged.md`): 35 right or the same
    man; 4 wrong, two of them wrong before as well; 1 uncertain.
  - The two new errors are bare kunyas («أبا مسعود» → Abū Masʿūd al-Rāzī, «أبا الأحوص» → Ḥakīm b.
    ʿUmayr). The binder makes the same pick for the nominative, so the fault is its kunya
    ambiguity, not the fold. Logged for E3.
- Six Books, canonical stack, D11 + D12 → D13 (with the word-start fixes): scored units 25,107 →
  25,844 (795 gained, 58 lost); median change of the changed scores +0.013 to +0.066.
- Item-6 and ʿIlal: no change (`ilal_bound_ent4` byte-identical). Golden unchanged (47/50, 46/50).

**Not adopted, measured: a Companion fallback for «عن أبيه» terminals.** 579 Six-Book chains end on
a bare «أبيه / جده» that `resolve_father` cannot resolve. In most of them the son's g4 row has no
edge to his Companion father (Burayda, Abū Mūsā, Salama b. al-Akwaʿ, Yaʿlā b. Umayya, Abū
Juḥayfa; `kinterm.py`). A fallback that takes the unique live Companion row matching the son's
patronymic, with `resolve_father`'s own grandfather / great-grandfather, nisba and 15–60-year
checks, resolves 139 of 515 «أبيه» chains (`compfather.py`). Hand check: 97 right and 42 wrong
(70 %). The worst error binds Abū Burda's and Abū Bakr's father to the row of Abū Mūsā's wife
(«امرأة أبي موسى» carries the kunya; 39 chains). Precision is too low. The father edges belong in
the graph (E3), not in a binder fallback.

**Recommendation:** adopt D11 + D12 + D13 in e12 before the 11-book run.

## D6. Decomposition of the Six-Book change (ruling 122 Q4)

Every run is the same Six-Book text under one change at a time. C0 reproduces canonical v61
(e10). The stacks are canonical (ks + g2 + ent19 + ent20h + rank5b), E2 (ksc + g4 + ent19 + the
same Layer 3 inputs) and R, the rescore stack (ksc + g4 + ent21 + rank9 + ent22). Scored units /
fused median (`d6_table_final.txt`; per-step unit diffs `d6_stepdiffs_final.txt`):

| run | change | Bukhārī | Muslim | Abū Dāwūd | Tirmidhī | Nasāʾī | Ibn Mājah | total | all-Companion terminals |
|---|---|---|---|---|---|---|---|---|---|
| C0 | e10, canonical stack (= v61) | 5,834 / 0.358 | 3,649 / 0.542 | 4,045 / 0.273 | 3,603 / 0.268 | 4,588 / 0.259 | 3,758 / 0.250 | 25,477 | 0.115 |
| C1 | e11 | 4,780 / 0.391 | 3,238 / 0.538 | 3,285 / 0.326 | 3,147 / 0.273 | 3,163 / 0.306 | 3,280 / 0.273 | 20,893 | 0.107 |
| D8 | e12: + D8 | 6,069 / 0.350 | 3,512 / 0.526 | 3,811 / 0.310 | 3,406 / 0.264 | 4,576 / 0.269 | 3,568 / 0.267 | 24,942 | 0.188 |
| D3 | + D3 | = D8 | | | | | | 24,942 | 0.188 |
| D9 | + D9 | = D8, except Abū Dāwūd 3,813 | | | | | | 24,944 | 0.188 |
| D10 | + D10 | 6,088 / 0.359 | 3,530 / 0.523 | 3,847 / 0.314 | 3,451 / 0.268 | 4,600 / 0.272 | 3,605 / 0.259 | 25,121 | 0.187 |
| D11+D12 | + D11 + D12 | 5,980 / 0.262 | 3,938 / 0.259 | 3,676 / 0.222 | 3,414 / 0.193 | 4,494 / 0.207 | 3,605 / 0.181 | 25,107 | 0.595 |
| D13 | final e12, canonical stack | 6,217 / 0.263 | 4,082 / 0.261 | 3,746 / 0.223 | 3,461 / 0.192 | 4,689 / 0.208 | 3,649 / 0.182 | 25,844 | 0.609 |
| E2 | final e12, ksc + g4 | 6,305 / 0.281 | 4,146 / 0.282 | 3,800 / 0.243 | 3,516 / 0.209 | 4,754 / 0.233 | 3,709 / 0.198 | 26,230 | 0.682 |
| R | final e12, rescore stack | 6,305 / 0.273 | 4,146 / 0.271 | 3,800 / 0.240 | 3,516 / 0.200 | 4,754 / 0.225 | 3,709 / 0.186 | 26,230 | 0.682 |
| R + B | Q6 variant B | 6,305 / 0.263 | 4,146 / 0.256 | 3,800 / 0.222 | 3,516 / 0.190 | 4,754 / 0.210 | 3,709 / 0.177 | 26,230 | 0.682 |

The last column is the share of scored units whose every bound terminal is a flagged Companion
(ksc flags, for every run). Scored units whose chains all have ≤ 2 nodes: 2,353 (C0), 2,247
(D10), 0 from D11 + D12 on.

- **e10 → e11 (C0 → C1):** −4,584 scored. The e11 terminal floor drops chains whose terminal
  mention cannot be bound, and in e11 many terminals were matn fragments (ruling 122 Q4).
- **D8 (C1 → D8):** +4,049. The trim recovers the terminals; medians fall back toward v61.
- **D3 and D9:** D3 changes nothing; D9 gains 2 Abū Dāwūd units.
- **D10:** about 500–1,300 units per book change binding; median of the changed scores +0.017 to
  +0.055 (Ibn Mājah −0.014). Whole-chain counts of al-Zuhrī (9437) double, 1,151 → 2,450, and
  Ṣāliḥ b. Kathīr (2499, the «صاحب الزهري» row) falls 1,001 → 236.
- **D11 + D12:** the large change, and a correction. Medians fall 0.07–0.26 and the
  Companion-terminal share rises 0.19 → 0.60. Split by cause, units scored in both runs
  (`d6_stepdiffs_final.txt`):

  | units | Bukhārī | Muslim | Abū Dāwūd | Tirmidhī | Nasāʾī | Ibn Mājah |
  |---|---|---|---|---|---|---|
  | had a ≤ 2-node chain: n, p50 before → after | 352, 0.701 → 0.415 | 1,121, 0.675 → 0.307 | 162, 0.712 → 0.410 | 66, 0.701 → 0.438 | 81, 0.737 → 0.408 | 72, 0.698 → 0.394 |
  | longest chain grew: n, median change | 3,302, −0.111 | 1,541, −0.201 | 2,053, −0.104 | 1,951, −0.097 | 2,354, −0.099 | 2,527, −0.089 |
  | same or shorter longest chain: n, median change | 1,912, 0.000 | 212, +0.057 | 1,147, 0.000 | 1,109, 0.000 | 1,739, 0.000 | 768, 0.000 |

  - A ≤ 2-node head chain («حدثنا X، حدثنا Y ح») was a DAG source with faithful = 1, so the
    fragment alone carried the unit at about 0.70. D12 joins or drops these. That is most of
    Muslim's v61 lead: Muslim's median was 0.542 against Bukhārī's 0.358, and now the two are
    level.
  - A chain that grows by the Companion hop now charges the Successor's own F · TH and the link
    to the Companion. Before, the Successor entered as an infallible source (Q6). Each hop costs
    about 0.1.
- **D13 (with the word-start fixes):** +737 scored units net (795 gained, 58 lost). Most are chains
  that end on «أبا هريرة», «أبا سعيد», «أنسًا», «جابرًا».
- **E2 stack (D13 → E2):** +0.019 to +0.025 median on the changed scores, from g4's new edges.
  This matches ruling 122's +0.003 to +0.013 on identical chains, plus rebinding.
- **Fit (E2 → R):** no binding changes. Median change −0.006 to −0.009.

**Held-out check, not a target** (`tirmidhi_validate_v62`; Tirmidhī's own grades are never fitted;
`tirmidhi_check_final.txt`):

| run | n | Spearman ρ (fused) | strata AUC (fused) |
|---|---|---|---|
| C0 (= v61) | 2,240 | 0.116 | 0.603 |
| D10 | 2,154 | 0.151 | 0.630 |
| D11 + D12 | 2,153 | 0.175 | 0.638 |
| D13 | 2,189 | 0.173 | 0.634 |
| E2 | 2,225 | 0.188 | 0.645 |
| R | 2,225 | 0.230 | 0.672 |
| R + B | 2,225 | 0.235 | 0.674 |

The ranking against al-Tirmidhī's grades improves at D10, at D11 + D12 and at the fit. The
absolute fused levels fall, because every added hop is now charged. This decision does not
address calibration of the level.

## Q6. The chain-source rule (found by D6)

In `fuse_unit` the last narrator of each chain is a DAG source:
- its edge from the super-source has weight 1.0;
- `best_single` starts it at `surv = 1.0`;
- the DP fallback sets `faithful = 1.0` for it.

That is right for a Companion. For anyone else, the chain scores as if that narrator were
infallible and the missing link above him were intact. D11 removed most such chains, but not all.
The anna-chains without a verb end on the Successor.

**Measured** (`termclass_final.txt`). Units are classed by the terminals of their used chains:
- all-early: every terminal is a flagged Companion or died ≤ 110 AH;
- any-late: some terminal died after 110 AH.

| run | scored | all-early: n (p50) | any-late: n (p50) |
|---|---|---|---|
| C0 (= v61) | 25,477 | 8,159 (0.298) | 9,601 (0.370) |
| D10 | 25,121 | 10,435 (0.277) | 7,456 (0.437) |
| D11 + D12 | 25,107 | 17,518 (0.217) | 3,302 (0.288) |
| D13 | 25,844 | 18,408 (0.217) | 3,129 (0.318) |
| R | 26,230 | 20,240 (0.230) | 2,126 (0.411) |
| R + B | 26,230 | 20,240 (0.225) | 2,126 (0.350) |

The rest have only undated terminals (3,864 in R). Terminals of used chains in R: 19,753
Companions, 2,539 early, 2,462 late, 4,225 undated (C0: 3,116 / 5,465 / 9,908 / 8,073).

Units whose chains end on a late narrator still have the higher median, because the late narrator
is scored as infallible and the gap above him costs nothing.

**Variant B (`mk_srcF.py`, a measurement copy, not an engine version):** a source that is not a
flagged Companion enters with its own node reliability F_v · TH_v. Those are the student-side
factors of `hop_params`: F_v = expit(1.4 + mem_mean_v), with `footprint_eta` for rows without a
posterior, and TH_v = expit(3.0 + 0.7 · hon_mean_v). No new constant. The missing link above him
is still not charged.
- R → R + B: 906–1,891 units per book change score (25–38 % of scored units); median change
  −0.039 to −0.050. No binding changes; scored counts unchanged.
- any-late median 0.411 → 0.350 (all-early 0.230 → 0.225). The gap that remains is the uncharged
  link above the late narrator.
- Tirmidhī check (held out): ρ 0.230 → 0.235, strata AUC 0.672 → 0.674.

**Options:**
- (a) Keep the rule and report the inversion.
- (b) Variant B in e12 (or an e13), no new constant.
- (c) Also charge the missing link: a mursal-hop factor. That needs a new constant, so it is not
  proposed without its own ruling and a fit that does not use held-out data.
- (d) Leave scores alone and flag units whose every chain stops short of a Companion, as a column
  next to the score, like A2's stratification.

**Recommendation:** (b) for this rescore, with (d) through A2's column. (c) is logged for after the
rescore.

## Q7. Coverage gate (ruling 122 Q3.2): drops over 2 %

Scored units, final e12 on the rescore stack against the canonical outputs. C0 reproduces v61.
`musnad_fusion7` on the canonical stack reproduces Musnad v4 exactly (21,999 / 0.360).

| book | canonical | rescore | change |
|---|---|---|---|
| Bukhārī | 5,834 | 6,305 | +8.1 % |
| Muslim | 3,649 | 4,146 | +13.6 % |
| Abū Dāwūd | 4,045 | 3,800 | **−6.1 %** |
| Tirmidhī | 3,603 | 3,516 | **−2.4 %** |
| Nasāʾī | 4,588 | 4,754 | +3.6 % |
| Ibn Mājah | 3,758 | 3,709 | −1.3 % |
| Musnad Aḥmad | 21,999 | 21,573 | −1.9 % |
| Muwaṭṭaʾ | 1,403 | 1,406 | +0.2 % |
| Dārimī | 3,196 | 3,201 | +0.2 % |
| Ibn Khuzayma | 2,455 | 2,503 | +2.0 % |
| Ibn Ḥibbān | 6,312 | 6,383 | +1.1 % |

**Decomposition** (`cov.py`, `coverage_gate_sixbooks.txt`): units scored in v61 and unscored now,
by cause in the final run:

| book | lost | no chain | kin terminal | anonymous terminal | other unbound terminal | inner gap | gained |
|---|---|---|---|---|---|---|---|
| Abū Dāwūd | 587 | 101 | 171 | 32 | 240 | 43 | 342 |
| Tirmidhī | 370 | 75 | 111 | 11 | 157 | 16 | 283 |
| all six | 2,801 | 589 | 695 | 89 | 994 | 434 | 3,554 |

- No chain: D12 drops chains of < 3 names, and D11 drops a lone mention before a boundary.
- Kin terminal: an unresolved «عن أبيه / عن جده», mostly a Companion father with no g4 edge from
  his son (the measured fallback is in Q5).
- Anonymous: «عن رجل», «عن امرأة», kept unbound by rule.
- Other: compound terminals («سعيد بن المسيب وأبو سلمة»), the article mismatch («عمران بن
  الحصين»), «زينب ابنة أبي سلمة», and matn fragments that still leak into a chain.
- Inner gap: an unbound name inside the chain (276 in Muslim). *Correction (review 122s2-123,
  finding 8):* 169 of the 276 (61.2 %) are Muslim's editorial glosses «(يعني …)» / «(وهو …)»;
  78 (28.3 %) are kin references («حدثنا ابن نمير، حدثنا أبي»); 33 other unbound names, 13 joint
  mentions, 1 ornate bracket.

In v61 these units were scored on a chain that stopped before the name that cannot be resolved.
The last resolved narrator then entered as an infallible source (Q6).

**Options:**
- (a) Accept the drops. Log the kin-father edges for E3, and compound terminals and the article
  mismatch for a later binder.
- (b) A truncation rule: when the terminal is unbound, score the chain up to its last bound
  narrator, as v61 in effect did. Under Q6 (b) that narrator would be charged F · TH. Not
  measured.

**Recommendation:** (a). An unidentified terminal is not evidence for the chain, and the rule set
prefers precision to recall in linking.

## Preview: Musnad and Item-6 under e12 (scratch runs, not canonical)

Musnad Aḥmad (`musnad_fusion8`):

| run | scored | p50 | p10 / p90 | multi-chain units |
|---|---|---|---|---|
| v4 reproduced: `musnad_fusion7` (e10), canonical stack | 21,999 | 0.360 | 0.115 / 0.646 | 133 |
| e12 without D11–D13, canonical stack | 21,196 | 0.368 | 0.141 / 0.635 | 108 |
| final e12, canonical stack | 21,405 | 0.269 | 0.115 / 0.471 | 827 |
| final e12, rescore stack | 21,573 | 0.282 | 0.116 / 0.486 | 833 |

- e10 → e12 without D11–D13: 1,925 lost, 1,122 gained; median change +0.010.
- D11–D13: 1,775 lost, 1,984 gained; median change −0.126. The causes are the same as in the
  Six Books: the Companion hop, and the ≥ 3 rule.
- Multi-chain units 108 → 827: Aḥmad's second shaykh («حدثنا شعبة. وحجاج») is now a ḥawāla.
- Stack: 66 lost, 234 gained; median −0.002.

Item-6 (`item6_fusion2`, on the units re-parsed with the 13b guard in step 1), scored / p50:

| run | Muwaṭṭaʾ | Dārimī | Ibn Khuzayma | Ibn Ḥibbān |
|---|---|---|---|---|
| canonical (e10, guard off) | 1,403 / 0.348 | 3,196 / 0.248 | 2,455 / 0.205 | 6,312 / 0.110 |
| guard on, e10, canonical stack | 1,411 / 0.348 | 3,200 / 0.249 | 2,461 / 0.205 | 6,324 / 0.110 |
| final e12, canonical stack | 1,381 / 0.454 | 3,171 / 0.262 | 2,453 / 0.210 | 6,296 / 0.121 |
| final e12, rescore stack | 1,406 / 0.532 | 3,201 / 0.274 | 2,503 / 0.224 | 6,383 / 0.121 |

- Item-6 chains come from the parsers, so D11 and D12 do not apply. D13 changes nothing there.
- e10 → e12, canonical stack: bound chains change in 1,825 / 2,543 / 2,184 / 6,306 units; lost
  81 / 67 / 48 / 118; gained 51 / 38 / 40 / 90.
- Stack: median change −0.003 to +0.006 in Dārimī, Ibn Khuzayma and Ibn Ḥibbān. *Correction
  (review 122s2-123, finding 8):* Muwaṭṭaʾ is the exception, 0.454 → 0.532. Its 973 chains that
  are the same on both stacks move 0.526 → 0.536 (median Δ +0.004). Its 401 changed chains move
  0.284 → 0.532 (median Δ +0.159), because g4 / ent22 restore 9459 (Mālik) → 5837 (Nāfiʿ)
  (260 chains, missing in g2 / ent20h) and 9459 → 8788 (Zayd b. Aslam) (81 chains).
- **The Muwaṭṭaʾ rise is a repair.** e10 bound the collector root «مالك» to Yaḥyā b. Saʿīd (6241,
  1,108 chains) or Anas b. Mālik (574, 759 chains). e12 binds Mālik b. Anas (9459, 1,864 chains).
  In the 1,320 units scored in both whose root is now 9459, the median goes 0.348 → 0.454
  (canonical stack) → 0.532 (rescore stack).

## Questions for the ruling

1. D9 in e12 (option a), or gate 1 amended to ≥ 46/50 (option b)?
2. D10 in e12 before the rescore?
3. D8 kept, given the hand check?
4. ent4 accepted for the rescore's ʿIlal gate, and the Mode B −3 accepted as a stack effect?
5. g11 / E3-t and twin merging logged for E3, as recommended?
6. D11 + D12 + D13 (chain extraction, ḥawāla heads, accusative forms) in e12 before the 11-book
   run? Is the D6 decomposition sufficient to explain the medians, as ruling 122 Q4 requires?
7. Q6, the chain-source rule: (a), (b), (c) or (d)? Recommended: (b) + (d).
8. Q7, coverage: accept the Abū Dāwūd and Tirmidhī drops as decomposed, with the kin-father
   edges logged for E3? Or require a truncation rule first?
9. Musnad and Item-6: accept the Muwaṭṭaʾ root repair as the cause of its median rise?

## Ruling (Antigravity, 2026-12-17)

Review: `collaboration/reviews/122s2-123-antigravity.md`. The reviewer rebuilt the step-2 stack
from canonical in a fresh scratch directory. All 7 stack hashes, both binder goldens (E2 47/50,
canonical 46/50), the byte-equal `ilal_bound_ent4.jsonl`, the four Daraqutni / Mode A / Mode B
cells, and Six Books rows R and R + B (with the held-out Tirmidhī check) reproduced exactly.

Per file: `fit_pass2_rank9` ACCEPT; `layer3_build_ent22` ACCEPT; `ilal_bind_ent4` ACCEPT;
`fusion_v49e12` (+ `musnad_fusion8`, `item6_fusion2`) ACCEPT WITH CONDITIONS: findings 1–4 and 7
land before the 11-book rescore.

1. **Q1: option (a), with conditions.** Gate 1 stays ≥ 47/50. D9 lands only with finding 1
   (twin pairs: |du − dv| ≤ 15 when both dated; ≥ 3 name tokens, or a kunya patronymic sharing a
   non-name token; resolved father 15 ≤ du − dt ≤ 60). This takes D9 from 5/10 to 6/6 right.
   It also needs finding 6: D3 aliases only from uid < 9831, with leading sigla stripped.
2. **Q2: ACCEPT.** D10 in e12.
3. **Q3: ACCEPT.** D8 kept, alongside D11.
4. **Q4: ACCEPT.** ent4 for the rescore's ʿIlal gate. Mode B −3 is stack effects plus the
   rival-binder change in case 348. Report ent3 beside ent4. Re-run `ilal_bind_ent4` after
   findings 1, 4 and 6 land, and check for regressions.
5. **Q5: ACCEPT.** g11 not adopted. ksc (`E5493CCE`) and g4 (`2A9AFDB6`) stay frozen for this
   rescore. E3 logs: E3-t, twin merging, a synthesis-row text-only Companion audit, kin-father
   edges.
6. **Q6:**
   - The D6 decomposition is sufficient.
   - D11 + D12 + D13 are accepted with conditions. They are adopted before the 11-book run only
     after findings 2, 3 and 4 are fixed:
     - Muslim wipeouts: «جميعا / كلاهما … قال X:», «ح قال و…», «ح.», «قال.» / «يحدث.»;
     - D12 stale pre-join tails and matn / sub-unit leaks;
     - D13 partial accusative fold and the ANON_TERMINAL bypass.
   - Strongly recommended in the same pass: finding 5 (a gap cap on non-adjacent hops and a
     salawat filter) and finding 9a (strip ⦗…⦘).
   - Then re-verify the binder golden (≥ 47/50), `ilal_bind_ent4` and Six Books row R.
7. **Q7: (b) + (d), with conditions.** Variant B goes into the rescore binder with finding 7a
   (the bottleneck DP also uses `_src_w(v)`, and non-Companion sources can be the bottleneck).
   A2's Companion-terminal column (d) goes alongside it. The mursal-hop factor (c) and the
   synthesis-row Companion audit (finding 7b: 309 Six-Book units end on an unflagged tabaqa-1
   Companion) are logged for after the rescore.
8. **Q8: option (a).** No truncation rule. E3 logs the kin-father edges. The next binder gets the
   compound terminals, the article mismatch and Muslim's «(يعني / وهو …)» glosses (169 of 276
   inner-gap losses). Fixing finding 2 also recovers about 166 Muslim and 4 Tirmidhī units.
9. **Q9: ACCEPT, with the clarification in the Item-6 preview above.** The Muwaṭṭaʾ rise is a
   repair at both steps. e10 → e12 fixes the collector root. The stack change restores
   Mālik → Nāfiʿ and Mālik → Zayd b. Aslam.

Prose corrections from finding 8 are made in place above.

**Next (run order):** e13 = e12 + findings 1–7 and 9a + Variant B. Then the golden, ent4 and
Six Books row R checks. Then the 11-book run, A2 on e13, and step 8 (the full gate table).

## e13 build (Claude, 2026-12-17)

`engine/fusion_v49e13.py` = e12 + findings 1–7 and 9a + Variant B, generated from e12 by exact-match
replacements (28 edits; script `collaboration/claude_inbox/round-124/mk_e13.py`, with `cmp_v63.py` /
`cmp_v63.json` and `extract_stats_e12_e13.json`). Output name `six_books_fused_v63.json`.
Successors that import it: `musnad_fusion9.py` (→ `musnad_ahmad_scored_v6.json`), `item6_fusion3.py`
(→ `item6_books_fused_v3.json`). Stack unchanged (rescore stage: ksc `E5493CCE`, g4 `2A9AFDB6`, ent21,
rank9, ent22). e13 sha256 `2725EED12763659B…`; v63 `77FACA70C5A80F8D…`.

### Two departures from the review's wording, both measured

1. **Finding 1 (D9 twins): the guards filter the candidates before the uniqueness test.** Applied
   after it, e13 kept 78 / 81 twins and 5 of the 6 right fathers (it lost 6499 → 2817). Applied
   before it, the result matches the review exactly: 137 backbone rows / 142 twins; D9 changes 6
   fathers (1409 → 9530, 2310 → 8901, 3260 → 5914 case 30, 5239 → 5895, 6499 → 2817, 8801 → 2169).
   The five wrong e12 fathers are gone (482 → 9495, 1403 → 2788, 2751 → 4489, 3606 → 8865,
   3767 → 3264).
2. **Finding 4 (D13): head alignment is skipped only for an accusative kunya («أبا X»).** The
   review's wider form (skip for every «أبو / أبي / أم» mention) cost the binder golden 4 cases:
   «أبو الدرداء» × 4 (cases 5, 6, 7, 16) went to 8008 instead of 6779 (E2 gate 43/50, canonical
   42/50). It also moved case 37 «أبو الأحوص» (6543 → 1354). With the narrow form, both gates
   are back to e12's cases exactly. The accusative fold itself applies everywhere the review
   listed (ANON, `_mtoks` / `_rawt`, `_mt2`, the «ابا» penalty, `_rawm`, `_ordered`).

### Checks the ruling asked for

| check | e12 (row R) | e13 |
|---|---|---|
| Binder golden, E2 stage | 47/50 (fails 23, 37, 47) | **47/50, same three** |
| Binder golden, canonical stage | 46/50 (fails 23, 37, 38, 47) | **46/50, same four** |
| `ilal_bind_ent4` (269 cases, 177 fully bound) | `E13F31E0…` | **byte-identical** |
| Tirmidhī blind (held out), ρ fused / strata AUC / n | R 0.230 / 0.672 / 2,225; R + B 0.235 / 0.674 | **0.241 / 0.675 / 2,218** |

Because ent4 is byte-identical, and the Dāraquṭnī evaluation reads its own frozen bindings, the
rescore ʿIlal and Dāraquṭnī gate figures (Q4 table above) carry over unchanged: Dāraquṭnī
77/77/78, Mode A 38/75/49 (n 106), Mode B 47/88.

### Six Books, row R → e13

| book | scored R → e13 | gained / lost | p50 R / R + B / e13 | same chains as R + B / changed |
|---|---|---|---|---|
| Bukhārī | 6,305 → 6,318 | +26 / −13 | 0.273 / 0.263 / 0.264 | 6,228 / 64 |
| Muslim | 4,146 → 4,376 | +248 / −18 | 0.271 / 0.256 / 0.254 | 3,882 / 246 |
| Abū Dāwūd | 3,800 → 3,808 | +22 / −14 | 0.240 / 0.222 / 0.223 | 3,756 / 30 |
| Tirmidhī | 3,516 → 3,509 | +17 / −24 | 0.200 / 0.190 / 0.191 | 3,456 / 36 |
| Nasāʾī | 4,754 → 4,767 | +15 / −2 | 0.225 / 0.210 / 0.210 | 4,719 / 33 |
| Ibn Mājah | 3,709 → 3,713 | +10 / −6 | 0.186 / 0.177 / 0.178 | 3,688 / 15 |
| **total** | **26,230 → 26,491** | **+338 / −77** | | |

- On the 25,729 units whose bound chains equal R + B's, e13's fused score is identical (max |Δ| =
  0.000). F7a (the bottleneck DP with `_src_w`) changes no score there. The per-book p50 moves
  against R are Variant B (R → R + B), as in the Q6 table above.
- Extraction counters over the Six Books, e12 → e13: chained units 31,373 → 31,539; dropped
  short 1,555 → 1,441; joined by name 544 → 561; joined by marker 516 → 398 (F3c drops 183
  one-name tails; F3b rejects 2 markers); F2a «جميعا / كلاهما عن X. قال Y: حدثنا» cuts 265 (all
  in Muslim; Muslim chained +225); F5 gap-cap breaks 428; F9a strips «⦗…⦘» in 1,017 units; D3
  aliases 19 → 15 (F6 drops synthesis-row pointers).
- **Lost units (77).** In a 20-unit sample, 19 e12 chains hopped 100–900 characters over a page
  break («الجزء»), an iḥāla or a compiler's note to a name of another isnad. Example: Bukhārī
  7110 bound علي / سفيان / الحسن, skipping إسرائيل أبو موسى. One (Bukhārī 6847,
  موسى / عبد الواحد / الشيباني) was right only by accident: `CHAIN_RE` misses
  «حدثنا الشيباني، سألت», and e12 picked الشيباني up from the تابعه note below. The cap is
  precision over recall, as intended. The `CHAIN_RE` miss is logged for the next extractor.
- **Gained units (338).** In a 12-unit sample, all are whole isnads, for example Muslim «جميعا
  عن القاسم بن مالك. قال عمرو: حدثنا …» (F2a), Bukhārī 32 and 339 «ح قال: وحدثني» (F2b),
  and Tirmidhī 3705 «قال. حدثنا» (F2c).

### Musnad Aḥmad and Item-6 on e13

| corpus | scored e12 → e13 | p50 e12 → e13 | identical chains, all-Companion terminals: Δ | identical chains, other terminals: median Δ |
|---|---|---|---|---|
| Musnad Aḥmad | 20,892 → 21,603 (+808 / −97) | 0.281 → 0.263 | 13,895 units, max \|Δ\| 0.000 | 6,168 units, −0.054 |
| Muwaṭṭaʾ | 1,406 → 1,406 | 0.532 → 0.527 | 795, 0.000 | 611, −0.084 |
| Dārimī | 3,201 → 3,201 | 0.274 → 0.248 | 1,693, 0.000 | 1,508, −0.053 |
| Ibn Khuzayma | 2,503 → 2,503 | 0.224 → 0.213 | 1,716, 0.000 | 787, −0.045 |
| Ibn Ḥibbān | 6,383 → 6,384 | 0.121 → 0.114 | 4,324, 0.000 | 2,059, −0.025 |

- Item-6 bound chains are identical e12 → e13 in all four books. Their chains come from the
  parsers, and findings 1, 4 and 6 move none of their bindings. The whole Item-6 change is
  Variant B: a Successor source (mursal, maqṭūʿ, cut chain) no longer enters at weight 1.0.
  That is the ruled intent of Q7 (b). The Muwaṭṭaʾ p90 falls 0.795 → 0.665 because its 2-node
  mursal chains (Mālik → al-Zuhrī) lose the free source.
- Musnad gains (808) are mostly terminals the accusative fold now binds («سمعت أبا ذر»,
  «سمع أبا سعيد الخدري», «سمعت أنسا», «سمعت هشاما», «سمعت خلاسا»): 10 of 10 sampled are
  right. Losses (97) are page-gap bodies that e12 hopped across (5 of 6 sampled), and one wrong
  e12 binding (أبو رهم السمعي → عبيد بن أبي عبيد) that is now left unbound.
- *Correction (review 124, finding 7b):* the Musnad row compares e13 with an e12 scratch run made
  before D13 (20,892 scored, p50 0.281), not with the final e12 (21,573, p50 0.282; the table above).
  So its +808 / −97, and the gain sample, mix D13's changes with e13's.
  - Against the final e12, e13 scores 21,573 → 21,603: 81 gained, 51 lost, 141 with changed
    chains.
  - Identical chains: 14,783 units with all-Companion terminals (max |Δ| 0.000) and 6,598 others
    (median Δ −0.053).
  - The e13 figures themselves are unchanged.
