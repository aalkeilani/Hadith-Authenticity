# Handoff notes for a new session (written 2026-12-23)

Read `automation/RUNBOOK.md` and `automation/TASKS.md` first; they are the
source of truth. This file holds what they do not say.

## State

- Branch `claude/eloquent-fermi-z300ek`. Push only there. Never main, never a
  pull request, never force-push.
- Done: Track K (K1a–K10), A0–A30, B1–B6, C1, C2. R1–R17, C3, C4, B7–B45, D1–D6 done. Next: B47, B46, B48, then D7.
- Owner decisions on record: Bukhari first (2026-12-11); re-cut the other
  Six Books before the rest of the queue (2026-12-23).
- Everything from Track K and Track R is a proposal for Pax to adopt or
  reject. Nothing canonical has been changed by any run.

## Working facts

- The local checkout is sparse and blob-less. Use `git add --sparse` for
  paths outside it (for example `.github/`). `git ls-tree --long` times out;
  use `--name-only`.
- Raw texts: `git show HEAD:data/artifacts/<book>.txt > <scratch>`
  (bukhari, muslim, abudawud, tirmidhi, nasai, ibnmajah and the Shamela
  biography works). Scratch files do not survive a new session.
- Env vars the Bukhari tools read: `BUKHARI_TEXT`, `RAW_LISTS`, `WORK`,
  `K7_DIR`, `TEXT_DIR`. `tools/bukhari/rescore.py` documents the WORK folder
  (canonical inputs plus `tadlis_tiers_e4_flat.json`,
  `itemA_stub_audit.json`); it imports `engine/fusion_v49e11.py` read-only
  with an expit shim because scipy is not installed.
- Narrator uid = row index in `tahdhib_merged_v49ks.jsonl` (11,047 rows;
  backbone below 9831, synthesis from 9831; the 1,172 class-(b) syntheses
  start at 9875).
- Engine chain-use rule and the meaning of "bottleneck": see
  `docs/proposals/unscored_units_census.md` and
  `docs/proposals/bottleneck_position_audit.md`.
- Tests: `python3 explorer/build_index.py` then
  `python3 -m unittest discover -s tests` (547 tests; about 3 minutes in one go, or a minute and a half with one process per file and per class of
  `tests/test_explorer.py`, 5 at a time with `PYTHONPATH=tests`, after the export; keep the `test_a2*` files one after another). GitHub Actions runs
  them on every push (`.github/workflows/tests.yml`).
- One test requires the Arabic tables (`AR_UI` … `UI_LANG`) to be identical
  in `explorer/static/app.js` and `explorer/web/app.js`.
- Hosted Explorer: artifact slug `d3cd76ce-419c-459f-bdf1-d6f31d8b4670`
  ("Hadith Explorer"), private to the owner. After a UI change run
  `python3 explorer/export_static.py`, then update it with the
  claude-artifacts tools (`guide` topic pages, `list_files`, `get_artifact`
  for the base version, `publish_files` with only the changed files). Data
  total is 62.83 MB; the limit is 64 MiB (67.11 MB), so about 4.1 MB is left (`app.js` and the other page files included, A30). `texts_`, `verdicts.json` and `cand_bukhari.json` are packed (`explorer/table_pack.py`, A25): read them with its `unpack_` functions, never as plain rows. Easy to gain next: the units files repeat the score in up to three columns. A
  corrected-text panel for another book must be packed (explorer/recut_panel.py `pack_book`): `PACKED` where the stored text is the
  proposal's old text (R12), `NUMBERED` where it is only the matn (R17).
  `narrators.json`, `meta.json` and `index.html` differ slightly between the
  hosted copy and an export made here; R7 and R8 did not overwrite them
  (`narrators.json` matches again). Publish `app.js` with LF line endings.
  **R8, R10, B8, B9, R12, R15, R16, R17, A10, A11, A12, A13, A14, A15, A16, A17, A18, A19, A20, A21, A22, A23, A24, A25, A26, A27, B12, B13, B15, B17, B18, B22, B23, B27, B28, B31, B32, A28, A29, B36, B37, B38, B39, B44, B40, B41, A30, B42, B43 and B45 are not in the hosted copy (still R7, version 1798079346-7484):** the scheduled
  session may not attach files from the job folder until the owner approves it. To publish:
  `app.js` and `narrators.json` (together, B8), `clusters_prop.json` (new, R10), `wrong_links.json` (new, A10 to A13, B12, B13, B15, B17, B18, B22, B23, B27, B28, B31, B32, A28, B37, B38, B39, B44, B40, B42, B43 and B45; only with the new `app.js`), `recut_ibn_hibban.json` (new, R12), `recut_ahmad.json` (new, R15), `chapters.json`, `recut_darimi.json`, `recut_ibn_khuzayma.json` and `recut_muwatta.json` (new, R16), `short_chains.json` (new, A14; only with the new `app.js`), `middle_names.json` (new, A21; the same), `misread.json` (new, A23, A24, A26, A27, A29, B36 and B41; the same), `other_men.json` (new, A26; the same), `critic_names.json` (new, A30; the same), `row_notes.json` (new, B22; the same), `style.css` (R16, A10, A14, A15, A16, A17, A20, A21, A23, B22, A30), `recut_` muslim, abudawud, tirmidhi, nasai, ibnmajah (R17; only with the new `app.js`), `verdicts.json`, `cand_bukhari.json` and all eleven `texts_` files (A25; only with the new `app.js`: the old one shows «0» for a section and no verdicts).
