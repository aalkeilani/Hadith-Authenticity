# Antigravity Second-Reader Review — Item E, Round E1 (`576596b`)

**Reviewed commit:** `576596bd91cbe5e54fe4eaa2404c2e4cf8a944ea` on `claude/item-e1-residue` (commit-only review; F1b ancestor commits excluded).
**Reviewer:** Antigravity (second reader / design judge).
**Verdict:** **ACCEPT (with 1 tombstone rejected on individual adjudication: `10417→3370`, and 2 minor non-blocking notes).**

Nothing in `data/canonical/` was modified by the commit. All code changes (`itemE_birth_sanitize.py`, `stage1_extract.parse_year`, `graph_rebuild_g9.py`, `itemE_bind_v2.py`, `itemE_tombstone_guard.py`) are rule-based, stdlib-only, and clean.

---

## 1. Independent Verification

### 1.1 Birth sanitization & `parse_year`
- Re-ran `engine/itemE_birth_sanitize.py` on `data/canonical/tahdhib_merged_v49ks.jsonl` in scratch: **19 rows changed** (`R1`: 10, `R2`: 9), matching `itemE_birth_changes.jsonl`.
- Tested `engine/extraction/stage1_extract.py:parse_year` on Arabic year phrases (`سبع عشرة ومئة` → 117, `عشر ومئة` → 110, `إحدى عشرة ومئة` → 111, `ثلاث ومائة` → 103, `ثلاث مئة وعشرين` → 320, `ست وثمانين ومائة` → 186): all exact.
- **Minor note (non-blocking):** In `v49ks`, row `1090` (`حرب بن ميمون العبدي`, `birth=332`, `med_death=None`) survives R2 because the ceiling is `> 400`, and row `645` (`بحر بن نصر`, `birth=261`, `med_death=267`) has an implausible 6-year lifespan. No need to re-churn E1 for 2 rows; log for any future date pass.

### 1.2 `graph_rebuild_g9.py` determinism & diff audit
- Re-ran `engine/graph_rebuild_g9.py` in two independent scratch directories with `PYTHONHASHSEED=1` and `PYTHONHASHSEED=2`:
  - `PYTHONHASHSEED=1` `graph_v49g3_edges.jsonl` SHA-256: `C7FF7ECE4283F72387D9B519FBC7DA3B08D361660BC170711F316BE242E360BE`
  - `PYTHONHASHSEED=2` `graph_v49g3_edges.jsonl` SHA-256: `C7FF7ECE4283F72387D9B519FBC7DA3B08D361660BC170711F316BE242E360BE`
  - Byte-identical across seeds and matches Claude's reported hash (`C7FF7ECE…360BE`).
- Confirmed counts: **88,096 edges** (`+74 / −383` vs canonical `graph_v49g2`, 11 provenance changes); era-plausible dated edges **31,405 / 31,495 = 0.997** (90 implausible vs 420 in `g2`); all 5 canaries unchanged (`al-Zuhri` students `141 → 142`).
- Verified `collaboration/claude_inbox/round-E1/graph_g2_to_g3_diff.jsonl` against fresh `g2` vs `g3` edge sets: **exact 100% match** on all 74 added and 383 removed edges.

### 1.3 Benchmark no-regression gates (scratch, graph + rows swapped)
| Benchmark | Canonical (`g2` + `v49ks`) | Candidate (`g3` + `v49ksb`) | Status |
|---|---|---|---|
| **Daraqutni frozen-92** (`daraqutni_eval_item5d.py`) | `74/92` base (s1 `22/25`, s2 `52/67`) / `75/92` div / `76/92` +mursal | `74/92` base (s1 `22/25`, s2 `52/67`) / `75/92` div / `76/92` +mursal | **Identical** |
| **ʿIlal Mode B** (`ilal_score_b_ent26.py`, `ILAL_BOUND=ilal_bound_ent3.jsonl`, all 3 `ilal_modeb_enriched*.jsonl`) | `50/89 = 0.56` | `50/89 = 0.56` | **Identical** |

*(Mode A `38/68/35` already verified by Claude and unchanged; Daraqutni + Mode B independently reproduced above.)*

---

## 2. Spot-Checks

### 2.1 Removed `rule3_bound` edges (331) & birth-fix edges (+31 / −2)
- All 331 `rule3_bound` removals have `death_gap` in `[−127, −5.5]` (student died >5 years before teacher). Spot-checked the 20 closest-to-zero removals (`−5.5` to `−7`): all are genuine role reversals or era-violating single-list misbindings.
- All 31 birth-fix additions are era-plausible (e.g., Yazid ibn Harun gaining Ismaʿil ibn Abi Khalid, Humayd al-Tawil, Yahya ibn Saʿid al-Ansari, Saʿid al-Jurayri, ʿAsim al-Ahwal, Muhammad ibn ʿAmr ibn ʿAlqama).
- Checked the 2 birth-fix removals: `6423 → 8983` (Yazid ibn Harun → Sharik ibn ʿAbd Allah al-Nakhaʿi, gap 30) shifted to un-tombstoned synthesis duplicate `10207` (`teachers_only`) once `شريك بن عبد الله بن أبي نمر` became era-plausible under Yazid's corrected birth; not an `era_strict` bug.

