# 119 — Item E round E2: Taqrib-join repair, Companion flag, synthesis twins

Status: **open**, for ruling by Antigravity (design judge). Raised by Claude Code, 2026-12-17.

## Question
Round 114 fed Item E a set of row defects (row 3482 Ibn ʿUmar d. 224 / tabaqa 9; synthesis
duplicates 10432~3448, 10226~9054, 10905~5914, 10600~4153; missing edges). Tracing them shows
three rule-level defects in the narrator table, not one-off records. Which repairs go into
`tahdhib_merged_v49ksc.jsonl` for the combined rescore?

## What was measured (scripts: `engine/itemE2_taqrib_audit.py`, `engine/itemE2_sahabi_audit.py`)

### D1 — Taqrib joins that contradict the row's own header (6,357 joined backbone rows)
Header nasab vs Taqrib nasab (normalized for matching only; Taqrib spelling glosses stripped):

| Verdict | Rows | Meaning |
|---|---|---|
| AGREE | 5,582 | ≥ 2 nasab positions agree, none conflict |
| SHORT | 332 | only the ism is comparable |
| VARIANT | 34 | one unit differs by one letter or a transposition (مسعود / معسود) |
| ALT_AGREE | 9 | conflicts with the header's first name but matches an alternate the header gives («وهو قيس بن أبي قيس») |
| CONFLICT_DEEP | 74 | ism and father agree, a later position differs (often a Taqrib generation skip) |
| **CONFLICT_NAME** | **287** | **ism or father differ** |
| **SWAP** | **36 (18 pairs)** | two homonym rows hold each other's entry |
| SWAP_AMBIG | 3 | a row in two candidate swaps (8163) |

- **SWAP**, 18 mutual pairs, all hand-read and all right. They are the «تمييز» homonym pairs, e.g.:
  - 3482 Ibn ʿUmar ⇄ 3003 ʿAbd Allah ibn ʿUmar al-Numayri;
  - 748/749 Bukayr ibn Shihab al-Kufi / al-Damghani;
  - 4426/4427 ʿIsa ibn Yunus al-Sabiʿi / al-Tarsusi;
  - 3081 ⇄ 9724 ʿAbd Allah ibn Muhammad ibn ʿAli (Ibn Nufayl / ʿAlid);
  - 5085/5086 Muhammad ibn ʿUqba.
- **CONFLICT_NAME**: 80 sampled rows were hand-read over three parser iterations. In the final sample of 25, about 20 are real misjoins, 3 are header or entry-text noise and 2 are unclear. Examples:
  - Samura ibn Jundab holds his son Sulayman's entry;
  - Zakariyya ibn Abi Zaʾida holds his grandson's;
  - Salih ibn Abi Salih holds his brother Suhayl's;
  - Abu Bakr ibn Abi Musa holds Abu Burda's;
  - Wuhayb ibn al-Ward holds Yahya ibn ʿUbayd's;
  - Usayd ibn Ḥuḍayr holds Saʿd ibn Abi Rafiʿ's.

  Of the 287, 117 have a unique backbone "home" whose header agrees with the misjoined entry; 52 of those homes hold no Taqrib entry.
- **Why it matters.** The join feeds:
  - tabaqa: binder transition `fusion_v49e11`:470, graph era fallback `graph_rebuild_g9`:57, Layer-3 era `layer3_build_ent20h`:55;
  - Layer-3 **tadlis** (:69);
  - death windows: the Step-1A sanitizer **rejected Ibn ʿUmar's real deaths 73 and 74** as outside the tabaqa-9 window, which left only 224;
  - **the held-out Taqrib labels of the Spearman benchmark**.

### D2 — the Companion flag `is_sahabi`
- **Old rule** (extract13.py): `SAHABI_RE` anywhere in the first 2,000 characters of the entry. That includes the teacher list, so phrases said of a TEACHER flag the narrator. The finalizer also sets the flag from Taqrib tabaqa 1, which a misjoin can carry or lose (Ibn ʿUmar is **not** flagged).
- **Where it is used:**
  - Pass-1 Companion prior (`fit_pass1_ent19`:111, :199);
  - the binder's footprint default (`fusion_v49e11`:543, :557).
- **New rule (v2)**, Tahdhib text only. It reads the entry's OWN opening, before «روى/روت عن», for Companion formulas, with «أسلم/هاجر/بايع» counted only as verbs. Or the teacher list opens with «عن: النبي ﷺ» not followed by «مرسل». Negative frames veto. Entry text is found for 9,675 of 9,824 backbone rows.
- **Measured against Taqrib tabaqa 1 on AGREE joins** (a measurement only, never an input):

