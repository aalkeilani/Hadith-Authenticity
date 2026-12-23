# K10: Page-order audit of the Shamela exports (report, 2026-12-18)

This report is read-only. Nothing under `data/` changed. Tool: `tools/bukhari/page_order_audit.py`; numbers: `page_order_audit.json`.

K4 found that `bukhari.txt` emits its pages out of order: a page from later in the volume appears early, and volume labels alternate. That put the editor's introduction inside Bukhari 1 and cut long reports short. K9 then saw the same pattern inside Shuʿba's entry in al-Tārīkh al-Kabīr. This audit runs the same check on every Shamela text in `data/artifacts/`.

Per volume, back-to-back repeats of one page marker are first collapsed into one page. Then:

- **displaced**: the number of pages that must move to make the volume increasing (pages minus the longest increasing subsequence). This is the cleanest measure of disorder.
- **bad transitions**: page breaks where the next page is not the following page. Text that crosses such a break runs into the wrong page. Missing blank pages also count, so this is an upper bound.
- **label switches**: how often the volume label changes. A clean book switches (volumes − 1) times.

> **Update (R1, 2026-12-23):** Muslim has no second page-number system. Its export opens one marker per hadith, not per page. See `docs/proposals/muslim/README.md`.

| text | status | pages | displaced | bad transitions | descents | non-adjacent repeats | volume-label switches (volumes) |
|---|---|---|---|---|---|---|---|
| ʿIlal Ibn Abī Ḥātim (`ilal_ibn_abi_hatim.txt`) | out of order | 4,011 | 1,160 | 2,003 | 171 | 0 | 1,857 (6) |
| Lisān al-Mīzān (`lisan.txt`) | out of order | 5,296 | 875 | 1,188 | 177 | 0 | 1,232 (10) |
| Ṣaḥīḥ al-Bukhārī (`bukhari.txt`) | out of order | 4,719 | 694 | 1,037 | 170 | 0 | 844 (9) |
| Sunan Abī Dāwūd (`abudawud.txt`) | out of order | 4,305 | 610 | 1,462 | 331 | 125 | 720 (8) |
| al-Tārīkh al-Kabīr (`tarikh_kabir.txt`) | out of order | 6,576 | 600 | 1,200 | 212 | 0 | 989 (11) |
| Jāmiʿ al-Tirmidhī (`tirmidhi.txt`) | out of order | 3,291 | 374 | 1,184 | 418 | 190 | 229 (7) |
| Sunan al-Nasāʾī (`nasai.txt`) | out of order | 3,924 | 245 | 655 | 141 | 108 | 373 (9) |
| al-Majrūḥīn (`majruhin.txt`) | out of order | 1,000 | 190 | 436 | 173 | 1 | 25 (2) |
| Sunan Ibn Mājah (`ibnmajah.txt`) | out of order | 2,966 | 174 | 464 | 97 | 55 | 246 (6) |
| al-Ḍuʿafāʾ (al-ʿUqaylī) (`uqayli.txt`) | needs inspection (second page-number system?) | 1,505 | 159 | 838 | 253 | 1,383 | 1,790 (4) |
| Ṣaḥīḥ Muslim (`muslim.txt`) | needs inspection (second page-number system?) | 2,200 | 145 | 679 | 183 | 822 | 318 (4) |
| al-Kāshif (`kashif.txt`) | out of order | 1,216 | 55 | 110 | 37 | 1 | 19 (2) |
| al-ʿIlal al-Kabīr (al-Tirmidhī) (`ilal_tirmidhi_kabir.txt`) | needs inspection (second page-number system?) | 329 | 2 | 582 | 279 | 462 | 0 (1) |
| al-Jarḥ wa al-Taʿdīl (`jarh_wa_tadil.txt`) | in order | 4,187 | 0 | 1 | 1 | 27 | 8 (9) |
| al-Kāmil (`kamil.txt`) | in order | 4,518 | 0 | 48 | 0 | 0 | 8 (9) |
| Mīzān al-Iʿtidāl (`mizan.txt`) | in order | 2,645 | 0 | 0 | 0 | 0 | 3 (4) |

**10 of 16 texts are out of order:** Ṣaḥīḥ al-Bukhārī, Sunan Abī Dāwūd, Jāmiʿ al-Tirmidhī, Sunan al-Nasāʾī, Sunan Ibn Mājah, al-Tārīkh al-Kabīr, Lisān al-Mīzān, al-Kāshif, al-Majrūḥīn, ʿIlal Ibn Abī Ḥātim.

**In order:** al-Jarḥ wa al-Taʿdīl, al-Kāmil, Mīzān al-Iʿtidāl. al-Kāmil's 48 bad transitions are forward jumps (missing pages), not disorder.

**Needs inspection:** Muslim, al-ʿUqaylī and al-Tirmidhī's ʿIlal repeat page numbers far from each other (822, 1,383 and 462 times). That fits a second page-number system in the export, such as the print edition's pages beside another edition's, better than it fits disorder alone. Their displaced counts are therefore uncertain.

## What this affects

- **The other five of the Six Books.** Unit texts and isnads that cross a bad transition carry text from the wrong page. In Bukhari, the same defect changed 904 of 7,318 unit bodies and 208 candidate chains (K4). Abū Dāwūd (610 pages displaced) and al-Tirmidhī (374) are likely affected on a similar scale. The canonical `matn_units.jsonl` and every Six-Books chain were built from emitted order.

- **The verdict books.** A biography that crosses a bad transition can lose its critics' words or pick up another man's. al-Tārīkh al-Kabīr (600 pages displaced), Lisān al-Mīzān (875), al-Majrūḥīn (190) and al-Kāshif (55) feed narrator evidence. Al-Jarḥ wa al-Taʿdīl and Mīzān, the two largest verdict sources, are clean. ʿIlal Ibn Abī Ḥātim is the worst text (1,160 pages displaced) and feeds the ʿilal layer.

## Suggested fix for Pax

`tools/bukhari/pages.py` gathers each volume's pages wherever they occur, sorts them by number and drops front matter. It fixed Bukhari (K4). Proposal: run it on each out-of-order text, spot-check the result, and re-cut. The three "needs inspection" texts first need their page-number systems separated. Re-parsing the units, entries and verdicts from re-cut texts is Pax's call, and it implies a rebuild.

## Not checked
- The re-cut was validated on Bukhari only. For the other texts, sorting by page number is the expected fix, not a verified one.
- No unit or entry counts were measured for books other than Bukhari. Bad transitions are page-level counts.
- Blank or missing pages were not told apart from misplaced ones in the bad-transition count.
