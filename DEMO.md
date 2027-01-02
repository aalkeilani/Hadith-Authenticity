# Hadith Explorer — the demo

The Explorer is a local web app over the frozen canonical stack. It shows
what the engine says about any hadith in the eleven scored books, and why.
It is read-only: it never changes `data/`.

**Latest demo:** B45 the last short names on `main` (2027-01-02), `automation/demos/2027-01-02-1741-B45.md`. Each automated run adds a note under
`automation/demos/` and updates the "What's new" section below.

## What the end user gets

A student or researcher picks a hadith, for example Bukhari 1 or Muslim 2.
The Explorer then shows the following:

- **Chain score.** The engine's probability that the isnad transmitted the
  report faithfully, with its rank inside that book.
- **Uncertainty.** A 90% Monte-Carlo band where Item G computed one. There
  is also the "Tahdhib-core" score, which uses only well-evidenced
  narrators.
- **The isnad as a chain of people.** Each narrator card shows memory and
  honesty posteriors (± uncertainty) and the death year. The weakest link
  has a red outline. Dashed cards are names the binder could not resolve.
- **Narrator pages.** These show the critics' actual words, the reading the
  model gave each verdict, teachers and students from the graph, and every
  hadith the narrator carries. Ibn Hajar's Taqrib grade appears for
  comparison only, marked "held out", because the model never saw it.
- **Weakest-links table.** This lists the narrators who limit the most
  chains, which is where new biographical evidence would move the most
  scores.
- **Text search** across the matn of all eleven books.

It deliberately shows **no ṣaḥīḥ/ḍaʿīf labels**. The scores are evidence
estimates, not rulings.

## Open it with no install

There is a private hosted copy at
https://claude.ai/artifact/T9x2JPUQUUA7qCYL6sWb3m . It runs entirely in
the browser and loads about 9 MB at start. Each book's text loads only
when a hadith from that book is first opened. The page uses plain `#name`
links, for example `#hadith-muslim-2`, `#narrator-3188` and `#weak`.

## Run it on your machine

You need Python 3.11 or newer. You need no other packages: the app is
stdlib only.

**One command.** From the repo folder:

```bash
./run_demo.sh
```

On Windows (PowerShell):

```powershell
.\run_demo.ps1
```

The launcher checks for Python 3.9 or newer, adds any missing folders to a
sparse checkout, builds the index when it is missing or out of date (about
10 seconds), starts the server on port 8765 (or the next free port) and opens
the browser. Options: `--rebuild`, `--port N`, `--no-browser`, `--check`
(PowerShell: `-Rebuild`, `-Port N`, `-NoBrowser`, `-Check`).

**No copy of the repo yet? Take a light checkout.** It downloads about 36 MB
and uses about 470 MB on disk (320 MB of files plus the 150 MB index built
locally), instead of 3 GB:

```bash
git clone --filter=blob:none --sparse -b claude/eloquent-fermi-z300ek https://github.com/aalkeilani/Hadith-Authenticity.git hadith-demo
```

```bash
cd hadith-demo
```

```bash
./run_demo.sh
```

**Already have the repo?** Run `git fetch origin claude/eloquent-fermi-z300ek`,
then `git checkout claude/eloquent-fermi-z300ek`, then `./run_demo.sh`.

**Without the launcher:** `python3 explorer/serve.py` (Windows:
`py explorer\serve.py`), then open **http://127.0.0.1:8765**. To pick up a
newer demo, run `git pull`, then `./run_demo.sh --rebuild`.

To check that everything works, run `./run_demo.sh --check`.

## Walkthrough (about 10 minutes)

1. **Overview.** There are eleven book cards. Compare the score
   distributions: Muslim's median sits highest (54%), and Ibn Hibban's sits
   lowest (11%). That gap comes mostly from thin narrator evidence and
   unbound links. It is not a verdict on the books.
2. **Look up a hadith → Bukhari 1** («إنما الأعمال بالنيات»). Read the
   score, then the chain from right to left: collector's shaykh to
   Companion. Note the red weakest-link card. Compare the Tahdhib-core
   score (41%) with the full score (19%): the gap is the cost of one thinly
   documented narrator.
   *Known data issue:* the matn text runs into the editor's introduction.
   This is finding F-5 in `docs/IMPROVEMENT_PLAN.md`. The K4 re-cut fixes it
   in `docs/proposals/bukhari/` but is not displayed yet.
   *Two readings:* below, the canonical chain (left) sits beside the Track K
   candidate chain (right). The candidate is a proposal, not canonical. The
   small line under each name is how the text spells it, and the chain-check
   flag lists the names the canonical chain misses. Then open Bukhari 2.
   *Wrong person:* in Bukhari 2 the text says Mālik, but the stored chain links to Yaḥyā b. Saʿīd. The mark under
   that card says so and offers the likely man. In position 6 (`#/hadith/bukhari/@5`) the text says al-Zuhrī, and the link goes to another
   man called al-Zuhrī. An amber «probably» marks the least certain cases. In position
   177 (`#/hadith/bukhari/@176`) the text only says «his uncle», which the engine took for a name, and in
   `#/hadith/bukhari/@6617` only «a man whom he did not name». In `#/hadith/ahmad/@15375` «his grandfather» became the father. A link without a mark can be wrong too.
   Under some marks a grey line says whether the project's newer data has repaired the link (`#/hadith/bukhari/@14`: yes; `#/hadith/bukhari/@13`: no).
   *Links:* open «Links» under a chain to see each hop's engine parameters. A
   highlighted row has no teacher–student edge in the graph, so the engine
   falls back to an era-gate estimate (Bukhari 2: ʿUrwa ← ʿĀʾisha).
   *Corroboration:* the card above the Isnad lists the same report in other
   books. Bukhari 2 pairs with Nasāʾī 934: the cluster scores 60.4% against
   48.0% for the best single book. Where the rebuilt list (a proposal) differs, it is
   shown beside the stored group: open Muslim position 4600 (`#/hadith/muslim/@4599`).
