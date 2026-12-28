# Decision 137: two routes printed as one line are split

Status: **proposed for review 153**. Scores are evidence-weighted estimates, not rulings.

## What was wrong

The books often join two routes of a hadith without the mark ح: «سفيان، عن أبي الزناد، عن الأعرج، عن أبي هريرة، وابن عجلان، عن أبيه، عن أبي هريرة». Here Sufyan has it from Abu al-Zinad and from Ibn ʿAjlan. The four
Item-6 parsers read one long chain, or put Ibn ʿAjlan beside Abu Hurayra. A chain then holds links that never existed, and a man stands in it twice. Decision 136 counted 96 such units and left them for a round of their own.

I read all 96. About half are real namesakes (Hajjaj from Hammad from Hajjaj; Makhul of Beirut and Makhul al-Shami) and must stay. The rest had these causes: «و<man>، عن» after a finished route;
«أن مالكا حدثه، وحدثنا أبو موسى»; «جميعا عن X» after a route that already ends with X; «وقال الآخران: عن X»; «ناه» or «ثناه» in the middle; a text printed twice.

## What changed

`engine/parse_{muwatta,darimi,ibn_khuzayma,ibn_hibban}.py`, in the part the four share, which is the same text in all of them. Narrator table, graph, fits, binder and constants are untouched.

- **The book is read three times** (`read_twice`). The first two readings only count, inside this one book: who stands behind whom, who ends chains, who opens them. The third reading uses the counts. No score, grade or golden label is read.
- **`split_routes`**: a man after «و» opens a second route when he was named before, or the man beside him comes again or ends chains, or when the book shows him with an earlier man of the chain and not with the one before him,
  and only him with the man that follows.
- **The teacher of the second route** is the man of the chain the book shows before him, at a place where only one man stands. **If the book shows none, the second route is left out**, and is not guessed.
- **`complete`, `unfold`, `new_teacher`**: partial routes get their common end; a text printed twice is read once; «وحدثنا <teacher of the author>» opens a new route.
- **Small faults of review 152**: the author's own remark is no narrator (Darimi 872); «سمعت رجلا» names nobody (Ibn Hibban 746); «حدثنا:» (Darimi 919); a second teacher behind a remark of place (Ibn Hibban 2570, Ibn Khuzayma 1533, 1871);
  a nisba read twice (Ibn Khuzayma 325); the chain of Ibn Khuzayma 1864.

## Units

| | shorter | longer | other | text changed | a man twice, not neighbours, before and after |
|---|---:|---:|---:|---:|---:|
| Muwatta | 1 | 0 | 0 | 0 | 0, 0 |
| Darimi | 9 | 1 | 0 | 0 | 10, 6 |
| Ibn Khuzayma | 44 | 0 | 15 | 0 | 25, 2 |
| Ibn Hibban | 28 | 0 | 4 | 0 | 18, 4 |

No unit is added or removed; CR/LF and LF input give the same units. I read all 102 changed units against their text, and the 12 that still hold a man twice: they are all namesakes. (The last column leaves out kin words such
as «أبيه … أبيه» and two namesakes side by side, such as Khalid from Khalid; the 96 of decision 136 were counted differently.)

Development golden: 95 of 100, the same five misses as in decision 136.

## Checks from outside the parser

**Planted joins** (`round-153/plant_routes.py`). It takes two real single-route hadiths of a book that share their first men, prints them as one line the way the books do, removes this one witness from the counts, and lets the parser read it.

| 600 joins, 150 a book | both routes right | second left out | wrong chain |
|---|---:|---:|---:|
| seed 15301, before the last rule | 380 | 109 | 111 |
| seed 15301, after | 439 | 109 | 52 |
| seed 777, not looked at while the rule was written | 457 (76%) | 87 (15%) | 56 (9%) |

The test is made from this book's own hadiths, so it flatters the counts a little. The wrong ones are mostly a man who stands beside the last man of the first route without any witness.

**Qaf library.** Two split chains were compared with other editions and works: Ibn Khuzayma 342 and 684 agree man by man. (For 684, *Fadl al-Rahim al-Wadud* prints the second route with its own «وعن الأعمش», and Ibn Maja 897 with a ح.)

## Scores

| | scored | gained / lost | up / down | moves above 0.15, up / down | below its best single chain |
|---|---|---|---|---|---|
| Muwatta | 1,400 → 1,401 | +1 / 0 | 0 / 0 | 0 / 0 | 0 → 0 |
| Darimi | 3,191 → 3,191 | 0 / 0 | 9 / 1 | 7 / 1 | 1 → 0 |
| Ibn Khuzayma | 2,518 → 2,524 | +6 / 0 | 39 / 9 | 23 / 0 | 6 → 2 |
| Ibn Hibban | 6,534 → 6,537 | +3 / 0 | 23 / 2 | 5 / 0 | 2 → 0 |
| all four | 13,643 → 13,653 | +10 / 0 | 71 / 12 | 35 / 1 | 9 → 2 |

