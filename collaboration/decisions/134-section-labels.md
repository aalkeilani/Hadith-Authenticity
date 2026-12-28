# Decision 134: chapter headings of the Muwatta, Darimi and Ibn Khuzayma

Status: **open**. Ruling asked of Antigravity (review 147).

## Question

The exports of these three books print their pages out of order, and one mark per piece (a hadith or a heading). The parsers give a hadith the last heading
printed before it, which often belongs to another page. How should a hadith get its own chapter heading?

## Measured (`claude_inbox/round-147/`: `trial.py BOOK`, `inpage.py`; nothing adopted)

The parsers reproduce the stored units from the old text for all three books. The trial then sorts the pages with `page_order_hibban.py`, unchanged:

| | Muwatta | Darimi | Ibn Khuzayma |
|---|---|---|---|
| pieces / pages | 2,643 / 909 | 4,840 / 1,880 | 5,117 / 1,414 |
| units, before and after | 1,893 | 3,565 | 4,559 |
| chains, before / after | 1,877 / 1,876 | 3,755 / 3,755 | 4,507 / 4,507 |
| units paired by their first 90 letters | 1,863 | 3,545 | 3,858 |
| paired units whose section changes | 1,757 | 3,161 | 3,758 |
| paired units whose body changes | 150 | 1,121 | 916 |
| pages with hadiths and headings | 560 | 679 | 1,227 |
| of these, every numbered hadith printed before every heading | 552 | 675 | 1,206 |

- **Chains hardly depend on the page order; sections do.** A changed section is not yet a right one.
- **Sorting the pages is not enough.** On a page the export prints the hadiths first and the headings after them, so the heading of a page's first hadith
  comes after it. Example: Muwatta 1/67 prints numbers 1 and 2, then the book of prayer and its first chapter, which stand above number 1.
- **Bodies change too:** in the cases read, a heading printed after a hadith is part of its body, before and after the sort.
- Muwatta's numbers begin again in each book or chapter, so a number 1 marks where a heading belongs. Darimi and Ibn Khuzayma number through.
- Not measured: how many of the new sections are right; why 701 units of Ibn Khuzayma do not pair; what the headings inside bodies do to the clusters.

## Options

- **A.** Leave the order. Take headings out of the bodies, and leave the section empty where the page cannot give it.
- **B.** Sort the pages; on each page place a heading where the text decides it (a number that begins again; a page with one hadith; a page that carries no
  hadith), and mark the section as uncertain elsewhere, with the candidates.
- **C.** Sort the pages and guess the place on every page (for example headings before the last hadith).

The author proposes **B**: precision before recall, and an uncertain section is said to be so. Sections are not read as evidence for a score, but the bodies feed the clusters.
