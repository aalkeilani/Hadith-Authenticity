# 131 — Page order of the source texts, and the sections of the Musnad

**Status:** accepted. Review 139 asked for three fixes, review 140 rules PROMOTE. Promoted with decision 130 on `claude/promote-e18`.
**Continues:** decision 130. The director's question about Bukhārī 323, which stops in mid-sentence, found the defect.
**Baseline:** binder e18 (decision 130) on graph g6. The binder, graph, posteriors and constants are the same in both builds.

## Findings

1. The Shamela exports print the pages of a volume out of order and mix the editor's introduction into them. A hadith that
   crosses a page break then runs into a foreign page or stops. The chain ends too early, or takes names from another
   hadith, and is scored that way.
2. In the Musnad the ordered text gives 5,244 of 27,028 units a different body.
3. `musnad_segment.py` knows only section headings of the form «مسند X». Most Companions are headed «حديث X», so their
   hadiths stood in the section of the last «مسند». Volume title pages («مسند الإمام أحمد بن حنبل») also counted as sections,
   for 16,421 units. Only 2,331 hadiths stood in a section that names a known Companion.
4. The section clamp gives an unbound last name the section's Companion, whatever that name is: «معبد بن سيرين» in Abū Saʿīd's
   section became Abū Saʿīd. In my sample of 60, about 18 were such errors. More sections would have spread them.

## Rules as built

- `engine/page_order.py`: gathers each volume's pages, leaves out introductions, title pages and (Musnad) pages without a
  letter, and sorts by volume and page. It uses the page marks alone. It stops if a page number comes back within a volume.
  Bukhārī volume 1 also loses the preface before hadith 1.
- `engine/musnad_segment2.py`: the same units as `musnad_segment.py`, number for number and body for body, but a section also
  opens at «حديث X», «أحاديث X», «بقية / تمام / زيادة في حديث X», also when the first word stands in brackets.
- `engine/musnad_fusion14.py`: `musnad_fusion13.py` on binder e18, with two new rules.
  - *Who the section names.* Only a Companion's entry counts: the flag, or the entry's own heading says so. The flag does not count
    when the entry's Taqrīb record gives generation 5 or later (the generation only, never the grade). The section's words must be the
    start of his name or of one of his kunyas. Pointer rows stand for the man they name (`ALIAS`); list fragments are out. Between
    several men the section's own hadiths decide: at least two bound chains, and twice as many as for the next man. Otherwise none.
  - *When he may fill the last place.* The name in the text must fit him: his own name with the ancestry and nisba the text gives,
    or «أبيه» after his child. The sex must fit, and he must not stand in the chain already.

## Measurements

Cross-check: another session repaired the page order separately (`docs/proposals/` on its branch). My text is the same on all
3,271 Six Books units and all 6,032 Musnad units it lists. CR/LF and LF input give the same output (checked on Bukhārī and the Musnad).

| book | scored before | after | gained / lost | units with changed chains | unbound hops |
|---|---:|---:|---|---:|---|
| Bukhārī | 6,260 | 6,304 | +51 / −7 | 95 | 797 → 785 |
| Abū Dāwūd | 3,971 | 3,991 | +74 / −54 | 214 | 1,364 → 1,344 |
| Tirmidhī | 3,520 | 3,580 | +71 / −11 | 116 | 741 → 724 |
| Nasāʾī | 4,806 | 4,820 | +20 / −6 | 96 | 947 → 938 |
| Ibn Mājah | 3,732 | 3,749 | +22 / −5 | 93 | 672 → 661 |
| Musnad | 21,481 | 22,009 | +657 / −129 | 1,466 | 5,948 → 5,538 |
| all eleven | 61,954 | 62,637 | +895 / −212 | 2,080 | |

Units are paired by sequence. In Abū Dāwūd 38 moved units cannot be paired, so they count as lost and gained; one more is only in the
old text and three only in the new. Muslim and the four Item-6 books do not change. Of the 1,466 Musnad changes, 922 come from the text
and 544 from the sections and the clamp (+380 / −86 scores). Clamped chains: 501, in 474 units (before: 165).

- With the new resolver, 19,644 hadiths stand under a section that names a known Companion (345 sections). With the old headings the same
  resolver gives 4,733 (14 sections).
- Where the binder's last name is a Companion and the section names one, they agree in 95.3 % of 14,824 chains (old headings: 38.8 % of
  3,125). Ten sections were settled by their own hadiths, so there the agreement is partly built in.
