# Bukhari candidate chains (v2) — PROPOSAL, not canonical

The canonical file `data/canonical/six_books_fused_v61.json` is untouched.
This folder holds a *candidate* re-reading of Ṣaḥīḥ al-Bukhārī's isnads for Pax
and Gemini to review.

## How to rebuild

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

All tuning used only the dev split. The held-out split was scored once.

**Disclosure.** After that held-out score I saw that hadith 1, which is in the
held-out split, bound «علقمة» to ʿAlqama b. Qays. I then removed the ambiguous
bare «علقمه» entry from `FAMOUS`. That entry was wrong in principle, because
the name is ambiguous between Medinan and Kufan chains. The held-out score was
the same before and after the removal.

The gold chains are DRAFT. They were written by Claude from the printed text
and need a human check before they become a benchmark.

## Known remaining errors

* Namesakes with no distinguishing words. Examples: «عمرو» → wrong ʿAmr;
  «ابو معمر» → ʿAbd Allāh b. Sakhbara instead of ʿAbd Allāh b. ʿAmr al-Minqarī.
* Matn words after the Companion sometimes bind to a random row.
* The `is_sahabi` flag in the tahdhib rows is unreliable. Ibn ʿUmar and Abū
  Hurayra are False, while ʿAbd Allāh b. Dīnār is True. So it cannot be used to
  end a chain. This should be reported upstream.
* Narrators who have no tahdhib row (e.g. ʿUbayd Allāh b. ʿAbd Allāh b. ʿUtba)
  can never bind.
