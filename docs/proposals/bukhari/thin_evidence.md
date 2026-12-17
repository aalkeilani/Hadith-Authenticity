# K7: Thin evidence behind Bukhari's chains (report, 2026-12-17)

This report contains proposals only; Pax decides. Nothing under `data/` changed. It is built by `tools/bukhari/thin_evidence.py`, and the full tables are in `thin_evidence.json`.

## Headline: Shuʿba has no fitted posterior

Shuʿba b. al-Ḥajjāj (uid 2432, coded «ع») is in the candidate chains of **745** Bukhari units. That is more than any narrator except Abū Hurayra, ʿĀʾisha and Anas. Yet no entry in `fit_pass1_ent19_posteriors.json` carries his name, so he is scored on priors alone. Canonical v61 hides this. It binds the word «شعبة» to **Ibrāhīm b. Ṭahmān b. Shuʿba** (uid 212) in 589 Bukhari units, and to Saʿīd b. Manṣūr b. Shuʿba (uid 8871) in 182: a substring match through the grandfather's name. Shuʿba has his own entries in al-Jarḥ wa al-Taʿdīl («شعبة بن الحجاج … أبو بسطام») and al-Tārīkh al-Kabīr. Linking his critics' verdicts is the largest single evidence gain available for Bukhari.

Repro: `python3 -c "import json;print([p['header'][:30] for p in json.load(open('data/canonical/fit_pass1_ent19_posteriors.json')) if 'شعبة بن الحجاج' in p['header'][:40]])"` prints `[]`.

## Counts

| | count |
|---|---|
| Bukhari units (candidate chains, binder v2.2) | 7,318 |
| distinct rows used | 1,530 |
| thin rows used (unfitted or synthesis) | 319 |
| of which unfitted / synthesis | 288 / 48 |
| of which likely Companions (no verdicts needed) | 127 |
| of which suspect bindings (binder error, not thin evidence) | 43 |
| units with a thin non-Companion link | 2,038 |
| units with a suspect binding | 512 |

Definitions:

- **Likely Companion:** `is_sahabi`, or Taqrib ṭabaqa 1 (a generation label, not a grade), or a 14-row list. `is_sahabi` alone is unreliable.

- **Suspect binding:** the name the text gives is not in the row's own name area (its header up to «روى / عن / له»). Examples:
  - uid 5949, Niyār b. Mukram, for «أبو الزناد» (145 units). Its header says «روى حديثه أبو الزناد».
  - uid 25, «فصل فيما روي…» (front matter), for «الحميدي» (72 units).
  - uid 8144 for the verb «رأيت» (54 units).

  These are candidate-binder defects for the next binder pass. Known false positive: uid 9713 ʿAbdān, whose laqab falls outside the name area.

The test misses two more binder errors in the table below. They also belong to the next binder pass, not to evidence work:
- uid 615, Ayyūb b. Bashīr («مجهول», coded د), for «أيوب» (159 units). It should be Ayyūb al-Sakhtiyānī (9823), whose row carries no siglum and so loses the Bukhari-siglum prior.
- uid 7159, Abū Qilāba al-Raqāshī, for «أبو قلابة» (40 units), where Bukhari's Abū Qilāba is usually al-Jarmī (2871).

## Top 30 thin rows by Bukhari use (non-Companion, non-suspect)

| uid | name (nasab) | thin | units (candidate) | units (v61) | sources with a matching entry |
|---|---|---|---|---|---|
| 2432 | شعبه بن الحجاج بن الورد | unfitted | 745 | 2 | jarh, tarikh |
| 615 | ايوب بن بشير بن كعب | unfitted | 159 | 97 | jarh, mizan, tarikh |
| 8832 | سعيد بن جبير بن هشام | unfitted | 138 | 97 | jarh, tarikh |
| 9900 | ابراهيم بن موسي بن يزيد | unfitted, synthesis | 75 | 0 | jarh, mizan, kamil, tarikh, lisan |
| 9719 | عبد الله بن عون بن ارطبان | unfitted | 46 | 2 | jarh, tarikh |
| 344 | اسحاق بن ابراهيم بن مخلد بن ابراهيم | unfitted | 46 | 34 | jarh, mizan, kamil, tarikh, lisan |
| 9971 | ثابت بن اسلم | unfitted, synthesis | 46 | 0 | tarikh, lisan |
| 9828 | احمد بن محمد بن حنبل بن هلال | unfitted | 44 | 111 | jarh, mizan, tarikh, lisan |
| 8477 | هند بنت ابي اميه | unfitted | 40 | 0 | — |
| 7159 | ابو قلابه | unfitted | 40 | 53 | — |
| 345 | اسحاق بن ابراهيم بن نصر | unfitted | 35 | 35 | jarh, mizan, kamil, tarikh, lisan |
| 10226 | طاوس بن كيسان | synthesis | 35 | 38 | jarh, tarikh |
| 8899 | سلمه بن عمرو بن الاكوع | unfitted | 32 | 0 | jarh, tarikh |
| 4274 | عمران بن حصين بن عبيد بن خلف | unfitted | 30 | 11 | jarh, tarikh, lisan |
| 7157 | ابو قلابه بن زيد | unfitted | 28 | 1 | — |
| 9150 | عقبه بن ثعلبه بن عمرو | unfitted | 26 | 6 | — |
| 9618 | وهب بن عبد الله | unfitted | 25 | 2 | jarh, tarikh |
| 9506 | المسور بن مخرمه بن نوفل بن اهيب | unfitted | 22 | 5 | — |
| 8439 | فاطمه بنت المنذر بن الزبير بن العوام | unfitted | 20 | 1 | — |
| 10338 | عبد الله بن محمد بن ابي شيبه | synthesis | 19 | 64 | jarh, mizan, kamil, tarikh, lisan |
| 11021 | اسما بنت ابي بكر | unfitted, synthesis | 17 | 0 | — |
| 412 | اسلم | unfitted | 17 | 0 | — |
| 10446 | عبد العزيز بن ابي سلمه بن عبيد | synthesis | 15 | 11 | jarh |
| 3144 | عبد الله بن نمير | unfitted | 15 | 15 | jarh, tarikh, lisan |
| 10590 | عمر بن سعيد بن ابي حسين | synthesis | 14 | 13 | jarh, mizan, kamil, tarikh, lisan |
| 10352 | عبد الله بن منير | unfitted, synthesis | 14 | 0 | jarh, tarikh |
| 10340 | عبد الله بن محمد بن ابي الاسود | synthesis | 13 | 18 | jarh, mizan, kamil, tarikh, lisan |
| 10293 | عبد الله بن عبد الرحمن بن ابي صعصعه | synthesis | 12 | 11 | jarh, mizan, kamil, tarikh, lisan |
| 9507 | المسيب بن حزن بن ابي وهب بن عمرو | unfitted | 12 | 5 | jarh |
| 8478 | هند بنت الحارث | unfitted | 12 | 0 | — |

