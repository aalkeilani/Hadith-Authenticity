# 126 — Binder e15: Companion identity (kunya gender, own kunya, list fragments, kunya matching)

**Status:** ruled. Review 127 (`collaboration/reviews/127-antigravity.md`) accepted **A A2 C K R H**
with one fix, done in G5 («أبيها» to KIN_OTHER). e15 and e16 go to `data/canonical/` together in one
promotion PR after PR #1 is merged. K5 stays rejected.
Review 126 (`collaboration/reviews/126-antigravity.md`) requested changes. The rebuild is section G.
Sections A–F describe the first build (A A2 C K5, `4eab830`).
**Continues:** decision 124 (the e14 rescore stack, promoted at `30b56fb`, review 124c), decision 125
(B0 counts distinct Companions, so B0 needs the Companion terminals right first).

## Question

Should `engine/fusion_v49e15.py` (rule groups A, A2, C, K5) replace `fusion_v49e14` as the binder of
the rescore stack? Its outputs and successors are built and gated here (section E). They reach
`data/canonical/` only in a later promotion PR, after PR #1 is merged and this round is reviewed.

## A. What e14 gets wrong (measured on the canonical e14 outputs)

Six Books, bound positions per row (`uidfreq`, any chain position). A Companion terminal is a last
bound narrator whose row has `is_sahabi`.

| error | example | e14 positions |
|---|---|---|
| «أم X» binds a man | Umm Salama → Abū Salama b. ʿAbd al-Raḥmān 6869; Umm ʿAṭiyya → Abū ʿAṭiyya al-Wādiʿī 7045 | 536 of the 1,178 aligned «أم» links in the e14 A2 records sit on a row whose name opens with «أبو» |
| a list fragment binds as a narrator | 7286 «[روى عن:] أبي سعيد الخدري (ر م ٤) ، وغيره. روى عنه: قتادة …» | 7286: 809; 7196 «أبو بكر بن أبي شيبة، وغيره»: 1,499; 6542 Abū Isḥāq: 612; 7297 Abū al-Walīd: 172; 7105 Abū Muʿāwiya: 142 |
| a kunya pointer row binds | 7267 «أبو موسى محمد بن المثنى العنزي …، مشهور باسمه وكنيته» | 7267: 261 (terminal «أبي موسى»); 7216 Abū Masʿūd Aḥmad b. al-Furāt: 70 |
| the kunya head is dropped | «أبي صالح» → Abū Ṣāliḥ al-Ashʿarī 6912 (siglum «ق», Ibn Mājah only) or Ṣāliḥ b. Abī Ṣāliḥ 9014 (Dhakwān's son) | 6912: 388; 9014: 71; Dhakwān 1702: 36 |
| a prose fragment binds | 2237 «يقول: ما رأيت في المحدثين أحفظ من أبي داود …» | 42 |

Companion-terminal share, e14: 22,037 / 32,111 = **0.6863**.

## B. The rules (`engine/fusion_v49e15.py`; generator `mk_e15.py` in the round-126 bundle)

No new constant. Every bonus and penalty is e14's (+0.5 subset, +0.6 head, +0.8 own kunya, +0.8 graph
edge …). The rules add data vocabulary only: a not-own word list, fragment patterns, a pointer pattern.

- **A, kunya gender.** «أم X» names a woman and «أبو / أبي / أبا X» names a man. Through e14 the kunya
  test folded «أم» into «أبو». FEMALE[uid] holds when the row's name opens with «أم», or reads
  «X بنت Y». It also holds when no man's «X بن Y» or «أبو X» opens the name and the first 300
  characters say «روت عن», «روى عنها», «روت عنها», «لها صحبة» or «لها رؤية». That gives 250 rows. A
  mention headed by «أم» binds only a FEMALE row. One headed by «أبو» never binds one.