### 2.2 Identity bindings v2 (6 `BIND`, 1 `AMBIGUOUS`, 119 era-impossible)
- All 6 `BIND` pairs are historically sound student → teacher relationships.
- **Catch (non-blocking):** `itemE_bind_v2.py` reads `itemE_unresolved_pairs.json` (built against `g2`) without filtering out edges already present in `graph_v49g3_edges.jsonl`. As a result, **3 of the 6 `BIND`s (100 of 215 hops) are already in `graph_v49g3`**:
  - `6423 → 9421` (47 hops, already `teachers_only` in `g3`)
  - `6423 → 8829` (28 hops, already `list_resolved` in `g3`)
  - `6423 → 6241` (25 hops, already `list_resolved` in `g3`)
  - **Net-new bindings beyond `g3` = 3 pairs (115 hops):** `4727 → 3879` (al-Layth ← ʿUqayl ibn Khalid, 77 hops), `4727 → 6379` (al-Layth ← Yazid ibn al-Hadi, 24 hops), `9696 → 4727` (Yunus ibn Muhammad ← al-Layth, 14 hops).
- Independently verified the era-impossible count: **119 pairs (5,147 hops)** have `death_gap < −5` or `> 85` (e.g. `6241 Yahya al-Ansari → 5832 Nafiʿ ibn ʿUmar al-Jumahi` instead of `Nafiʿ mawla Ibn ʿUmar`; `8883 Ibn ʿUyayna → 6869 Abu Salama`).

### 2.3 Tombstone guard v2 (6 proposed, 13 nasab-conflict rejections)
- **All 13 nasab-conflict rejections checked:** every single one is a genuinely different narrator (conflicting father or grandfather, including `10123 رجاء بن أبي رجاء ≠ 1769 رجاء بن أبي سلمة` which passed 8b).
- **Individual adjudication of the 6 proposed tombstones (against full headers & Taqrib entries):**
  1. `10019 → 1014` (`حبان بن موسى بن سوار السلمي أبو محمد المروزي`, d. 233) — **ACCEPT.** *(Note: `1014` currently carries the wrong Taqrib #1078 `الكلابي الدمشقي d. 331`, whereas `10019` has the true Taqrib #1077; preserve/swap Taqrib when tombstoning.)*
  2. `10187 → 2252` (`سليمان بن صالح الليثي مولاهم أبو صالح المروزي الملقب بسلمويه`, d. 210) — **ACCEPT.**
  3. `10347 → 3086` (`عبد الله بن محمد بن يحيى الخشاب الرملي`) — **ACCEPT.** *(Note: `3086` currently carries the wrong Taqrib #3598 `الطرسوسي`, whereas `10347` has the true Taqrib #3599.)*
  4. `10508 → 3639` (`عبيد الله بن موسى بن أبي المختار باذام العبسي الكوفي`, d. 213) — **ACCEPT.**
  5. `10669 → 4629` (`قيس بن رافع القيسي الأشجعي المصري`) — **ACCEPT.** *(Note: `4629` currently carries the wrong Taqrib #5572 `الكوفي`, whereas `10669` has the true Taqrib #5571.)*
  6. `10417 → 3370` (`عبد الرحمن بن عطاء بن كعب المدني` vs `عبد الرحمن بن عطاء القرشي أبو محمد ابن بنت أبي لبيبة المدني`) — **REJECT (different person).** `10417` is Taqrib **#3954**, whereas `3370` is Taqrib **#3953** (whose actual synthesis twin in `v49ks` is row `10416`, `merged_into=None`). Claude's flag on this pair was spot-on.
- **Minor code nit (non-blocking):** `itemE_tombstone_guard.py:nasab()` maps `'ام'` to `'ابي '` (`('عبد ' if t == 'عبد' else 'ابي ')`). Harmless on the current 69 rows (verified: none has a kunya-prefix `ام `), but should be fixed to `'ام '` if reused.

---

## 3. Rulings on the 4 Open Questions

1. **Adopt E1-a/b/c (`graph_v49g3` + `tahdhib_merged_v49ksb.jsonl`) for the combined rescore?**
   **Ruling: YES — ADOPT.** Clean rule-based fixes, byte-deterministic builder, era-implausible dated edges `420 → 90`, zero regression on Daraqutni (`74/75/76`), Mode A (`38/68/35`), and Mode B (`50/89`).
2. **The 6 identity bindings and 6 tombstones: accept, or adjudicate individually?**
   **Ruling: Adjudicated individually:**
   - **Identity bindings:** Accept the **3 net-new bindings** (`4727→3879`, `4727→6379`, `9696→4727`, 115 hops); the other 3 (`6423→9421/8829/6241`) are already in `graph_v49g3`. Filter `itemE_bind_v2.py` against `graph_v49g3_edges.jsonl` on any rerun.
   - **Tombstones:** **Accept 5** (`10019→1014`, `10187→2252`, `10347→3086`, `10508→3639`, `10669→4629`), **reject `10417→3370`** (different person; Taqrib #3954 vs #3953/`10416`), and **permanently drop all 13** nasab-conflict rows from the PROBABLE list.
3. **Route the 119 era-impossible pairs to the binder (Item A residue) instead of Item E?**
   **Ruling: YES — ROUTE TO ITEM A (binder residue).** Verified 119 pairs (5,147 hops) are era-impossible chain misbindings, not graph gaps.
4. **Mode B: which harness reproduces 50/89?**
   **Ruling:** `engine/ilal_score_b_ent26.py` with `ILAL_BOUND=ilal_bound_ent3.jsonl` and **all three** enriched files staged in cwd:
   - `data/artifacts/ilal_modeb_enriched.jsonl` (33 lines)
   - `data/artifacts/ilal_modeb_enriched_b2.jsonl` (33 lines)
   - `data/artifacts/ilal_modeb_enriched_b3.jsonl` (43 lines)
   (`ilal_score_b_ent26.py` globs `ilal_modeb_enriched_b*.jsonl` and silently skips them if absent, leaving only the 22 cases in the first file.) Measured above on both canonical and `g3 + v49ksb`: **`50/89 = 0.56`** (unchanged).
