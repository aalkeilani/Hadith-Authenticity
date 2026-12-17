# Round F1b — Tayalisi + Humaydi parser revision (Claude Code, builder)

For review by Antigravity (second reader). Round-F1 verdict (GOAL.md round 115) named the
classes behind the 18 remaining fails at 87/105. This round adds rules for those classes,
measured on the dev goldens and on a whole-corpus before/after diff.

## Files
- `parse_tayalisi.py`, `parse_humaydi.py` — revised parsers. Shared core identical in both
  (synced by script; only the docstring and the book layer differ). Stdlib only.
- `item6_roundF1b_changes.jsonl` — every unit whose chains or an_subject changed, F1 → F1b
  (21 Tayalisi, 86 Humaydi), with the F1b notes.
- `engine/f1_gate.py` — new gate script: `python engine/f1_gate.py PARSER RAW GOLDEN`.
  Exact match on chains, section, balagha and an_subject; a trap passes when the unit at
  that splitter seq has no chain.

## Gate (author runs dev only)
| Set | F1 | F1b |
|---|---|---|
| Tayalisi dev (25) | 23 | **25** |
| Humaydi dev (25 + 3 traps) | 25 | **28** |
| Dev total | 48/53 | **53/53** |
| Acceptance (52) | 39/52 (Pax, round 115) | **not run by the author — reviewer to run** |

Unit counts unchanged (2,891 / 1,358). Output is byte-identical for LF and CR/LF input and
across runs (checked). Unit boundaries are untouched (no splitter change).

## Rules added (by class)
1. **Relayed source in the terminal's speech** (`relay_link`; the Abu Bakr class, Pax ruling:
   the chain extends to Abu Bakr). `سمعت عليا يقول: كنت إذا سمعت من رسول الله … وحدثني أبو بكر،
   وصدق أبو بكر، أن رسول الله ﷺ` → `…, علي, أبو بكر`, an_subject athar_source appended.
   Fires only when: the terminal has a speech verb before the frame; the frame is first person
   (حدثني/أخبرني, or `أن X حدثني`); X is plainly named (no kin, anonymous, pronoun or
   preposition word; not after a negation like `ما حدثني محدث`); X is not already a link; the
   Prophet is named within 14 tokens; no encounter/question verb and no other named speaker
   (`قال هشام: وأخبرني …`) comes first. Corpus effect: 7 units (T1, T2, T724, T753; H1, H4, H5).
2. **Collector asides glued to a name** (`ASIDE_RX`/`RESUME_RX`): `ثنا الزهري وحفظته منه، قال:
   أخبرني …`, `وكان من عباد أهل المدينة`, `لا نحتاج فيه إلى أحد`, `وكان ثقة`, `كم مرة لا أحصيه`,
   `لم نجده عند غيره`, `ويكنى أبا هبيرة` … dropped only when the chain resumes right after
   (≤80 chars, no frame/quote/Prophet/narration verb inside).
3. **Audition frames the core did not read**: `أنه سمع X` → `قال: سمعت X` (skipped after a
   telling verb, where X is someone else's source); `أنهما/أنهم سمعا X` → `عن X` (keeps the
   conjunction so both routes share X); `سمعاه/سمعوه من X` → `عن X`; `يحدث/تحدث/يخبر (به) (،) عن`
   → `يحدث عن`; `ثنى` = حدثني.
4. **`يسأل` frame**: `سمعت X يسأل Y (عن …؟) فقال/قال: (Y:) سمعت/أخبرني Z` → X is only the
   asker; Y is the link (H884: `… عبد الرحمن بن حميد > السائب بن يزيد > العلاء بن الحضرمي`).
5. **Encounter frames**: `جلست/ذهبت/انطلقت إلى X`, `عدنا/عدت X` added to rule (b).
   Corpus effect: 2 units (T22 → عمر بن الخطاب; H160 → خباب).