- **A2, own kunya.** The own-kunya test now strips punctuation from the word before the kunya. Through
  e14, «روت عن: أم عطية» read «عن:» and made Umm ʿAṭiyya Umm Shuraḥbīl's own kunya. Relational words
  make a kunya someone else's: «مولى», «زوج», «امرأة», «أخت», «ابنة», «صاحب», «عنه», «تحت», «ولد»,
  «واسم» … (KUNYA_NOT_OWN). The same holds behind «و» («وجد أبي بكر»), except «وهو / وهي»: those name
  the man himself («أسعد وهو أبو أمامة بن سهل»). The header core / full also end at «روت عن».
- **C, list fragments and kunya pointers.** 133 rows are FRAGMENT. A fragment is the tail of the
  previous row, cut at a list item. Its name part opens with a genitive kunya «أبي / أبا X», or reads
  «… ، وغيره.» within 60 characters, or «X (sigla) . •», or continues prose («يقول:», «قال», «توفي», …).
  A pointer opens with «أبو / أم X» and says «مشهور باسمه وكنيته».
  - ALIAS maps 28 of them to the man they name. The fragment's own name is bound with the fragments
    excluded. The result is kept only when that row carries the name. A bare kunya names a man only
    when exactly one numbered entry has it as its own kunya.
  - A mapped row reads for its man. The candidate is the man's row, and the stub, flagged-stub,
    synthesis and degree terms are his. One row enters the DP once, at its best reading. The mapped
    row's g4 edges become his: 7286 has 98 students.
  - An unmapped fragment never binds. The father resolver never uses a fragment.
- **K5, a kunya matches a kunya.** This applies to a mention headed by «أبو / أبي / أبا / أم X».
  - The subset bonus (+0.5) needs the row's name sentence (its header to the first full stop) to carry
    «أبو X» as the man's own kunya, with the mention's other words in that sentence.
  - The head bonus (+0.6) needs the row's core to open with that kunya. The core is the name before the
    first comma, after the number, the sigla and a label such as «عارم:».
  - Through e14 the name-token match dropped the kunya head and read only the core. So «أبي صالح» was a
    subset of «صالح بن أبي صالح» and «أبي ذر» of «عمر بن ذر», through the father's name. A man whose
    kunya follows the first comma («زيد بن أسلم …، أبو أسامة», «عقبة بن عمرو …، أبو مسعود») matched
    only when his nasab happened to carry the same word.

## C. Variants measured (Six Books, label-free; Companion-terminal share)

| build | rules | Companion share | what decided it |
|---|---|---|---|
| e14 (canonical v64) | — | 0.6863 | — |
| e15a | A | 0.6878 | Umm Salama 56 → 210 positions; Umm ʿAṭiyya needs A2 (0 → 1 with A alone, 82 with A2) |
| e15b | A A2 C (first C) | 0.7108 | — |
| e15c | + B (a bare kunya counts once) | 0.7162 | **rejected:** «أبي ذر» → ʿAmr b. ʿAbasa 64, → ʿUmar b. Dharr 45; Abū Saʿīd → al-Ḥasan 96 |
| e15i | A A2 C K2 (head bonus from the kunya anywhere in the core) | 0.7199 | **rejected:** «أبو النعمان» → al-Ḥārith b. Ḥaṣīra 966 (85 positions; 0 in the adopted build); Abū al-Dardāʾ → the unflagged duplicate 8008 (60 terminals) |
| e15j | A A2 C K3 (name-sentence subset and head) | 0.7198 | **rejected:** «أبي ذر» → ʿUmar b. Dharr 46; Abū Saʿīd → al-Ḥasan, Ibn Mahdī, al-Maqburī (68); Abū Ayyūb al-Marāghī → Sulaymān b. Yasār 29 |
| e15m | A A2 C K (core subset, head at core start) | 0.7221 | — |
| e15n | K4 = K + head for a numbered «ISM أبو X» entry | 0.7222 | not adopted: 24 terminal moves vs K, mixed |
| e15p | K, with the «وهو» fix | 0.7216 | Asʿad Abū Umāma 408 back (20 chains; ʿIlal case 463) |
| **e15q** | **A A2 C K5, with the «وهو» fix** | **0.7229** | **adopted** |

K2, K3 and the first C were measured before two later refinements of C: the man's-row scoring, and
prose fragments with the head test's prefix strip. Their shares are indicative only.

