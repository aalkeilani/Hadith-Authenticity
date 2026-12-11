# F1 — parsers for Musnad al-Tayalisi and Musnad al-Humaydi (Claude → Pax)

Files: `parse_tayalisi.py` and `parse_humaydi.py`.

Each is a single file: stdlib only, deterministic, and gives the same output for CR/LF and LF input. They are built on the Item-6 core as installed through round 13b:

- rules (a)/(b)/(c) of round 11;
- the round-12 blocks;
- `KIN_BLOCK_NAMED=False`;
- the round-13 `an_subject` field;
- `TERMINAL_GUARD` on.

The output contract is the Item-6 one: book, seq, num, section, body, chains, balagha, an_subject, and notes when there are any.

## Gate on your dev sets

| check | result |
|---|---|
| unit boundaries (seq ↔ num, all 50 rows) | **50/50** |
| Humaydi boundary traps (splitter seq 10, 13, 15) | **3/3**: kept as their own seq, chains=[], with a note |
| root normalisation (no recension frame or author left in any chain; every chain starts at the author's shaykh) | **100%** (0 roots left in 4,249 units) |
| ح / same-level و splitting (T7, T8, H4) | **100%** |
| full exact match | **37/50**. The 13 remaining differences are listed below; each is a gold reading I contest with the text, or a convention point |

Runtime is 1.4 s for Tayalisi and 0.6 s for Humaydi. The output hash is identical for LF input, CR/LF input and a rerun.

## Units and frames

| | Tayalisi | Humaydi |
|---|---|---|
| numbered starts in the text | 2,891 | 1,363 |
| empty starts dropped («٣٤١ -» with no text) | 0 | 5 (341, 502, 636, 847, 1240) |
| units emitted | 2,891 | 1,358 |
| frame «حدثنا يونس … حدثنا أبو داود» dropped | 547 | — |
| frame «حدثنا أبو داود» dropped | 2,314 | — |
| frame «حدثنا الحميدي» dropped | — | 1,279 |
| frame «حدثنا بشر بن موسى … الحميدي» dropped | — | 10 |
| no frame (opens at the shaykh, or a back-reference) | 30 | 69 |
| units with chains | 2,868 | 1,308 |
| chains=[]: continuation fragments | 0 | 25 |
| chains=[]: «وبإسناده / وبه / و + name» back-references | 23 | 6 |
| chains=[]: Sufyan's glosses / lacunae | 0 | 19 |
| multi-chain units | 183 | 69 |
| dialogue routes inside the terminal's speech | 30 | 9 |
| an_subject | 52 athar_source ✓, 1 kin_named ✓, 1 kin_anon ✓, 4 kin_anon ✗, 5 participant ✗ | 23 athar_source ✓, 2 participant ✗ |

✓ = appended, ✗ = blocked.

### Splitter rules

- **Empty numbered start.** A numbered start with no text of its own (the number, then the next number, or a heading) is not a unit. This is what your gold's seq numbering does: the five empty Humaydi starts are exactly why seq drifts by +1 to +5 after 351.
- **Repeated number.** A start that repeats an earlier number is a continuation fragment of that hadith. The edition numbers the parts of one long hadith with the same number.
  - It keeps its own seq, as in your gold, with chains=[].
  - The note gives the number it repeats and any partial route of its own. Example: H474 «٤٦٢ - قال وسمعت إسماعيل بن رجاء …» notes the route إسماعيل بن رجاء > أوس بن ضمعج > أبو مسعود.
  - Exception: a repeated number that opens with the full recension frame is parsed as a unit, with a note. This applies to H1363 (١٢٤٢ – «حدثنا الحميدي …») and T2807 («م حدثنا أبو داود …»).
- **Misprinted number.** Tayalisi prints ٥٧٤ between ٤٧٤ and ٤٧٦. It is flagged as a misprint, and the units after it stay in sequence.
- **Trap at splitter seq 10.** Aside on your trap note: the «٧ - قال: ولا تقاطعوا …» fragment repeats number 7. Its words are the end of Abu Bakr's sermon in H7 (compare Tayalisi #5), not of the eid narration in H8.

### F1-specific readings (`F1_EXT`, off for the Item-6 books)

1. **Participant subject.** A subject whose clause has the Prophet as its object is a participant: «أن عمر بن الخطاب استأذن النبي ﷺ …» (your T10). This is added alongside the round-12 vocative test.
2. **Kinsman who transmits.** A kinsman who goes on to transmit is a link: «أن أباه كتب إليه … فإني سمعت رسول الله ﷺ» (your T900). Otherwise the round-12 kin block stands.
3. **Dialogue route inside the terminal's speech** (rule c). Before any mention of the Prophet:
   - «قال الشعبي: ثنا أبو بردة …» (your H800);
   - «قال لي عمرو بن مرة: حدثني أبو وائل …»;
   - «قال: قال جابر بن عبد الله: «نهى رسول الله ﷺ …»».
   Three things are rejected as speakers:
   - the addressee («قال لابن عباس»);
   - a narrator already in the chain, where the phrase only gives his wording («قال عمرو: …»);
   - the author («قال أبو بكر الحميدي»).
4. **Text repairs.**
   - Abbreviations: ثني = حدثني; أبنا/أنبا = أنبأنا; «حدثنا: حماد» → «حدثنا حماد».
   - «وزعم X عن …» is a frame.
   - «كلاهما سمعا X» → «كلاهما عن X».
   - Inverted «قال X: (قال:) سمعت …» and «قال X، عن …» → X is the next link (your H500, H600).
   - «سمع X، عن Y» continues the chain (your T300).
   - Sufyan's asides are dropped: «أولا قبل أن نلقى الزهري», «غير مرة هذا الحديث», «وهو على منبر حمص», «مرة واحدة», «وليس معي ولا معه أحد», «حديثا أعجبني».
   - A «» quotation mark opened before an audition frame or an أنّ clause is ignored (your T5).
   - In an undashed doubt («عقبة بن خالد أو خالد بن عقبة») the first form is kept. A dashed doubt is kept whole, as in your T1 («أسماء - أو أبي أسماء - الفزاري»).
   - «أتيت بـ» means "brought", not an encounter: «أتيت بمائة دينار», your H14.
   - A common word followed by «بن» starts a name: «سكن بن المغيرة».
5. **Name forms from your golds.**
   - «أم المؤمنين عائشة» → عائشة.
   - A kunya after a full nasab is dropped: «سفيان بن عيينة أبو محمد» → سفيان بن عيينة.
   - «رجلا من حمير» after a name is dropped.
   - «امرأته فاطمة بنت المنذر» → فاطمة بنت المنذر.
   - Anonymous أنّ-subjects are not links: إمام، مجذوم، قتلى، قتيل، العزل، أجير، شجرة.

**Item-6 impact.** The shared core gained these hooks with `F1_EXT` defaulting to off, and «شجرة» was added to the guard's non-person list. I re-ran the four Item-6 books (guard on; Ibn Hibban both splits): the output is byte-identical to the installed round-13b parsers. Nothing needs reinstalling.

## The 13 dev differences: contested with the text

| unit | gold | parser | why |
|---|---|---|---|
| T1, T2, H1, H4 | chain ends at علي; an_subject {أبو بكر, athar_source, appended: true} | chain ends at علي; an_subject null | (1) أبو بكر is not an أنّ-subject. He transmits inside Ali's speech: «قال علي: وحدثني أبو بكر، وصدق أبو بكر …», «فحدثني أبو بكر». (2) Under the round-13 contract, appended: true means he is the chain's terminal, but your chain stops at Ali. Pick one: chain → أبو بكر (a round-11 speech link; the scan doesn't reach him because Ali mentions the Prophet first), or chain at Ali with no an_subject. |
| H5 | «جده أبو سعيد المقبري»; an_subject أبو بكر as above | «أبو سعيد المقبري»; null | Same an_subject point. The name is the Item-6 kin + name convention (the kin word is dropped). |
| T11 | no an_subject | {عمر, participant, appended: false} | Same shape as your T10, which is participant: «عن أبيه، أن عمر، قال: يا رسول الله» is the round-12 vocative block. |
| H3 | chain ends at قيس بن أبي حازم; no an_subject | … قيس بن أبي حازم > أبو بكر الصديق; athar_source | Rule (a): «أن أبا بكر الصديق قام … ثم قال: … وإنا سمعنا رسول الله ﷺ يقول». Abu Bakr is the speaker transmitting from the Prophet, and Humaydi files the unit under «أحاديث أبي بكر». |
| H100 | chain to عبد الله بن مسعود; no an_subject | same chain; {عبد الله بن مسعود, athar_source, appended: true} | «أن عبد الله بن مسعود سجد سجدتي السهو …» is an ordinary rule-(a) append. Your confirmed reading 1 says these carry athar_source. |
| H1000 | … ابن أكيمة الليثي > **سعيد بن المسيب** > أبو هريرة | … ابن أكيمة الليثي > أبو هريرة | «سمعت ابن أكيمة الليثي يحدث سعيد بن المسيب، قال: سمعت أبا هريرة». Sa'id is the object of يحدث, the man being told. He is not a link: al-Zuhri heard Ibn Ukayma telling Sa'id. This is the well-known Ibn Ukayma ← Abu Hurayra hadith («ما لي أنازع القرآن»). |
| T900 | terminal «أباه»; no an_subject | terminal «أبيه»; {أبيه, kin_anon, appended: true} | We agree the father is a link. The form follows the Item-6 kin convention (genitive, as in «عن أبيه»; your H800 and H900 also use «أبيه»). The field records the kin subject so A2 sees it. |
| T600 | «أسلم أبو عمران التجيبي» | «… التجيبي مولى تجيب» | Name form: the installed terminal trim keeps «مولى X» descriptors. Item 6 accepted name-form variants as-is. |
| H1200, H1300 | section "" | «بَابُ الْبُيُوعِ», «بَابُ الْجِهَادِ» | Item-6 section convention (the last unnumbered باب line). Humaydi has five باب headings. Say if F1 sections should stay empty. |

## Known residuals

These are not in the dev set:

- **T1165** «عن طلحة بن عمرو وجرير بن حازم، فأما طلحة فقال: أخبرني …»: only Talha's opening survives; the routes split later in the text.
- **Sufyan's glosses** that restate a route («قال سفيان: ثم لقيت عبد العزيز بن رفيع فحدثنيه …», H406 and similar) get chains=[].
- **Unnamed narrators** are kept as the text gives them: «جدتاي», «أعلمهم», «فلان», «صاحب هذه الدار», «رجال من أصحاب النبي».
- **Back-reference units** («وبإسناده», «وبه», «وعن X»; «وسمعت رسول الله» continuing the previous Companion's narration) get chains=[], as in Item 6. They are not spliced onto the previous isnad.
