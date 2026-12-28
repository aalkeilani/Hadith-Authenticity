# Decision 135: narrators a chain skips, or loses at its end

Status: **open** (found 2026-12-28 by the first outside audit). No code is adopted.

## How it was found

1. Every chained unit of the Six Books and every unit of the Muwatta (33,528) was compared, in memory, with another digital edition (fawazahmed0/hadith-api,
   Unlicense; its own source is not stated, so it may share ancestors with ours). `round-148/compare_editions.js`, `export_for_compare.py`.
2. Reading the disagreements showed men missing from our chains although our own text names them. That needs no second edition, so
   `round-148/skipped.py BOOK` reads the words between two neighbours of a chain, and after its last man, in all eleven books.

## Measured

| | Bukhari | Muslim | Abu Dawud | Tirmidhi | Nasai | Ibn Majah | Muwatta |
|---|---|---|---|---|---|---|---|
| units compared | 6,984 | 5,539 | 5,037 | 4,154 | 5,617 | 4,304 | 1,893 |
| every name of ours found in order, nothing between | 6,465 | 3,657 | 3,489 | 2,839 | 4,589 | 3,278 | 1,299 |
| a name of ours not found (spelling, joined names, wrong pair, or a fault) | 263 | 813 | 1,113 | 635 | 724 | 638 | 404 |
| other words between two names (routes, remarks, or a skipped man) | 250 | 1,016 | 433 | 533 | 227 | 384 | 50 |

These rows are candidates, not errors.

In our own text, all eleven books: **3,002 candidates for a man lost at the end, 3,716 for a man skipped inside** (raw hits, with false ones).
A random sample of 22 of the first kind, read by the author (Bukhari, Muslim and Ibn Khuzayma only): 17 real, 4 not («أن امرأة توفي زوجها» is the story), 1 unclear.
The second kind is much noisier: many hits are «قال زهير: حدثنا …» or a second route. Its precision is not measured.

## Causes seen

- **«أن X قال» is not read as a link** (only «أن X حدثه / أخبره» is). Bukhari 3670: «أخبرني سعيد بن المسيب، أن أبا هريرة قال» ends at Said b. al-Musayyab; it is
  scored 0.351 and labelled UNRESOLVED. Of the 718 candidates in Bukhari and Muslim, 409 are scored, end on a man who is not a Companion, and are UNRESOLVED.
- A remark inside the chain: Muslim 5859 in the other edition, «عن مالك بن أنس، فيما قرئ عليه، عن سمي», loses Malik.
- One short name between two full stops: «حدثنا شبابة. حدثني ورقاء» loses Shababa. A comma inside a name: «عبد الوهاب بن عطاء، الخفاف عن سعيد».
- A misprint of our edition: «مالك بن نافع عن ابن عمر» for «مالك عن نافع».

## Questions for the ruling

1. When does «أن X» name the source («أن أبا هريرة قال: بينا نحن …»), and when the hero of the story («أن عمر حمل على فرس»)? Which form words decide it without guessing?
2. Order of work: the lost ends first, in the binder and in the four parsers?
3. Which counts must hold before adoption, and which sample must be read by hand?