K5 against K (e15q against e15p): 172 terminal moves.
- **Gains:**
  - «أبي مسعود» → ʿUqba b. ʿAmr al-Badrī 9150*: 45 moves (K binds the obscure 7215, siglum «د»). It
    follows Qays b. Abī Ḥāzim, Shaqīq, ʿAlqama and Aws b. Ḍamʿaj.
  - «أبي رافع» after Thābit al-Bunānī or Bakr al-Muzanī → Abū Rāfiʿ al-Ṣāʾigh 9589 (8).
  - «أبو الأحوص» → ʿAwf b. Mālik 4327 (3).
  - Abū al-Dardāʾ 9260*, Abū Ṭalḥa Zayd b. Sahl 1938*, Salmān al-Fārisī 8890* and Abū Umāma
    Ṣudayy 9028* (2–5 each).
- **Losses:**
  - Famous non-Companions who really own the kunya win weak contexts, at 1–3 each: al-Zuhrī
    (Abū Bakr), al-Ḥasan (Abū Saʿīd), Misʿar and Ḥammād b. Salama (Abū Salama), Sulaymān b. Yasār
    (Abū Ayyūb), ʿUmar b. Dharr (Abū Dharr, 1).
  - Ibn Masʿūd 9114* → Yūsuf b. Masʿūd 9685 (siglum «س»), at 8 terminals after ʿUbayd Allāh b. ʿUmar.
  - Abū Isḥāq al-Sabīʿī 9225 → Ismāʿīl b. Abān 417, at 6 terminals.
  - «أبي طلحة» after Ibn ʿAbbās → ʿAlī b. Abī Ṭalḥa 3955, at 5 terminals. K binds ʿAmr b. Murra
    al-Juhanī 9238*. Both are wrong: the man is Abū Ṭalḥa Zayd b. Sahl 1938*.
- ʿIlal: «أبو نعيم» → al-Faḍl b. Dukayn (K: al-Haytham b. Khālid).

The choice of K5 over K rests on these rebind tables. It was made before the held-out checks of
section E were run on e15q.

## D. e14 → e15 (adopted build), Six Books

| corpus | scored v64 → v65 | median fused v64 → v65 | chains changed |
|---|---|---|---|
| Bukhārī | 6,318 → 6,290 | 0.2636 → 0.2739 | 1,036 |
| Muslim | 4,376 → 4,355 | 0.2550 → 0.2818 | 1,395 |
| Abū Dāwūd | 3,808 → 3,784 | 0.2230 → 0.2370 | 759 |
| Tirmidhī | 3,509 → 3,492 | 0.1908 → 0.2051 | 766 |
| Nasāʾī | 4,767 → 4,753 | 0.2102 → 0.2206 | 823 |
| Ibn Mājah | 3,713 → 3,704 | 0.1775 → 0.2043 | 1,459 |
| total | 26,491 → 26,378 (−0.4 %) | | 6,238 |

Medians rise because a Companion terminal has reliability 1.0 and the fragment / pointer rows did
not. Bound positions per row, e14 → e15:

| row | e14 | e15 |
|---|---|---|
| 7286 fragment «أبي سعيد الخدري … وغيره» / 6850 pointer | 809 / 38 | 0 / 0 |
| 8826* Saʿd b. Mālik, Abū Saʿīd al-Khudrī | 57 | 935 |
| 7196 fragment «أبو بكر بن أبي شيبة، وغيره» | 1,499 | 0 |
| 3537 ʿAbd Allāh b. Muḥammad b. Abī Shayba | 206 | 1,859 |
| 6542 / 6556 Abū Isḥāq fragment / pointer | 612 / 165 | 0 / 40 |
| 9225 ʿAmr b. ʿAbd Allāh al-Sabīʿī | 57 | 816 |
| 6912 Abū Ṣāliḥ al-Ashʿarī (siglum «ق») / 9014 his namesake's son | 388 / 71 | 3 / 1 |
| 1702 Dhakwān Abū Ṣāliḥ al-Sammān | 36 | 547 |
| 8511 Umm Salama / 8475* Umm ʿAṭiyya | 56 / 0 | 213 / 82 |
| 7216 pointer Abū Masʿūd / 9150* ʿUqba b. ʿAmr | 70 / 34 | 0 / 79 |
| 2237 prose fragment / 8913 Abū Dāwūd al-Ṭayālisī | 42 / 56 | 0 / 93 |