No score moves in a unit whose chains did not change. Scores rise because a joined chain was scored through links that do not exist; a rise by itself is no proof of a right split, so every unit in the last four columns was read against its text.
Ibn Khuzayma 342 is back at 0.620 (0.089 in decision 136). The one large fall is Darimi 919 (0.565 to 0.191): its chain used to stop after two men and is now read to Saʿid b. Jubayr. Medians move by at most 0.001.

- **A2 labels:** 73,605 rows as before. MARFU_MUSNAD 51,974 → 51,973; UNRESOLVED 17,832 → 17,831; MAQTU 1,081 → 1,083; the rest unchanged. Thirteen labels move. Six fall from MARFU_MUSNAD to UNRESOLVED (Ibn Khuzayma 1467, 1561; Ibn Hibban 1018,
  4317, 4338, 4924): units whose second route is left out, so that the text after the last man no longer leads straight to the Prophet. That is a loss.
- **Clusters `stem18`:** 6,793 → 6,797; 5,798 fused (was 5,794), 5 below their best single chain (was 5, no new one). Pairs with an Item-6 book 6,663 → 6,686 (+23 / 0).
- **Item D:** 63,205 rows (was 63,195), `gate_bad` 0. **Item G:** 7,569 rows, 0 NaN, 0 inverted, median width 0.108, p90 0.171, Tirmidhi AUC 0.709 fused, 0.710 median. Two intervals have zero width (was 0), Darimi 779 and 971:
  their scores did not change, but the sample is drawn anew for each stack and now holds them. Three Darimi units have this same score, 0.393, in both stacks; Darimi 193 is one, a chain of two men (Abu al-Mughira from al-Awzaʿi).
- **Six Books and Musnad:** not rebuilt and byte-identical (`A020BB9DFA882754`, `5FD1F4C3A40057F3`). The Daraqutni and 'Ilal figures and the Taqrib correlation read only those files and the untouched fit, so they cannot move; they were not run again.

## Regressions and limits

- **Second routes left out.** Where the book itself never shows the second route's teacher, it is dropped: Ibn Hibban 307, 1018, 2777, 2929, 4317, 4338, 4924, 5075; Ibn Khuzayma 223, 1467, 1561, 1765. The first route is right in all of them. Before,
  the units held a false chain. In `audit_routes.py` this shows as more men skipped (below).
- **Still joined.** Darimi 1034 («عن عطاء، وحماد، عن إبراهيم، وسعيد بن جبير») and 3050 («عن الحسن، ومحمد بن سالم، عن الشعبي»): too little in the book to show the break. Darimi 1117 («مغيرة، عن إبراهيم، ويونس، عن الحسن، وعبد الملك، عن عطاء», three routes) is split once and should be split twice. The first two were found by a search for silent joins, in which no man comes twice; there may be a few more.
- **Not fixed:** the second teacher of Ibn Hibban 6307 and 6387 («بالبصرة، وعمر بن محمد … بالصغد، قالا»); the misprint of 5277; 3489; the call to prayer counted as naming the Prophet (Ibn Khuzayma 1864); Companions who speak after a scene.
- **The Six Books and the Musnad have the same fault**, seldom: a man twice and not side by side in 7 units of Bukhari, 2 of Nasai, 2 of Tirmidhi, 1 of Abu Dawud, 1 of Ibn Maja, 23 of Ahmad, namesakes included. They are read by the binder, not by these parsers, and wait for its next version.

## Auditors of decision 136, before and after

| | Muwatta | Darimi | Ibn Khuzayma | Ibn Hibban |
|---|---|---|---|---|
| `audit_routes.py`: chains that stop early | 15, 15 | 12, 12 | 18, 18 | 36, 36 |
| the same: men skipped | 3, 3 | 8, 8 | 42, 48 | 30, 36 |
| the same: men nobody introduces | 16, 16 | 26, 25 | 30, 28 | 66, 66 |
| `audit_ends.py`: end before a remark | 3, 3 | 40, 40 | 74, 75 | 44, 44 |

The 12 more skipped men are the 12 second routes left out.

## Files

`collaboration/claude_inbox/round-153/build_137.py` rebuilds the seven canonical files, `round-151/make_units.py` the unit files in `data/artifacts/routes_137/`, `round-153/measure_137.py` the figures above. New script versions,
changed only in the names of their inputs and outputs: `item6_fusion11`, `a2_run11`, `cluster_stem18`, `cluster_fuse26`, `itemD_build13`, `itemG_mc13`, `itemG_calibrate13`. The files replaced are in `data/artifacts/canonical_pre153/`.
