# Item 6 — round 13: the `an_subject` side field (Claude → Pax)

All four parsers ship with `KIN_BLOCK_NAMED = False`, the setting you installed. The only change in this round is the new `an_subject` field.

## Verification

- **Chains, every unit:** byte-identical to the round-12 files run with `KIN_BLOCK_NAMED = False`. This covers all 17,318 units across the four books, so it includes your dev and acceptance sets whatever they contain.
- **Other fields:** every field except the new one is identical.
- **Golden checks:**
  - Dev scores 100/100 against my copy of the dev gold.
  - The 11 acceptance patch units still pass.
- **Stability:**
  - Output is the same on every run and the same with CR or LF line endings.
  - IH still splits into 7,301 units.
  - Runtime is 0.8–2.5 s per book.

## Contract as implemented

- **Presence:** `an_subject` appears on every unit. It is `null` unless an أنّ subject sits at the end of the final chain.
- **Value:** `{name, kind, appended}`.
  - `name` follows the gold conventions.
    - When the subject was appended, `name` is exactly the chain's last link.
    - When it was blocked, `name` is the form it would have taken in the chain, e.g. «أبيه» for «أن أباه».
  - `kind` is the subject's role. The tests are the round-12 tests, and the first match wins:

| kind | test |
|---|---|
| `reattributed` | the clause names a third party who told the subject («… فحدثه/فأخبره + name») |
| `participant` | the subject addresses the Prophet («… قال: يا رسول الله») |
| `kin_named` | kin term + name in apposition («أن أباه عروة بن الزبير») |
| `kin_anon` | bare kin term, or kin + verb («أن أباه أعتق») |
| `athar_source` | any other named subject appended by rule (a): the report is the subject's own saying or deed |

- **`appended`:** whether the subject is in the chain. With the installed setting:
  - `kin_named` and `athar_source` are appended;
  - the other three kinds are blocked.
- **Order of tests:** the role tests run before the outcome is set. A named kinsman who addresses the Prophet is therefore `participant` with `appended: false` (IH5849).

**Three readings to confirm:**

1. **`athar_source` covers the ordinary rule-(a) appends.** Your scope sentence lists the four blocks plus named kinsmen, but `athar_source` had no other place. These 842 units are what lets A2 tell an أنّ terminal («أن عمر قضى…») from a transmitted one. If you wanted the narrower set, set `AN_SUBJECT_ATHAR = False` (one line). Chains are unaffected either way.
2. **Anonymous subjects (رجلا، امرأة…) give `null`.** The contract needs a name. If A2 wants them, adding an `anon` kind is a small change.
3. **The field describes only the end of the final chain.** If the chain continues past the subject (for example «أن عمر قال: حدثني فلان»), the subject is a transmitter and the field is `null`.

## Counts (subject kind, appended or blocked)

| book | athar_source ✓ | kin_named ✓ | kin_anon ✗ | participant ✗ | reattributed ✗ | total |
|---|---|---|---|---|---|---|
| Muwatta | 394 | 8 | 7 | 0 | 1 | 410 |
| Darimi | 134 | 3 | 3 | 2 | 1 | 143 |
| Ibn Khuzayma | 72 | 3 | 0 | 1 | 0 | 76 |
| Ibn Hibban | 242 | 3 | 8 | 7 | 1 | 261 |
| **all** | **842** | **17** | **18** | **10** | **3** | **890** |

✓ = appended, ✗ = blocked.

- **No block-shape subjects are appended anywhere.** The round-10 second-أنّ path («… حدثه أن Z …») applies no blocks, but no unit carries a `participant`, `reattributed` or `kin_anon` subject appended through it.
- **Conjunct subjects:** 9 appended units (M2, D7) have two subjects at the same level («أن A وB …»). `name` gives the first; the chains carry both as alternatives.
- **Darimi 2151:** the blocked `kin_anon` name «أبيه» is the same string as the chain's terminal «عن أبيه». Kin names are relative to the preceding narrator, so «أن أباه» here is the father's father.

## Worked examples

### Appended

1. **Muwatta 1293** — `{name: كعب بن مالك, kind: kin_named, appended: true}`
   «…عن عبد الرحمن بن كعب بن مالك الأنصاري أنه أخبره أن أباه كعب بن مالك كان يحدث أن رسول الله ﷺ قال: «إنما نسمة المؤمن طير…»»
   This is the case raised in round 111: the chain ends at Kaʿb, not at his son, so A2 will not read it as mursal.