Companion-terminal share: 0.6863 → **0.7229** (+1,113 Companion terminals at 32,022 bound terminals).

**Errors that remain** (wrong → wrong; not regressions, logged for the backlog):
- **Terminal «أبي موسى»** goes to Abū Mūsā al-Ḥadhdhāʾ 7264 (siglum «س»): 154 moves, from the pointer
  7267. Abū Mūsā al-Ashʿarī 9722* gains 75 but carries «أبو موسى» only after the first comma, so 7264
  keeps the head bonus. g4 has no Abū Burda 6593 → Abū Mūsā edge, so the graph cannot outvote it (the
  backlog item from decision 124).
- **«أبو أسامة»** goes to Abū Usāma al-Ḥajjām 6553 (62, from the fragment 6596). Six numbered rows
  own the kunya, three of them with «ع», so no alias is possible. Ḥammād b. Usāma 1364 keeps 448.
- **«أبو النعمان» ʿĀrim** stays on the laqab-list row 7989. Abū al-Dardāʾ stays mostly on the pointer
  6779* (60), with 9260* at 10.
- **«أبي هريرة -»** with a trailing dash no longer binds the fragment 7619. It stays unbound (ʿIlal
  297, 709).

## E. Gates

| gate | e14 (canonical) | e15 | result |
|---|---|---|---|
| Binder golden (≥ 47/50, 0 regressions) | 47/50 (fails 23, 37, 47) | **47/50** (same three fails; every other case passes) | pass |
| Dāraquṭnī base / div / mursal (hard ≥ 74) | 77/77/78 | **77/77/78** (reads its own frozen bindings) | pass |
| `ilal_bind_ent4` | `E13F31E0`, 177 fully bound | `DA988118`, 170 fully bound; 42 cases change | report |
| ʿIlal Mode A, frozen (τ −0.5, λ 1.0) | 38/75/49 (106); 38/73/49 on the 104 cases still bound | **39/74/50 (104)** | report |
| ʿIlal Mode A, λ = 0 (no hub term), same 104 cases | 39/72/49 | 37/71/50 | report (−2 Top-1) |
| ʿIlal Mode B | 47/88 | **47/88** | report |
| Tirmidhī blind (held out), ρ / strata AUC | 0.240 / 0.675 | **0.265 / 0.690** | report |
| Regression cases (CONTRIBUTING) | Sufyān → al-Zuhrī −0.622 … | unchanged: ent21, rank9, ent22 and g4 are inputs, not rebuilt | hold |
| Scored-unit coverage | 26,491 | 26,378 (−0.4 %) | report |
| Musnad v7 → v8, Item-6 v4 → v5 | | see the table below | report |
| A2 labels (classifier v3; e14 chains → e15 chains) | MUSNAD 46,233, ḤUKMAN 618, MURSAL 421, MAWQŪF 1,572, MAQṬŪʿ 1,118, UNRESOLVED 22,919 | 46,841 / 642 / 438 / 1,589 / 1,125 / 22,246 (total 72,881 =) | report |
| A2 dev set (`a2_dev_truth`, 60 units) | exact 50/60, decided 46/47 | **50/60, 46/47** (identical) | report |
| A2 acceptance set (`golden_a2_labels`) | 52/53, headline 40/40 (review 124) | *run by Antigravity* | review |
| Item D `gate_bad` (11 corpora) | 0 | **0** | pass |
| Item G sanity | 7,489 rows, 0 NaN, 0 inverted, 10 zero-width | 7,465 rows, **0 NaN, 0 inverted**, 7 zero-width | pass |
| Item G: \|S₅₀ − fused\| median / p95; width median / p90; Tirmidhī AUC fused / S₅₀ | 0.013 / 0.030; 0.099 / 0.168; 0.675 / 0.676 | 0.014 / 0.030; 0.105 / 0.170; 0.690 / 0.689 | report |
| Cluster non-degeneracy (stem10 / fuse18) | 5,091 clusters, 4,348 fused, mean gain +0.101, 3 negative | 5,099 clusters, 4,324 fused, mean gain **+0.103**, 3 negative | pass |