## Verdict-source coverage of the top 100

A matching entry is an entry whose nasab agrees with the row's over their common prefix (at least «X بن Y»), or an existing strict link to the row. The last column counts rows with exactly one such entry, which is the stronger lead.

| source | top-100 rows with an entry | with exactly one |
|---|---|---|
| al-Jarḥ wa al-Taʿdīl (Ibn Abī Ḥātim) | 69 | 35 |
| al-Tārīkh al-Kabīr (al-Bukhārī) | 65 | 38 |
| Mīzān al-Iʿtidāl (al-Dhahabī) | 34 | 12 |
| Lisān al-Mīzān | 29 | 11 |
| al-Kāmil (Ibn ʿAdī) | 22 | 18 |
| **any** | **73** | |

11 of the 100 have no «X بن Y» name, only a kunya or an ism, and cannot be searched this way.

A name match is a lookup lead, not an identity. Common names hit namesakes: for example, 9900 Ibrāhīm b. Mūsā al-Farrāʾ also matches al-Zayyāt and al-Jurjānī. Each lead needs the usual strict linking. Mīzān, Lisān and al-Kāmil are books of criticised narrators, so their hits on Bukhari's shaykhs are more often namesakes. al-Jarḥ wa al-Taʿdīl and al-Tārīkh al-Kabīr are the sources to link next.

## Synthesis → backbone duplicate proposals (round-112 rule, TASKS B6)

Rule: same name (the synthesis nasab equals the start of the backbone nasab, at least 2 words), and either at least 2 shared graph neighbours or at least 1 shared neighbour of degree below 20.

| synthesis uid | name | backbone uid | backbone header | shared | rule | Bukhari units |
|---|---|---|---|---|---|---|
| 10568 | علي بن داود | 3933 | ٤٠٦٥ - ق: علي بن داود بن يزيد التميمي القنطري ، أبو الحسن بن | 2 | >=2 shared | 8 |
| 10681 | محمد بن ابراهيم بن الحارث بن خالد | 4732 | ٥٠٢٣ - ع: محمد بن إبراهيم بن الحارث بن خالد بن صخر بن عامر ب | 1 | >=1 shared of degree<20 | 3 |
| 9892 | ابراهيم بن ابي عبله | 8598 | ٢١٠- خ م د س ق: إبراهيم بن أبي عبلة، واسمه شمر بن يقظان بن ا | 1 | >=1 shared of degree<20 | 1 |
| 10596 | عمر بن عثمان بن عمر بن موسي | 4116 | ٤٢٨٥ - رق: عمر بن عثمان بن عمر بن موسى بن عبيد الله بن معمر  | 1 | >=1 shared of degree<20 | 1 |

All four have a unique backbone target. Note that 10568 → 3933 targets a row coded ق only. Most synthesis rows that Bukhari uses have **no** backbone namesake that shares graph neighbours, so the rule proposes nothing for them. Examples: 9900 Ibrāhīm b. Mūsā al-Farrāʾ (75 units), 9971 Thābit al-Bunānī (46) and 10226 Ṭāwūs (35). They need their own evidence or a looser identity rule.

## Not checked
- The entity ids in `*_links_strict.jsonl` were written against `tahdhib_merged_v37e`. They are read here as v49ks uids, assuming backbone ids below 9831 are stable. This was not verified row by row.
- The suspect-binding test is a heuristic. It has one known false positive (9713) and two known misses (615, 7159).
- The name hits in the five books were not opened one by one.
- The counts come from candidate chains, which still carry binding errors (held-out precision about 0.85).
