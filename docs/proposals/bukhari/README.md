# Bukhari candidate chains (v2) — PROPOSAL, not canonical

The canonical file `data/canonical/six_books_fused_v61.json` is untouched.
This folder holds a *candidate* re-reading of Ṣaḥīḥ al-Bukhārī's isnads for Pax
and Gemini to review.

## How to rebuild

In a sparse checkout, fetch the two inputs from git first (the binder reads
`BUKHARI_TEXT` and `RAW_LISTS` when `data/artifacts/` is absent):

    git show HEAD:data/artifacts/bukhari.txt > /tmp/bukhari.txt
    git show HEAD:data/artifacts/graph_g8_raw_lists.json > /tmp/graph_g8_raw_lists.json
    python3 tools/bukhari/bind.py          # writes bukhari_v2_chains.json (~10 s)
    python3 tools/bukhari/measure.py --chains docs/proposals/bukhari/bukhari_v2_chains.json --split dev

## What changed vs v61

* `tools/bukhari/extract.py`: a new name extractor. It splits on every
  transmission formula, including «أنه سمع» and «يقول», which v61 dropped. It
  also handles ح route switches (including a dropped ح), cuts at «النبي ﷺ», and
  strips trailing matn words.
* `tools/bukhari/bind.py`: a new row matcher. It builds a name-form index (nasab
  prefixes, ibn-X, kunya, laqab, nisba) plus a short table of conventional
  Bukhari short forms (`FAMOUS`, e.g. «ابن شهاب» → al-Zuhrī). It then runs a
  Viterbi pass that rewards teacher→student edges in the canonical graph and
  prefers rows carrying the خ/ع siglum. There is no substring identity matching.

## Results (DRAFT gold, 60 chains, split 30 dev / 30 held-out)

| set      | version | link recall | link precision | exact chains |
|----------|---------|-------------|----------------|--------------|
| dev      | v61     | 0.448       | 0.524          | 2/30         |
| dev      | v2      | 0.903       | 0.873          | 15/30        |
| held-out | v61     | 0.447       | 0.576          | 0/30         |
| held-out | v2      | 0.807       | 0.765          | 7/30         |
| dev      | v2.1    | 0.924       | 0.931          | 20/30        |
| held-out | v2.1    | 0.840       | 0.832          | 13/30        |

v2.1 (K3 remainder, 2026-12-17) adds three rules, tuned on dev only; held-out
was scored once at the end:

* **Matn-junk cut.** A trailing mention is dropped when its first word starts
  no name form of a real Tahdhib entry (one carrying a book siglum), e.g.
  «كان», «قالوا يا», «اصحاب»; or when it only binds after cutting words and
  follows a Companion («عن عائشة أن الحارث بن هشام سأل»). Siglum-less
  fragment rows such as uid 116 «كان ثقه ...» and uid 0 «قالوا في الامام
  المزي» no longer count as names. 536 units lost only trailing links.
* **No nasab cutting.** Binding «علي بن حفص» as bare «علي» now costs 4 more
  points, so a row named «علي بن حجر» cannot win through a graph edge.
* **Namesake cue from Tahdhib lists.** For rows whose name match is within 2
  points of the best, +2.5 when the row's «روى عن» list names the next
  mention, and +2.5 when its «روى عنه» list names the previous mention (or
  al-Bukhari, for the first link). Source:
  `data/artifacts/graph_g8_raw_lists.json`. On dev this cue alone moved
  nothing net: it fixed 6000 and 6762 (أبو الوليد, موسى) and broke 5183 and
  6902 until the tie window was added. The lists are noisy (e.g. uid 3482
  Ibn ʿUmar has empty lists).
* «أم سلمة» → uid 8477. Without it the kunya scan bound uid 1342, whose
  header says «مولى امرأة ... يقال لها أم سلمة».
* The Companion test used by the cut is `is_sahabi`, OR Taqrib ṭabaqa 1 (a
  generation label, not a grade), OR a six-row list (Ibn ʿUmar, Ibn ʿAbbās,
  Ibn Masʿūd, Abū Hurayra, ʿĀʾisha, Abū Mūsā).

