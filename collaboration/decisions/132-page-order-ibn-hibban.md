# 132: page order of Ibn Hibban's text

Status: accepted, 2026-12-28 (review 142: PROMOTE, with three fixes, all applied here). Rule 5 was added after the review, from its backlog.

## Question

Hadith 2836 stops at «زمن», at the foot of page 77. The export (`data/texts/ibn_hibban_raw.txt`) weaves two readings of the
book together: pieces that open with a heading or a number, and pieces that carry a text on from the page before. They
often come from different volumes: the volume changes about 5,000 times between 11,223 pieces. A hadith that crosses a page
break therefore stops there, or runs into a foreign page. `engine/page_order.py` (decision 131) refuses such a text,
because its page numbers come back inside a volume.

## Rule (`engine/page_order_hibban.py`)

1. Leave out pieces without a letter (975 rows of dots: pages that hold footnotes only).
2. Sort the pieces by volume and page.
3. On one page, the piece that carries a text on comes first. A page carries at most one text on: when several pieces look
   so, the one with a heading line above a numbered hadith opens (7/481 «كر وصف القدر», a misprint, and 10/149 «عتق العبد»).
4. When the page before is finished, the last opening piece of this page stops inside an isnad, and the next page carries
   nothing on, the carried text follows that piece. This applies once, at 5/501.
5. When the next page carries a text on, the last piece of this page is finished, and one earlier opening piece is not, that
   piece goes last. This applies at 5/135, 10/491 and 15/260, where a finished hadith is printed after a cut one. It gives
   1828, 4634 and 6847 their own ending; no chain changes.

No hadith number is read. No text is changed: the only words that leave the file are the 118 of its title header.
Units come from the unchanged parser, `parse_ibn_hibban.parse(text, True)`, which reproduces all 7,699 stored units from the
raw text.

## Measurements

| | stored | page order |
|---|---:|---:|
| units | 7,699 | 7,699 (all matched) |
| body changed | | 4,429 |
| chain changed | | 715 (713 longer, 0 shorter) |
| units over 20,000 characters, unscored | 4 | 0 |
| scored | 6,416 | 6,450 (+76 / -42) |
| scores changed | | 549 (531 down, 18 up; 202 by more than 0.1) |
| changed scores above 0.5 | 58 | 2 |
| median score | 0.133 | 0.127 |
| clusters / fused / negative gain | 5,809 / 4,881 / 3 | 5,902 / 4,961 / 3 |
| Tirmidhi AUC, fused | 0.710 | 0.710 |

- No score changes without a change of its chain. The other three Item-6 books, the Six Books and the Musnad are identical.
- Largest fall: 2986, 0.827 to 0.004. The stored chain ended after two names («أبو سعيد»); the whole one reaches Abu Said al-Khudri.
- 40 page joins drawn at random (seed 1320) were read: all 40 read on correctly.
- 11 openings still follow a text that stops at a comma, a colon or inside an isnad. 5 are stray commas after a finished text,
  3 are colons, 2 lack their end in the export (1764, 7414), and 6870 (15/287) stops before a repeat of itself.
- Cross-check: another session wrote a rule for this book independently (`docs/proposals/ibn_hibban` on its own branch).
  Of our 715 new chains, 713 equal its chains; in the other two (6008, 6491) and in 7414 its chain ends in hadith text or a
  person of the story («ناقة», «تدرون من …»). The two rules share their main idea, so this checks the code more than the idea.

## Costs

- 42 scores are lost. Review 142 read all of them: the whole chain now holds a link that does not bind, where the stored score
  rested on a chain cut before it. 19 are kin words («أبيه», «عمه», «جده»), 16 are named men («عبد الله بن بحينة الأسدي»), and 7 are
  persons of the story or unnamed men that the parser takes for a narrator (2951, 4488, 5869, 6568, 7185; 2405, 7353).
- 6146 (14/14) stays cut: its first half ends in a full stop, so its ending goes to 6143. 6847 has its text, but the export prints its
  opening twice, run together, and the chain still ends at «عثمان».
- A2 labels: 809 of this book change (MARFU_MUSNAD +632, UNRESOLVED -603), and 2 units gain a label.
- Units 1 to 3 carry the last chapter title of the table of contents as their section (48 units did before).
- The order of the units changes for most of them, so `seq` shifts; match old and new units by number and first line.
- The heading of the next hadith still stays at the end of the unit before it, as in every book.
- The kin words that do not bind are older faults, now visible in more units.

## Not in this decision: Muslim

His pieces are whole hadiths, so their order changes no chain. His fault is another one: records without a number of their own
(«(١٣٤) - حدثني …», «١٩ - م - …») are glued to the unit before them. That needs a segmentation rule and its own decision.

## Reproduce

    python collaboration/claude_inbox/round-143/build_e18_132.py REPO WORK      (the promoted build; about 20 minutes)
    python collaboration/claude_inbox/round-142/build_132.py REPO WORK          (the build of review 142, without A2)
    python collaboration/claude_inbox/round-142/measure_132.py REPO WORK