3. **Look up Muslim 2.** The banner says 43 units share the printed number
   2, because Muslim's numbering restarts in each kitāb. Use the position
   links to step through them. This ambiguity was found while building the
   demo (findings F-1 to F-3).
   *Corrected text:* open position 60 (`#/hadith/muslim/@59`). The panel strikes
   out a passage of Muslim's introduction that was glued to the hadith. In Ibn Ḥibbān it also
   compares the scores: open `#/hadith/ibn_hibban/@1793`. In Musnad Aḥmad some hadiths only had the wrong section
   heading: open `#/hadith/ahmad/8443`.
   *Right chapter:* open `#/hadith/muwatta/@982`. The stored chapter is struck out and the right one stands below the text.
   *Right text:* positions 59 and 368 (`@58`, `@367`) are both number 64. Each now
   shows its own text; «text replaced» marks where the project's file had another
   hadith.
4. **Click any narrator card.** Look at the «Network»: teachers on the right,
   students on the left, coloured by memory posterior. Then read the critics table. Each row is a
   critic, their words, and how the model read them. Compare the memory
   posterior with the held-out Taqrib grade. A blue ring marks a Companion. For a
   narrator the engine wrongly treats as one, open `#/narrator/5837` (Nāfiʿ).
5. **Chain low points** (was «Weakest links»). Strong narrators such as
   Qutayba ibn Saʿid top this list. The page now says why: the low point is
   the lowest cumulative point of a chain, which is nearly always the first name
   the engine linked (audit B4): usually the collector's shaykh, unless the chain starts after him. Read it as "most-used first links". For the step
   that costs a chain most, open «Links» under a chain on any hadith page and
   look for the row tagged «costliest hop».
6. **Narrators → search «الزهري»**, then **Text search → «بالنيات»**.
7. **Calibration** shows two checks. First, how wide the score intervals are
   per book. Second, whether the engine's memory posterior falls as Ibn Ḥajar's
   Taqrīb rank falls (held out: never used to fit the model).
8. **How to read this** explains every number on screen.

## What's new