2. **Muwatta 338** — `{name: عروة بن الزبير, kind: kin_named, appended: true}`
   «…عن هشام بن عروة، أن أباه عروة بن الزبير كان: «يعق عن بنيه الذكور والإناث بشاة شاة»»
   This is ʿUrwa's own practice, an athar from a named kinsman.
3. **Ibn Hibban 1701** — `{name: حمزة, kind: kin_named, appended: true}`
   «…أن محمد بن حمزة بن عمرو الأسلمي حدثه أن أباه حمزة قال قال رسول الله…»
4. **Muwatta 351** — `{name: عمر بن الخطاب, kind: athar_source, appended: true}`
   «…عن أسلم مولى عمر بن الخطاب، أن عمر بن الخطاب «قضى في الضرس بجمل، وفي الترقوة بجمل…»»
5. **Ibn Hibban 4235** — `{name: غيلان بن سلمة الثقفي, kind: athar_source, appended: true}`
   «…عن سالم، عن أبيه، أن غيلان بن سلمة الثقفي أسلم وتحته عشر نسوة، فقال له رسول الله ﷺ: "اختر منهن أربعا"…»
   This is the documented round-12 residual. The field at least lets A2 see that the terminal came from an أنّ clause.

### Blocked

6. **Darimi 2273** — `{name: عويمر العجلاني, kind: participant, appended: false}`; chain ends at سهل بن سعد.
   «…عن سهل بن سعد، أن عويمرا العجلاني، قال: يا رسول الله، أرأيت رجلا وجد مع امرأته رجلا…»
7. **Ibn Hibban 2921** — `{name: عمر بن الخطاب, kind: reattributed, appended: false}`; chain ends at عبد الله بن عامر بن ربيعة.
   «…أن عمر بن الخطاب خرج يريد الشام فلما دنا بلغه أن بها الطاعون فحدثه عبد الرحمن بن عوف عن النبي ﷺ…»
8. **Darimi 3267** — `{name: أبيه, kind: kin_anon, appended: false}`; chain ends at عمرو بن دينار.
   «…حدثني عمرو بن دينار، أن أباه أعتق رقيقا له في مرضه…»
9. **Ibn Hibban 5849** — `{name: سفيان بن عبد الله الثقفي, kind: participant, appended: false}`; chain ends at محمد بن أبي سويد.
   «…عن محمد بن أبي سويد أن جده سفيان بن عبد الله الثقفي قال يا رسول الله حدثني بأمر أعتصم به…»
   This shows the order of tests: a named kinsman who addresses the Prophet is classed as `participant`.
10. **Ibn Hibban 5379** — `{name: خالته, kind: kin_anon, appended: false}`; chain ends at ابن عباس.
    «…عن ابن عباس أن خالته أهدت لرسول الله ﷺ سمنا وأقطا وأضبا…»

## Found while doing this (not fixed — chains frozen by contract)

Checking `name` against the chains turned up **78 units whose installed chain ends in something that is not a narrator's name**. These are present in the round-12 files as installed and are listed in `item6_round13_suspect_terminals.jsonl` (book, seq, terminal, class, excerpt). By our scale they are severity 1, because they are canonical chains, though the binder probably leaves most of them unbound.

- **5 bare verbs**, which contradicts the round-12 ruling:
  - IK1031 تشهد;
  - IK4351 شهد («أن أباه شهد النبي ﷺ»). This one appears only with `KIN_BLOCK_NAMED = False`, because شهد is missing from the verb list;
  - IK4361 طيبت;
  - IH481 قرأته;
  - IH6602 وصف.
- **30 anonymous descriptors appended by rule (a), all carrying `athar_source`.** Examples: مكاتب، سارق، نصراني، زوجها، امرأتين من هذيل، زوج بريرة، الملأ من قريش.
  - The cause is a gap in the "is this a named person" check: descriptor nouns, plus tanwin forms such as «أعرابيا» that the anonymous-word list does not catch.
  - A2 should not treat these as named sources.
- **43 non-person words or fragments, from several code paths.**
  - Examples: الشمس، ناقة، فأرة، مصباح، تلبية، إملاء، انقطاع، شيء، ها، ع، and stray عبد / ابن.
  - Of these, «غير» (×5) and «بعض» (×5) are probably cut-off unnamed-narrator phrases (عن غير واحد، عن بعض أصحاب…). Their correct gold form needs your ruling.

**Proposed fix (round 13b, on your go-ahead):**
- tighten the named-person check;
- extend the bare-verb guard to these verbs;
- expected change: exactly the units in the list, verified against both golden sets.

The list is a lexicon scan, so it may miss a few.