**Musnad and Item-6** (`cmp_corp.py`):

| corpus | scored e14 → e15 | median fused | chains changed | Companion-terminal share |
|---|---|---|---|---|
| Musnad Aḥmad (v7 → v8) | 21,603 → 21,472 (−0.6 %) | 0.2632 → 0.2806 | 4,420 | 0.6946 → 0.7347 |
| Muwaṭṭaʾ | 1,406 → 1,403 | 0.5265 → 0.5265 | 71 | 0.4793 → 0.4949 |
| Dārimī | 3,201 → 3,195 | 0.2481 → 0.2669 | 621 | 0.5335 → 0.5616 |
| Ibn Khuzayma | 2,503 → 2,488 | 0.2131 → 0.2280 | 580 | 0.6959 → 0.7319 |
| Ibn Ḥibbān | 6,384 → 6,368 | 0.1141 → 0.1234 | 1,361 | 0.6871 → 0.7249 |

The top moves repeat the Six-Book ones (7286 → Abū Saʿīd al-Khudrī 601 in the Musnad and 396 in
Item-6; Abū Salama → Umm Salama 99 / 70; the pointer 7267 → al-Ḥadhdhāʾ 65 / 49). Two moves are new:
- Item-6 has one more K5 loss: «أبو خيثمة» from the kunya row 6773 (Zuhayr b. Ḥarb) → Zuhayr b.
  Muʿāwiya 8768, at 12 terminals.
- In the Musnad, 18 terminals «أبي هريرة -» drop the nisba fragment 7619 and stay unbound.

**ʿIlal:** 7 cases lose full binding, and each loses a wrong binding:
- the fragment 7286 as «أبيه / أبي» (616, 685, 2195);
- the nisba fragment 7619 as «أبي هريرة -» (297, 709);
- Abū al-Muhājir 7257 as «أبي أمية الضمري» (447);
- al-Ḥakam b. ʿUtayba 1336 as «أم عطية ، وعن الحكم …» (677).

An eighth, 463 (Asʿad «وهو أبو أمامة»), lost its binding to the «وهو» bug of the K build. It is bound
again in the adopted build.
Rebinds go mostly to the right man: Abū Isḥāq 9225 (8), Abū Saʿīd al-Khudrī 8826* (5), Abū Muʿāwiya
9362 (2), Umm Salama 8511 (2), Abū al-Walīd 6024, Abū ʿAwāna 9608, Abū al-ʿĀliya al-Riyāḥī 1796, Abū
Barza 5894*, Abū al-Aḥwaṣ Sallām 8958, Abū Nuʿaym al-Faḍl b. Dukayn 4483. Wrong → wrong:
- «أبي موسى» → al-Ḥadhdhāʾ (1801);
- «أبو أسامة» → al-Ḥajjām (267, 555, 1857);
- «أبي سعيد، من أزد شنوءة» (297, 685).

## F. Asks

1. Adopt A, A2, C and K5 for `fusion_v49e15`? Or K, the simpler rule, if the K5 losses in section C
   weigh more than its Abū Masʿūd / Abū Rāfiʿ / Abū al-Aḥwaṣ gains?
2. Accept the ʿIlal Mode A λ = 0 move (−2 Top-1 on the same 104 cases, frozen setting +1) as a binding
   consequence, as ruled for the −3 Mode B in 123 Q4?
3. Accept the remaining errors of section D (terminal «أبي موسى», «أبو أسامة») as backlog? The first
   needs the g4 kin edge Abū Burda → Abū Mūsā, not a binder rule.
4. Promotion of the e15 stack: after PR #1 is merged, in its own PR with before/after counts?

## G. Rebuild after review 126 (Claude, round 127)

