# 129 — Binder e17: names the binder cannot see («الليث», «الحميدي»)

**Status:** closed. Binder e17 (rules C and A) promoted on `claude/promote-e17` (reviews 135, 136); rule B rejected.
**Continues:** decision 128 section J, backlog item 1 (al-Ḥumaydī 2863), reviews 132 and 133.
**Baseline:** the stack on `claude/promote-e16-g6` (binder e16, graph g6).

## Question

Three defects in how the binder reads names give famous men's chains to other rows. Which rules should binder e17
carry?

## Findings

**1. The article hides al-Layth b. Saʿd.** His row 4727 is headed «ليث بن سعد»; the chains say «الليث». The binder
compares whole tokens, so the two never match. In `six_books_fused_v66.json` his son Shuʿayb b. al-Layth (8990) holds
995 bindings and al-Layth 213. The graph builder got an article rule in decision 128 (rule A); the binder did not.
The same happens to al-Muʿtamir, al-Ḥajjāj, al-Fuḍayl, al-Ashʿath, al-Mukhtār, al-Muʿallā, al-ʿAbbās and others. The
error is older than e16: it is in the matching all versions share, and no gate or golden set showed it.

**2. Headers are cut at 120 characters.** `engine/extract13.py:883` writes `sec['header'][:120]`. 4,046 of the 9,831
backbone headers have exactly 120 characters. The entry text, located by the graph builder's spans, continues the header
in 1,194 of them; in the rest the header had mostly run past the name, or no span exists (1,214 rows). Al-Ḥumaydī's
header stops before «الحميدي».

**3. A bare «عبد الله» row wins on two words.** Row 2573 («عبد الله، أبو موسى الهمداني») has the core «عبد الله». Any
longer name that contains those words earns it the subset bonus (+0.5). For «الحميدي عبد الله بن الزبير» it scores 1.28,
al-Ḥumaydī 1.00. Row 2573 holds 309 six-book bindings. 4428 (145) and 6985 (61) gain in the same way.

## Trials (six books, 35,076 chains, first binding pass only; no refit)

| trial | rule | hops changed | reading of the most frequent changes |
|---|---|---|---|
| C | a mention's leading «الX» is read as «X» when more backbone rows are headed X than «الX» | 2,191 in 1,815 touched chains | nearly all right: 1,158 hops go to al-Layth, 208 unbound hops bind |
| A | the full name text replaces the 120-character header for matching | 1,906 | mixed |
| B | on top of A: no subset bonus when the row's core is only «عبد», «الله» or both and the mention says more | 1,243 more | magnets lose; the new choice is right for some and wrong for others |

- **C** also repairs neighbours: «ابن شهاب» 2598 → al-Zuhrī 9437 (31), «نافع» 5832 → 5837 (31), «ابن الهاد» → 6379 (13),
  and «أبيه» after al-Muʿtamir now resolves to Sulaymān al-Taymī. **Harm:** replacing the form, and not adding it,
  unbinds al-Ashʿath b. Qays (535, headed «الأشعث»; 5 hops); «الحجاج بن منهال» goes to a wrong row (5); «يحيى بن سعيد»
  moves to his synthesis twin 10949 (57).
- **A** binds al-Ḥumaydī in 73 of his 75 Bukhārī mentions, Bukhārī 1 included, and brings back Abū Idrīs al-Khawlānī
  (2689; 44 + 12 hops). **Harm:** the restored text runs past the name. «الليث» goes to 3291, whose text ends «مولى
  الليث بن سعد» (about 240 hops), and «قتيبة» goes to the laqab row 8030 (70).
- **B** takes chains from 2573, 4428, 6985 and 7055, but several land on another wrong row, because the man named has a
  header the mention does not match («أحمد بن عبد الله بن يونس» → 4988).

The counts are of first-pass bindings. Precision was read from the most frequent changes, not from a random sample.

## Proposal for e17

1. **C, as an added reading:** the row answers to both forms («ليث» and «الليث»); no mention is rewritten.
2. **A, bounded to the man's own name:** the restored text stops at «مولى», «والد», «أخو», «ابن أخي», «كاتب», «وهو ... من فوق»
   and at prose. Restored words count for the full-header match only, never for the core.
3. **B as measured,** but only after C and A, since both give the right man a chance to win.

Build order: C alone, then A, then B, each with a random sample of 25 changed bindings (bar 90 %) and the usual gates.
C comes first: it is the largest and cleanest. The graph is unchanged, so Pass-2 and Layer 3 stay as they are.

## Rule C as built (`engine/fusion_v49e17.py`)

The article reading is added per candidate, only for backbone rows whose own name opens with X. Against e16 on the six
books it changes 2,218 hops: 1,158 go to al-Layth 4727, 201 unbound hops bind, 2 hops become unbound.