- 60 random clamps read by me: 59 right. The wrong one is Musnad 17937 (below).
- Tirmidhī's own grades: ρ 0.288 → 0.288, AUC 0.709 → 0.710 (n 2,233 → 2,263).
- A2 development set: 50 of 60 exact, 46 of 47 decided, as before. A2 labels: 72,893 → 73,136 rows; MARFU_MUSNAD 47,428 → 48,848, UNRESOLVED 21,675 → 20,592.
- Clusters 5,146 → 5,809, fused 4,342 → 4,881, below best single 3 → 3, mean gain 0.1001 → 0.0996; agreed-upon clusters 240 → 239.
- Item D: no gate failure. The Dāraquṭnī, ʿIlal and binder gates run on their own frozen inputs with the binder, which did not
  change. Review 139 ran them again: all hold.

My samples on the first build: 20 changed Six Books units and 24 changed Musnad units. All 44 new texts are right. Three of the
44 chains gain a wrong name with the restored text (Abū Dāwūd 2732, Tirmidhī 17, Musnad 22797; see below).
Of 40 lost Six Books units and 14 lost Musnad units, I found no chain that was right and complete before: they were scored
on a chain cut at the page break, or on a clamp that skipped a narrator.

## What review 139 changed

| defect | fix | result |
|---|---|---|
| 27 preface pages stay in Bukhārī and make two false units; the front cut drops the opening of the Tafsīr | the cut is for volume 1 only and skips the examples «مثل: • [n]» | units 6,986 → 6,984, volume 6 page 5 is back |
| 15 clamps put a man after himself | refused | 0 |
| 72 clamps go to a pointer row, a list fragment or a namesake; «عبد الله» sections lose the word «الله» | the rule for who the section names | the listed sections resolve to the right man or to nobody, except row 969 |
| four headings missed, kin clamps with «عبيد» and «أم» refused | read | all four headings are read; «بشر الخثعمي» gets no hadith, because hadith 18957 is printed «* 18957 -» and stays inside 18956 |

## Costs and limits

- A few refused clamps had the right Companion with a narrator missing before him (Musnad 647, 713). They now have no score.
- Row 969 mixes two men: its heading is al-Ḥārith b. Ziyād the Syrian, its Taqrīb record the Companion al-Sāʿidī. The section
  «الحارث بن زياد» resolves to it (one clamp, Musnad 17937). The table needs the repair.
- 51 of 501 clamps are in sections where the binder never finds the man itself. I tried to refuse them all: 49 are right, so I did not.
- Review 140 read all 501 clamps: 494 right. Wrong besides row 969: three bare «عمه» (21882, 21883, 23751), two names split at «و» inside
  a gloss (13708, 21885), one client of the Mahrīs taken for Abū Saʿīd al-Khudrī (11554).
- It read all 345 sections: 340 right. Four wrong or broken rows cause no clamp: «أبي طريف» 9806, «أم حكيم» 8508, «أم العلاء الأنصارية» 8534,
  «أوس بن أوس» 585. One real Companion, 5422, is out by the generation rule; he heads no section.
- The stricter rules cost 39 scores that the first build had right: 18 Companions without a flag (Yaʿlā b. Umayya, Ḥudhayfa, …), 15 nisbas that
  the shortened header lacks, 5 ties between double rows, 1 in the kin rule. No wrong name replaces them.
- Large sections still name nobody because the heading is worded unlike the table: ʿĀʾisha (2,379 hadiths), Jābir b. Samura, Ḥudhayfa,
  Saʿd, Abū Umāma. They get no clamp.
- Older than this decision: 104 units in the eleven books have one usable chain and still score above it, because that chain names a
  man twice. None of the clamps does this any more. It needs its own rule in the binder.
- Chains that are now complete meet older binder defects: Abū Dāwūd 2732 («عائشة - قال يحيى: إن رجلا» → 8377), Tirmidhī 17
  («أبي عبيدة، عن عبد الله» → Ibn ʿUmar, should be Ibn Masʿūd), Musnad 22797 («سفيان، عن أبي حازم» → al-Thawrī; Aḥmad hears
  from Ibn ʿUyayna).
- The heading of the next section can stay at the end of a unit's body, as before.
- Muslim is not repaired: his export has one mark per hadith, not per page. The page order of the Item-6 books is not checked here.
- `tirmidhi_grades.json` was extracted from the old text. It stays frozen, because it is held out.

## Promotion

Branch `claude/promote-e18`. Nine files in `data/canonical/` are replaced; the old nine are in `data/artifacts/canonical_pre141/`. The ordered
texts and Musnad units are in `data/artifacts/ordered_131/`. `round-141/build_e18.py` built the files from the repository alone: the
content of all ten equals the build of review 140 (three score files differ only in the run times they record).

## For the reviewer

Brief, counts and samples: `collaboration/claude_inbox/round-139/`, and `round-140/` for the revision.