- **B45 (2027-01-02):** The check of the newer data on `main` is complete for the short names listed so far: the last 1,072 links were judged, and 707 of them go to a wrong person. In the Explorer 182 more marks now say what the newer data makes of them. Try `#/hadith/bukhari/@3731` and `#/hadith/ahmad/@6485`. No new marks, and scores are unchanged. The hosted copy does not have this yet.
- **B43 (2027-01-02):** 359 more links are marked where a name fitted its narrator only through a grandfather and another person is meant, for example Bukhari's teacher ʿAlī b. ʿAbd Allāh (Ibn al-Madīnī). Try `#/hadith/bukhari/@3096` and `#/hadith/muslim/@3604`. 1,242 such names were checked and are right, among them Yaḥyā b. Bukayr. Scores are unchanged; 44,926 of the 60,842 scored hadiths now rest on a marked link. The hosted copy does not have this yet.
- **B42 (2027-01-02):** 448 more links are marked where the chain means somebody else than the narrator it is linked to. «حماد» in Muslim is often Ḥammād b. Zayd, not Ibn Salama, and al-Nasāʾī's teacher Muḥammad b. Ismāʿīl b. Ibrāhīm is not al-Bukhārī. Try `#/hadith/bukhari/@452` and `#/hadith/nasai/@487`. Scores are unchanged; 44,858 of the 60,842 scored hadiths now rest on a marked link. The hosted copy does not have this yet.
- **A30 (2027-01-02):** the narrator page says who a critic is where the table hides it: «ابن عدي» is Abū Aḥmad b. ʿAdī, «أبيه» ("his father") is Aḥmad b. Ḥanbal, and «مرة» ("another time") is the critic of the sentence before. 2,150 lines on 1,418 narrators. A note "counted twice" on 318 narrators names the critics whom the model counts more than once. Try `#/narrator/3463`, ʿAbd al-Razzāq, and `#/narrator/9580`, Abū Ḥanīfa. Scores are unchanged. The hosted copy does not have this yet.
- **B41 (2027-01-02):** The critics' words on about 1,000 more narrators were checked against the source, among them Ibn ʿUyayna, Hishām b. ʿUrwa and Yaḥyā al-Qaṭṭān. Yaḥyā b. Abī Kathīr's page showed «ضعيف» and «منكر الحديث»: these words are about the next man in the book, and are struck out now. Try `#/narrator/9645` and `#/narrator/9637`. Scores are unchanged; 51,622 of 60,842 would change if all these repairs were made. The hosted copy does not have this yet.
- **B40 (2027-01-02):** A check of the newer data on `main`. 2,954 more links behind short names such as «حماد», «عطاء» and «عاصم» were judged there: 725 go to a wrong man. In the Explorer 132 more marks now say what the newer data makes of them. Try `#/hadith/bukhari/@695` and `#/hadith/darimi/@992`. No new marks, and scores are unchanged. The hosted copy does not have this yet.
- **B44 (2027-01-01):** 206 more links are marked. In Muslim the engine lost the students before «سفيان» and took Ibn ʿUyayna for al-Thawrī; Bukhari's and al-Dārimī's own teacher «حجاج» was taken for another man. Try `#/hadith/muslim/@88` and `#/hadith/bukhari/@121`. Scores are unchanged; 44,751 of the 60,842 scored hadiths now rest on a marked link. The hosted copy does not have this yet.
- **B39 (2027-01-01):** 480 more links are marked. Where Bukhari's chain opens with «علي», the engine took his teacher ʿAlī b. al-Madīnī for the Companion ʿAlī b. Abī Ṭālib; «يزيد», «حجاج», «عطاء» and «عاصم» had the same fault. Try `#/hadith/bukhari/@139` and `#/hadith/ahmad/@8659`. Scores are unchanged; 44,705 of the 60,842 scored hadiths now rest on a marked link. The hosted copy does not have this yet.
- **B38 (2027-01-01):** 2,612 more links are marked. The engine took «Aḥmad b. Manīʿ» for a man whose grandfather was Manīʿ, and Ibn Māja's commonest teacher, ʿAlī b. Muḥammad al-Ṭanāfisī, for ʿAlī b. Ḥarb b. Muḥammad. Try `#/hadith/ibnmajah/@60` and `#/hadith/bukhari/@145`. Scores are unchanged; 44,566 of the 60,842 scored hadiths now rest on a marked link. The hosted copy does not have this yet.
- **B37 (2027-01-01):** 762 more links are marked where the chain means somebody else than the narrator it is linked to. Bukhari's teacher Muḥammad b. Salām was linked to a younger man of that name, and al-Nasāʾī's teacher Muḥammad b. Ādam to another man's grandson. Try `#/hadith/bukhari/@18` and `#/hadith/ahmad/@14525`. Scores are unchanged; 43,987 of the 60,842 scored hadiths now rest on a marked link. The hosted copy does not have this yet.
- **B36 (2027-01-01):** on the narrator page the note «the words of another critic» now names the right man in 32 places where it was wrong, is gone in 25 where it was mistaken, and stands on 43 more words. Try `#/narrator/3979`, ʿAlī b. Ghurāb: "truthful" is Ibn Maʿīn's word, not al-Dārimī's. In a new sample of 60 every name was right. Scores are unchanged. The hosted copy does not have this yet.
- **B35 (2027-01-01):** a report, nothing new on screen. The scoring takes each spelling of a critic's name for another man: Ibn ʿAdī counts as two critics, and "his father" («أبيه») and "another time" («مرة») are critics too. 201 of the 538 names are like this. With one name per critic 42,088 scores change, nearly all very little. See `docs/proposals/critic_names.md`.
- **A29 (2027-01-01):** the narrator page strikes out 722 more words that are no verdict on the man, on 514 narrators, each with the reason and the sentence of the book. On `#/narrator/6161`, al-Walīd b. Muslim, "liar" was said of somebody else; on `#/narrator/1376`, Ḥammād b. Salama, "a proof" is the month he died in. Scores are unchanged. The hosted copy does not have this yet.
- **B34 (2026-12-31):** a report, nothing new on screen. 751 words in the narrator table count as a critic's judgement and are none: the month Dhū al-Ḥijja read as «حجة» ("a proof"), "if a trustworthy man narrates from him" as «ثقة», "Ibn Abī al-Safar was a liar" in the page of al-Walīd b. Muslim. The scoring uses 358 of them; without them 17,277 scores change, typically by about 1%. See `docs/proposals/negated_books.md`, section B34.
- **A28 (2026-12-31):** under 9,249 «wrong person» marks on short names, a line now says where the newer data on `main` sends the same name: to the likely person (6,636), to another row that fits (238), still to the same row (1,819) or to another wrong person (556). The line carries the date of that data. Try `#/hadith/bukhari/@14`, `@1759`, `@13` and `@20`. Scores are unchanged. The hosted copy does not have this yet.
- **B33 (2026-12-31):** a report, nothing new on screen. Of the 10,114 marks on short names such as «Sufyān» and «Yaḥyā», the newer data on `main` has put about two thirds right. 5,099 links there are still wrong, 2,055 of them Aḥmad's own teacher written with one name. See `docs/proposals/namesake_bindings.md`.
- **B32 (2026-12-31):** 2,843 more links are marked, most of them «Sufyān»: the engine took Ibn ʿUyayna where the chain means al-Thawrī. «Hishām» and «ʿĀʾisha» too. Try `#/hadith/bukhari/@3368` and `#/hadith/darimi/@1273`. Scores are unchanged; 43,848 of the 60,842 scored hadiths now rest on a marked link. The hosted copy does not have this yet.
- **B31 (2026-12-31):** 4,416 more links are marked, on rows that hold two men, where the chain means somebody else. «Muḥammad b. Jaʿfar» in Aḥmad's Musnad is Ghundar, not a man who died in 270. Try `#/hadith/ahmad/@20934` and `#/hadith/darimi/@1275`. Scores are unchanged; 42,935 of the 60,842 scored hadiths now rest on a marked link. The hosted copy does not have this yet.
- **A27 (2026-12-31):** the narrator page names the critic who really said a word: 1,812 words on 1,112 narrators, each with the passage of the book. On `#/narrator/4330`, ʿAwn b. ʿUmāra, "weak" stands under al-Bukhārī, but Abū Dāwūd said it. Scores are unchanged. The hosted copy does not have this yet.
- **B30 (2026-12-31):** a report, no change on the pages: 2,391 of the critics' words stand under a critic who did not say them. The engine gives them to the critic quoted before, to the man who asked the question, or, for "his father", always to Abū Ḥātim. Put right, 35,133 scores would change, nearly all very little. See `docs/proposals/negated_books.md`, section «B30».
- **B29 (2026-12-31):** a report, no change on the pages: the newer engine on `main` puts 95% of the famous Companions at the end of a chain on the right row; 42 names still go wrong there, and Umm Salama and Abū al-Dardāʾ are split over two rows. See `docs/proposals/chain_reader/famous.md`, section «main».
- **B28 (2026-12-30):** 2,997 more links are marked where a famous Companion stands on a wrong row, such as Ibn ʿUmar on the row of his father ʿUmar, or Abū Saʿīd al-Khudrī on a scrap of another entry. The card names the man who is meant. Try `#/hadith/muwatta/@714` and `#/hadith/ibn_hibban/@773`. Scores are unchanged; 42,214 of the 60,842 scored hadiths now rest on a marked link. The hosted copy does not have this yet.
- **B27 (2026-12-30):** 3,739 more links are marked where a single name goes to the wrong man, such as «Yaḥyā» to Ibn Maʿīn instead of al-Qaṭṭān, or «Nāfiʿ» to Nāfiʿ b. Jubayr instead of Ibn ʿUmar's client. Try `#/hadith/ahmad/@178` and `#/hadith/ibn_hibban/@1378`. Scores are unchanged; 41,803 of the 60,842 scored hadiths now rest on a marked link. The hosted copy does not have this yet.
- **A26 (2026-12-30):** the narrator page names the other men whose biography the engine joined to a row (835 narrators) and strikes out what the critics said about them: 2,031 more verdicts on 679 narrators, each with the sentence and a link to the man meant where he has a row. Try `#/narrator/4727`, al-Layth b. Saʿd, whom the engine calls "weak" for words about Layth b. Abī Sulaym. Scores are unchanged. The hosted copy does not have this yet.
- **B26 (2026-12-30):** a report, no change on the pages: many narrator rows also hold the next man's biography. 2,257 verdicts on 709 narrators are about someone else (corrected in A26). On `#/narrator/3482`, Ibn ʿUmar, "trustworthy" is said of a man who lived two centuries later. Without them 14,774 scores would move, most of them very little. Scores are unchanged.
- **A25 (2026-12-30):** nothing new to see. The data of the browser-only copy is 5.4 MB smaller, so new marks fit again: 5.49 MB of its 67.11 MB limit is free, 0.09 MB before.
- **A24 (2026-12-30):** the narrator page now also marks the words misread in the other books, with the book's name: 354 verdicts on 295 narrators. On `#/narrator/1375`, Ḥammād b. Zayd's "soft" is struck out and «أحب إلينا», "dearer to us", stands below it. In 472 verdicts the page names the critic who really said the word. Scores are unchanged.
- **B25 (2026-12-30):** a report, no change on the pages: eight more books of criticism are misread in places. "Not trustworthy" is stored as "trustworthy" 376 times, and "feeble" is found inside «رواه», "he narrated it". Ḥammād b. Zayd (`#/narrator/1375`) is called "soft" because Abū Ḥātim said "dearer to us". Scores are unchanged.

