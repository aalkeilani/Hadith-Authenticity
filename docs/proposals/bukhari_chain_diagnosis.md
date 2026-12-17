# Bukhari 1: why the Explorer showed a wrong isnad (diagnosis, 2026-12-11)

Reported by Abdulwahab after checking the printed edition and qaf.ai.

## The true chain (printed edition, Dar al-Ta'sil, hadith 1)

al-Ḥumaydī ʿAbd Allāh ibn al-Zubayr → Sufyān (ibn ʿUyayna) → Yaḥyā ibn
Saʿīd al-Anṣārī → Muḥammad ibn Ibrāhīm al-Taymī → ʿAlqama ibn Waqqāṣ
al-Laythī → ʿUmar ibn al-Khaṭṭāb → the Prophet ﷺ.

## What the canonical stack holds

`six_books_fused_v61.json`, bukhari unit 1 holds
`bound_chains = [[2573, 8883, 10949, 6436]]`. That is four links where six
are correct.

| Position | True narrator | Extracted string | Bound row | Correct row | Verdict |
|---|---|---|---|---|---|
| 1 | al-Ḥumaydī | «الحميدي عبد الله بن الزبير» | 2573 ʿAbd Allāh Abū Mūsā al-Hamdānī | 2863 | wrong person |
| 2 | Sufyān ibn ʿUyayna | «سفيان» | 8883 Sufyān ibn ʿUyayna | 8883 | correct |
| 3 | Yaḥyā ibn Saʿīd al-Anṣārī | «يحيي بن سعيد الانصاري» | 10949 (synthesis duplicate) | 6241 (backbone) | right person, wrong row |
| 4 | Muḥammad ibn Ibrāhīm al-Taymī | not extracted | — | 4732 | dropped |
| 5 | ʿAlqama ibn Waqqāṣ | not extracted | — | 3895 | dropped |
| 6 | ʿUmar ibn al-Khaṭṭāb | «عمر بن الخطاب ﵁ علي المنبر» | 6436 Yasār ibn Numayr, *mawlā ʿUmar ibn al-Khaṭṭāb* | 9186 | wrong person |

## Three separate defects

1. **Extraction (engine/six_books.py `extract_chain`).** The regex knows
   only these verbs: حدثنا, حدثني, اخبرنا, اخبرني, انبانا, حدث, سمعت and
   «عن». It has no rule for «أنه سمع فلانا» or for «فلان يقول». So
   al-Taymī and ʿAlqama vanish. It also keeps trailing honorifics and
   circumstance («﵁ علي المنبر») in the name. The Six Books still use this
   Phase-2 regex. The Item-6 books (Darimi, Ibn Khuzayma and the others)
   got golden-gated parsers; the Six Books never did.
2. **Binding.** «عمر بن الخطاب …» bound to the row whose header *contains*
   «مولى عمر بن الخطاب». That is the substring-identity failure that
   ONBOARDING doctrine 2 forbids. Al-Ḥumaydī went to a bare «عبد الله»
   namesake: the kunya/nisba token «الحميدي» was not used. Yaḥyā went to
   synthesis row 10949, a known duplicate class (Item E), so it has no
   posterior.
3. **Text.** In `bukhari.txt` the matn of hadith 1 runs into the
   editor's muqaddima, which sits between pages. The unit cutter does not
   strip front matter.

## How widespread (Bukhari, canonical v61)

These are measured; the commands are in the session record and will move
to `tools/` under task K1.

- 7,064 units hold 30,065 bound links.
- 1,450 links are unbound (`None`).
- 1,317 links point at synthesis rows (uid > 9830).
- 2,218 links point at non-Companion rows with no fitted posterior.
- **3,600 of 7,064 units (51%) have at least one such problem link.**
- These counts do NOT include wrong-person bindings like positions 1 and
  6 above. Those can only be counted against a gold set (task K1).
- Rough extraction-recall proxy: in 5,631 of 7,320 cut units, the
  extractor returned fewer names than there are transmission verbs before
  «رسول الله». The proxy over-counts (it also counts «عن» inside the
  matn), so read it as "under-extraction is common", not as a rate.

## Why "no posterior", "unfitted" and "synthesis row" appear so often

- **No posterior / unfitted.** Only 6,531 of 11,047 narrator rows have a
  fitted memory/honesty posterior. The rest have no critic verdict that
  the extraction captured. This is the project's known thin-evidence
  ceiling (ROADMAP item 1).
- **Synthesis row.** 1,216 rows (uid 9831–11046) were rebuilt from Taqrib
  cross-references. Many duplicate a backbone row. A chain bound to one
  loses the backbone row's evidence.
- **Both are made worse by defect 2.** A wrong binding often lands on a
  thin namesake or a synthesis duplicate, which then shows as the weakest
  link. In Bukhari 1, the "weakest link" Abū Mūsā al-Hamdānī is simply
  the wrong person.

## Consequence

Bukhari scores in v61 should not be read as measurements of Bukhari's
chains until extraction and binding are re-gated. This is a proposal for
Pax. Nothing in `data/` has been changed.

## Update 2026-12-17: measured against a 60-chain gold set

The draft gold set is `docs/proposals/bukhari/bukhari_gold_{dev,heldout}.jsonl`:
60 units (hadith 1–21 plus 40 sampled with seed 2026), split 30/30. It was
transcribed from the edition text and bound by exact name and sigla. It is
**DRAFT** until the owner or Pax verifies it.

Run `python3 tools/bukhari/measure.py --split all` to reproduce these
numbers for canonical v61:

| Metric | Value |
|---|---|
| True narrators found in the stored chain (recall) | 44.7% |
| Stored links that are the right narrator (precision) | 54.9% |
| Chains exactly right | 2 / 60 |

**The errors are systematic.** The most-used names in Bukhari bind to
the wrong row. Counts are links in Bukhari v61 chains:

- «شعبة» goes to Ibrāhīm ibn Ṭahmān (row 212, *ibn Shuʿba* in his nasab):
  589 links. Shuʿba ibn al-Ḥajjāj (row 2432) gets 2.
- «مالك» goes to Yaḥyā ibn Saʿīd al-Anṣārī (row 6241) and others. Mālik
  ibn Anas (row 9459) gets 0.
- «الليث» goes to his son Shuʿayb ibn al-Layth (row 8990): 363 links.
  al-Layth's own row is 4727, headed «ليث بن سعد» without the article.
- «شعيب» goes to ʿAmr ibn Shuʿayb (row 4196): 219 links.
- «أبو اليمان» goes to Muʿallā ibn Rāshid (row 5607, sigla ت ق only): 253
  links. Al-Ḥakam ibn Nāfiʿ is row 1342.
- «الزهري» often goes to Abū Salama ibn ʿAbd al-Raḥmān al-Zuhrī (row 6869),
  through the nisba.

**Coverage gaps in the narrator table.** These Bukhari narrators have no
row of their own:

- ʿUbayd Allāh ibn ʿAbd Allāh ibn ʿUtba, one of the seven jurists of Medina.
- Aḥmad ibn ʿAbd Allāh ibn Yūnus.
- Ibrāhīm ibn Mūsā al-Farrāʾ.

Others exist only as synthesis rows (Ibn Abī Awfā 10251, Mardawayh 9875)
or as cross-reference rows (Abū Idrīs al-Khawlānī 6780). Some rows lack a
parsed sigla (Ayyūb al-Sakhtiyānī 9823, Ibn ʿUlayya 423, al-Aswad 504).