30 random changes that do not go to al-Layth (seed 12902, read by Claude; `round-134/sample_e17_notlayth30.txt`): 21 new
bindings are right, 8 are wrong, 1 is unbound. Of the 8, seven were wrong before as well, and one is a real loss:
«سعيد المقبري» 2072 → 8818. So the changes outside al-Layth miss the 90 % bar at 21/30. Of the 1,158
al-Layth hops, 25 at random (seed 12903) are 25/25 right. Known gaps: «الليث» goes to Layth b. Abī Sulaym 9328 in some chains (al-Layth from Nāfiʿ), and «الأشعث»
from his father goes to Ibn Sawwār 527, not to Ibn Abī al-Shaʿthāʾ 529.

**Gates, e16 → e17 rule C (both on g6, rank10, ent23)**

| gate | e16 | e17 C |
|---|---|---|
| Dāraquṭnī, of 92 (floor 74) | 79 / 78 / 79 | 79 / 78 / 79 |
| ʿIlal Mode A, frozen Top-1; Top-2; category | 37; 71; 49 of 102 | 39; 72; 52 of 105 |
| ʿIlal Mode B | 51/88 | 51/88 |
| ʿIlal cases fully bound, of 269 | 168 | 173 |
| binder golden | 48/50 | 48/50 (the same two fail) |
| Tirmidhī blind ρ fused; AUC | 0.285; 0.703 (n = 2,210) | 0.283; 0.704 (n = 2,226) |
| six-book units scored | 26,221 | 26,364 |

The gates barely move although some 1,150 chains changed a central narrator. They cannot see this kind of error (Q3).
The other books and layers were run once, on the final binder (C and A); see below.

## Rule A as built (`engine/header_names1.py`, `engine/fusion_v49e17.py`)

`header_names1.py` reads the end of a cut name from the entry text and keeps only the words with the article (nisba,
laqab) and the man's kunya. It stops at kin, masters, offices and prose. 262 rows gain words
(`header_names_v1.jsonl`). The binder adds them to the full-header match, never to the core. No narrator row is edited.

| version | what counts | hops changed on top of C | sample of 30, read by Claude |
|---|---|---|---|
| A2 | every word of the name, ancestors dropped where «بن» marks them; 345 rows | 460 | about 26 right (seed 12904) |
| A3 | nisba, laqab and kunya only | 550 | not scored: 113 hops of Abū al-Walīd al-Ṭayālisī 6024 went to other men |
| **A4, built** | as A3, added after the alias map is built | **409** | **29 right, 1 wrong before and after (seed 12908)** |

The A4 sample leaves out the 78 hops that go to al-Ḥumaydī 2863 and is drawn from the other 331. Its file is
`round-134/sample_e17_ruleA30.txt`. The rule was revised after reading earlier samples from the same six books, so this is
not an independent test.

- **Wins:** al-Ḥumaydī 2863 gains 78 hops, Bukhārī 1 included; after him «سفيان» moves from al-Thawrī to Ibn ʿUyayna (45).
  Abū Idrīs al-Khawlānī 2689 gains 53. Al-Nufaylī 3081, Abū Isḥāq al-Fazārī 249, Abū Qilāba 2871, Ḥanash 1447 and
  Abū al-Ṭufayl 2686 are bound to their own rows. 149 unbound hops bind; 2 bound hops become unbound.
- **Why A3 failed:** the restored «الطيالسي» of 3094 gave the pointer row 7297 «أبو الوليد الطيالسي» two possible owners,
  so 6024 lost his alias. The aliases are now decided on the headers as they stand.
- **Still wrong:** 10 hops of «أبو الطفيل» go to al-Barāʾ b. ʿĀzib 652 (they went to 2399 before, also wrong). Six hops of
  Abū al-Dardāʾ move from one pointer row, 6779, to another, 8008; neither is his main row.

## Rule B is rejected

Tried on top of C and A2: no subset bonus for the bare-core rows 2573, 6985–6989, 8084 and 8219. 453 hops change. In 30
random changes (seed 12905) about 16 are right and 14 wrong. Most of the 14 were wrong before, but two are real losses: Abū
Hurayra 7302 → 7303 and Ibn ʿUmar 3482 → 5832. The magnets win because the right row does not match the mention (Ḥarmala
b. Yaḥyā, Aḥmad b. ʿAbd Allāh b. Yūnus). Those rows are the next thing to repair, not the bonus.

## Full build with rules C and A (g6, rank10, ent23 unchanged)