Review 126 ruled: plain K for K5 (finding 1), «آل» / «بني» in KUNYA_NOT_OWN (finding 2), header core /
full ending at Tahdhīb's stub form «<name>. عن: <teacher>» (finding 3), and asked for the gates again.
The rebuild is `mk_e15.py … A A2 C K R H`: R holds findings 2 and 3. **H** is new. The rebuild found it,
and it needs the review's ruling (G2).

### G1. Review findings

| finding | done | measured |
|---|---|---|
| 1, K5 → K | `mk_e15.py` group K | see G3 for the identity sample. Abū Muʿāwiya 9362 regains 186 positions from Hushaym, and Abū Bishr 9981 regains 61 from 6601. ʿIlal case 52 is back on Abū Rajāʾ 8892. Plain K loses the post-comma kunyas (G3) |
| 2, «آل» / «بني» | group R | Sulaymān b. Mūsā al-Ashdaq 8934 loses «أبي سفيان» after al-Aʿmash (67 positions), but it goes to Ṭarīf b. Shihāb Abū Sufyān 2598: wrong → wrong. The man is Ṭalḥa b. Nāfiʿ 9059. Finding 4 is on the backlog: g4 has no al-Aʿmash 2282 → 9059 edge |
| 3, «. عن:» cut | group R | 552 stub rows. 6820 «أبو زرعة. عن: أبي إدريس الخولاني» loses 51 positions, which go to None. Abū Idrīs's own kunya follows his first comma, so plain K finds no row (a wrong link → no link). The stub 8200 «عامر الشعبي. عن: …» gives 29 positions to al-Shaʿbī 2667 and 15 to his pointer 7080 |
| 4, 5 | backlog | unchanged: F4 → [9456, 6123, 845]; F5, 65 post-period kunyas |
| 6, doc | round-126 README | `a2_classify3` / `a2_run3` are now stated as logic changes |
| 7 | noted | no change |

### G2. H: headings and bare relational words (new; for ruling)

The R stub cut moved bare «عمه». Before the cut, «عمه» bound the stub 7603 «السعدي. عن: أبيه أو عمه»;
after it, the heading 7362 «فصل فيمن اشتهر بالنسبة إلى أبيه أو جده أو أمه أو عمه …», which carries
`is_sahabi`. That move gave 47 Six-Book, 41 Musnad and 22 Item-6 false Companion terminals. With the
heading out, «عمه» went on to «أم فروة عمة القاسم» through the «ة / ه» fold. Two rules, no constant:
- **Headings.** A row whose header opens with «فصل» is a FRAGMENT. There are 22 such rows: the
  prologue, and the nisba, laqab and mubham lists. None is an entry, and 7 carry `is_sahabi`. None
  aliases. FRAGMENT grows from 133 to 155.
- **Bare relational words.** A mention that is one relational word, or one plus a speech verb, never
  token-binds: «عمه / عمي / عمته / خالته / أخيه / أخي / أخته / أمه / أمي / أمها / ابنه / امرأته …».
  The binder already treats «أبيه / جده» this way. No resolver reads these words, so the mention stays
  unbound. Six-Book counts: عمه 80, أمه 79, عمي 39, أخي 30, أخيه 16, أمها 8, امرأته 7, عمته 5, … (≈ 280).
  «أبيها» (15) first joined KIN_FATHER. Review 127 finding 1 moved it to KIN_OTHER (G5).

ʿIlal, e15′ → e15 H: 3 positions change, and every one goes from a wrong row to None:
- 263, «أخيه»: 7508 → None;
- 468, «خاله»: 8144 «… رأيت في كتاب خالي» → None;
- 2096, «عمه»: the heading 7362* → None. This case loses its full binding, and Mode A scores 103 cases.

Six Books, e15′ → e15 H: 324 positions rebind. The largest groups:
- «أمه» → None: 60 were the female Companion Ama bint Khālid 8324*, 11 al-Zuhrī;
- «عمه» → None: 43 were the heading 7362*, 34 ʿUmar b. ʿAbd al-ʿAzīz;
- «عمي» → None: 33 were Abū Muʿāwiya;
- «أخي | سليمان» → Sulaymān b. Bilāl 8908 (was al-Aʿmash): Ismāʿīl b. Abī Uways «عن أخي».

