# 127 — Binder e16: rescue of candidates cut by the ten-best prune

**Status:** ruled. Review 127 (`collaboration/reviews/127-antigravity.md`): adopt the tie rescue (F1 (a));
e15 and e16 go to `data/canonical/` together after PR #1 is merged; g5 (decision 128) comes before more
binder rules; K5 stays rejected. Section G records the ruling and the round-128 follow-up.
**Continues:** decision 126 and review 126 (finding 3 put "the `scored[:10]` eviction" on the backlog;
the τ-grid reading of decision 125 found the bare «عبد الله» of Musnad Ibn Masʿūd bound to Ibn ʿUmar).

## Question

Should `engine/fusion_v49e16.py` (the e15 build of decision 126, A A2 C K R H, plus the **tie rescue**)
replace `fusion_v49e15` as the binder of the rescore stack? The edge rescue and a K5-based variant were
measured too (section C). Outputs reach `data/canonical/` only in a later promotion PR.

## A. The failure

`_bind_dp` scores every row a mention can name, keeps the ten best (`scored[:10]`) and runs the DP over
those lists only. A bare «عبد الله» matches the 616 rows whose name opens with it, all with the same name
score. The degree term (0.06 · log(1 + degree)) alone orders them, and Ibn Masʿūd 9114* is 11th: Ibn
ʿUmar, Ibn al-Mubārak, Ibn ʿAbbās, Ibn ʿAmr, Ibn Idrīs, Ibn Numayr, Ibn Wahb, Ibn Lahīʿa and others rank
above him. So «عن أبي وائل، عن عبد الله» and «عن علقمة، عن عبد الله» bound Ibn ʿUmar or Ibn ʿAbbās,
although g4 has the edges Abū Wāʾil 8993 → Ibn Masʿūd and ʿAlqama 9154 → Ibn Masʿūd and none to Ibn
ʿUmar. The DP never saw the reading the edges support.

Measured on e15′ (decision 126 as ruled, before H):
- Six Books: «عبد الله» after Abū Wāʾil / Shaqīq / al-Aswad / ʿAbīda → Ibn ʿUmar (192 positions), after
  ʿAlqama → Ibn ʿAbbās (101).
- Musnad, section «عبد الله بن مسعود» (333 units), first chain's terminal: Ibn ʿUmar 3482* 122, Ibn
  Masʿūd 9114* 75 (canonical e14: 121 / 75).

## B. The rule (`engine/fusion_v49e16.py`; generator `mk_e16.py` in the round-127 bundle)

No new constant. A candidate below the ten re-enters the DP when both hold:
1. **edge:** the graph makes it a teacher of a kept candidate of the mention before it, or a student of
   a kept candidate of the mention after it (the neighbours' kept lists, so the order of positions is
   moot);
2. **tie:** its name score (its score before the degree term) is at least the best name score among
   the kept ten. The prune cut it on the degree term alone, among equal name matches.

The DP then weighs it as before (+0.8 per graph edge, the era / tabaqa penalties, the degree term).

## C. Variants measured (Six Books, against e15′; built before H)

| variant | position rebinds | random sample of 40 (N / O / W / ?) | precision of the change | Tirmidhī ρ / AUC |
|---|---|---|---|---|
| e15′ (A A2 C K R) | — | — | — | 0.266 / 0.687 |
| **edge** (rule 1 only) | 4,950 | 19 / 11 / 10 / 0 | 19 / 30 = 0.63 | 0.288 / 0.698 |
| **tie** (rules 1 and 2) | 1,751 | 22 / 6 / 11 / 1 | 22 / 28 = **0.79** | 0.275 / 0.693 |
| K5 + R + tie, against **tie** | 1,354 | 6 / 19 / 13 / 2 | 6 / 25 = 0.24 | 0.273 / 0.695 |

N = the new row is the man, O = the old row was, W = both wrong. Samples: `group_ctx.py`, seed 1271
(1273 for the K5 row), uniform over rebound positions; Claude's verdicts with a reason per item in
`sample_e15r_e16edge_verdicts.txt`, `sample_e15r_e16tie_verdicts.txt` and
`sample_e16tie_k5tie_verdicts.txt`.

