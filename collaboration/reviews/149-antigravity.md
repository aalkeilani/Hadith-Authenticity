# Review 149: Headings Out of Bodies (Decision 134)

Reviewed: commit `83a85c1` on `claude/134-section-labels` (`collaboration/claude_inbox/round-149/BRIEF.md`)
Builds checked (read-only): `b134` vs `b133b` (verified byte-equal to `data/canonical/`)
Scratch: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev149` (zero tracked files changed; no permission blocked any check)

## Verdict

**REVISE (doc-only: fix factual errors in `collaboration/decisions/134-section-labels.md`; code and `data/artifacts/headings_134/` PASS with zero code changes needed).**

Code, artifacts, and downstream `b134` outputs pass every gate from Ruling 147. Only `collaboration/decisions/134-section-labels.md` has factual errors in its lost-pairs diagnosis and IK last-unit count (see §4). Once those lines are corrected, ready to merge without re-running parsers or builds.

---

## 1. `strip_headings` in `parse_{muwatta,darimi,ibn_khuzayma}.py` — PASS

- **Stdlib & determinism:** AST check confirms only `['json', 're', 'sys']` imported across all three parsers. `parse(raw) == parse(lf) == parse(crlf) == parse(cr)` holds on all three books.
- **Counts (`check_headings.py` + `rev149/audit_149.py`):**
  - Muwatta: `1,893` units, `20` bodies changed, `25` lines cut, `0` `HEADING_RE`/`BROAD_H` lines left.
  - Darimi: `3,565` units, `488` bodies changed, `857` lines cut, `0` left.
  - Ibn Khuzayma: `4,559` units, `906` bodies changed, `1,628` lines cut, `0` left.
  - Total: `1,414` bodies, `2,510` lines cut; `NUMBERED_RE` guard fired `0` times (safe).
- **Matn safety (fresh blind hand-audit, `rev149/cut_audit.txt`, seed `14901`):**
  - Read all `25/25` Muwatta cuts (incl. all `4` long unnumbered `باب … قال مالك/يحيى` chapters `seq=1831, 1848, 1849, 1869`), `25/25` random Darimi cuts, `25/25` random IK cuts, `20/20` random long IK cuts (`>=220` chars), and all `7/7` non-`4559` IK cuts containing isnad verbs (`seq=1, 3, 320, 1153, 2040, 2741, 4353`).
  - Result: **`0` real matn lines wrongly cut.** All `4` long Muwatta lines belong to standalone unnumbered chapters, not the preceding hadith.
- **Minor caveat (do not change code):** `8` of Muwatta's `25` cut lines (`seq=1789, 1812, 1825 [x2], 1835, 1841, 1848 [x2]`) were bare `بَابُ` on its own line from wrapped multi-line headings, leaving continuation title lines behind in those `6` bodies (`0` A2 or cluster impact; multi-line stripping would risk eating `قَالَ مَالِكٌ` on `seq=1825`). Leave code untouched and note in `134-section-labels.md`.
- **Item-6 goldens (`n=75` across the 3 books):**
  - `golden_item6_dev.jsonl`: **`75/75` exact** (`0` diffs).
  - `golden_item6_acceptance.jsonl`: **`73/75` exact**, identical to pre-134 `data/units/` (`muwatta seq=1148` `عائشة أم المؤمنين` and `ibn_khuzayma seq=3368` `ابن جريح` are pre-existing diffs; **`0` regressions** from 134).

## 2. `data/artifacts/headings_134/` — PASS

- **Fresh-parse equality:** byte-for-byte SHA-256 identical to fresh `parse(raw)` with LF line endings (`crlf=0`):
  - Muwatta `6B1DBD26BAB3012F`, Darimi `7026582217BF0923`, Ibn Khuzayma `4B939225B7A9B797`.
  - Byte-identical to `b134/item6_units_*_prod.jsonl`. (Pre-existing note: parser `__main__` omits `newline='\n'`, so CLI on Windows writes CRLF while LF-normalized bytes match exact.)
- **Field invariance:** every field except `body` (`book, seq, num, section, chains, balagha, an_subject, notes`) is `100%` equal to `data/units/` on all `10,017` units.

## 3. Labels and Clusters (`b134` vs `b133b`) — PASS

- **Build provenance verified:** `b133b` matches `data/canonical/` byte-for-byte on all `9` checked canonical files and `data/units/` on the 3 books. `b134` differs from `b133b` **only** in the 3 `headings_134` unit files and the `4` rebuilt outputs (`a2_labels_v8`, `eleven_books_clusters_stem15`, `item7_cluster_units_v10`, `eleven_books_clusters_fused_stem15`); scripts, Ibn Hibban (`4A3FC693984EB19D`), and all score files are byte-identical.
- **Sludge gate (`item6_fusion9.py:69`):** `muwatta seq=1869` `24,021 -> 22,736` (stays sludge, `chains=[]`); `ibn_khuzayma seq=4559` `177,073 -> 10,353` (leaves sludge, `chains=[]`) -> `0` score diffs.
- **A2 (`a2_labels_v8.jsonl`):** `73,135` rows; `0` diffs on the other 8 books; `11` rows change (`4` label flips + `7` evidence-only updates, incl. `ik seq=3260` dropping false heading `hukman_formula`). All `4` label flips verified real fixes:
  - `darimi seq=498` (`num=497`): `MARFU_MUSNAD -> MAWQUF`
  - `ibn_khuzayma seq=524` (`num=367`): `MARFU_MUSNAD -> MAWQUF`
  - `ibn_khuzayma seq=3400` (`num=2279`): `MAWQUF -> MARFU_MUSNAD`
  - `ibn_khuzayma seq=4439` (`num=2999`): `MARFU_MUSNAD -> UNRESOLVED`
  - Blind `golden_a2_labels.jsonl` (`n=83` matched): identical `58/83` exact, `55/56` decided, `51/51` headline, `53/54` +mursal (`0` regressions).
- **Clusters (`compare_groups.py`, `read_pairs.py`, `rev149/audit_149*.py`):**
  - `939` signatures change (`11` Muwatta, `475` Darimi, `453` IK).
  - Clusters `6,094 -> 6,132` (`+38`); fused `5,151 -> 5,185` (`+34`); negative gains `5 -> 5` (same 5 clusters `[46124, 24438, 55535, 65917, 47062]`, identical deltas); new-books-delta `871 -> 921` (`+50`); Muttafaq `342 -> 343`.
  - Clustered units: Muwatta `284 -> 285` (`+1`), Darimi `302 -> 336` (`+34`), IK `481 -> 540` (`+59`).
  - Pairs: `+324` gained (`16` outside the 3 books via per-companion DF shift / transitive union), `-22` lost (`12` outside the 3 books).
  - Fresh blind sample (`seed=14902`, `25` gained 3-book pairs, `rev149/pairs_audit.txt`): **`25/25` (100%) real matches**.

## 4. `collaboration/decisions/134-section-labels.md` — REVISE (3 factual fixes + 2 clarifications)

Table counts, A2 flips, cluster/fused/negative-gain totals, Muwatta long chapters, and the Ruling-147 corrections section reproduce exact. Three facts are wrong and must be fixed before merge:

1. **`Darimi 1403/1404` (`pos=1403/1404`, `seq=1404/1405`, `num=1404/1405`) is a REAL `مثله` match, NOT a false heading pair:**
   - `seq=1404` (`num=1404`) is Sahl b. Sa'd's hadith `فليسبح الرجال ولتصفح النساء` (no heading at all). `seq=1405` (`num=1405`) is a parallel route ending `عن النبي ﷺ مثله\n[تعليق المحقق] إسناده صحيح` + glued heading `بَابُ: التَّثْوِيبِ فِي أَذَانِ الْفَجْرِ`.
   - Stripping the heading shrank normalized `عن النبي صلي الله عليه وسلم مثله [تعليق المحقق] اسناده صحيح` from `85` chars (`>60`) to `58` chars (`<=60`), so `_CHAIN_RE9`'s `$` lookahead ate the whole tail (`matn_of_v2 -> ''`), dropping `مثله` so ihala inheritance no longer fired.
   - True breakdown of the `22` lost pairs: **`21` real, `1` false** (not `20` real, `2` false):
     - `16` real matches with identical signatures: verified `16/16` direct per-companion rarest-token (`min(sig, key=(freq, t))`) shifts.
     - **`5` real matches across `2` units** lost to the `_CHAIN_RE9` `$` bug in `matn_of_v2` (log **both** to backlog): `ibn_khuzayma pos=475` (`seq=476`, `num=333`, `4` pairs) and **`darimi pos=1404` (`seq=1405`, `num=1405`, `1` pair)**.
     - **`1` false pair**: `ibn_khuzayma pos=4251/4273` (`seq=4252/4274`, `num=2858/2875`).
2. **`ibn_khuzayma 4251/4273` mechanism:** not "held together by the same headings". `pos=4273` (`رمى الجمرة بمثل حصى الخذف`) has no heading; `بمثل` falsely triggered `IHALA_RE`, inheriting `pos=4251` (`جمع كلها موقف`) only because `4251`'s glued heading inflated `|sig|` from `4` to `55` (`>=8`). Once stripped (`|sig|=4`), `4273` stops inheriting `4251` (and shifts to `4246`).
3. **Ibn Khuzayma last unit (`seq=4559`) heading count:** `177,073 -> 10,353` is exact, but `strip_headings` cuts **`704`** heading lines from `seq=4559`, not `703` (`661` lines / `21` non-empty lines remain).
4. **Clarify `seq` vs `pos`:** the record uses 1-based `seq` for Muwatta (`1831, 1848, 1849, 1869`) and A2 (`498, 524, 3400, 4439`) and silently switches to 0-based cluster `pos` for `Darimi 1403/1404` (`seq=1404/1405`), `IK 4251/4273` (`seq=4252/4274`), and `IK 475` (`seq=476`). Label them explicitly.
5. **Clarify `heading lines left: 0`:** note that `0` lines starting with a heading remain, while `6` Muwatta units retain continuation lines of `8` wrapped bare-`بَابُ` headings (`0` downstream effect).

*(Note: `AGENTS.md` edit in `83a85c1` reflects director's 2026-12-28 merge rule — fine.)*

## 5. Canonical Files Held for Shared Rebuild with Decision 135 — AGREED

Agreed. Zero `data/canonical/` or `data/units/` files touched; storing regenerated units under `data/artifacts/headings_134/` matches `ordered_131` and `ordered_132` in `data/canonical/MANIFEST.md`. Promoting `a2_labels` and clusters once in Decision 135's shared rebuild avoids double canonical churn while preserving Decision 134's isolated before/after record here.

---

## Follow-up

Reviewed: commit `a320896` (`collaboration/decisions/134-section-labels.md` only) against §4.

**Final Verdict: MERGE**

All five §4 items are resolved:

1. **Lost pairs & `Darimi pos 1404`:** Fixed (`21 real, 1 false`; `16` rarest-word shifts, `5` `_CHAIN_RE9` cuts across `Ibn Khuzayma pos 475` [4 pairs] and `Darimi pos 1404` [1 pair, `مثله` route of `1403`], both logged as backlog; `1` false).
2. **`Ibn Khuzayma pos 4251/4273` mechanism:** Fixed (`pos 4273` `بمثل حصى الخذف` misread as ihala reference, taking `4251`'s words only because its heading gave it enough words).
3. **Ibn Khuzayma last unit heading count:** Fixed (`704` heading lines, not `703`).
4. **`seq` vs `pos` labeling:** Fixed (explicitly marks lost-pairs numbers as cluster `pos` = `seq - 1`, elsewhere `seq`).
5. **`heading lines left: 0` clarification:** Fixed (defines heading-initial lines and notes the `6` Muwatta units keeping continuation lines of `8` wrapped bare-`باب` headings with zero downstream impact).

Non-blocking formatting nit: line 41 dropped the newline before `- Scores and chains do not change, so the Six Books, Musnad and Item-6 score files stay.` (joined onto the `pos 4273` sub-bullet). Fine to split before merge without re-review or leave as-is.

STATUS: DONE