Across all 7,318 units, 3,042 units changed versus v2. Bound+unbound links
went from 39,679 to 38,615; unbound links from 2,171 to 2,495, because
nasab-cut matches now stay unbound (precision over recall).

### Gold entries that look wrong (for the human check)

* **12**: gold uid 9213 is «عمرو بن خالد أبو خالد القرشي», coded ق only. Al-Bukhari's
  shaykh is ʿAmr b. Khālid al-Ḥarrānī, uid 4174 (خ ق), which v2.1 binds.
* **876**: gold uid 3315 is «عثمان بن عبد الرحمن ... الوقاصي» (ت), but the text
  says «عثمان بن عمر» (ʿUthmān b. ʿUmar b. Fāris). No row for him was found
  by a header search; v2.1 binds uid 9799 «عثمان بن عمر بن موسى» (خت), which
  is probably also wrong. Gold should likely be None or the right row.
  **Corrected in B38:** he is row 3771, whose heading is misprinted («عثمانبن»).


All tuning used only the dev split. The held-out split was scored once.

**Disclosure.** After that held-out score I saw that hadith 1, which is in the
held-out split, bound «علقمة» to ʿAlqama b. Qays. I then removed the ambiguous
bare «علقمه» entry from `FAMOUS`. That entry was wrong in principle, because
the name is ambiguous between Medinan and Kufan chains. The held-out score was
the same before and after the removal.

The gold chains are DRAFT. They were written by Claude from the printed text
and need a human check before they become a benchmark.

## K8: binder v2.3 (2026-12-18)

The binder fixes found by K7, tuned on dev + dev2 only. Held-out was scored once
at the end.

| set | v2.2 recall / precision / exact | v2.3 |
|---|---|---|
| dev + dev2 (60) | 0.900 / 0.894 / 37 | 0.918 / 0.911 / 37 |
| held-out + held-out2 (60) | 0.837 / 0.848 / 24 | 0.864 / 0.875 / 29 |
| held-out (part 1, 30) | 0.827 / 0.832 / 13 | 0.860 / 0.866 / 16 |
| held-out2 (30) | 0.848 / 0.865 / 11 | 0.868 / 0.885 / 13 |

Rules:
* **Name area.** The kunya, laqab and nisba scans in the row index stop at the
  row's name area, which ends at the first «روى / عن / له / في …». So «روى حديثه
  أبو الزناد» no longer names uid 5949, and «الحميدي» inside front-matter row 25
  no longer names it.
* **Conventional resolutions (`FAMOUS`).** «أبو الزناد» → 2847, «أبو قلابة» → 2871
  al-Jarmī, «الحميدي» → 2863, «أيوب» → 9823 al-Sakhtiyānī, «أبو بكرة» → 5914, and
  «أنس» / «أنس بن مالك» → 574. Several of these rows carry no siglum, so the
  Bukhari-siglum prior could not pick them.
* **«رأيت» is not a name.**

Whole-book use of the K7 problem rows (units, v2.2 → v2.3): 25: 72 → 0;
5949: 145 → 0; 615: 159 → 0; 7159: 40 → 0; 6649: 35 → 0; 575: 31 → 1; 8144: 54 → 5.
Units with a suspect binding: 1,040 → 205. 591 units' chains changed.

The K5 scores were recomputed for v2.3. The regression check is still 5,832 of
5,832. 6,855 units are scored; p50 is 0.279; the same-length median change is +0.034.
The K7 report (`thin_evidence.md` / `.json`) is left as written, for v2.2.

## K5: candidate rescore (2026-12-17) — sidecar, NOT canonical

