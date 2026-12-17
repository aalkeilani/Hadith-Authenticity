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


All tuning used only the dev split. The held-out split was scored once.

**Disclosure.** After that held-out score I saw that hadith 1, which is in the
held-out split, bound «علقمة» to ʿAlqama b. Qays. I then removed the ambiguous
bare «علقمه» entry from `FAMOUS`. That entry was wrong in principle, because
the name is ambiguous between Medinan and Kufan chains. The held-out score was
the same before and after the removal.

The gold chains are DRAFT. They were written by Claude from the printed text
and need a human check before they become a benchmark.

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