The K5 row asks whether the rescue changes review 126's K5 → K ruling. It does not. On top of the tie
rescue, K5 again moves Abū Muʿāwiya 9362 to Hushaym (187 positions) and Abū Bishr 9981 to 6601 (61). It
gains back the kunyas that follow the first comma (al-Zubayrī, al-Sukkarī, Abū al-Ashʿath): 6 against
19 in the sample, and 6 against 7 without the 12 Abū Muʿāwiya items. ʿIlal on K5 + R + tie: frozen
41/74/50 (n = 104), λ0 39/72/50, grid best 42/76/50, Mode B 48/88, Dāraquṭnī 77/77/78.

The edge rescue lets two graph edges (+1.6) carry a partial name match past a full one: «عبد العزيز بن
عبد الله | الليث» → ʿAbd al-ʿAzīz b. Abān, «عبد الملك بن محمد الصنعاني» → al-Walīd b. Muslim, «أبا
سعيد» after Abū al-Haytham → al-Ḥasan, «عبد الرحمن بن خالد بن مسافر» → al-Layth. The tie condition
removes that class. Tirmidhī ρ is not an identity measure: a rescued candidate is graph-linked by
construction, and linked hops score higher, so a wrong but linked binding can raise ρ. The variant is
chosen on the identity sample, not on ρ.

## D. What the tie rescue changes

Largest groups (e15′ → tie, positions):

| from | to | n | context | verdict |
|---|---|---|---|---|
| Ibn ʿUmar 3482* | Ibn Masʿūd 9114* | 192 | after Abū Wāʾil 81, Shaqīq 40, al-Aswad 23, ʿAbīda 20 | right |
| Ibn ʿAbbās 9106* | Ibn Masʿūd 9114* | 101 | after ʿAlqama 99 | right |
| Jābir b. ʿAbd Allāh 8647* | Jābir b. ʿUmayr 840* | 55 | after ʿAṭāʾ 54 | **wrong** |
| Abū Muʿāwiya 9362 | Muḥammad b. ʿAbd Allāh al-Anṣārī 5006 | 51 | «محمد بن بشار \| محمد \| شعبة» (Ghundar) | wrong → wrong |
| Hishām al-Dastuwāʾī 6022 | Hishām b. Yūsuf 6030 | 38 | «هشام \| معمر» | right |
| Ibn ʿUmar 3482* | 2573 «عبد الله، أبو موسى الهمداني» | 27 | after Nāfiʿ 13, Abū al-Aḥwaṣ 13 | Nāfiʿ: **wrong**; Abū al-Aḥwaṣ: wrong → wrong |
| Ibn ʿUmar 3482* | ʿAbd Allāh b. Ḥunayn 2835 | 26 | after Nāfiʿ | **wrong** |
| Ibn Jurayj 9775 | ʿAbd al-ʿAzīz b. Ṣuhayb 3491 | 24 | «عبد الوارث \| عبد العزيز \| أنس» | right |
| 975 / 986 | al-Ḥārith al-Aʿwar 10007 | 37 | «أبي إسحاق \| الحارث \| علي» | right (the Taqrīb row) |
| Abū Salama 6869 | Salama b. al-Akwaʿ 8899* | 15 | after Yazīd b. Abī ʿUbayd | right |

**Why it loses where it loses: g4 gaps.** The rescue trusts the graph, and g4 misses links that every
student of the field knows:
- g4 has ʿAṭāʾ b. Abī Rabāḥ 9811 → Jābir b. ʿUmayr 840 (840 has 2 students) and no 9811 → Jābir b. ʿAbd
  Allāh 8647. The rescued 840 takes the +0.8 that 8647 cannot.
- After Nāfiʿ, the chain re-routes. g4 has no edge Ibn ʿUmar 3482 → Nāfiʿ mawlā Ibn ʿUmar 5837 and none
  5837 → al-Layth 4727. It has al-Layth → Nāfiʿ b. ʿUmar al-Jumaḥī 5832 and 5832 → «عبد الله، أبو موسى
  الهمداني» 2573. So «الليث | نافع | عبد الله» follows the edges to 5832 and a rescued 2573 (in the
  Musnad 12 times). Before the rescue, the prune had removed 2573, and the degree term picked Ibn ʿUmar:
  right, but not on evidence. In the Six Books «الليث» also has no al-Layth candidate (his header there
  reads «ليث بن سعد», without the article).
- Abū Isḥāq al-Sabīʿī 9225 has 2573 as a teacher in g4. After Abū Isḥāq, «عبد الله» moves from Ibn ʿUmar
  to 2573 (wrong → wrong). In the Musnad section of Ibn Masʿūd, the man is Ibn Masʿūd, reached through
  Abū al-Aḥwaṣ, whom the binder misses.