`tools/bukhari/rescore.py` imports `engine/fusion_v49e11.py` read-only, the
script that wrote v61. It runs the engine's `fuse_unit` on the candidate
chains, with the same canonical inputs (ent19 posteriors, rank5b delta
pairs, Layer-3 ent20h edges, graph_v49g2, the tadlis tiers and the stub
audit). scipy is not installed here, so the script supplies the same logistic
`expit`. Output: `bukhari_candidate_scores.json` (`report` + per-unit `fused`,
`best_single`, `bottleneck`, and v61's values beside them).

**Regression identity.** v61's own stored bound chains were re-fused. All 5,832
scored units reproduce v61's `fused` exactly (0 mismatches). So any difference
below comes from the chains, not the scorer.

| | v61 | candidate |
|---|---|---|
| units scored | 5,832 | 6,842 |
| fused p10 / p50 / p90 | 0.098 / 0.358 / 0.601 | 0.006 / 0.269 / 0.470 |

5,545 units are scored by both, 1,297 by the candidate only, and 287 by v61 only.
On units scored by both, the median change is −0.084: 906 units rose by more
than 0.1 and 2,605 fell by more than 0.1. The weakest link (bottleneck) changed
in 2,209 units.

**Why the scores fall.** v61's chains are often shorter. It usually drops the
Companion hop: Bukhari 2 stops at ʿUrwa and 21 at Qatāda. Each extra hop
multiplies the score by a factor below 1. Grouping by the longest bound chain:

| candidate vs v61 bound links | units | median change |
|---|---|---|
| longer | 3,969 | −0.136 |
| same | 1,172 | +0.030 |
| shorter | 404 | +0.156 |

So, at equal length, the candidate scores are slightly higher. The fall shows
that v61's Bukhari scores were inflated by incomplete chains. It is not a
finding about the narrators. A second cause is narrators whose only row is
thin. For example, 18 binds Abū Idrīs to kunya row 6780 and scores 0.004.
That is the K7 question.

On the 61 gold chains that the candidate binds exactly, the scores are what
the engine gives a correct chain. They are the right baseline for Pax to compare
against v61.

## K3b: binder v2.2 (2026-12-17)

Tuned on dev + dev2 (60 chains) only. Held-out was scored after the main
rules. It was scored again after two late rules (the «اباه» and «سمعته منه»
entries below), which came from a whole-book spot-check, not from held-out.
Both held-out scores were the same.

| set | v2.1 recall / precision / exact | v2.2 |
|---|---|---|
| dev + dev2 (60) | 0.869 / 0.888 / 29 | 0.900 / 0.894 / 37 |
| held-out + held-out2 (60) | 0.844 / 0.849 / 23 | 0.837 / 0.848 / 24 |
| held-out (part 1, 30) | 0.840 / 0.832 / 13 | 0.827 / 0.832 / 13 |
| held-out2 (30) | 0.848 / 0.866 / 10 | 0.848 / 0.865 / 11 |

Rules:
* **Accusative forms.** «سمع أبا هريرة» → «ابو هريرة» (extract.py). «سمعت أنسًا»
  also tries «انس» (bind.py), and the matn cut no longer treats it as a story word.
* **«اباه» = KIN:father.** «سمعته منه» is ignored instead of ending the chain.
* **Kinship after a compound ism.** «عبد الله بن أبي قتادة، عن أبيه» now resolves
  to Abū Qatāda. Before this, `kin_resolve` gave nothing for any «عبد X» / «أبو X»
  narrator.
* **The isnad ends at the first story word.** For example «كنا», «لقد انزل …»,
  not only when such words trail the chain. A kunya followed by story words
  («أبا بكر كتب له …») after a Companion is also cut.
* **Glued kunyas** in headers are indexed («ابوالتياح» → «ابو التياح»).
* **Anas b. Mālik (574)** is added to the Companion list, because his row has no siglum.

Whole book: 1,445 units' chains changed. Links went from 38,489 to 36,757 and
unbound links from 2,268 to 889. Most of the removed links are story words that
used to be read as narrators. A random sample of 12 of the 652 units that lost a
bound tail link was read by hand. Most cuts were right. Two real losses (1555,
2594) led to the «اباه» and «سمعته منه» rules. One remains (5194, «تذاكرنا عند أبي
الضحى» before the Companion), and 857 is a mawqūf report cut before Ibn ʿUmar.

## K1b part 1: gold set 2 (2026-12-17)

`tools/bukhari/sample_gold.py` draws 60 more units with seed 2027. The
population is the 6,900 units of the K4 re-cut whose body opens with
حدثنا/حدثني/أخبرنا/أخبرني, minus the 60 part-1 units. The draw is shuffled with
the same seed and dealt alternately to dev and held-out. Part 1 hand-reads
the first 30 draws into `bukhari_gold_dev2.jsonl` (15) and
`bukhari_gold_heldout2.jsonl` (15). The chains are in
`tools/bukhari/gold_k1b_part1.py`. Uids were looked up by exact
header-core prefix, not with bind.py. The file is DRAFT and needs a human check.

| set      | version | link recall | link precision | exact chains |
|----------|---------|-------------|----------------|--------------|
| dev2     | v61     | 0.493       | 0.583          | 0/15         |
| dev2     | v2.1    | 0.845       | 0.896          | 6/15         |
| held-out2| v61     | 0.507       | 0.683          | 0/15 (1 unit missing from v61) |
| held-out2| v2.1    | 0.880       | 0.882          | 5/15         |

v2.1 was frozen before these chains were written, so both halves are unseen
by it. The new dev2 errors show a K3 regression. The matn cut drops a final
Companion written in the accusative («سمعت أنسًا», «أنه سمع أبا هريرة») or as
«عن أبيه» after a story word. Seen in 139, 2293 and 2871. Fix this in a later
binder pass, tuning on dev/dev2 only.

### K1b part 2 (2026-12-17)

Draws #31–60 were hand-read the same way (`tools/bukhari/gold_k1b_part2.py`,
which rewrites both files with both parts). Gold set 2 now has 30 dev2 and
30 held-out2 chains. Measured with `tools/bukhari/measure.py`:

