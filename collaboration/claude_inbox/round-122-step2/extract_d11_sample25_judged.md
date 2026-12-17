# D11 + D12 (Six-Book chain extraction): hand check of 25 changed units

Sample: `sample_d11.py`, seed 123. It draws 25 of the 25,890 Six-Book units whose extracted chains
change between:
- **a:** `fusion_v49e12` without D11/D12 (D3 + D8 + D9 + D10);
- **b:** the first full D11 + D12 build.

The listing is `extract_d11_sample25.txt`. Its line **c** shows the final e12 for the same unit.
Four fixes went in after this judging (see below), and c differs from b on exactly the four units
those fixes target.

Judged by Claude from the printed unit text. A chain counts as:
- **correct and complete:** every name is the narrator the text gives, in order, and the chain
  ends where the isnad ends (the Companion, or the narrator before «قال رسول الله»);
- **correct but incomplete:** every hop is true, but the chain stops early;
- **wrong:** a false hop (a skipped narrator), or a matn word taken as a name.

| # | unit | a (e12 without D11/D12) | b (D11 + D12) | c (final) |
|---|---|---|---|---|
| 1 | bukhari 2375 | incomplete (no Asmāʾ) | complete | = b |
| 2 | muslim 60 | complete, head missing | complete | = b |
| 3 | bukhari 3966 | incomplete | complete (+ «أبيه») | = b |
| 4 | ibnmajah 3490 | incomplete | complete (+ ʿImrān) | = b |
| 5 | abudawud 3232 | incomplete | complete (+ Jābir) | = b |
| 6 | muslim 23 | wrong («جرير > أبي زرعة») | complete (ends at al-Ḥasan; «أن عائذ» is a story) | = b |
| 7 | bukhari 4879 | wrong (Hārūn → Ṭāwūs) | incomplete (stops at Ibn Jurayj) | **complete** (+ al-Ḥasan b. Muslim > Ṭāwūs > Ibn ʿAbbās) |
| 8 | bukhari 1738 | incomplete | incomplete (+ Nāfiʿ; «أن عبد الله قال») | = b |
| 9 | abudawud 2016 | wrong (junk «عنه > كثير») | complete | = b |
| 10 | tirmidhi 3294 | incomplete | complete (+ Abū Hurayra) | = b |
| 11 | nasai 49 | incomplete | complete (+ Salmān) | = b |
| 12 | muslim 17 | wrong (Maʿmar → Abū Hurayra) | incomplete (Ṣaḥīfa formula «هذا ما حدثنا») | = b |
| 13 | abudawud 340 | wrong (junk tail) | wrong (junk tail after Abū Hurayra) | **complete** (ends at Abū Hurayra) |
| 14 | bukhari 2350 | incomplete | complete (+ Ẓuhayr b. Rāfiʿ) | = b |
| 15 | bukhari 7347 | wrong (junk from the later report) | complete (ends at ʿAmr b. al-ʿĀṣ) | = b |
| 16 | bukhari 6156 | wrong | wrong (junk «فراشه») | complete, but the last name carries «في قصصه يذكر» |
| 17 | abudawud 188 | incomplete | complete (+ al-Mughīra b. Shuʿba) | = b, «-المعني-» no longer in the first name |
| 18 | tirmidhi 4285 | incomplete | complete (+ Jābir) | = b |
| 19 | abudawud 49 | incomplete | complete (+ «أبيه») | = b, «-المعني-» dropped, so the joint mention now expands into its two chains |
| 20 | ibnmajah 902 | wrong (skips Muḥammad b. Bakr) | **wrong**: false hop al-Muʿtamir → Yaḥyā b. Ḥakīm across «(ح)» (first judged complete; corrected) | correct: Yaḥyā b. Ḥakīm's path complete; the head path (Muḥammad b. Ziyād > al-Muʿtamir) has no join point, so it is dropped |
| 21 | muslim 12 | none | incomplete (stops at Anas b. Sīrīn) | **complete** (+ Ibn ʿUmar) |
| 22 | bukhari 7533 | wrong (junk from the muʿallaq) | complete (ends at Abū Hurayra) | = b |
| 23 | bukhari 77 | incomplete | complete (+ Ibn ʿAbbās) | = b |
| 24 | abudawud 4482 | incomplete | complete (+ Muʿāwiya) | = b |
| 25 | ibnmajah 3664 | incomplete | complete (+ Abū Usayd) | = b |