- g4 edge recall, measured as g4 degree over the Tahdhīb-listed teacher + student count (rows listing
  ≥ 20): median 0.62–0.67 in every uid range. Ibn Masʿūd has 40 of 130 listed students in g4; Abū
  Muʿāwiya 9362 lacks al-Aʿmash 2282 as a teacher.

## E. Gates (on the H builds: e15 H → e16 H)

Outputs: the round-127 build (binder sha256 first 16 9846A0A2B7CA8FE1), against e15 H. `rescore_e16/` now
holds the build with decision 126 G5 (14019517E7940EFF), 3 chains away from this table (126 G5). Logs:
the round-127 bundle (`h_*`). The tie sample of section C was read on the pre-H builds. On the H builds
the tie rescue rebinds 1,744 positions (1,751 before H), and the largest groups are the same, with the
same counts.

| gate | e15 H | **e16 H (tie)** |
|---|---|---|
| binder golden (dev) | 47/50 (fails 23, 37, 47) | 47/50 (same) |
| ʿIlal fully bound / hops attested | 169 / 477 of 773 | 169 / 481 of 773 |
| ʿIlal Mode A frozen (n = 103) | 40/73/50 | 41/73/50 |
| Mode A λ = 0 | 38/72/50 | 39/72/50 |
| Mode A grid best | 42/77/50 (τ 1.0, λ 1.0) | 43/77/50 (τ 1.0, λ 1.0) |
| Mode B / Dāraquṭnī | 47/88 / 77/77/78 | 48/88 / 77/77/78 |
| Tirmidhī (blind) ρ / AUC | 0.264 / 0.686 | 0.272 / 0.693 |
| Six Books scored / Companion terminals (share) | 26,046 / 23,105 (0.7256) | 26,054 / 23,023 (0.7231) |
| Musnad scored / share / p50 | 21,187 / 0.7391 / 0.2804 | 21,196 / 0.7363 / 0.2826 |
| Musnad section of Ibn Masʿūd (333 units): Ibn Masʿūd / Ibn ʿUmar terminals | 75 / 122 | 135 / 50 |
| Item-6 scored: Muwaṭṭaʾ, Dārimī, Ibn Khuzayma, Ibn Ḥibbān | 1,386 / 3,160 / 2,441 / 6,288 | 1,386 / 3,162 / 2,441 / 6,289 |
| Item-6 Companion share (same order) | 0.4943 / 0.5636 / 0.7334 / 0.7261 | 0.4943 / 0.5585 / 0.7318 / 0.7250 |
| A2: MUSNAD / UNRESOLVED | 46,721 / 22,373 | 46,597 / 22,507 |
| A2: MAQTU / ḤUKMAN / MURSAL / MAWQUF | 1,129 / 638 / 434 / 1,586 | 1,137 / 639 / 428 / 1,573 |
| A2 dev (60 units) exact / decided-correct | 50 / 46 of 47 | 50 / 46 of 47 |
| clusters / fused; gain mean, negative | 5,096 / 4,291; 0.1022, 3 | 5,083 / 4,276; 0.1017, 3 |
| Item D gate_bad | 0 everywhere | 0 everywhere |
| Item G rows / NaN / inverted / zero-width | 7,440 / 0 / 0 / 7 | 7,439 / 0 / 0 / 4 |
| Item G \|S50 − fused\| median, p95; Tirmidhī AUC fused / S50 | 0.0142, 0.0303; 0.686 / 0.685 | 0.0142, 0.0302; 0.693 / 0.692 |

ʿIlal: 5 cases change. Two are right: 274 and 2464, «عبد الله» → Ibn Masʿūd. Two are wrong: 1584,
«أيوب» → Abū Ayyūb al-Marāghī; 638, «جابر» → Jābir b. ʿUmayr. One goes from a wrong row to a wrong row
(332).

**Regressions, stated with the wins.** The rescue puts Ibn Masʿūd at 293 Six-Book positions, about
160 Musnad positions and 144 Item-6 positions that held Ibn ʿUmar or Ibn ʿAbbās. That fix keeps the
terminal a Companion, so the share does not move. The losses come from the g4 gaps of section D:
- Ibn ʿUmar moves to two non-Companion rows. After a wrong Nāfiʿ (5832) or after Abū Isḥāq, he moves to
  2573 (94 positions in all corpora). After the right Nāfiʿ 5837, he moves to ʿAbd Allāh b. Ḥunayn 2835
  (43), because g4 lacks the mawlā edge 3482 → 5837 and has 2835 → 5837 (corrected in round 128, see
  section G). The terminal stops being a Companion, so:
  - the Companion share falls: Six Books 0.7256 → 0.7231, Musnad 0.7391 → 0.7363;
  - A2 MUSNAD falls by 124, and those units go to UNRESOLVED;