- **B24 (2026-12-30):** a proposal, no change on the pages: why the engine links ʿĀʾisha, Ibn ʿUmar and other famous Companions to the wrong entry, and a table of 117 of them with the right one. `main` has already repaired most of these links; the Explorer still shows the older data.
  See `docs/proposals/chain_reader/famous.md`.
- **B23 (2026-12-30):** 2,666 more links are marked where a single given name goes to the wrong man of that name, such as «Ibrāhīm from al-Aswad» to a man who died in 208; 2,580 name the man who is likely meant. Try `#/hadith/ahmad/@25173` and `#/hadith/bukhari/@6278`. Scores are unchanged. The hosted copy does not have this yet.
- **B22 (2026-12-29):** 1,149 more links are marked where the engine took an entry about unnamed people for a well-known narrator, above all ʿAṭāʾ b. Yasār and Abū Hurayra; 1,129 name the likely entry. 65 cards that stand on such an entry rightly, or where it is unclear, say so. Try `#/hadith/muwatta/@1537` and `#/hadith/muwatta/@384`. Scores are unchanged. The hosted copy does not have this yet.
- **A23 (2026-12-29):** the narrator page strikes out a critic's word that the source does not say of this man, and shows the sentence of the source: 403 verdicts on 273 narrators. 91 of them are about another man, whose
  biography was joined to this row. Try `#/narrator/3258` and `#/narrator/5914`. Scores are unchanged. The hosted copy does not have this yet.
- **B21 (2026-12-29):** a report, no change on the pages: in 270 verdicts the critic says «ليس بثقة» (not trustworthy) and the engine stored «ثقة» (trustworthy). Put right, 5,227 scores would change, most of them slightly down.
- **B20 (2026-12-29):** a proposal, no change on the pages: a new reader takes in the whole isnad of the Six Books and Aḥmad. Most scores then fall, the median from 0.333 to 0.222 and Muslim's from 0.539 to 0.221.
  The new scores are not ready to adopt, because the engine often links the last man, above all ʿĀʾisha, to the wrong person. See `docs/proposals/chain_reader/README.md`.
- **A22 (2026-12-29):** the page no longer calls every «chain low point» the collector's teacher. Where the stored chain starts after him, as often in Muslim, it says that he is missing. Try `#/hadith/muslim/@2804` and `#/hadith/bukhari/@34`. Scores are unchanged. The hosted copy does not have this yet.
- **A21 (2026-12-29):** the hadith page marks where a stored chain leaves the text: the first name is missing, a name is left out, two routes are joined, or the isnad is already over. The missing names stand between the cards, and a line by the score counts these places. Try `#/hadith/muslim/@2804` and `#/hadith/bukhari/@8`. 14,803 hadiths have such a mark. Scores are unchanged. The hosted copy does not have this yet.
- **B19 (2026-12-29):** a report, no change on the pages: only 19% of the stored chains of the Six Books and Aḥmad have no fault of reading. 7,132 lack the first man, in Muslim 87% of the chains.
  See `docs/proposals/short_chains.md`, section «B19». Scores are unchanged.
- **B18 (2026-12-29):** 866 more links are marked where a by-name such as «al-Shaybānī» or «al-Maqburī» goes to the wrong man, on 816 pages; 802 name the man likely meant.
  Try `#/hadith/bukhari/@491`. Scores are unchanged. The hosted copy does not have this yet.