## Totals

| | a | b | c (final) |
|---|---|---|---|
| correct and complete | 1 | 18 | 22 (#20: one ḥawāla path dropped), plus #16 with a name tail |
| correct but incomplete | 14 | 4 | 2 (#8 anna «أن عبد الله قال»; #12 Ṣaḥīfa formula) |
| wrong | 9 | 3 | 0 |
| no chain | 1 | 0 | 0 |

## The fixes made after judging

The «c» column is the final e12. It includes the Musnad fixes below, so c also differs from b on
#17, #19 and #20.

1. «أن X، أخبره» with a comma before the verb now counts as transmission (#7).
2. A name introduced by «أن X حدثه/أخبره» closes the chain unless a transmission follows it
   (#13, matn after Abū Hurayra).
3. «؛ أنه سمع X» continues the chain (#21).
4. The stop-at-the-Prophet test also sees «النبي» (#16).

Plus «حدث(?!ان)», so «مالك بن أوس بن الحدثان» is no longer split at «حدث».

Then the Musnad check (`musdiff.py`) found 1,021 Musnad units losing their chain. Five more
fixes followed:
- Page-gap dot runs inside a name («عبد الله بن . . . . سليمان») are blanked.
- «(ح)» is read as «ح».
- «حدثنا شعبة. وحجاج، أخبرني شعبة» counts as a ḥawāla when everything before the «.» is pure
  isnad. This is Aḥmad's second shaykh, written without «ح».
- «-المعني-» / «، المعني،» may stand between a name and the next transmission.
- «حدثتني / أخبرتني» (feminine) are transmission verbs.

Their Six-Book effect (`extract_fin1_vs_final.txt`): 933 units change, mostly false hops across
«(ح)» or a page marker that are now removed; 5 units lost, 18 gained.

## Musnad Aḥmad (musnad_fusion8 uses this extractor): 30-unit sample (`musnad_d11_sample30.txt`)

- e12 without D11/D12: 0 of 30 complete. 27 end one name early (mostly the Companion), and 4
  carry a false hop or junk.
- Final e12: 25 complete and correct, and 3 correct but incomplete (#10 and #12 stop at the
  story frame, which is right; #16 stops one name early).
  - #28 has a junk name fragment (in a too). #30 had one («بريد بن ابي مريم ي») until the
    word-start fixes below; the final e12 reads «بريد بن ابي مريم > ابي الحوراء».
  - #21 has no chain: the text is a kitāba, «أخذت هذا الكتاب من»; a's chain was junk from
    elsewhere.
- Counts over the 26,890 Musnad units (final e12):
  - Units with a chain: 26,125 → 25,783. The losses (539) are mostly 2-name chains, now dropped
    by D12's ≥ 3 rule, and false-hop chains. Gained: 197.
  - Mentions: 102,564 → 123,056.
  - First chains: 16,505 extended, 1,012 shorter.

## Word-start fixes after this sample (`extract_d11_wordstart_fixes.txt`)

The sample's c column predates three small extractor fixes. None of the 25 Six-Book sample units
changes; Musnad #30 does (above).
- A transmission verb must start a word (or follow «و» or punctuation). Before, «حدثنا» matched
  inside «يحدثنا», «سمع» inside «المسمعي» and «وأنا أسمع», and «حدث» inside «يحدث», which left
  fragments such as «أبو غسان الم» and «ابن جريج ي».
- «يحدث / يحدثنا / يحدثه / يخبر …» after a name lead to the next transmission or close the
  chain, also before Muslim's «؛» and before «.».
- «(وحدث أيضا)» is not a verb.
- fin2 → final over the Six Books: 837 units change, 4 lost, 5 gained. One regression seen in
  the diff: Bukhārī 6007 «عن أبي عثمان النهدي - يحدثه أبو عثمان - عن أسامة» now ends at
  Abū ʿUthmān.