| set | version | link recall | link precision | exact chains |
|---|---|---|---|---|
| dev2 (30) | v61 | 0.486 | 0.590 | 0/30 |
| dev2 (30) | v2.1 | 0.815 | 0.845 | 9/30 |
| held-out2 (30) | v61 | 0.477 | 0.605 | 0/30 (1 unit missing in v61) |
| held-out2 (30) | v2.1 | 0.848 | 0.866 | 10/30 |
| dev_all (60) | v61 | 0.467 | 0.556 | 2/60 |
| dev_all (60) | v2.1 | 0.869 | 0.888 | 29/60 |
| held-out_all (60) | v61 | 0.462 | 0.591 | 0/60 |
| held-out_all (60) | v2.1 | 0.844 | 0.849 | 23/60 |

New dev2 error classes for the next binder pass (dev only):
* «سفيان» after Muḥammad b. Kathīr is al-Thawrī (3598, 6973); v2.1 picks Ibn ʿUyayna.
* «سعيد» after al-Layth is al-Maqburī (4234); v2.1 picks Ibn al-Musayyab.
* «أبو حازم» is Salmān al-Ashjaʿī when the student is Muḥammad b. Juḥāda (2296).
* A story clause inside the isnad («كنا مع مسروق ... فقال: سمعت عبد الله») breaks
  the chain (5955). So does a long matn after al-Aswad (4581).

More coverage gaps: Aḥmad b. Abī Rajāʾ al-Harawī has no row. Ismāʿīl b. Jaʿfar,
Asmāʾ bt. Abī Bakr (backbone 8585) and al-Ashʿath b. Abī al-Shaʿthāʾ (529, no
siglum) have only merged or siglum-less rows. Three shaykhs named without a full
name (981, 3590, 1617) are None, and two (3384, 614) are medium-confidence readings.

Coverage gaps found: Ḥumayd b. ʿAbd al-Raḥmān b. ʿAwf al-Zuhrī has no row.
Ḥudhayfa b. al-Yamān's only row (1076) is his entry's tail merged with
al-Bāriqī's header. Rāfiʿ b. Khadīj exists only in cross-reference fragments
(8096, 8167). Ibn Abī Uways (463) and Ayyub (9823) rows carry no siglum.

