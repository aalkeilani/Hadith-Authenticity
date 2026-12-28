# Decision 138: the reader of the Six Books and the Musnad, binder e21

Status: **adopted** (review 154: scope and rules approved; its five reader faults and the errors in this record are fixed below). Scores are evidence-weighted estimates, not rulings.

## What was wrong

Decision 135 (binder e20) left two kinds of fault in the chains of the Six Books and the Musnad. About 300 chains still ended before their last man, and routes without a clear mark ح were read as one long chain,
or the second route was not read at all. An audit against the printed text and the Qaf library (after decision 137) gave the list this round works from.

## What changed

Only `extract_all_chains` in `engine/fusion_v49e21.py`. Binding, scoring, narrator table, graph, fits and constants are those of e20. No score, grade or golden label is read.

- **A. Words.** Verbs and marks the reader did not know («أنبأني», «حدثتها», «أخبرتها», «أنه: سمع», «أن عثمان قال له:»), and a title after the blessing: «أن عائشة ﵂ زوج النبي ﷺ أخبرته». A verb after a name («يخطب», «يزعم») is no part of the name.
- **B. Second routes without ح.** «. وحدثني محمد بن مقاتل، قال: أخبرني عبد الله …» opens a route when the man opens at least two units of the Six Books or the Musnad; the staged texts are counted, nothing else. «. قال: وأخبرنا X» does so only
  when X has a full name, or when both routes name the same teacher: in Ahmad 342 («حدثنا عبد الرزاق. قال: وأخبرني هشيم») it is ʿAbd al-Razzaq who speaks.
- **C. The marks** «ح:», «ح.», «(ح):» of the printed Nasai, and «ح وحجاج، عن ابن جريج».
- **D. Asides.** «عن قتادة - وقال أبو نعيم: عن قتادة - عن أنس» no longer puts one man in twice.
- **E. Ends.** Words that open the story («عن الطاعون», «سمعت أذناي») are no narrators.
- **F. Joining at ح.** A route before ح is completed where its last two men stand together in the later route; e20 took any man of that name. The case of a kunya and a remark after a name no longer prevent the match, and Ibn Shihab is al-Zuhri.
- **G. Questions.** «سمعت عمر بن عبد العزيز يسأل السائب … قال: سمعت العلاء»: the man asked is the source. «قرأت على عبد الرحمن: مالك» is two men.

## Units changed

| | longer | more routes | shorter | same length | first chain | fewer routes |
|---|---:|---:|---:|---:|---:|---:|
| Bukhari | 43 | 31 | 14 | 23 | 5 | 0 |
| Muslim | 28 | 7 | 13 | 33 | 3 | 0 |
| Abu Dawud | 25 | 12 | 34 | 54 | 8 | 4 |
| Tirmidhi | 12 | 0 | 3 | 10 | 1 | 0 |
| Nasai | 24 | 127 | 8 | 22 | 15 | 3 |
| Ibn Maja | 14 | 1 | 4 | 8 | 0 | 1 |
| Ahmad | 271 | 106 | 59 | 169 | 36 | 15 |

1,246 in all. (Ten units of the last column have no chain left; what they had was false, such as «سفيان > عمرو > أذناي».) I read all of them against their text.
Reading the first build found the last faults of F and B and the title after the blessing; the stack was then built twice more, and once more after review 154. All figures are of the last build.

## Checks

- **Blind sample** (seed 1380, before those last fixes): 70 units drawn from all had no wrong name, a few stop one man short as before. Of 70 drawn from the changed units, 69 are right. Ahmad 24047 holds ʿAʾisha twice (a misprint in the text), as before.
- **Qaf library:** four new chains (Bukhari 3924, Ahmad 23918 and 21546, Nasai 255) agree with other editions and commentaries.
- **Auditor** (`round-151/audit_chains.py`; it shares no pattern with the reader). Chains that end early: Bukhari 77 → 61, Muslim 48 → 44, Abu Dawud 57 → 47, Tirmidhi 19 → 15, Nasai 43 → 32, Ibn Maja 22 → 14, Ahmad 274 → 227.
  Many of what is left are asides or story. Of 200 spoiled chains it catches 191 to 199 of each kind in the Six Books, 186 to 199 in Ahmad.