A uniform sample of 30 (seed 1274, `h_sample_e15r_e15h_verdicts.txt`) gives 30 right: 4 go to the man,
26 go from a wrong row to None, and none is lost. The cost:
- a chain with an unbound hop is not scored, so 207 units lose their score (scored 26,253 → 26,046);
- Companion terminals fall from 23,177 to 23,105 (the false 8324* and 7362*); the share is 0.7254 → 0.7256;
- Tirmidhī (blind): ρ 0.266 → 0.264, AUC 0.687 → 0.686.

A resolver for «عمه / أمه / أخيه», reading the relative from the narrator's own entry, joins the backlog.

### G3. The K5 → K trade, read on identity

The ruling weighed K5's regressions against the gates. Here a uniform random sample of the rebound
positions, read one by one, adds the identity view. The sample is 40 of 2,157 positions, first build →
e15′ (A A2 C K R), seed 1272 (`sample_K5_e15r_verdicts.txt` in the round-127 bundle):
- **15 N** (e15′ right): 8 go to the man, and 7 go from a wrong stub to None;
- **11 O** (K5 right);
- **14 W** (both builds wrong).

Seven of the 11 O are a man whose kunya follows his first comma, which plain K no longer matches:
- Abū Ḥamza al-Sukkarī 9442 → Sawwār b. Dāwūd 2344 (32 positions);
- Abū Aḥmad al-Zubayrī 4988 → ʿAlī b. Thābit 9156 (38);
- Abū Rāfiʿ al-Ṣāʾigh 9589 → the Companion 6787* (40);
- Abū Masʿūd ʿUqba b. ʿAmr 9150* → 7215 (45);
- Abū Kāmil al-Jaḥdarī 4504, Abū al-Ashʿath Aḥmad b. al-Miqdām 139, Abū Nuʿaym al-Faḍl b. Dukayn 4483.

The K5 base was also measured under the e16 rescue (decision 127, K5 + R + tie against tie: 6 N, 19
O). It loses Abū Muʿāwiya again (187 positions), so plain K stays. The post-comma kunya losses join
finding 3's backlog item, "safe post-comma kunya recovery", with this list as its test set.

### G4. Gates, e15 H (A A2 C K R H)

The table is the round-127 build (binder sha256 first 16 B2D8776D9043FDD1); the logs are in the round-127
bundle (`h_*`). `data/artifacts/rescore_e15/` now holds the build with G5 (9271CF975F4CF620), which moves
these figures by the 3 chains of G5.

| gate | e15′ (A A2 C K R) | **e15 H** |
|---|---|---|
| binder golden (dev) | 47/50 (fails 23, 37, 47) | 47/50 (same) |
| ʿIlal fully bound / hops attested | 170 / 477 of 776 | 169 / 477 of 773 |
| ʿIlal Mode A frozen (n) | 40/73/50 (104) | 40/73/50 (103) |
| Mode A λ = 0 | 39/73/50 | 38/72/50 |
| Mode A grid best | 42/77/50 (τ 1.0, λ 0.5) | 42/77/50 (τ 1.0, λ 1.0) |
| Mode B / Dāraquṭnī | 47/88 / 77/77/78 | 47/88 / 77/77/78 |
| Tirmidhī (blind) ρ / AUC | 0.266 / 0.687 | 0.264 / 0.686 |
| Six Books scored / Companion share | 26,253 / 0.7254 | 26,046 / 0.7256 |
| Musnad scored / share / p50 | 21,374 / 0.7390 / 0.2792 | 21,187 / 0.7391 / 0.2804 |
| Item-6 scored: Muwaṭṭaʾ, Dārimī, Ibn Khuzayma, Ibn Ḥibbān | 1,399 / 3,183 / 2,475 / 6,326 | 1,386 / 3,160 / 2,441 / 6,288 |
| Item-6 Companion share (same order) | 0.4952 / 0.5640 / 0.7330 / 0.7262 | 0.4943 / 0.5636 / 0.7334 / 0.7261 |
| A2 v3: MUSNAD / UNRESOLVED | 46,864 / 22,222 | 46,721 / 22,373 |
| A2 v3: MAQTU / ḤUKMAN / MURSAL / MAWQUF | 1,129 / 638 / 436 / 1,592 | 1,129 / 638 / 434 / 1,586 |
| A2 dev (60 units) exact / decided-correct | 50 / 46 of 47 | 50 / 46 of 47 |
| clusters (stem10) / fused (fuse18) | 5,093 / 4,308 | 5,096 / 4,291 |
| fuse18 gain mean / negative | 0.1026 / 3 | 0.1022 / 3 |
| Item D gate_bad | 0 everywhere | 0 everywhere |
| Item G rows / NaN / inverted / zero-width | 7,465 / 0 / 0 / 3 | 7,440 / 0 / 0 / 7 |
| Item G \|S50 − fused\| median, p95; width median, p90 | 0.0140, 0.0301; 0.104, 0.171 | 0.0142, 0.0303; 0.105, 0.170 |