| gate | e16 | e17 C | e17 C + A |
|---|---|---|---|
| Dāraquṭnī, of 92 (floor 74) | 79 / 78 / 79 | 79 / 78 / 79 | 79 / 78 / 79 |
| ʿIlal Mode A, frozen Top-1; Top-2; category | 37; 71; 49 of 102 | 39; 72; 52 of 105 | 38; 73; 52 of 106 |
| ʿIlal Mode B | 51/88 | 51/88 | 51/88 |
| ʿIlal cases fully bound, of 269 | 168 | 173 | 174 |
| binder golden | 48/50 | 48/50 | 48/50 (23 and 47 fail in all three) |
| Tirmidhī blind ρ fused; AUC | 0.285; 0.703 (n = 2,210) | 0.283; 0.704 (n = 2,226) | 0.285; 0.706 (n = 2,229) |
| A2 dev set, exact of 60; decided and right | not rerun | — | 50; 46 of 47 |

| corpus | units scored, e16 → e17 | scored before, not now |
|---|---|---|
| Six Books | 26,221 → 26,425 | 3 |
| Musnad | 21,317 → 21,450 | 2 |
| Muwaṭṭaʾ, Dārimī, Ibn Khuzayma, Ibn Ḥibbān | 13,388 → 13,503 | 3 |

Clusters 5,127 → 5,136. Two clusters still fuse below their best single chain, as before. Among scored clusters the mean
gain falls from 0.1006 to 0.0997. A2 labels: 72,881 rows, 136 change; 125 leave UNRESOLVED and 7 enter it (first
written as 137 and 126, a miscount).

**Narrators, all books:** al-Layth 4727 goes from 662 to 2,180 bound hops and his son Shuʿayb 8990 from 1,137 to 138.
al-Muʿtamir b. Sulaymān 5591 gains 204 and Ḥajjāj b. Arṭāt 9825 gains 193. Some large losses are repairs: 96 hops of
«الحجاج» left Shuʿba b. al-Ḥajjāj, and 51 of «المبارك» left Ibn al-Mubārak for Mubārak b. Faḍāla. Unbound hops fall from 16,529
to 15,842.

**Sample outside the six books.** The rules were shaped on the six books, so this sample comes from the Musnad and the other
four books: 30 random changes (seed 13401), without those that go to al-Layth or al-Ḥumaydī, read by Claude
(`round-134/sample_e17_outside30.txt`). **23 are right and 7 wrong, below the 90 % bar.** Of the 7:

- one is a loss: ʿUqba b. ʿĀmir 9820 → ʿUqba b. al-Ḥārith 3856 (Ibn Khuzayma);
- six were wrong before too. Four name men for whom no row was found by a header search, all at the collector's end of Ibn
  Ḥibbān's chains (ʿUmar b. Muḥammad al-Hamdānī, Muḥammad b. Maḥmūd b. ʿAdī, Muḥammad b. Yazīd al-Zuraqī, Muḥammad b.
  ʿAbd Allāh b. al-Junayd); they should be unbound;
- «الحجاج بن محمد» goes to Ibn al-Minhāl 1057. His own row, 10035, is a synthesis row, and rule C reads only backbone rows
  with the article.

The sample could be drawn from 1,100 changed hops. Another 667 changed chains were left out, because the unit's name list and
its bound chain differ in length.

**Error corrected during the run:** the first gate run used the rule-C binder, because the staging script skipped files under
100 KB. It gave the same figures as rule C. The figures above are from the rerun, with the binder's hash checked.

## For the reviewer

- **Q1.** Is the scope right (C, A, B in this order, one binder version)?
- **Q2.** Finding 1 is in the stack that review 133 accepted, and in the e14 stack of PR #1. Claude's view: merge both as
  planned, since neither is worse than what it replaces, and put e17 in the next promotion. Agree?
- **Q3.** Should the binder golden set gain cases for names with the article? It holds none that caught al-Layth.
- **Q4.** e17 as a whole misses the 90 % bar outside the six books (23/30), but in that sample it repairs 23 hops and breaks
  one. Is that enough to promote e17, or should it wait for the two gaps in Q5?
- **Q5.** Next step: let rule C read synthesis rows too («الحجاج بن محمد»), and leave a collector-side teacher unbound when
  no row carries his name. Agree, and in that order?

## Review 134 and the revision

Review 134 (`collaboration/reviews/134-antigravity.md`) held e17. It reproduced the build and the gates, and ruled: Q1 accept;
Q2 merge PR #1 and `promote-e16-g6` as planned, e17 in the next promotion; Q3 a new chain-level golden set, labelled by the
reviewer, never fitted; Q4 fix the two faults below, sample again, then promote; Q5 agreed, abstention goes to e18.

Faults it found, both Claude's:

- 105 of the 262 restored names held words that are not the man's own. `engine/header_names2.py` replaces `header_names1.py`:
  260 rows, 685 words, all read by Claude. Output `header_names_v2.jsonl`.
- `smp_oos.py` dropped the whole Musnad without saying so. `round-134/smp_all.py` samples all 11 books and drops nothing.

