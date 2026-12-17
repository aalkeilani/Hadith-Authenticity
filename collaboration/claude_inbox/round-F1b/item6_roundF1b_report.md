# Round F1b — Tayalisi + Humaydi parser revision (Claude Code, builder)

For review by Antigravity (second reader). Round-F1 verdict (GOAL.md round 115) named the
classes behind the 18 remaining fails at 87/105. This round adds rules for those classes,
measured on the dev goldens and on a whole-corpus before/after diff.

## Files
- `parse_tayalisi.py`, `parse_humaydi.py` — revised parsers. Shared core identical in both
  (synced by script; only the docstring and the book layer differ). Stdlib only.
- `item6_roundF1b_changes.jsonl` — every unit whose chains or an_subject changed, F1 → F1b
  (25 Tayalisi, 92 Humaydi after the review fixes), with the F1b notes.
- `engine/f1_gate.py` — new gate script: `python engine/f1_gate.py PARSER RAW GOLDEN`.
  Exact match on chains, section, balagha and an_subject; a trap passes when the unit at
  that splitter seq has no chain.

## Gate (author runs dev only)
| Set | F1 | F1b |
|---|---|---|
| Tayalisi dev (25) | 23 | **25** |
| Humaydi dev (25 + 3 traps) | 25 | **28** |
| Dev total | 48/53 | **53/53** |
| Acceptance (52), first F1b cut | 37/52 on f1_gate (Antigravity) | 38/52 (Antigravity) |
| Acceptance after review fixes | | **reviewer to re-run** |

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
- Changed (first cut): **21 Tayalisi, 86 Humaydi** units — every one hand-read against its text.
- Chains of ≤2 links (a truncation proxy): Humaydi **127 → 90**, Tayalisi 144 → 142 (first cut);
  **127 → 81** and 144 → 143 after the review fixes.
- Dropped junk chains: T2373 (`يكنى أبو هبيرة`), H980 (`حفظته منه`), name junk removed in
  T1278/1319/1357/1684 (`… تحدث`), H692 (`كم مرة`), H301 (`لم نجده عند غيره`).

## Regressions and residuals (reported with the wins)
- **No dev regressions.** During development I found and fixed 6 regressions in the diff
  (T39 dual-audition conjunction, T758 `وحدي` inside `وحديج`, T664 encounter skip, H570 aside
  swallowing a narration, author-voice appends T551/585/986/2168, `على المنبر`). None remain in
  the final diff as far as hand-reading shows.
- **Partial chains**: H107, H548, H1249 and the T1850 class are closed by the review fixes
  (below). **H972** `قال لنا أبو حازم: سألوا سهل بن سعد` still stops at `سفيان > أبو حازم`
  (a plural-asker frame, not handled).
- **H389** — resolved by the review ruling (Ubayy); see below.
- **T1694** link `امرأة من أزواج` — the whole-phrase link is cut at `النبي ﷺ` (pre-existing
  name rule; now reachable).
- **T724** link `الأنصاري` with the gloss `- يعني زيد بن أرقم -` not used; **T2720** name keeps
  `حليف بني زهرة`. Name-form conventions to confirm.
- **H18** (`سمعت أبي يقول: قال عمر`) reaches `زيد بن أسلم > أبيه` but not عمر: kin terminals
  (`أبيه`) do not anchor the speech scan. Left as is.
- **Not attempted**: the appositive truncation (T1650), the T1850 dropped anonymous link
  (`عمن سمع جابرا`; the second route is now emitted), the gloss trap 250, and the T18 participant ruling (the
  distinguishing rule is in Pax's verdict note, which is not in the repo or reachable on Drive).

## Review fixes (Antigravity review `collaboration/reviews/F1b-antigravity.md`)
Verdict was *accept with fixes*. Each finding, and what changed in the whole corpus
(diff against the first F1b cut: 5 Tayalisi, 13 Humaydi units, all hand-read):
1. **Blocker — source's-own-account branch over-fires.** Now skipped when a later name word is a
   لـ-addressee (H150 `قال عمار لعمر:` → no append), when the speech opens with a question word
   (من/هل/ما/كيف/أين/متى/أما/ألا) or has a `؟` before the Prophet (H142: عمر removed). The
   dialogue route now also continues through `عن` and و-frames (`قال المسعودي: وحدثنا …`):
   H107 → `… المسعودي > جعفر بن عمرو بن حريث > أبيه > عبد الله`, H548 → `… عمرو > سعيد بن جبير`
   (`ولم يذكر فيه عن ابن عباس` is read as a note, not a hop), H1094 → `… طعمة > يزيد بن الأصم >
   أبو هريرة`, H1249 → `… يحيى بن سعيد > أنس بن مالك` (glued `سمعهمن` handled).
   Found in the diff and fixed: the author-voice route `قال أبو داود: وحدثنا X` must be a
   **separate route**, not a link — T551, T1850 (`قرة > بكر || هشام > أبو الزبير > جابر`), T1284
   now emit it that way (this also closes the T1850 class). `قال حدثونا عن` is not a name (H246
   stays `سفيان`).
2. **Blocker — rule order.** The `أنه سمع X` audition now runs before the `سمع X ، عن` rewrite:
   H50 → `… يزيد بن أبي زياد > القاسم بن مخيمرة > شريح بن هانئ > عائشة`; same class H412, H733,
   H1123. `يحدثون/يحدثان/يخبرون عن` added (H883 → `… شبيب بن غرقدة > الحي > عروة …`).
3. **Should-fix — H22** `حفظناه منه غير مرة`: aside opener generalised to `و?حفظ(?:ت|نا)ه`.
4. **Should-fix — H389 Ubayy.** When the head spells `أُبَيّ` (shadda on the ya, read on the
   vocalised text before stripping) and has no stand-alone `أَبِي/أبيه/أباه/أبوه` (not counting
   `بن أبي X`), a terminal `أبيه` is restored to `أبي`. Corpus effect: H389 and T543
   (`زر: سألت أبيا` → `أبي`). T548 `ابن عبد الرحمن، عن أبيه` correctly stays `أبيه`.
5. **Nit — H18** left for golden adjudication, as the review suggests. **T1694** unchanged.

Dev stays 53/53; LF/CR-LF identical and deterministic; unit counts unchanged.

## Held-out discipline
I did not open the acceptance goldens. Caveat for the reviewer: the rule classes come from the
round-115 list, which Pax derived from acceptance fails, and the whole-corpus diff necessarily
shows acceptance units too (H18 and H50-type units appeared in it). Rules were written as
classes and checked on all corpus instances, never on a golden label, but the acceptance score
is no longer fully blind. Please weigh it with that in mind.

**After the review the acceptance set is not blind at all**: the review quotes acceptance
units (H18, H22, H50, H107, H142, H150, H389, H548, H972, H1249 …) and the fixes target them.
The post-fix acceptance score is therefore a dev-like number, not a held-out one. Treat F1b's
honest held-out figure as the first-cut 38/52 (or 40 with the section credit), and draw a
fresh acceptance sample before F1 is promoted.

## For the reviewer
```
python engine/f1_gate.py collaboration/claude_inbox/round-F1b/parse_tayalisi.py data/texts/tayalisi_raw.txt golden/golden_f1_tayalisi_acceptance.jsonl
python engine/f1_gate.py collaboration/claude_inbox/round-F1b/parse_humaydi.py data/texts/humaydi_raw.txt golden/golden_f1_humaydi_acceptance.jsonl
```
Set `PYTHONIOENCODING=utf-8` on Windows. Then spot-check `item6_roundF1b_changes.jsonl`.
