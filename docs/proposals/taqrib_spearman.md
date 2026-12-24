# C4: the 0.708 headline, measured again

Task C4, 2026-12-24. The README says the engine's narrator memory values agree with Ibn
Ḥajar's Taqrīb grades at Spearman 0.708. This report measures that again from the stored
files. It is read-only: nothing in `data/`, `engine/` or `results/` changed, and nothing
here was used to adjust the engine. The Taqrīb stays held out.

## Answer

1. **The number is right.** The stored ent19 posteriors give **0.7079 over 1,391
   narrators** (95% interval 0.677 to 0.736). The check value, 0.602 for the earlier fit
   ent15, also comes back exactly.
2. **The rise from 0.602 to 0.708 is mostly not a better model.** Between the two
   measurements, the project corrected which Taqrīb entry belongs to which narrator. The
   old ent15 values, scored with today's links, already give 0.699. The model's own share is
   about 0.01, and on this cohort it cannot be told apart from zero.
3. **0.708 describes well-documented narrators.** Over every graded narrator the value is
   0.577.

In plain terms: take two narrators of the cohort whom Ibn Ḥajar graded differently. The
engine puts them in the same order as he does 85% of the time.

## Where the rise came from

Each row is a fit; each column is the set of Taqrīb links used to grade it.

| Memory values from | Links at ent15 (n = 1,269) | Links at ent18 (n = 1,386) | Links today (n = 1,391) |
|---|---|---|---|
| ent12 | 0.594 | 0.692 | 0.693 |
| ent15 | **0.602** | 0.699 | 0.699 |
| ent18 | 0.600 | 0.697 | 0.697 |
| ent19 | 0.620 | 0.707 | **0.708** |

Going down a column changes the model. Going across a row changes the links, and with them
which narrators can be graded at all. Of the total rise of 0.106, the links account for
0.088 to 0.097 and the model for 0.009 to 0.018, depending on which is changed first.

On today's links, the gain from ent15 to ent19 is 0.009, with a 95% interval of −0.006 to
0.024.

**The link correction looks right, and it was not circular.**

- `engine/taqrib_relink.py` matches on names only. It does not read the critics' verdicts,
  the engine's values or the grades, so it could not favour links that agree with the engine.
- 67 narrators were in both measurements with a different grade. The *old* memory values
  disagree with their old grades (−0.286) and agree with their new ones (0.729). That is
  what wrong links being corrected would look like.
- 103 narrators left the measurement and 225 entered it.

So the older figure of 0.602 was too low because of wrong links. It was not a fair picture
of the older model.

## The second quoted number, 0.581

BENCHMARKS also quotes 0.581 for a wider «common expanded cohort». The script that made it
(`engine/frozen_eval_ent19.py`) reads the grades from the ent15 file, so it still uses the
old, partly wrong links.

| Memory values from | Old links (n = 1,627) | Today's links (n = 1,763) |
|---|---|---|
| ent15 | 0.555 | 0.655 |
| ent18 | 0.554 | 0.653 |
| ent19 | **0.581** (quoted) | **0.671** |

Here ent19 does improve on ent18: 0.018 on today's links, 95% interval 0.003 to 0.034.

## How far the headline reaches

The cohort file holds 1,905 narrators:

| | Narrators |
|---|---|
| used | 1,391 |
| no Taqrīb grade linked | 351 |
| wording not on the engine's scale (such as «مجهول», «لا بأس به») | 89 |
| maqbūl or mastūr, left out by design | 74 |

| Population | n | Spearman |
|---|---|---|
| the frozen cohort | 1,391 | 0.708 |
| every graded narrator with 3 or more verdicts | 1,938 | 0.645 |
| of those, the ones outside the cohort | 547 | 0.480 |
| every graded narrator | 3,804 | 0.577 |

The design's own target for this check was 0.80 (`docs/design-record/GOAL.md`, line 61).

## Does it depend on small choices?

| Change | n | Spearman |
|---|---|---|
| leave out narrators Ibn Ḥajar himself judges in the fit | 1,388 | 0.708 |
| leave out narrators flagged as Companions | 1,337 | 0.714 |
| leave out Taqrīb entries linked to two narrators | 1,383 | 0.709 |
| add maqbūl and mastūr, at the engine's 2.5 | 1,465 | 0.665 |
| use the Explorer's finer grade scale | 1,391 | 0.695 |

Only adding maqbūl and mastūr moves it by more than 0.02. They were left out by a rule
written before the first fit.

The engine's scale reads «صدوق يهم» or «صدوق سيء الحفظ» as plain «صدوق», because it looks
for two exact phrases only. The Explorer's scale separates them, and the result hardly
changes.

## How independent is the check?

- **Ibn Ḥajar is one of the critics in the fit**, through his remarks in Tahdhīb
  al-Tahdhīb and similar works. 76 narrators have such a verdict; 3 of them are in the
  cohort. The effect is nil. One verdict credited to «ابن حجر في التقريب» is in the table,
  but it is marked not eligible and the fit does not read it.
- **The Taqrīb grade is a summary of largely the same critics the engine reads.** Agreement
  shows that the engine weighs them much as Ibn Ḥajar did. It is not evidence from a second
  source.
- **The number has been used to choose between versions.** The ent20 changes had to «hold or
  improve» this Spearman, among other checks, and were rejected when it fell from 0.708 to
  0.692 (GOAL.md, lines 1525–1533). The grades were never an input to a fit, but «held out»
  is not quite the same as «never looked at».

## Found on the way: the Companion flag

The narrator table marks 1,163 rows as Companions (`is_sahabi`), and the fit gives them a
high starting memory value (1.64 instead of 0). The flag was already known to be unreliable
(`docs/proposals/bukhari/README.md`); this counts one side of it. Of the 593 flagged rows
with a Taqrīb grade, **279 carry an ordinary grade** and no mention of Companionship. 54 of
those 279 have a death date after 120 AH, which no Companion reached. Examples: row 249,
Abū Isḥāq al-Fazārī (d. 186), and row 390, Isḥāq b. Mūsā al-Anṣārī (d. 244).

Some of the 279 may be men who lived in the Prophet's time without meeting him, so the
count is not a count of errors. Queued as task B7.

## For Pax

Suggestions only; none has been applied.

1. Quote 0.708 with its population, for example «0.708 on 1,391 well-documented narrators;
   0.577 on all 3,804 graded».
2. Do not present 0.602 → 0.708 as model progress without saying the links were corrected.
3. In the next evaluation script, take grades from the current table for every fit. The
   0.581 would then read 0.671.

## Run it again

```bash
python tools/audits/taqrib_spearman.py --write
```

It needs only Python. Numbers: `docs/proposals/taqrib_spearman.json`. Test:
`tests/test_taqrib_spearman.py`.

## Not checked

- Whether every link used today is right. 4 Taqrīb entries in the cohort are still linked
  to two narrators each. The links were not read one by one.
- The honesty values. The headline concerns memory only.
- Refitting. C3 showed a refit gives other memory values, so only stored ones were used.
- The intervals resample narrators as if they were independent. They do not cover errors
  in the links or in the verdicts.
- Whether the Companion flag changes hadith scores. That is for B7.