- Screenshots: Playwright is pre-installed (`require('playwright')`). Do not
  commit screenshots.
- Arabic page: `ltrNumbers` in both `app.js` files keeps every signed number, percentage, range or fraction left to right (A17). It works on one text node, so a value split over two
  elements needs its own `<bdi dir="ltr">`. Do not judge the order of digits from a screenshot: measure it with a `Range` per character.
- Translation goes by text node: a sentence broken by a `<b>` needs one `AR_UI` entry per piece, word for word. After changing an English sentence change its key too, or it falls back to English;
  `tests/test_arabic_help.py` catches this for `viewAbout`, which is identical in both builds (A18). `inEnglishParagraph` keeps a label English where its paragraph has no translation.
  Tooltips, placeholders and the graph's labels go through `translateAttrs` and `trTip` (A19): a new tooltip needs an `AR_UI` or `AR_RX` entry, and `tests/test_arabic_sentences.py` fails without one.
  Full book names stand in `BOOK_FULL`. Our own words inside an Arabic text box need the class `ui` to be translated.
- The engine's codes (readings, scope, source of a link) get their words from `READING`, `SCOPE` and `PROV` in both `app.js` files (A20). A new code needs a line there and its `AR_UI` entries;
  `tests/test_plain_codes.py` fails when the exported data hold a code that is not listed. The evidence cards still carry the codes.
- Commit messages carry no model name.

## Known pitfalls

- All ten `recut_<book>.json` files point into `texts_<book>.json` by word, and `chapters.json` by character (R12, R15, R16, R17). Publish each pair from the same export. Ahmad's proposal keeps «ؤ» and «ئ», the others do not (`FORM`). The word
  folding exists twice, in `recut_panel.py` and `explorer/web/app.js`; a test compares them and needs Node.
- Unattended runs could not start a preview server in R12. In A10 they could: start `explorer/serve.py --port N` and `python -m http.server` on
  `explorer/web` as background commands, then open both in the built-in browser. The panel code can also be run with Node on the exported data.
- `wrong_links.json` counts cards through the chains in `units_<book>.json` (A10): publish them from the same export.
- Before looking at a page, check that the port is yours: another session's demo may already answer on it, and `serve.py` starts without an error all the same (A14, port 8791). `Get-NetTCPConnection -LocalPort N` names the owner.
- B10's `likely` row can be a client, descendant or namesake of the man. `opens_with` in `explorer/wrong_panel.py` holds those back (A10). Never use it on B11's
  rows: they are filtered already, and «الزهري» does not open his entry (A11).
- A2 classifier: the dev sample has no unit of the classes the verdict listed. Compare all four books before and after any
  change (`tools/a2/run_a2.py`) and read the changed units (D2). Ibn Hibban's stored bodies often stop early or continue
  with another hadith: take `body_new` from docs/proposals/ibn_hibban/ (R11) by `canonical_pos`.
- The generation (tabaqa) of a table row is at `taqrib.tabaqa`; there is no `tabaqa` at the top level. D2 missed this and got None for
  everyone (D3). `companion_flag_rows.jsonl` leaves out men judged «not» who have no flag: use `b7_verdicts()` in `tools/a2/run_a2.py`.
- A narrator link can go to the wrong man: in four books 16% of the last links do (D4), mostly to a son or client whose heading contains the
  written name. `name_check` in `collaboration/claude_inbox/round-A2d/a2_classify.py` finds them, except where the wrong man has the same name.
  B10 did this for all links of all books: 20% are wrong. Use the `Table` class in `tools/audits/wrong_bindings.py`, not `name_check` alone:
  it treats «الليث» and «ليث» as one name, reads rows with two headings and cleans the written names of the Six Books and Ahmad.
  `tools/audits/written_names.py` gives the written name behind every stored link (exact, 4 minutes with 12 workers).
  D5 finds some wrong men of the same name: `Links` in `tools/a2/run_a2.py` tells the classifier the links before the last man and whether the
  biographies know him as a teacher (`known_teacher`). That list has gaps: it lacks many pupils of al-Hasan al-Basri, so never use it alone.
- B11 finds more of them (`tools/audits/namesake_bindings.py`): 10,550 links, mostly by-names such as «الزهري». Do not use D5's `too_late` and `namesake`
  to call a link wrong: about a third of what they flag is right. Do not trust `taqrib.tabaqa` or `med_death` blindly either: some rows carry another
  man's (Ibn ʿUmar, row 3482, generation 9). `Judge._generation` there drops the doubtful ones.
- The A2 dev sample cannot show whether MURSAL is right: it stayed at 40 of 40 while about 30 of 40 random MURSAL were wrong (D5). Read
  random units of each label. Unit numbers in the A2 reports are `seq`, not the printed number.