- Jābir b. ʿAbd Allāh moves to Jābir b. ʿUmayr: 55 Six-Book, 31 Musnad and 10 Item-6 positions.

Tirmidhī ρ is not an identity measure (section C).

## F. Asks

1. **Adopt the tie rescue?** The options:
   - (a) adopt `fusion_v49e16` (on e15 A A2 C K R H) now, with the losses of section E as known bias.
     The sampled precision of its changes is 0.79. e15 and e16 would go to `data/canonical/` together,
     in one promotion PR after PR #1 is merged.
   - (b) hold e16 until the g4 gaps behind its losses are fixed (ask 2), and promote e15 alone.

   Claude's reading: (a). The rescue binds the man on evidence in 22 of 28 sampled decided changes.
   Its Companion-terminal losses (137 positions to 2573 / 2835) come from the graph, and the binder had
   Ibn ʿUmar right there only by the degree term.
2. **The losses are g4 gaps.** The tie rescue has two wrong groups: «جابر» after ʿAṭāʾ → Jābir b. ʿUmayr
   (55), and «عبد الله» after Nāfiʿ (53: section D's rows 2573 and 2835). The rescue is right only as
   far as g4 is complete, and g4 edge recall is 0.62–0.67. Should a g5 graph (re-resolving the Tahdhīb teacher / student
   lists of the high-degree rows, by rule) come before more binder rules, or go on the backlog?
3. **K5.** The rescue does not change review 126's K5 → K ruling (section C). The post-comma kunya losses
   (al-Zubayrī, al-Sukkarī, Abū al-Ashʿath, Abū Rāfiʿ al-Ṣāʾigh, Abū Masʿūd) stay on the backlog as
   "safe post-comma kunya recovery". Confirm?

## G. Ruling (review 127, Antigravity) and round 128 (Claude)

Review 127 reproduced every gate of section E and both manifests, and ruled:
- **F1: (a).** Adopt `fusion_v49e16` (tie). e15 and e16 go to `data/canonical/` together, in one
  promotion PR after PR #1 is merged. Its blind A2 acceptance read: e14 64/91, e15 H 64/91, e16 H 63/91
  (darimi|3364 MAWQUF → UNRESOLVED via 2573); the headline subset 44/44 → 43/43.
- **F2: g5 first.** Order: the promotion PR; then decision 125's clean-signature τ-grid on e16; then
  decision 128, a g5 graph with a full refit. g5's scope: the mawlā rule below, and the missing edges ʿAṭāʾ
  9811 → Jābir 8647, Abū Muʿāwiya 9362 → al-Aʿmash 2282, al-Aʿmash 2282 → Ṭalḥa b. Nāfiʿ 9059, Abū Burda →
  Abū Mūsā, and «ليث بن سعد» matching without the article.
- **F3.** K5 stays rejected; the post-comma kunya losses stay on the backlog.
- **Finding 1** (decision 126): «أبيها» leaves KIN_FATHER. Done in round 128 (126 G5); both rescore dirs
  are rebuilt.
- **Finding 2** (non-blocking): smaller loss groups that trace to the same g4 gaps.

Round 128 corrects section E. Ibn ʿUmar's move to ʿAbd Allāh b. Ḥunayn 2835 comes after the **right** Nāfiʿ
5837, not a wrong one. Bound chains ending on 2835 or 2573, by the hop before the terminal, all corpora,
e16 H (`chk2835.py` in the round-128 bundle): 2835 after
Nāfiʿ 5837, 42 (e15 H: 0); 2573 after Abū Isḥāq 9225, 65 (0), and after the wrong Nāfiʿ 5832, 31 (0). g4
lacks Ibn ʿUmar 3482 → 5837 because its list parser keeps «مولاه»: Nāfiʿ's teacher list reads «ومولاه عبد
الله بن عمر», and Ibn ʿUmar's student list reads «ونافع مولاه». The probe is
`round-127/g5_probe_mawla.md`: «مولاه» heads 89 teacher items and 43 student items, and ends 19 student
items. It is g5's first rule.