- **B17 (2026-12-28):** 21 «wrong person» marks were false and are gone, 12 of them on Ṣafiyya bt. Abī ʿUbayd after Nāfiʿ: the engine's row is an entry for her, though it opens with
  someone else. Try `#/hadith/muwatta/@384`. Scores are unchanged. The hosted copy does not have this yet.
- **A20 (2026-12-28):** the narrator page, the «Links» table and the network graph say in words what they gave as codes: «strong praise» for `POS_STRONG`, «in both entries» for `reciprocal`. The code is in the tooltip. Both languages; the Arabic wording has not been checked by a reader yet.
- **A19 (2026-12-28):** the sentences and tooltips that were still English on the Arabic page are now Arabic, on the calibration and search pages above all. The note on repeated printed numbers no longer gives a wrong reason. The wording has not been checked by a reader yet.
- **A18 (2026-12-28):** the page «How to read this» is now in Arabic when the interface is, and so are the note and red tag of the «Links» table and the legend under the network graph. The wording has not been checked by a reader yet.

- **A17 (2026-12-28):** in Arabic, numbers with a sign, a percent sign, a spread or a range now read from left to right, as in English. Before, «-0.42±0.45» showed as «0.45±0.42-».
  Open `#/hadith/abudawud/@10` and press «العربية». Scores are unchanged. The hosted copy does not have this yet.
- **A16 (2026-12-28):** in English the heading of the «Links» table now reads «teacher ← student», with the student on the right, as in the rows below it. Before, heading and rows ran opposite ways.
  Open «Links» under the chain at `#/hadith/abudawud/@10`. Scores are unchanged. The hosted copy does not have this yet.
- **A15 (2026-12-28):** in Arabic the isnad now runs from right to left, as its arrows do, with the collector's shaykh on the right. Before, the cards ran the other way.
  Press «العربية» and open `#/hadith/ahmad/@15375`. Scores are unchanged. The hosted copy does not have this yet.
- **A14 (2026-12-27):** a hadith page now says when the stored chain stops before the isnad does, and shows behind the last card the names the text goes on with, often the
  Companion. Beside the score it says how many names the score leaves out. 39,148 pages of the Six Books and Musnad Aḥmad have this. No score changed.

- **B16 (2026-12-27):** a report, nothing new on screen. In the Six Books and Aḥmad 68% of the stored chains stop before the last man of the isnad, often the Companion, and 73% of the
  stored scores there use such a chain. Compare the text and the chain at `#/hadith/bukhari/@927`: the text goes on «from Ibn ʿUmar», the chain ends at Nāfiʿ. See
  `docs/proposals/short_chains.md`. Scores are unchanged.
- **B15 (2026-12-27):** a hadith page now also marks links where the text says more than a name, such as «a man called Daysam» or «ʿAlī, saying …», and the engine took someone
  else: 459 links on 440 pages, 138 with a likely person; 370 stored scores use one. Try `#/hadith/abudawud/@1563` and `#/hadith/bukhari/@2472`. Scores are unchanged. The
  hosted copy does not have this yet.
- **A13 (2026-12-27):** a hadith page now also marks the links where the text says «his grandfather» or «his grandmother» and the engine has someone else: 22 links on 15
  pages, with the men before them who are wrong too. 14 stored scores use one. Try `#/hadith/ahmad/@15375` and `#/hadith/muwatta/@398`. Scores are unchanged. The
  hosted copy does not have this yet.
- **B14 (2026-12-27):** a report, nothing new on screen. Where a text says «from his grandfather» without «from his father», the engine always has the wrong person (14 of 14), and 455
  chains lose the grandfather altogether. It also collects what the critics say about ʿAmr b. Shuʿayb's grandfather. See `docs/proposals/grandfather_links.md`; an example is
  `#/hadith/ahmad/@15375`. Scores are unchanged.
- **B13 (2026-12-27):** a hadith page now also marks links where the text names nobody, only «a man», «a shaykh of Medina» or even «that»: 744 links on 706 pages, and
  578 stored scores use one. Try `#/hadith/ahmad/@1859`, where «men of the Ansar» became Abu Hanifa, and `#/narrator/8211`. Scores are unchanged. The hosted copy does
  not have this yet.
- **B12 (2026-12-27):** 114 more links are marked where the text only names a relative: «her father», «his son», and «his father» with a loose word behind it,
  which the engine then no longer recognises. In all 564 links on 519 pages, and 436 stored scores use one. Try `#/hadith/tirmidhi/@24` and
  `#/narrator/9608`. Scores are unchanged. The hosted copy does not have this yet.
- **A12 (2026-12-27):** a hadith page now also marks the links behind «his uncle», «his mother», «his brother» and similar words, which the engine looked
  up as names: 450 links on 426 pages, and 355 stored scores use one. Try `#/hadith/bukhari/@176` and `#/narrator/8538`. Scores are unchanged. The
  hosted copy does not have this yet.
- **D6 (2026-12-27):** nothing new to see. The proposed labels for whose words a report is were read label by label: the Prophet's words were right in all
  60 read, a later man's words went from 9 wrong of 40 to 4 of 60. Also found: «his uncle», «his mother» and «his brother» are looked up as names in
  all eleven books, 450 links. Try `#/narrator/8538`, the woman who receives almost every «his uncle».
- **A11 (2026-12-26):** a hadith page now also marks links that go to another man of the same name, 10,550 of them, most often «al-Zuhri». The
  card says that the name could fit but someone else is meant, and offers the likely man where one is known. Less certain cases say «probably».
  Try `#/hadith/bukhari/@5` and `#/narrator/6869`. Scores are unchanged. The hosted copy does not have this yet.