- D6 read every label: MUSNAD is sound, MAQTU was not. Any A2 rule that looks for a Companion's name must refuse «بن» after it («عمر بن عبد العزيز»), «يا» before it
  («يا أبا بكر» is said to Ibn Sirin) and «عليَّ» (`companion_name` in round-A2f). «قال عبد الله» late in a Darimi unit is al-Darimi himself.
- The binder resolves only father and grandfather, and only when the word stands alone. «عمه», «أمه», «أبيها», but also «ابيه و» and «ابيه انه», are looked up as names, 564 links; B10 and B11
  cannot see them (D6, B12, `tools/audits/kin_words.py`, half a minute). The Explorer marks them from `kin_words_units.jsonl` (A12). Do not pipe that tool into
  `Select-Object -First`: PowerShell then stops it early. `kin_word` refuses «امراته» (B10 marks it) and «رجل», «شيخ» (no relatives, B13).
- The binder also looks up words that name nobody: «رجل», «شيخ من أهل المدينة», «ذلك», 747 links (B13, `tools/audits/no_name.py`, seconds once `written_names.jsonl` exists). Its word
  lists are closed on purpose: «حكم», «سواء», «عسل» and «مسكين» look like words but are narrators there. `COULD_BE` holds five links that may be right.
- Phrases that hold a name, and pieces of sentences, were read one by one (B15): the verdicts are in `docs/proposals/phrase_links.tsv`, and `tools/audits/phrase_links.py` stops if the data hold a
  link that is not there. After any change to the earlier audits' files, run it again.
- By-names with «ال» were judged by pair of name and row (B18): `docs/proposals/by_name_links.tsv`, read by `tools/audits/by_name_links.py`, which stops when a pair or a number of links differs. Run it again,
  after `phrase_links.py`, when an earlier audit's file changes. The graph is no proof against such a verdict: it knows the wrong namesake beside the neighbour in 387 of the 866, because it was built from the same names.
  «الأنصاري» is Isḥāq b. Mūsā (390) as Tirmidhī's teacher and Muḥammad b. ʿAbd Allāh (5006) elsewhere. «العمري» stays open on purpose.
