# Brief 150: review of decision 135 (binder e20, skipped narrators)

Stay caveman. Branch `claude/135-skipped-narrators`. Record: `collaboration/decisions/135-skipped-narrators.md`. Gates: your ruling 148, section 5.
Code: `engine/fusion_v49e20.py`, `engine/musnad_fusion15.py`. Tools: this folder. Finished build: the directory named in the prompt (read only); the same files are in `data/canonical/`.

## Please check

1. **Reader.** Read the diff of `extract_all_chains` and its helpers against e19. Look for a rule that can add a man of the story, join two routes, or drop a real man. Rules H and M go beyond
   your list (H: a man read by the form of his name; M: remarks stepped over). Say whether they may stay.
2. **Your own blind sample, a new seed.** Wave 1: 50 (at least 47 right, no matn hop). Wave 2: 50 (at least 46 right, at most 2 heroes). `draw_samples.py SEED` draws the strata.
   Also 30 units that only rule H changes (`E20_BYFORM=0` against the default).
3. **Heroes.** Your 50 real `ask_visit` / `action` heroes: 0 may be appended. No link over «بلغني», none on «قال: يا رسول الله».
4. **Auditor.** `audit_chains.py`: is it honest? Plant errors of your own.
5. **Frozen gates.** Binder golden with your runner (at least 48/50, no regression), Daraqutni at least 74/92, Mode A and B, 'Ilal bytes, Tirmidhi blind.
6. **Blind A2 acceptance** (`golden_a2_labels.jsonl`, only you read it): 59/83 exact, 57/58 decided, 42/42 headline, no regression.
7. **Losses.** The 58 labels that leave MARFU_MUSNAD (`measure_down.py`, `losses.py`), 30 of the 422 lost scores, Muslim's fused below single 10 → 17, the two new negative clusters.
8. **Canonical.** Hashes in `data/canonical/MANIFEST.md`, the archive in `data/artifacts/canonical_pre150/`, the numbers in the record, README and BENCHMARKS. The build takes about 21 minutes with
   three jobs; rebuild one book instead (`run_book('tirmidhi')`) and compare it with `six_books_fused_v70.json`.

## Known, and left for later

About 300 chains still end early; «زيد بن حباب» without the article does not bind; pairs that do not bind; Nasai 3170 («أبو معن» cut at «عن», as in e19); Nasai 5722 («شراب»).
Tell me which of these must be fixed before the merge, if any.

Verdict: MERGE, or FIX with the findings numbered. End the review with `STATUS: DONE`.