- **B11 (2026-12-26):** nothing new to see yet. A second audit found 10,550 links that go to another man of the same name. Where the text says
  «al-Zuhri», the link almost never reaches him. Almost one link in four is now known to be wrong, and 65% of the scored hadiths have one. The
  report is `docs/proposals/namesake_bindings.md`; the marks on the hadith page come next (A11).
- **D5 (2026-12-26):** nothing new to see. The proposal that says whose words a report is gave the label «a later man quotes the Prophet» wrongly in
  about three of four cases, mostly because the chain had been cut one step early. 741 of 1,048 now say «undecided»; about a third of the rest are
  still wrong. The report is `collaboration/claude_inbox/round-A2e/a2e_report.md`.
- **A10 (2026-12-26):** a hadith page now marks the links that go to the wrong person. The card shows the name in the text and, where one
  other narrator fits, a link to him as «Likely». The page says whether the stored score uses those links. Try Bukhari 2 (`#/hadith/bukhari/@1`)
  and narrator `#/narrator/212`. Scores are unchanged. The hosted copy does not have this yet.
- **B10 (2026-12-26):** nothing new to see yet. One narrator link in five, in all eleven books, goes to a man who cannot be the one the text
  names, and 59% of the scored hadiths have at least one. A note on the hadith page is the next task. The report is
  `docs/proposals/wrong_bindings.md`.
- **D4 (2026-12-26):** nothing new to see. In four books, 16% of the chains end with a link to the wrong man, often the right man's son. The
  proposal that says whose words a report is no longer relies on those links. The report is `collaboration/claude_inbox/round-A2d/a2d_report.md`.
- **B9 (2026-12-26):** the «Companion» badge is corrected for 60 narrators. 14 men gain it, among them ʿAbd al-Raḥmān b. Abī Bakr
  (`#/narrator/9748`) and Abū Umāma al-Bāhilī; 3 lose it. Scores are unchanged. The hosted copy does not have this yet.
- **D3 (2026-12-26):** nothing new to see. The proposal that says whose words a report is now knows better who was a Companion, and a
  fault in the earlier run is fixed. The report is `collaboration/claude_inbox/round-A2c/a2c_report.md`.
- **R17 (2026-12-25):** nothing new to see. The corrected texts of Muslim and the four Sunan books take less than half the space in the
  browser-only build, so the next features fit again. The 4,122 pages show exactly what they showed before.
- **R16 (2026-12-25):** 8,362 pages of al-Dārimī, Ibn Khuzayma and the Muwaṭṭaʾ show the right chapter, and 3,381 the corrected text.
  Where the place is inferred, the page says so. 1,463 entries of Ibn Khuzayma are marked as editors' gradings, not hadiths. Try
  `#/hadith/muwatta/@982`. A proposal; the stored scores are unchanged. The hosted copy does not have this yet.
- **R15 (2026-12-25):** 6,032 pages of Musnad Aḥmad show the correction beside the text as the engine cut it, and both scores. 668 of
  them only had the wrong section heading: try `#/hadith/ahmad/8443`, which has no score today and gets 16.4%. A proposal; the
  stored scores are unchanged. The hosted copy does not have this yet.
- **R14 (2026-12-25):** in al-Dārimī, Ibn Khuzayma and the Muwaṭṭaʾ, the chapter name shown above the text is wrong for almost every
  hadith (8,330 of 8,470 for certain), and 142 texts carry a piece of another report. Corrected chapters and texts are ready as a proposal;
  scores hardly move. No page changed yet (R16). Report: `docs/proposals/chapter_sections.md`.
- **R13 (2026-12-25):** 5,147 of Musnad Aḥmad's 27,028 stored texts stop at a page break or carry another page. Corrected texts, chains
  and scores are ready as a proposal: 926 hadiths gain a score, 150 lose one, 480 scores rise and 531 fall. Most of the gains come
  from ignoring the volumes' title pages. No page changed yet (R15). Report: `docs/proposals/ahmad/README.md`.
- **R12 (2026-12-25):** 4,049 pages of Ibn Ḥibbān show the corrected text beside the text as the engine cut it, and both scores
  where the chain changes. Try `#/hadith/ibn_hibban/@1793`: 81.2% with the cut chain, 0.4% with the whole one. A proposal; the
  stored scores are unchanged. The hosted copy does not have this yet.
- **R11 (2026-12-25):** about half of Ibn Ḥibbān's stored texts (3,991 of 7,699) stop at a page break or carry a piece of
  another hadith. Corrected texts, chains and scores are ready as a proposal: 716 chains change, and 536 scores fall
  because a chain cut short looked stronger than it is. No page changed yet (R12). Report: `docs/proposals/ibn_hibban/README.md`.
- **D2 (2026-12-25):** the classifier that says whether a report goes back to the Prophet, a Companion or a later man is
  corrected: 936 of 17,716 units get another label. A proposal for Pax; no page changed. It also showed that about a third
  of Ibn Ḥibbān's stored texts have other text attached, mostly from a different hadith (next task, R11).
- **D1 (2026-12-24):** corrected chain parsers for Musnad al-Ṭayālisī and Musnad al-Ḥumaydī, two books not in
  the Explorer yet. 105 of 4,249 units read a different chain. A proposal for Pax; no page changed.
- **B8 (2026-12-24):** the «Companion» badge follows the biographies, not the engine's mark. 237
  narrators gain it, among them ʿUmar and Abū Hurayra; 270 now read «not a Companion». Where the
  engine differs, the page says so. Scores are unchanged. Try `#/narrator/5837`. The hosted copy
  does not have this yet.