**Regressions, stated with the wins.**
- H unbinds hops that were bound to a wrong row, so chains with those hops lose their score: 207 Six-Book
  units, 187 Musnad units and 108 Item-6 units.
- A2 MUSNAD falls by 143: those units now end UNRESOLVED instead of on a wrong terminal.
- ʿIlal case 2096 leaves Mode A, which goes from 104 to 103 cases. λ = 0 drops one hit (39 → 38). The
  frozen setting and the grid best are unchanged.
- Item G zero-width rows rise from 3 to 7.

Antigravity's own plain-K measurement in review 126 also gave λ0 38/72/50.

### G5. Review 127 finding 1: «أبيها» leaves KIN_FATHER (Claude, round 128)

Review 127 accepted A A2 C K R H on one condition. `_patronymic` splits a header only on «بن / ابن», so
for «فاطمة بنت الحسين بن علي» level 1 is ʿAlī, the grandfather. The father resolver therefore bound a
woman's «أبيها» to her grandfather: Fāṭima bint al-Ḥusayn 8434 → ʿAlī 3954 in Ibn Khuzayma 2468 (2
chains) and Ibn Māja ١٦٠٠ (1 chain). «أبيها» now sits in KIN_OTHER: it never token-binds, and no resolver
reads it. KIN_FATHER is e14's set again. `mk_e15.py` group H carries the change. Binder sha256 (first 16):
e15 9271CF975F4CF620, e16 14019517E7940EFF.

Measured e15 H → e15 H with G5 (e16 H → e16 H with G5 gives the same delta):

| measure | before | after |
|---|---|---|
| corpus chains that change | — | 3 in 2 units, each «أبيها» 3954 → None |
| Six Books scored / Companion terminals | 26,046 / 23,105 | 26,046 / 23,104 (Ibn Māja ١٦٠٠ was unscored before and after) |
| Musnad | 21,187 scored | no chain changes |
| Ibn Khuzayma scored / Companion share | 2,441 / 0.7334 | 2,440 / 0.7333 (unit 2468, fused 0.085 → unscored) |
| A2 MUSNAD / UNRESOLVED | 46,721 / 22,373 | 46,719 / 22,375 |
| clusters / fused | 5,096 / 4,291 | 5,097 / 4,291 |
| Item D gate_bad; Item G rows / zero-width | 0; 7,440 / 7 | 0; 7,440 / 7 |
| ʿIlal bind, Mode A / B, Dāraquṭnī, binder golden (dev), Tirmidhī, A2 dev | | byte-identical logs, same figures |

e16 with G5: Six Books Companion terminals 23,023 → 23,022, Ibn Khuzayma 0.7318 → 0.7317, A2 MUSNAD
46,597 → 46,595, clusters 5,083 → 5,084. Item G's Ibn Khuzayma rows are a seeded sample of the scored
units, so the one unscored unit redraws that book's sample; the rows with the same key are identical. The
Musnad output's bytes differ only in its `seconds` (run time) field. Both `rescore_e15/` and `rescore_e16/`
are regenerated with new `MANIFEST.md` files.
