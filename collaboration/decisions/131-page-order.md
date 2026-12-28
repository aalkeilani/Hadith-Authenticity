# 131 — Page order of the source texts, and the sections of the Musnad

**Status:** proposed, review 139 pending. Nothing in `data/canonical/` or `data/units/` has changed.
**Continues:** decision 130. The director's question about Bukhārī 323, which stops in mid-sentence, found the defect.
**Baseline:** binder e18 (decision 130) on graph g6. The binder, graph, posteriors and constants are the same in both builds.

## Findings

1. The Shamela exports print the pages of a volume out of order and mix the editor's introduction into them. A hadith that
   crosses a page break then runs into a foreign page or stops. The chain ends too early, or takes names from another
   hadith, and is scored that way.
2. In the Musnad the text of 5,244 of 27,028 units is cut or foreign.
3. `musnad_segment.py` knows only section headings of the form «مسند X». Most Companions are headed «حديث X», so their
   hadiths stood in the section of the last «مسند». Volume title pages («مسند الإمام أحمد بن حنبل») also counted as sections,
   for 16,421 units. Only 2,331 hadiths stood in a section that names a known Companion.
4. The section clamp gives an unbound last name the section's Companion, whatever that name is: «معبد بن سيرين» in Abū Saʿīd's
   section became Abū Saʿīd. In my sample of 60, about 18 were such errors. More sections would have spread them.

## Rules as built

- `engine/page_order.py`: gathers each volume's pages, leaves out introductions, title pages and (Musnad) pages without a
  letter, and sorts by volume and page. It uses the page marks alone. It stops if a page number comes back within a volume.
- `engine/musnad_segment2.py`: the same units as `musnad_segment.py`, number for number and body for body, but a section also
  opens at «حديث X», «أحاديث X», «بقية / تمام / زيادة في حديث X».
- `engine/musnad_fusion14.py`: `musnad_fusion13.py` on binder e18, and the clamp needs a fitting name: the Companion's own name with
  the ancestry the text gives, or «أبيه» after his child. The sex must fit too.

## Measurements

Cross-check: another session repaired the page order separately (`docs/proposals/` on its branch). My text is the same on all
3,271 Six Books units and all 6,032 Musnad units it lists. CR/LF and LF input give the same output (checked on Bukhārī and the Musnad).

| book | scored before | after | gained / lost | units with changed chains | unbound hops |
|---|---:|---:|---|---:|---|
| Bukhārī | 6,260 | 6,306 | +53 / −7 | 95 | 797 → 785 |
| Abū Dāwūd | 3,971 | 3,991 | +74 / −54 | 214 | 1,364 → 1,344 |
| Tirmidhī | 3,520 | 3,580 | +71 / −11 | 116 | 741 → 724 |
| Nasāʾī | 4,806 | 4,820 | +20 / −6 | 96 | 947 → 938 |
| Ibn Mājah | 3,732 | 3,749 | +22 / −5 | 93 | 672 → 661 |
| Musnad | 21,481 | 21,972 | +620 / −129 | 1,416 | 5,948 → 5,579 |
| all eleven | 61,954 | 62,602 | +860 / −212 | 2,030 | |

Units are paired by sequence. In Abū Dāwūd 39 moved units cannot be paired, so they count as lost and gained. Muslim and the four
Item-6 books do not change. Of the 1,416 Musnad changes, 922 come from the text and 494 from the sections and the clamp
(+339 / −85 scores). Hadiths under a section with a known Companion: 2,331 → 13,787. Clamps: 165 → 458.

- Where chain and section both name a Companion (every third unit), they agree in 72.2 % before and 94.9 % after.
- Tirmidhī's own grades: ρ 0.288 → 0.288, AUC 0.709 → 0.710 (n 2,233 → 2,263).
- A2 development set: 50 of 60 exact, 46 of 47 decided, as before. A2 labels: 72,893 → 73,138 rows; MARFU_MUSNAD 47,428 → 48,799, UNRESOLVED 21,675 → 20,644.
- Clusters 5,146 → 5,820, fused 4,342 → 4,888, below best single 3 → 3, mean gain 0.1001 → 0.0995; agreed-upon clusters 240 → 239.
- Item D: no gate failure. The Dāraquṭnī, ʿIlal and binder gates run on their own frozen inputs with the binder, which did not
  change, so their results stay those of decision 130; they were not run again.

My samples: 20 changed Six Books units and 24 changed Musnad units. All 44 new texts are right. Three of the
44 chains gain a wrong name with the restored text (Abū Dāwūd 2732, Tirmidhī 17, Musnad 22797; see below).
Of 40 lost Six Books units and 14 lost Musnad units, I found no chain that was right and complete before: they were scored
on a chain cut at the page break, or on a clamp that skipped a narrator.

## Costs and limits

- A few refused clamps had the right Companion with a narrator missing before him (Musnad 647, 713). They now have no score.
- The clamp can still pick a namesake: «الحارث بن زياد» (Musnad 15540) resolves to a Syrian, the text says al-Sāʿidī al-Anṣārī.
- Chains that are now complete meet older binder defects: Abū Dāwūd 2732 («عائشة - قال يحيى: إن رجلا» → 8377), Tirmidhī 17
  («أبي عبيدة، عن عبد الله» → Ibn ʿUmar, should be Ibn Masʿūd), Musnad 22797 («سفيان، عن أبي حازم» → al-Thawrī; Aḥmad hears
  from Ibn ʿUyayna).
- The heading of the next section can stay at the end of a unit's body, as before.
- Muslim is not repaired: his export has one mark per hadith, not per page. The page order of the Item-6 books is not checked here.
- `tirmidhi_grades.json` was extracted from the old text. It stays frozen, because it is held out.

## For the reviewer

Brief, counts and samples: `collaboration/claude_inbox/round-139/`.