- **Frozen benchmarks:** binder golden no difference (29 pass, 1 fail, 20 not located, with either binder); ʿIlal cases the same bytes (`C3DB8C03B2EF3D4E`); Mode A 39/73/52 at the frozen setting, 42/75/52 at the best of its grid; Mode B 51 of 88; Daraqutni 79 of 92. Tirmidhi blind: n 2,286 → 2,292, rho 0.287 → 0.285 fused,
  0.288 → 0.286 single, AUC 0.709 → 0.709.

## Scores

| | scored | gained / lost | median | up / down | moves above 0.15 | below best single chain | a chain ends at a Companion |
|---|---|---|---|---|---:|---|---|
| Bukhari | 6,373 → 6,407 | +36 / −2 | 0.282 → 0.282 | 32 / 29 | 20 | 2 → 3 | 80.0% → 80.3% |
| Muslim | 4,860 → 4,886 | +29 / −3 | 0.289 → 0.289 | 10 / 21 | 8 | 17 → 10 | 78.2% → 78.4% |
| Abu Dawud | 4,084 → 4,119 | +38 / −3 | 0.242 → 0.242 | 41 / 15 | 19 | 5 → 2 | 72.5% → 72.6% |
| Tirmidhi | 3,641 → 3,652 | +11 / 0 | 0.213 → 0.213 | 1 / 9 | 1 | 0 → 0 | 81.5% → 81.6% |
| Nasai | 4,825 → 4,857 | +44 / −12 | 0.220 → 0.219 | 51 / 68 | 47 | 2 → 6 | 74.4% → 76.3% |
| Ibn Maja | 3,739 → 3,751 | +13 / −1 | 0.205 → 0.204 | 3 / 6 | 4 | 2 → 1 | 84.1% → 84.2% |
| Ahmad | 22,030 → 22,170 | +154 / −14 | 0.284 → 0.284 | 157 / 164 | 120 | 9 → 4 | 78.8% → 79.1% |
| all | 49,552 → 49,842 | +325 / −35 | | 295 / 312 | 219 | 37 → 26 | |

I read all 219 large moves and all losses. Scores fall where a chain that stopped early now runs to its end; they rise where a glued chain is now two.

- **A2 labels:** 73,605 → 73,662 rows. MARFU_MUSNAD 51,974 → 52,382, MARFU_HUKMAN 715 → 722, MARFU_MURSAL 420 → 422, MAWQUF 1,583 → 1,598, MAQTU 1,083 → 1,086, UNRESOLVED 17,830 → 17,452.
- **Clusters `stem19`:** 6,797 → 6,848; fused 5,798 → 5,856; below their best single chain 5 → 4. Pairs 24,160 → 24,513 (+443 / −90); a Bukhari with a Muslim unit 512 → 521, none lost.
- **Item D:** 63,495 rows (was 63,205), `gate_bad` 0. **Item G:** 7,557 rows, 0 NaN, 0 inverted, 0 of zero width (was 2); median width 0.108, p90 0.171.
- **Item-6 books:** the same bytes (`0100168FF7E75830`).

## Regressions and limits

- **35 scores are lost.** Mostly the chain now reaches its true end and the last man cannot be bound («جدته», «رجل»), where a cut chain carried the score before. Ten units had only a false chain and now have none: Ahmad 12992, 12993, 14086, 21053 and 26751
  lose a score with it; Nasai 1880 and Ahmad 10766, 14134, 15076, 19398 had no score before either.