- Rows 8140–8330 and 11008–11046 are often entries for an unnamed person, several in one heading («نافع عن امرأة ابن عمر هي صفية»). A link there can be right although the heading opens with another
  man (B15, B17). `docs/proposals/unnamed_entries.tsv` holds the 43 links read; `his_entry` in `tools/audits/unnamed_entries.py` gives the 21 that B10, B11 and B15 leave alone. Run that tool again after any
  change to the binder or the name reader. The opposite mistake, an ordinary name bound to such a row, was judged by pair in B22: `docs/proposals/unnamed_rows.tsv`, read by `tools/audits/unnamed_rows.py` (half a minute), which stops when a pair or a number of links differs.
  Run it after `by_name_links.py` when an earlier audit's file changes, and leave its links out of any later audit. Its kind «self» means: right name, but the row is about people he does not name. The notes without a mark are in `unnamed_rows_notes.jsonl`; `sharedRow` in both `app.js` files must hold the same rows as `SHARED`. 
  One-word given names stand in `docs/proposals/given_names.tsv` (B23), read by `tools/audits/given_names.py`: per name and row, the first rule that fits the men before and after counts. Run it last, after `unnamed_rows.py`. Its `--late` list is a question only: in about half of it the student is the wrong row. «unread» there means not judged.
  B27 added men of the same generation («يحيى», «نافع», «إسماعيل») to that table, and the verdict «name» for «أبيه» bound to a stranger. A collector's first bare name depends on the book: «يحيى» is al-Qaṭṭān for Aḥmad, but open for Bukhari.
  B32 added «سفيان» and «هشام». A bare «سفيان» after an old student (Wakīʿ, Ibn Mahdī, al-Firyābī …) is al-Thawrī (al-Dhahabī, Siyar 7:465–466). Where a chain in Aḥmad opens with him, read the text: sometimes the reader dropped «وكيع وعبد الرحمن». After a change to this table run `famous_links.py` and `two_man_links.py` with --write too: their counts of scores build on it.
  B39 added «علي», «يزيد», «عطاء», «عاصم» and «حجاج». «علي» is a collector's teacher at the start of a chain. Where a name opens a chain in Aḥmad, look for a student in the text first («حدثنا نصر بن باب، عن حجاج»). After a change run `given_names.py`, `famous_links.py`, `two_man_links.py`, `skipped_father.py` and `namesakes_main.py`, in this order, all with --write;
  B44 read the rest of «سفيان» and «هشام» in the text, and the usual rows. The isnad texts of the Six Books and Aḥmad stand by position in `C:\Claude-Jobs\tmp\hadith\b16\bodies.jsonl` ([book, position, text]): quicker than the raw books. «حجاج» at the head of a chain is Ibn al-Minhāl for Bukhari and al-Dārimī, al-Aʿwar for Aḥmad.
  A rule «right» there names the students that were read, so that nothing unread on `main` is judged; keep it so.
  Each tool stops when the one before took a link from its table. Ibn Abī Rabāḥ has two rows, 9811 and 10544; the marks name 9811. Rules by neighbour count on `main` too, those for one link do not.
  Famous Companions stand in `docs/proposals/famous_links.tsv` (B28), read by `tools/audits/famous_links.py`: run it after `given_names.py`. Its `plain` folds every spelling but keeps «ئ» and «ؤ», as the table of
  Companions does; `famous.plain` alone misses «أبو هريرة» in the four books outside the Six and Ahmad. Row 1075 is headed another Hudhayfa but holds Ibn al-Yaman's biography: its links are open, not wrong.
  Links to rows that hold two men stand in `docs/proposals/two_man_links.tsv` (B31), read by `tools/audits/two_man_links.py`: run it last of all, after `famous_links.py`. Its verdict «second» means the other man of the row, who has no usable row of his own: no mark.
  B37 added every pair with two links or more. An empty name in that table stands for «عن X», where the cleaning leaves nothing: such a link needs a line of its own. Row 807 took «أبا نضرة يـ» and 19 more such names (`سمعت أبا نضرة يحدث`, cut in the verb).
  B42 judged all the rest, so every link there has a line. After `merged_biographies.py --write` run `two_man_links.py` and `skipped_father.py` too: B41 had added seven rows with 988 links, and no test said so. «حماد»: read the text for the student, the reader often drops him; Abū al-Rabīʿ, Qutayba, Musaddad and Sulaymān b. Ḥarb mean Ibn Zayd. Do not take a row number from memory: print its heading (8647 is Jābir, Umm Salama is 8477).
  Do not pipe it into `Select-Object -First`: PowerShell stops it before it writes. No row is headed by Jaʿfar al-Ṣādiq. Ḥajjāj b. Muḥammad al-Aʿwar is row 10035: rows from 9831 on often write «ابن» for «بن», so search with both.
  A man who died long before his student nearly always means that the student's row is wrong. The browser-only build has other addresses (`#hadith-ahmad-p178`), so a program that compares the builds must translate them.
  Names that fit only through the grandfather stand in `docs/proposals/skipped_father.tsv` (B38), read by `tools/audits/skipped_father.py`: run it last of all, after `two_man_links.py`. It leaves out every link B31 and B37 judged, so a new line there can take links from this table, and the tool then stops.
  B43 judged all the rest, also the pairs for which no other row has the written father, so every link there has a line now and the tool stops at a new one. The chains of Ibn Ḥibbān, Ibn Khuzayma and al-Dārimī have no text in `bodies.jsonl`: take `body` from `units` in explorer/explorer.db.
  Bukhari's «محمد بن عبد الله» and «محمد بن خالد» are al-Dhuhlī (9452), named after his grandfather: no mark. Before you call such a name wrong, look for the short entry «- خ: محمد بن عبد الله» in the Tahdhib, where al-Mizzī says who is meant.
  Run `namesake_bindings.py --write` always with `--gold dev dev2 --d5`, or its counts are lost.
- The written names behind the chains of `main`: `tools/chain_reader/main_names.py` (B29; about 20 minutes, so start it first and in the background). On the owner's PC the result for commit 3adbc44 is kept as `C:\Claude-Jobs\tmp\hadith\b29\main_names.jsonl`, with the inputs in `stage\`.
  If `main` has moved, change `COMMIT` and use another folder. `famous_main.py` then stops where a count of `famous_main.tsv` no longer fits, and `namesakes_main.py` (B33, half a minute) where one of `namesakes_main.tsv` does.
  Positions on `main` are not those here: compare by printed number and neighbour (`places` there). The rules of `given_names.tsv` count on `main` too, so run `namesakes_main.py --write` after any change to that table or to `by_name_links.tsv`: it also writes
  `namesakes_main_marks.jsonl`, which the Explorer shows under each mark with the date of the commit (A28, `newer_marks` in `explorer/wrong_panel.py`), and `tests/test_wrong_panel.py` fails when a mark is missing there.
  A new file of marks or a new panel must also go into the lists of inputs in `run_demo.ps1` and `run_demo.sh`, or an old index is not rebuilt.
  A one-word name that opens a chain in Aḥmad is his own teacher unless the reader dropped a student: the text's opening settles it.
  B45 judged the small pairs, so every link behind the names of these tables has a verdict on `main` and a new one shows as «not read». Its scripts are in `C:\Claude-Jobs\tmp\hadith\b45`: `sheet.py` prints numbered reading sheets, `verd45.py` holds the verdicts by number, `lines.py` makes the lines, `agree45.py`
  compares them with the earlier audits (do this before the tool runs: it found seven wrong rows). Ismāʿīl b. Jaʿfar is 439 as the man meant (440 is the rest of his entry), al-Mājishūn is 3010, and his heading is misspelt «العزييز». A link that holds two names («حسن وعفان») is judged by the first.
  B40 judged every pair on `main` with eight links or more. Its scripts are in `C:\Claude-Jobs\tmp\hadith\b40`: `ev.py` counts the full names beside the same student and teacher, `txt.py` prints the text round a link, `verd.py` holds the verdicts
  and turns them into lines, `apply.py` checks that no older verdict changed. `judged.pkl` there is the state before B40: delete it first. That count is a question, not a verdict: full names are written where they are unusual, so it misleads for «عطاء» and the two Sufyāns.
  Lines that hold for a student or teacher must fit no link judged by an older table, or they take it over silently.