## K4: text re-cut (2026-12-17)

**Defect.** The Shamela export `data/artifacts/bukhari.txt` emits pages out
of order, in every volume. In volume 1 it also interleaves the editor's
front matter (pages 2–178) with the hadith pages (179 onward). The
engine's unit cut (`engine/six_books.py`, same bullet split) reads the file
in emitted order. So a hadith that straddles a page break gets whatever page
was emitted next:

* **Bukhari 1** reads «… إلى دنيا يصيبها، أو» + the whole muqaddima page 27 +
  «إلى امرأة ينكحها …» (finding F-5).
* **Bukhari 3** loses pages 181–182, which are emitted after page 305 and end
  up inside a hadith about 150 numbers later.
* Long reports are cut to one page. For example, unit 2747 (the Ḥudaybiyya
  report) had pages 566 and 576 only, and units 4128 and 3690 had one page
  each. Their middle pages sat inside other units.
* The editor's sample bullets «مثل: • [٢٨]» and «• [٦٢]» in the introduction
  create duplicate unit numbers 28 and 62.

**Fix (proposal).** `tools/bukhari/pages.py` gathers each volume's pages
wherever the export put them, sorts them by page number, and drops pages
below the volume's first hadith page. `extract.load_units()` now applies
it by default (`recut=False` gives the old cut).

**Counts** (`bukhari_recut_stats.json`). Of 7,318 units, 904 have a changed
body: 382 gained their own missing pages, 578 lost foreign pages, and 9 lost
text from the muqaddima. One unit (1571) changed in another way. 350 units are
longer and 554 shorter. Characters in the changed units went from 839,955 to
703,348. 152 front-matter pages were dropped (151 in volume 1, plus the
«كتاب التفسير» opening page 5 of volume 6, which carries no hadith).
Out-of-order pages per volume: 51, 15, then 1 in each of volumes 3–9. Duplicate
bullet numbers went from 2 (28, 62) to 0.

**Effect on chains.** 208 units' candidate chains changed, because their isnad
crossed a misplaced page. Examples: in 29, «عطاء بن يسار عن ابن عباس» is
restored; in 116, a page of the editor's preface had been read as five
narrators. Gold scores are unchanged (dev 0.924 / 0.931 / 20; held-out
0.840 / 0.832 / 13).

Candidate texts: `bukhari_recut_units.jsonl`, changed units only, with old and
new bodies (devocalised and normalised). Repro:

    git show HEAD:data/artifacts/bukhari.txt > /tmp/bukhari.txt
    BUKHARI_TEXT=/tmp/bukhari.txt python3 tools/bukhari/pages.py
    BUKHARI_TEXT=/tmp/bukhari.txt python3 tools/bukhari/recut_report.py

**For Pax.** `data/units/matn_units.jsonl` and every Bukhari matn derived
from the emitted order carry this defect. The same Shamela export pattern
may affect other books; that was not checked.

## Known remaining errors

* Namesakes with no distinguishing words, still wrong on dev: «عمرو» after
  Sufyān → uid 4263, not ʿAmr b. Dīnār (2106); «سفيان» after Qabīṣa → Ibn
  ʿUyayna, not al-Thawrī (3512); «ابو معمر» → ʿAbd Allāh b. Sakhbara, not
  al-Minqarī (727; uid 3006 also gets a −5 position penalty from a bad death
  year); «ابو يعفور» (5491); «عكرمة» (6902); «عبد الله بن عمر» → al-Numayrī
  (119).
* Matn words after a non-Companion can still bind (e.g. a story name that
  follows a Successor).
* The `is_sahabi` flag in the tahdhib rows is unreliable. Ibn ʿUmar and Abū
  Hurayra are False, while ʿAbd Allāh b. Dīnār is True. So it cannot be used to
  end a chain. This should be reported upstream.
* Narrators who have no tahdhib row (e.g. ʿUbayd Allāh b. ʿAbd Allāh b. ʿUtba)
  can never bind.