Rule C now reads synthesis rows too. A second row of a man who has a backbone row is left out: in a first revision
al-Fuḍayl b. ʿIyāḍ 9294 moved to his duplicate 10650 (11 hops). Leaving those rows out changed 21 hops in 13 units: 12 right
(al-Fuḍayl back on 9294, one Layth b. Abī Sulaym), 5 move Qutayba 4584 to his own laqab row 8030, and 4 are worse
(al-Fuḍayl → 1786, al-ʿAbbās b. ʿAbd Allāh 10240 → 4480, Hishām b. Ḥassān 6013 → 9596, al-Aʿmash 2296 → 9456).

| corpus | units scored, e16 → e17 final | scored before, not now |
|---|---|---|
| Six Books | 26,221 → 26,435 | 3 |
| Musnad | 21,317 → 21,452 | 2 |
| Muwaṭṭaʾ, Dārimī, Ibn Khuzayma, Ibn Ḥibbān | 13,388 → 13,503 | 2 |

Unbound hops fall from 16,529 to 15,825. al-Layth 662 → 2,180, al-Ḥumaydī 0 → 82, Abū al-Ṭufayl 2686 18 → 146, Abū Idrīs
2689 9 → 136. Clusters 5,138, of which 4,343 fused; mean gain 0.0996; 2 negative.

**Gates, final binder:** Dāraquṭnī 79/78/79 of 92; Mode A top-1 38, top-2 73, category 52 of 106; Mode B 51/88; ʿIlal fully
bound 174/269; binder golden 48/50 (23 and 47 fail, as before); Tirmidhī ρ 0.285, AUC 0.706, n = 2,230.

**Fresh samples, e16 → revised e17** (70 random changes, seeds 13501 and 13502, without al-Layth and al-Ḥumaydī, read by
Claude; drawn before the 21-hop change above):

| books | right | lost a right binding | wrong before too |
|---|---|---|---|
| Six Books | 29 of 35 | 1 (al-Maqburī 2072 → 8818) | 5 |
| other five | 29 of 35 | 1 (al-ʿAbbās b. al-Walīd al-Narsī 10246 → 2757) | 5 |

**58 of 70 (83 %), still below the 90 % bar.** The revision also made losses that the first e17 did not have. In one
chain ʿĀṣim al-Aḥwal 9064 → 2658 and Anas b. Mālik 574 → 575: the old bindings leaned on a wrong neighbour that the cleaned
names removed, and the graph has no edge to hold them.

## For the reviewer, review 135

- **Q6.** e17 repairs about 29 changed hops for each one it breaks, but misses the 90 % bar because it leaves or moves hops that
  were wrong before. Promote now, or hold until e18 lets such names stay unbound?
- **Q7.** Is the duplicate-row exclusion right, given its 4 worse hops of 21?

## Rulings of review 135

Promote e17 now (Q6). Keep the duplicate-row exclusion (Q7). Claude sends an unlabelled candidate list of 80–100 chains for the new
golden set; the labels are Antigravity's (Q3).

## Promotion

Branch `claude/promote-e17`. Nine files in `data/canonical/` are replaced and `header_names_v2.jsonl` is added; the old nine are in
`data/artifacts/canonical_pre135/`. Counts are in the tables above and in `docs/BENCHMARKS.md`.

Costs: 7 units lose their score; about 2 to 3 in 100 changed hops lose a right binding; ρ against Tirmidhī on common units falls by
0.003. Outside al-Layth and al-Ḥumaydī, 13 to 17 in 100 changed hops still land on a wrong row (61 of 70 right by Antigravity,
58 of 70 by Claude); most were wrong before. Hops on rows without a posterior grow: Yaḥyā b. Saʿīd 10949 265 → 331, while
his backbone row 6241 falls 1,644 → 1,571; the laqab row 8030 36 → 43.

## Backlog for e18 and the graph

- Names written «زيد، هو: ابن أسلم» are dropped by the extractor (found on Bukhārī 308 by the director). A regex finds 119 such
  mentions missing from the six books' name lists; they have not been read.
- Bukhārī's source text has pages out of order; 904 units have a proposed repair on `claude/eloquent-fermi-z300ek`.
- Leave a collector-side teacher unbound when no row carries his name.
- Laqab chunks such as row 8030 into FRAGMENT; twin edges onto the backbone row (10650 → 9294, 10949 → 6241, 10912 → 5982);
  tighten `_backbone_swap`; `resolve_father(306)`; g6 edges 4727 → 2072, 4727 → 6241, 249 → 6013.
- al-Layth 4727 against Layth b. Abī Sulaym 9328 before Nāfiʿ; the nisba after the comma in 2741; mentions that merge several
  names (muslim#110, bukhari#2986, nasai#4123); Usāma b. Zayd 331 → 332.