- `written_names.py` can take 10 minutes when other jobs use the PC. Start it in the background first and read the task meanwhile. On the owner's PC the
  result of 2026-12-27 is kept as `C:\Claude-Jobs\tmp\hadith\written_names.jsonl`; it holds as long as `data/` and `engine/` do not change (sha256 9848053752C6…).
- «جده» is right only behind «أبيه» (B14, `tools/audits/grandfather_links.py`, 10 seconds with `--texts`). Its `HAND` table holds every other case, read by hand; the tool stops if the
  data hold one that is not there. The Explorer marks 22 links from `grandfather_links_units.jsonl` (A13); their likely rows were chosen by hand. Stored chains of the Six Books and Ahmad mostly stop before the end of the isnad: never take the last row for the last man of the text (B16).
- 68% of those chains end too early and 73% of the scored hadiths use one (B16, `tools/audits/short_chains.py`, 20 seconds with `written_names.jsonl`). `follow` there gives the names the text goes on with; `short_chains_units.jsonl` lists them, and the Explorer shows them (A14).
  The word «علي» is also «على»: a list of words that end a name must not refuse it as the first word.
- Only 19% of those chains have no fault of reading (B19, `tools/audits/middle_names.py`, half a minute). 7,132 lack the first man, so never take the first card for the collector's teacher, least of all in Muslim.
  The Explorer shows its marks (A21, `explorer/middle_panel.py`); where a chain has a `run-on`, the names behind its last card stand after the isnad, so do not call that chain short.
  B20's trial reader (`tools/chain_reader/reader.py`) reads the whole isnad; its chains and scores are in `docs/proposals/chain_reader/`, not in the Explorer. `trial.py` takes 5 minutes, 1 with `--cache`
  (kept on the owner's PC as `C:\Claude-Jobs\tmp\hadith\b20\bound.json`; good as long as `data/` and `engine/` do not change). Its held-out chains were looked at once: tune on dev and dev2 only.
  Never trust the row of a last man without a look: ʿAʾisha is never bound to 8417 there, and B10's check does not see it. Take him from `famous_companions.tsv` (B24, `own_row` in `tools/chain_reader/famous.py`, 20 seconds).
  Never score a chain that ends with row 3482 without correcting his death year (224, should be 73): the engine then takes the link for next to impossible. The held-out chains were looked at a second time in B24, for the table only.
  The binder does not cut «،» off heading words (B24; repaired on `main`): that a name does not lead to a row there does not mean the row lacks it.
  B19's rules go by wording; `HAND` holds the places read by eye. A test that needs `engine/` or `collaboration/` must skip without them, or the tests on GitHub fail.
- The stored `bottleneck` is the collector's shaykh in 53,420 of 60,842 scored hadiths only (A22). `LOW_WHY` and `lowPlace` in both `app.js` files choose the wording; do not write «by construction the collector's shaykh» elsewhere.
  In Arabic never call a man «ساقط»: said of a narrator it means that he is rejected. The badge «الاسم الأول ساقط» speaks of the name.
- A row of the narrator table can hold two men: 2,825 of 10,415 entries of the Tahdhib go on with the next man's biography (B26). Before you quote a critic on a man, look at the sentence in its place in the source
  (`later_headings` in `tools/audits/negated_about.py`). `negated_readings_about.tsv` holds the 99 verdicts judged by hand; the Explorer's marks come from it, B21's rows and B25's two files (`explorer/misread_panel.py`, A24), and since A26 from B26's files (`explorer/merged_panel.py`; the page names the other men and links to their rows). A word that is another man's loses its mark «critic»: one mark per word.
  A row's man is the one its header names, not the title of its entry: two titles on one page mixed them up in B26 (A26, `numbered` in `merged_biographies.py`). Run that tool always with `--other-table` (v49kt from `main`), or its count for `main` is lost; then check `merged_biographies_no_verdict.tsv` against it.
  A mark of the kinds «critic», «asker» and «joined» (`byAnother` in both `app.js` files) does not doubt the word, only who said it: never strike it out or count it as misread. Such a list needs `he_says_it_too` (the first critic may say the word as well).
  They come from B30's file since A27, no longer from `other_critic_rows.jsonl`; a word can have such a mark beside another one. The names were corrected in B36; a few can still be wrong.
  B21's 5,227 changed scores include men lowered for words about another man: do not use them as a repair.
- Whose biography a sentence of the Tahdhib stands in: `Book` and `men_of_sentence` in `tools/audits/merged_biographies.py` (B26, 5 seconds to load). Do not trust a row's verdicts, Companion mark or lists of teachers without it: 709 rows hold another man's verdicts.
- The seven other books are misread in the same way, and «واه» is found in «رواه», «لين» in «إلينا» (B25, `tools/audits/negated_books.py`, half a minute). Never take «واه» or «لين» of a verdict from Mizan, Lisan, al-Jarh or al-ʿUqayli without its text.
  Book verdicts have the extractors' own values ([2, 3] for «ثقة»), not the lexicon's ([2, 4]): `right_value` there tells the two apart. `NOT_OF_HIM` holds eight words read by hand.
  Rows with `recovery_source` «taqrib_crossbook_recovery» got every book entry whose name fits, up to 37 rows from one entry: their verdicts are often another man's. `main` has emptied most of them.
- Who says a word of the Tahdhib: never take the stored critic for it, 2,409 words stand under the wrong one (B30, `tools/audits/wrong_critic.py`, one minute with scores). `speakers` there follows the passage; `names_in` gives one name per critic
  and knows whose father «his father» is. Places read by hand stand in `HAND` there (B36); `SOMEBODY` means that the speaker is not known. After a change to `speakers` compare the judgement of every word before and after and read each change, then run `no_verdict_words.py` and `critic_names.py` with --write: they read its rows, and a word it no longer moves can need a line in `critic_names_places.tsv`. When you move words, move only those the fit already uses (`in_fit`): under the critics it leaves out stand many pieces of stories, and those of two narrators alone (3426, 4426) push some 1,500 scores down by more than 5%. Run it with `--other-table` (v49kt; on the
  owner's PC `C:\Claude-Jobs\tmp\hadith\b25\v49kt.jsonl`), or its count for `main` is lost, and after `negated_books.py` and `merged_biographies.py`, whose files it reads.
- Words that are no verdict (B34): `docs/proposals/no_verdict_words.tsv`, one line per place, read by `tools/audits/no_verdict_words.py` (under a minute with scores; always with `--other-table`, after `wrong_critic.py`), which stops when a line no longer fits the book. The word stands between ⟦ and ⟧. `--sample N` prints random words that are not on the list.
  Entry numbers there count the Tahdhib's entries, not the rows of the table. When you move B30's words, leave out those that stand in `no_verdict_words_rows.jsonl` too (94).
  The Explorer strikes them out (A29, `explorer/no_verdict_panel.py`). One mark per word: marks of A23, A24 and A26 stay, B30's give way (`skip` of `add_critics`). A new kind needs a line in `KIND` there, in `MISREAD` and `AR_UI` of both `app.js` files, and in `MISREAD_STATUS`.
  After a change to B34's table run its tool with --write before the index is built: the page takes the passage and `changes` from the rows file.
- The Explorer shows B35's names since A30 (`explorer/critic_panel.py`, from `critic_names_rows.jsonl`, which `critic_names.py --write` writes). It runs after every other panel that marks a critic's word, because those marks go first. A new kind needs a line in `KINDS` there, in `CRITIC_IS` and `AR_UI` of both
  `app.js` files, and in `NAMES_STATUS`. After a change to one of the two tables of names run the tool, then build the index.
- One critic, one name (B35): `tools/audits/critic_names.py` (under a minute with scores; always with `--other-table`, last of all, because it reads the files of `wrong_critic.py` and `no_verdict_words.py`). `critic_names.tsv` has one line per name, `critic_names_places.tsv` one per place; it stops when a name or place has no line.
  A new wrong word in B30's or B34's files can make a line of the second table unused: the tool does not mind, unless the name has left the row. No critic has a strictness in the stored fit (all 0); only the sharpness (`alpha`) differs, from 0.01 to 294. Do not write that a critic is strict or mild.
  Rows 8596–9830 are read since B41: `tools/audits/later_entries.py` cuts their biographies as the engine did and adds them behind the 10,456 entries, in every tool that uses `replay` or `passages`. Entry numbers from 10456 on in `no_verdict_words.tsv` are these. `again` marks a sentence that the entry of the man before holds too: count it once.
  Run the six tools in this order: `negated_readings.py` and `negated_books.py` (side by side), `merged_biographies.py`, `wrong_critic.py`, `no_verdict_words.py`, `critic_names.py`; all but the second with `--other-table`.
  A heading of the kind «bare» is often only the top of a page in the middle of a biography (`a_new_life` there tells them apart). These tools read the fit's input: a verdict that only the canonical table has is not checked (B46).
- `run_demo.ps1 -Check` runs the whole test suite in one go, about 3 minutes: start it in the background.
- Do not run `run_a2.py names` and `tests/test_a2d_names.py` at the same time: the test reads the file the first one writes.
- F1 parsers: `tools/f1/score_dev.py` scores the dev goldens only. They miss most error classes, so compare the output of
  both books before and after any change and read every changed unit. The recension names «يونس» and «بشر» are also
  ordinary narrators: never cut them by name (D1).
- `tools/bukhari/pages.py recut`: never drop a page chunk that starts a
  unit. An earlier version lost 751 Muslim units.
- Shamela exports emit pages out of order with alternating volume labels; in
  five books an editor's introduction paginated from 1 shares page numbers
  with hadith pages. The introduction has its own label («الجزء مقدمة» or
  «المقدمة»), which `pages.py` ignores. For the Sunan books use
  `tools/recut/recut.py`: it reads the label (R2–R5). Its
  `page_joins` count checks the page order without using any numbers; read
  the joins it still flags. It also leaves out each volume's title pages (R5);
  after any change to it, run all four Sunan books again.
- Ibn Hibban: several pieces share a page number, and the piece that carries a text on is emitted long after the headings of
  its page. Emission order inside a page is wrong; use `recut_order` in `tools/recut/ibn_hibban_recut.py` (R11). Always run
  that tool with `--score`, or it writes the files without scores.
- Musnad Ahmad: `tools/recut/ahmad_recut.py` (R13) runs the engine's segmenter on a copy. A title page «مسند الإمام أحمد» counts as a
  section heading there, so leave the title pages out of any text you give it. A row of dots inside an isnad also stops the name reader.
- Darimi, Ibn Khuzayma, Muwatta: never use the stored `section`; take `chapter` from R14's files. Headings and hadiths are two streams there, and
  their order inside a page is inferred (`merge` in `tools/recut/chapter_recut.py`): say so wherever it is shown. Ibn Khuzayma's «N - قال الألباني» units are not hadiths.
- Muslim: one page marker opens one hadith record, so page numbers repeat;
  there is no second numbering system (R1). Never run `pages.recut` on it (it
  drops 413 hadith records). Hadith numbers restart in each kitāb, so match
  units by record. Rule: `docs/proposals/muslim/README.md`.
  Do not use `ordered()` in `muslim_records.py` alone either: use
  `tools/recut/muslim_recut.py` (R6), and
  `docs/proposals/muslim/muslim_position_map.tsv` for positions. Its `HAND`
  table goes by record index and is tied to the export by a checksum.
- Musnad Ahmad has continuation rows that are not clustered. A count over the cluster units
  is therefore not a position in the book (R10 corrected this in R9's files).
- The stored v61 chains and scores come from `fusion_v49e10.py`, which reproduces them (C3).
  `fusion_v49e11.py` does not (this is what K9 saw) and writes the same file name: never run
  it in a folder that holds the stored file.
- `cluster_stem6.py` and `graph_rebuild_g8.py` depend on Python's set order. Set
  `PYTHONHASHSEED` when running them (C3, `docs/PROVENANCE.md`).
- A refit of `fit_pass1_ent19.py` gives other memory values (C3). Measure from the stored
  posteriors, as C4 did (`tools/audits/taqrib_spearman.py`).

- `is_sahabi` is unreliable. Use `verdict` in `docs/proposals/companion_flag_rows.jsonl` (B7); it lists
  flagged rows, missed Companions and disputed ones by `uid`. Its «disputed» also covers men who only
  lived in the Prophet's time, such as Masrūq: do not call their status disputed (B8).
  Rows that no rule can judge are in `HAND`, `HAND_NOT` and `HAND_DISPUTED` in `tools/audits/companion_flag.py` (B9). After a change
  there, compare all verdicts before and after, read each one that changes, and run `companion_effect.py` and `run_a2.py status` again.

## Open findings waiting on the owner or Pax

- R14: chapters and texts of Darimi, Ibn Khuzayma and the Muwatta (`docs/proposals/chapter_sections.md`): adopt or reject, with two parser
  questions (headings the engine skips; editors' gradings and book titles stored as units).
- R13: Musnad Ahmad's corrected texts, chains and scores (`docs/proposals/ahmad/`): adopt or reject. Two small engine points there:
  title pages read as sections, and `resolve_section` not stripping ﵄.
- R11: Ibn Hibban's corrected texts, chains and scores (`docs/proposals/ibn_hibban/`): adopt or reject. The engine scores a chain
  that stops after two names as if it were whole (0.81): it may need a rule for unfinished chains.
- Bukhari candidate chains and scores (`docs/proposals/bukhari/`): adopt or
  reject. Gold files dev2/heldout2 are drafts.
- B3: 947 non-narrator rows in the backbone; row 2195 is another fragment
  row that B3 missed.
- B6: 8 tombstone candidates; 4 clear, 2 to reject.
- C2: the Six Books summaries count 1,506 units the unit lists do not hold.
  R1 found why: the engine skips units with no extracted chain.
- R1: `matn_units.jsonl` holds the wrong text for 4,147 of 4,638 Muslim units
  (one text per printed number). R8 fixed the display from a sidecar; the file itself is unchanged.
- R9: candidate clusters (`docs/proposals/clusters/`): adopt or reject, and whether to drop
  the engine's rarest-stem shortcut, which misses many matches in large groups.
- R8: the stored clusters have the same defect (295 of 345 with a Muslim unit), and their
  scores take chains from the wrong unit too. Three engine scripts need a lookup by
  position: `docs/proposals/unit_texts/README.md`.
- R6: whether Muslim's 1,646 uncut records become units of their own
  (`muslim_new_records.jsonl`; 1,344 refer back to the hadith before them).
- R6: 129 stored Muslim units have a chain that the engine could extract only
  with the help of text that is not theirs (`chains_new` empty in `muslim_recut_units.jsonl`).
- C3: rename the output of `fusion_v49e11.py`; sort before the tie in the two scripts above; give σ
  a floor before the next fit (`docs/PROVENANCE.md`, «For Pax»).
- C4: quote 0.708 with its population; the 0.581 in BENCHMARKS uses outdated Taqrib links
  (`docs/proposals/taqrib_spearman.md`).
- B7: the Companion flag is wrong both ways, and the Companion prior does not reach Companions without
  verdicts. The two need fixing together, with a new fit (`docs/proposals/companion_flag.md`, «For Pax»).
- D1: round F1b is ready for Pax's acceptance gate, with four questions in its report (the asker in Humaydi 18,
  the name of an unnamed link, «كنا عند X», «قالت عائشة»). D1 did not open the F1 acceptance goldens: keep it so.
- D2: round A2b is ready for Pax's gate, with five questions in its report («مثله», «كنا نفعل» without the era, «فُرضت», who may say
  «أُمِرَ», «عصى الله ورسوله»). D2 did not open the A2 golden set: keep it so.
- D3: two questions in round A2c's report (men who only saw the Prophet or lived in his time; undecided men who died by 100 AH).
  B7's verdicts are corrected (B9) and ready for Pax.
- D4: two questions in round A2d's report: may a famous written name overrule a wrong row (445 more units decided), and should the
  binder itself use the name check.
- D6: three questions in round A2f's report: may a later man's report about a Companion become MAWQUF (45 units), should the binder leave words of kinship
  unbound (564 links, B12), and may MURSAL be shown now that one in ten is wrong.
- B10: should the binder leave the entries for unnamed people out (B22), and refuse a row whose own name does not fit; and which rows to fix first (`docs/proposals/wrong_bindings.md`, «For Pax»).
- B13: should the binder leave words that name nobody unbound, in every place of a chain (`docs/proposals/no_name.md`, «For Pax»).
- B15: should the reader cut «that he heard», «a man called» and «meaning» before a name is looked up, and leave «one who heard X» unbound (`docs/proposals/phrase_links.md`, «For Pax»).
- B14: who is ʿAmr b. Shuʿayb's grandfather (64 links now, 250 more hadiths once chains no longer stop early); should «جده» stay open where «أبيه» is not before it; should the reader's
  30-character stop go (`docs/proposals/grandfather_links.md`, «For Pax»).
- B16, B19: should the chain reader take every name behind a link word, let a full stop end a name, and should the seven books be scored again before their scores are quoted (`docs/proposals/short_chains.md`, «For Pax»).
- B20: adopt the new reading rules once the binder can place the famous Companions; until then do not compare the stored scores of Muslim and Bukhari (`docs/proposals/chain_reader/README.md`, «For Pax»).
- B24, B29: `main` has already repaired what B24 found (the comma, Ibn ʿUmar's year, ʿAʾisha); 95% of its famous last men are right. Open: merge the second rows of Umm Salama (8511) and Abū al-Dardāʾ (6779, 8008), and a table for the names still wrong, 1,470 chains; should an empty entry lose 1.2 points when it is a known Companion's (`docs/proposals/chain_reader/famous.md`, «For Pax»).
- B11 and B18: should the binder get a list of by-names (ten repair 6,886 links; B18 has more, 802 links), and should the Taqrib entries of rows such as 3482 be relinked before the next
  fit (`docs/proposals/namesake_bindings.md`, «For Pax»).
- B21: should the extractor refuse a denied phrase («ليس بثقة» is stored as «ثقة», 270 verdicts), and what value has «ليس بحجة» (`docs/proposals/negated_readings.md`, «For Pax»)? Read its correction first: 91 of the 404 verdicts are about another man (A23).
  The table on `main` (v49kt) has the same fault.
- B25: should `map_phrase` look for whole words and refuse a denied one; should every word be stored under the man who says it (B30: 1,890 words, four small changes in `extract13.py`), and one critic have one name (`docs/proposals/negated_books.md`, «For Pax»). `main` still has the fault on ordinary rows.
- B34: should 751 words that are no verdict be taken out, 358 of them in the fit (`docs/proposals/negated_books.md`, «For Pax», 5)? `main` has all of them.
- B35: should each critic have one name before the next fit, should people without a name count as critics, and should the sharpness get a tighter prior (`docs/proposals/critic_names.md`, «For Pax»).
- B26: should the Tahdhib be cut at the printed headings, and the 2,257 verdicts about another man be taken out; the 109 rows joined by a number printed twice, Ibn ʿUmar's among them, need splitting (`docs/proposals/merged_biographies.md`, «For Pax»). `main` has the same fault.
- This branch still works on the stack of v61 / v49ks. `main` has moved on (decisions to 139: binder e22, v49kt, six_books_fused_v72), so the counts of B10 to B24 (B24's faults too) describe the older
  stack. The owner should say whether to bring `main` into this branch; until then check a finding against `origin/main` before calling it current.
- Not verified anywhere: `run_demo.ps1` starting the server (`-Check` passes), downloads
  inside the hosted Explorer, the Arabic interface wording.