- **Seven labels fall from MARFU_MUSNAD to UNRESOLVED** (Ahmad 16354, 16925, 20629, 27463; Muslim 2; Nasai 176; Abu Dawud 996) **and one to MARFU_MURSAL** (Ahmad 19082). In 19082 a cleaner name shifts the binding of the last man. In Abu Dawud 996 the chain is
  right, but the text prints «عن عبد الله» twice, and the label rule takes the second for one more man; the binder still takes this ʿAbd Allah for Ibn ʿUmar, as e20 did, where Ibn Masʿud is meant. In the others the chain is right or better, and the label rule does not find
  the way from its last man to the Prophet.
- **Tirmidhi blind falls by 0.002.** Six more units are counted. I changed nothing because of it.
- **Not read:** «قال: قال عبد الله:» after a finished chain leaves out the Companion in about 690 units (Ahmad 317, Bukhari 89, Nasai 87, Muslim 65, Abu Dawud 64, Tirmidhi 39, Ibn Maja 31). It needs a ruling and measurement of its own.
- **Still wrong:** Nasai 3284 (Zaynab, daughter of Umm Salama, is not bound), 1165, 1880, 3684; Bukhari 2258, 6117; Abu Dawud 2655, 4503; Ahmad 15434, 20479, 22441; four units that name one man twice side by side (Ahmad 600, 24047; Bukhari 2745;
  Abu Dawud 3164); three with a remark read as a man (Ahmad 14214, 18300; Bukhari 7277); Muslim 312, whose third route loses Bishr b. al-Hakam at its start.
- **Two older faults of the binding, for the next round.** Bukhari's teacher «إسماعيل» before Malik is Ibn Abi Uways (uid 463), but 127 chains bind him to Ibn ʿUlayya (423), who died before Bukhari was born. And the reviewer found that the Pass-1 posteriors
  are looked up by the first 20 letters of the header, so that by the reviewer's count 165 rows get the posterior of another man. I have not measured that count myself yet.

## Review 154

Antigravity read 80 changed and 100 unchanged units with seeds of its own, every unit in which rule B fires (156), and all losses; ran the acceptance goldens (A2 exact 63 of 83, binder golden without a difference) and the frozen benchmarks; and compared all hashes. Rule B is sound: it counts
only the openers of the printed books, and none of the 156 is a narrator inside a text taken for a teacher. It found:

| finding | done |
|---|---|
| «- وهو ابن قيس -» after a name was cut at «وهو», so the man was lost or misbound in nine units (Nasai 96, 160, 1443, 2139, 3001, 3859; Tirmidhi 2401; Ahmad 14538, 20877) | the words stay when they say who he is |
| rule B ran into the next hadith where a unit holds more than its own text (Ahmad 1147, 1284, 17970; Bukhari 2253) | it stops at the printed number |
| «وقرأت على عبد الرحمن: مالك» after a full stop (Ahmad 10310) became a name | read as a route |
| an aside left «عن عبد الله، عن عبد الله» (Abu Dawud 996) | named once |
| Muʿawiya, who only asks for the hadith, stood in the chain (Ahmad 15670) | an order to tell it on names no source |
| this record: two labels called right that were not, three of seven doubled names that are none, the ten units without a chain | corrected |

Its remedy for the first would have left «البراء - وهو غير كذوب -» unbound. Such praise is now cut, also in brackets, which binds al-Baraʾ in eight units where neither e20 nor the reviewed version did (Bukhari 697, 820; Muslim 197, 198; Abu Dawud 620; Tirmidhi 280; Ahmad 18511, 18657) and Abu Hurayra in one (Ahmad 7834);
and «عن عمه - وهو عبد الله بن زيد -» is read as the man named (Nasai 160, Ahmad 20877). One score of the reviewed build goes again, Ibn Maja 3236, which had none in e20. I read all 29 units these fixes change.

## Files

`collaboration/claude_inbox/round-154/build_138.py` rebuilds the nine canonical files, `measure_138.py` gives the figures above. New versions, changed only in the names of their inputs and outputs: `musnad_fusion16`, `item6_fusion12`, `a2_run12`, `cluster_stem19`,
`cluster_fuse27`, `itemD_build14`, `itemG_mc14`, `itemG_calibrate14`. The files replaced are in `data/artifacts/canonical_pre154/`.