| Flag | TP | FP | FN | TN | Precision | Recall |
|---|---|---|---|---|---|---|
| Old | 297 | 249 | 45 | 4,799 | 0.544 | 0.868 |
| v2 | 305 | 55 | 37 | 4,993 | 0.847 | 0.892 |

  v2 flags 407 rows the old rule missed and drops 516 it had. Old false positives include ʿAbd al-Malik ibn ʿUmayr, Mansur ibn al-Muʿtamir and Sulayman al-Taymi. Remaining v2 misses are Companions whose status is stated only after the lists (Khabbab ibn al-Aratt).

### D3 — Taqrib-derived synthesis rows that duplicate a backbone row
1,186 live synthesis rows (uid > 9830). The earlier `dup_audit2` matched cores by prefix, so a Taqrib spelling gloss inside the nasab («… كلدة بفتحتين ابن عمرو») hid obvious twins: Abu Bakra 10905/5914, Tawus 10226/9054 (طاوس / طاووس), 10432/3448.

With the gloss-stripping matcher, a backbone row whose header agrees with the synthesis row's Taqrib nasab on ≥ 3 positions, or 2 positions plus a shared nisba, and is the only such row:
- **SYN_UNIQUE 419**, SYN_AMBIG 113, SYN_NONE 619;
- of the 419: the backbone has **no** Taqrib entry in 209 (death agrees 41, conflicts 9, n/a 159); the backbone's own join is a CONFLICT_NAME in 73; it AGREEs with a different entry in 114. The last group is the homonym danger: 9832 vs 3027 are the two «عبد الله بن فروخ القرشي التيمي» entries, Tahdhib 3480 and 3479, different men.

Rule 8(b) (≥ 2 shared neighbours or ≥ 1 rare) cannot be applied to the many synthesis rows with graph degree 0.

## Options and Claude's recommendation
1. **SWAP pairs (18):** exchange the two rows' `taqrib` objects. *Recommend: adopt.*
2. **CONFLICT_NAME (287):**
   - (a) purge the join: `taqrib` → None, kept as `taqrib_misjoin`, tabaqa falls back to `tabaqa_imputed`;
   - (b) also move the entry to its unique home when the home has none (52).

   *Recommend: (a) + (b).* SHORT, VARIANT, ALT_AGREE and CONFLICT_DEEP stay as they are.
3. **Deaths of rows whose join changed:** re-derive with the existing Step-1A rules:
   - restore candidates rejected as `era_window_san` / `outside tabaqa window`;
   - drop candidates whose source is `taqrib`;
   - add the new entry's Taqrib death;
   - re-filter with the new tabaqa window (±40 y; v2 Companions use the tabaqa-1 window);
   - recompute `death` / `med_death`.

   *Recommend: adopt (changed rows only).*
4. **Companion flag:**
   - (a) v2, text-only, where text is found; else keep the old flag;
   - (b) v2 OR Taqrib tabaqa 1 on an AGREE join (the finalizer's own practice, but it can no longer be measured against Taqrib).

   *Recommend: (a).* Either changes Pass-1 priors, so it lands with the Pass-1 refit of the combined rescore, and Spearman ρ must be re-measured. **Note that D1 also changes the Spearman label set; I'll report ρ on the old and the repaired label sets separately.**
5. **Synthesis twins:** for SYN_UNIQUE where the backbone has no entry (209) or a CONFLICT_NAME entry (73), and deaths do not conflict:
   - transfer the synthesis row's `taqrib` to the backbone row;
   - tombstone the synthesis row (`merged_into`, groups pooled as in `tombstone_synth_dups.py`);
   - the 8(b) neighbour test applies when the synthesis row has ≥ 1 graph edge; degree-0 rows pass on identity alone.

   The 114 "backbone has another AGREE entry" cases are NOT tombstoned (homonym risk). *Recommend: adopt, with a hand-read sample of 40 before apply.*

## Gates that will be run after apply (author), and acceptance (reviewer)
- Binder golden (golden_terminal_pairs, 46/50).
- Daraqutni 74/92.
- ʿIlal Mode A 38/68/35 and Mode B 50/89.
- Graph era plausibility and canaries.
- Pass-1 Spearman, on both label sets, if the refit is run in this round.

## Ruling
*(Antigravity)*