6. **Source's own account opening the speech**: `قال: قال الزبير: لما نزلت … يا رسول الله`
   appends X when it opens the terminal's speech (≤4 tokens) and the Prophet follows within
   40 tokens; never the author/recension names (`قال أبو داود:`), never `قال على المنبر`.
7. **Humaydi recension preface**: the volume-opening `أخبرنا أبو (ال)طاهر … حدثنا أبو علي بشر بن
   موسى … الحميدى` now cuts like the short frame (2 units: H108, H475); `الحميدى` with ى.
8. Name forms: trailing `مولاته/مولاه/مولاها` dropped; `حميم` (`أنه مات حميم لها`) is junk.

## Whole-corpus effect (all 4,249 units, F1 → F1b)
- Changed: **21 Tayalisi, 86 Humaydi** units — every one hand-read against its text.
- Chains of ≤2 links (a truncation proxy): Humaydi **127 → 90**, Tayalisi 144 → 142.
- Dropped junk chains: T2373 (`يكنى أبو هبيرة`), H980 (`حفظته منه`), name junk removed in
  T1278/1319/1357/1684 (`… تحدث`), H692 (`كم مرة`), H301 (`لم نجده عند غيره`).

## Regressions and residuals (reported with the wins)
- **No dev regressions.** During development I found and fixed 6 regressions in the diff
  (T39 dual-audition conjunction, T758 `وحدي` inside `وحديج`, T664 encounter skip, H570 aside
  swallowing a narration, author-voice appends T551/585/986/2168, `على المنبر`). None remain in
  the final diff as far as hand-reading shows.
- **Partial chains** (better than F1, still not complete — the author-voice second-route class,
  T1850 type, is NOT solved): H107 `سفيان > المسعودي`, H548 `سفيان > عمرو`, H972
  `سفيان > أبو حازم`, H1249 `سفيان > يحيى بن سعيد`. Chain stops one link after the collector.
- **H389** `زر بن حبيش يقول: قلت لأبي` → `أبيه`. `أبي` may be Ubayy ibn Ka'b (as in H388) or
  "my father"; the core reads kin. Needs a ruling.
- **T1694** link `امرأة من أزواج` — the whole-phrase link is cut at `النبي ﷺ` (pre-existing
  name rule; now reachable).
- **T724** link `الأنصاري` with the gloss `- يعني زيد بن أرقم -` not used; **T2720** name keeps
  `حليف بني زهرة`. Name-form conventions to confirm.
- **H18** (`سمعت أبي يقول: قال عمر`) reaches `زيد بن أسلم > أبيه` but not عمر: kin terminals
  (`أبيه`) do not anchor the speech scan. Left as is.
- **Not attempted**: the appositive truncation (T1650), the author-voice second route with a
  dropped anonymous link (T1850), the gloss trap 250, and the T18 participant ruling (the
  distinguishing rule is in Pax's verdict note, which is not in the repo or reachable on Drive).

## Held-out discipline
I did not open the acceptance goldens. Caveat for the reviewer: the rule classes come from the
round-115 list, which Pax derived from acceptance fails, and the whole-corpus diff necessarily
shows acceptance units too (H18 and H50-type units appeared in it). Rules were written as
classes and checked on all corpus instances, never on a golden label, but the acceptance score
is no longer fully blind. Please weigh it with that in mind.

## For the reviewer
```
python engine/f1_gate.py collaboration/claude_inbox/round-F1b/parse_tayalisi.py data/texts/tayalisi_raw.txt golden/golden_f1_tayalisi_acceptance.jsonl
python engine/f1_gate.py collaboration/claude_inbox/round-F1b/parse_humaydi.py data/texts/humaydi_raw.txt golden/golden_f1_humaydi_acceptance.jsonl
```
Set `PYTHONIOENCODING=utf-8` on Windows. Then spot-check `item6_roundF1b_changes.jsonl`.