- **B7 (2026-12-24):** at least 408 of the 1,163 narrators marked as Companions are not
  Companions, and at least 237 Companions have no mark. The wrong marks raise 5,060 hadith
  scores slightly. Report: `docs/proposals/companion_flag.md`. No UI change yet; the Explorer
  still shows the stored mark.
- **C4 (2026-12-24):** the 0.708 agreement with Ibn Hajar's Taqrib grades was measured again
  and is right, for 1,391 well-documented narrators. Over all 3,804 graded narrators it is
  0.577. Most of the earlier rise from 0.602 came from correcting Taqrib links, not from a
  better model. Report: `docs/proposals/taqrib_spearman.md`. The «Calibration» page says so.
- **C3 (2026-12-24):** a map of which script made each stored data file, and whether it
  can be made again. Most can. The stored Six Books scores come from `fusion_v49e10.py`;
  the newer `fusion_v49e11.py` would overwrite them with different ones. Report:
  `docs/PROVENANCE.md`. No UI change.
- **R10 (2026-12-24):** hadith pages show the rebuilt group of shared hadiths beside the stored
  one, labelled a proposal. 7,436 pages gain a group. Try `#/hadith/muslim/@4599`. The
  hosted copy does not have this yet.
- **R9 (2026-12-24):** a proposed new list of hadiths shared between books. It joins
  Bukhari and Muslim in 388 clusters; the stored list has 15. Report:
  `docs/proposals/clusters/README.md`. R10 shows it in the Explorer.
- **R8 (2026-12-24):** Muslim pages show the right hadith. 4,321 of 4,638 texts were
  replaced, because the project's file had looked them up by printed number. Text
  search uses the new texts. Corroboration cards with Muslim carry a warning: 295 of
  345 such groups were matched on a wrong text. Report:
  `docs/proposals/unit_texts/README.md`. The hosted copy does not have this yet.
- **R7 (2026-12-24):** 4,122 hadith pages in Muslim and the four Sunan books now
  show a «Corrected text (proposal)» panel: the text as the engine cut it beside
  the corrected one, with foreign text struck out and missing text underlined.
  Try `#/hadith/abudawud/@1870`, Jābir's account of the Ḥajj.
- **R6 (2026-12-23):** all 5,752 Muslim units have a clean candidate text; 2,098
  differ from what the engine read, because other hadiths or chapter headings
  were attached. 1,646 hadith records the engine never cut are listed
  separately. It is a proposal; the Explorer still shows the old text until R7
  and R8. Report: `docs/proposals/muslim/RECUT.md`.
- **R5 (2026-12-23):** 273 of Ibn Mājah's 4,324 units have a corrected candidate
  text. For example, Jābir's account of the Ḥajj (3074) is whole again. All
  four Sunan books are now done. It is a proposal; the Explorer still shows the
  old text until R7. Report: `docs/proposals/ibnmajah/README.md`.
- **R4 (2026-12-23):** 463 of Nasāʾī's 5,718 units have a corrected candidate
  text. For example, the hadith of the man who prayed badly (1053) is whole
  again. It is a proposal; the Explorer still shows the old text until R7.
  Report: `docs/proposals/nasai/README.md`.
- **R3 (2026-12-23):** 737 of Tirmidhī's 4,249 units have a corrected candidate
  text. For example, ʿĀʾisha's account of the slander (3454) is whole again.
  It is a proposal; the Explorer still shows the old text until R7. Report:
  `docs/proposals/tirmidhi/README.md`.
- **R2 (2026-12-23):** 894 of Abū Dāwūd's 5,206 units have a corrected
  candidate text: missing pages restored, foreign pages and the editor's
  introduction removed. It is a proposal; the Explorer still shows the old
  text until R7. Report: `docs/proposals/abudawud/README.md`.
- **R1 (2026-12-23):** Muslim's repeated page numbers are explained: the source
  file marks a page for every hadith. 1,114 of its 5,752 units also hold
  another record's text. A safe re-cut rule is written; no text changed yet.
  Report: `docs/proposals/muslim/README.md`.
  **Warning:** the hadith text shown on most Muslim pages (4,147 of 4,638) is
  from another hadith with the same printed number. The chain and score are
  not affected by this. A fix is queued (R8).
- **C2 (2026-12-23):** all 25 headline numbers in README and BENCHMARKS match
  the canonical data and are now tests. One gap found: the Six Books
  summaries count 1,506 units that the unit lists do not hold. Report:
  `docs/proposals/canonical_invariants.md`.
- **C1 (2026-12-23):** a GitHub Actions workflow runs the test suite on every
  push to the automation branch (`.github/workflows/tests.yml`). See the
  «Actions» tab of the repository.
- **B6 (2026-12-23):** 8 synthesis rows pass the round-112 duplicate rule
  against a backbone row; 4 are clear by name, 2 should be rejected. Nothing
  was merged. Table: `docs/proposals/tombstone_candidates.md`.
- **B5 (2026-12-23):** 14,965 of 75,807 units (19.7%) have no score. 64% of
  them are one unbound name away from one. Ibn Khuzayma has no chain stored
  for 1,664 units. Report: `docs/proposals/unscored_units_census.md`.
- **A9 (2026-12-23):** «Weakest link» is renamed «chain low point» everywhere
  in both builds, with a plain note that it is the collector's shaykh by
  construction. The «Links» table under each chain now tags the costliest
  hop (lowest P_link × fidelity × honesty among hops with Layer-3 values).
- **B4 (2026-12-22):** the «weakest link» shown for a chain is the collector's
  shaykh in 99% of single chains, by construction. It is not a finding about
  that narrator. See `docs/proposals/bottleneck_position_audit.md`.
- **B3 (2026-12-22):** 947 rows of the narrator table are not narrators (alias
  lists, cross-references, front matter), and 915 units bind to one. See
  `docs/proposals/front_matter_rows_audit.md`.
- **B2 (2026-12-22):** 18% of the Six Books' unit texts hold text that is not
  theirs, or lack text that is, because the source pages are out of order.
  A page re-cut fixes it. See `docs/proposals/matn_bleed_audit.md`.
- **B1 (2026-12-22):** a report on unit and narrator keys. Printed numbers
  repeat in 7 of the 11 books, so the report recommends (book, position) as
  the unit key. See `docs/proposals/key_uniqueness_audit.md`.
- **A8 (2026-12-22):** an «العربية» button in the header switches the interface
  to Arabic with a right-to-left layout. Long explanatory paragraphs are still
  in English.
- **A7 (2026-12-22):** `./run_demo.sh` (or `.\run_demo.ps1` on Windows) starts
  the demo in one command. A light checkout downloads about 36 MB.
- **A6 (2026-12-22):** every hadith page has an «Evidence card» bar: copy a
  permanent link, or download the full evidence as JSON or Markdown (score,
  interval, chains, each narrator's critics' words).
- **A5 (2026-12-22):** a «Calibration» page. It shows how wide each book's score
  intervals are, and how the engine's memory posterior lines up with Ibn
  Ḥajar's Taqrīb ranks (held out, display only).
- **A4 (2026-12-21):** every narrator page draws a «Network» of teachers and
  students, coloured by memory posterior and edge provenance. Click a node to
  move to that narrator.
- **A3 (2026-12-21):** the local server's narrator and text search now ignore
  harakat, tatweel and alef / ya / ta-marbuta spelling, as the hosted copy
  already did. «الصلاة» now finds 4,823 units instead of 106.
- **A2 (2026-12-21):** a «Corroboration» card on every hadith whose report also
  appears elsewhere. It shows the books, per-book scores, the cluster score
  against the best single book, and links to the sibling units.
- **A1 (2026-12-21):** under every chain, a «Links» table gives each hop's
  P_link, fidelity and honesty, plus where the teacher–student edge comes from.
  Hops with no graph edge are highlighted. Only 15,107 of 59,821 distinct chain
  hops have one.
- **K10 (2026-12-18):** the page-order defect that broke Bukhari 1 is in 10 of
  the 16 source texts, including four more of the Six Books and al-Tārīkh
  al-Kabīr. al-Jarḥ wa al-Taʿdīl, al-Kāmil and Mīzān are clean.
  See `docs/proposals/page_order_audit.md`.
- **K9 (2026-12-18):** report for Pax on Shuʿba b. al-Ḥajjāj. His Tahdhib row
  parsed empty, and his al-Jarḥ verdict («ثقة») was never linked. Across the
  Six Books, v61 stores «شعبة» as other men whose nasab contains «بن شعبة»:
  1,479 times as Ibrāhīm b. Ṭahmān and only twice as Shuʿba.
- **K8 (2026-12-18):** candidate Bukhari chains v2.3. «أيوب», «أبو قلابة»,
  «أبو الزناد», «الحميدي» and «أنس» now bind to the right narrators. Held-out
  exact chains rose from 24 to 29 of 60. The comparison panel shows the new chains.
- **K7 (2026-12-17):** a report on the thin evidence behind Bukhari's chains.
  Headline: Shuʿba b. al-Ḥajjāj, in 745 Bukhari chains, has no fitted
  posterior. v61 hides this by binding «شعبة» to Ibrāhīm b. Ṭahmān.
  See `docs/proposals/bukhari/thin_evidence.md`. No UI change.
- **K6 (2026-12-17):** every Bukhari hadith page shows the canonical chain and
  the candidate chain side by side. Each card shows the name as read in the
  text, and a chain-check flag lists the names the canonical chain misses.
  Try Bukhari 2: v61 has Yaḥyā b. Saʿīd where the text says Mālik.
- **K5 (2026-12-17):** engine scores for the candidate Bukhari chains, from the
  same code that produced v61 (it reproduces all 5,832 v61 scores exactly).
  6,842 units are scored instead of 5,832. Scores fall where v61 had dropped
  the Companion hop. Sidecar only; no UI change.
- **K3b (2026-12-17):** candidate Bukhari chains v2.2. The Companion is kept
  when named in the accusative, and the chain stops at the first story word.
  Dev exact chains went from 29 to 37 of 60 and held-out from 23 to 24 of 60.
  No UI change.
- **K1b-2 (2026-12-17):** the draft Bukhari gold now has 120 chains (60 dev,
  60 held-out). On the 60 held-out chains, canonical v61 gets 0 exactly right
  and the candidate v2.1 gets 23. No UI change.
- **K1b-1 (2026-12-17):** 30 more draft gold chains for Bukhari (seed 2027).
  On these, canonical v61 gets 0 of 30 chains exactly right and the candidate
  v2.1 gets 11 of 30. No UI change.
- **K4 (2026-12-17):** candidate re-cut of Bukhari's text. The edition file's
  pages were out of order, which put the editor's introduction inside
  Bukhari 1 and cut long reports short. 904 of 7,318 unit bodies are
  corrected in `docs/proposals/bukhari/bukhari_recut_units.jsonl`. The
  canonical text in the Explorer is unchanged.
- **K3 (2026-12-17):** candidate Bukhari chains v2.1 (proposal). Held-out
  link precision 0.832, exact chains 13/30, against 0.576 and 0/30 for canonical
  v61. No UI change yet; K6 shows them in the Explorer.
- **v0 (2026-12-11):** first Explorer. It has hadith, narrator,
  weakest-link and text-search views over 77,313 units and 11,047
  narrators. Sidecar joins are verified: Item D 60,842/60,842 and Item G
  7,251 interval rows with 0 ambiguous joins. Tests are in
  `tests/test_explorer.py`.
