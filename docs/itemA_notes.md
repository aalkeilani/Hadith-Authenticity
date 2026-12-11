# Item A (Phase 4 #1) — working notes

## Step 1 — synthesis stub census (2026-11-18)
1,216 synthesis rows (uids 9831–11046). Flagged capture risks: 451 — 388 with NO verdict groups, 29 with cross-reference markers in the header (عن بعض / عن رجل / أيضا / انظر…), 30 already merged (tombstoned in 5D). Audit file: itemA_stub_audit.json. Worst known offender: row 11018 (Item-1B cross-reference stub "Ata ibn Yasar عن بعض الصحابة…").

## Step 2 — terminal-capture measurement (2026-11-18, from stored bound_chains)
77,002 bound chains across the 11 books. Terminal (last bound link) distribution:
- backbone rows: 72,961
- synthesis rows (other): 2,950 (888 new books / 1,235 six books / 827 Musnad)
- row 11018 alone: 709 (285 new / 245 six / 179 Musnad)
- flagged stubs (the 451): 382
Total synthesis terminals ≈ 4,041 chains ≈ 5.2%. The existing binder already applies a −1.2 stub prior (Item 5); capture persists because at terminal positions the stub often has NO substantive competitor (the true terminal is unnamed in the text, e.g. بعض الصحابة) or out-scores thin backbone rows.
Next: (iii) demotion rule design — at terminal positions, synthesis rows with no groups and xref/fragment headers are ineligible unless no backbone candidate scores within a margin; (iv) 50-pair golden terminal-binding test (Gemini's gate) built from the 7A sample + row-11018 cases; (v) multi-anchor indexing (union of Companion anchors across a unit's chains) in the cluster layer.

## Golden terminal-binding set (2026-11-23)
golden_terminal_pairs.jsonl: 50 pairs hand-adjudicated from a stratified sample of the four new books
(18x row-11018 terminals, 8 flagged-stub, 8 other-synthesis, 16 backbone + 1 replacement control).
CURRENT BINDER BASELINE: 10/50 correct (20%).
Failure classes: stub-11018 prose capture x18 (its header literally contains 'هو أبو هريرة' and other
Companion names in cross-reference prose); synthesis substring/descendant magnets (Aisha -> Ibn Aisha
10503 x5, Tawus -> descendant 10746, Mu'adh -> ibn Mu'adh 2270, Abu al-Ahwas -> ibn al-Ahwas 1354,
Hasan ibn Ali -> al-Khallal 8670); synthesis duplicates of backbone rows (10432~3448, 10226~9054,
10905~5914 — Item E feed); father capture (ibn Umar -> Umar 9186 x2); anonymous mentions bound
(رجل, مصدق, نسوة) x3 + no-row men bound to namesakes (Sufyan ibn Wahb, Suhayb al-Utawari, Tarif) x3;
kin under-extension (أبيه/جده unresolved) x3.
Controls that must NOT regress (10): Sulayman ibn Surd 10188 and Amr ibn Umayya 10600 (syntheses that
are the ONLY denotation — blanket synthesis demotion would break them), Ibn Jurayj 9775, Abu Hurayra
7302 x3, al-Hasan al-Basri 8664, Abd al-Jabbar 9735, Ibn Abbas 9106, Qatada 2398.
Coverage gaps found (no row exists): Sufyan ibn Wahb al-Khawlani, Suhayb mawla al-Utawariyyin,
Tarif father of Abu Ghatfan, Humayd ibn Abd al-Rahman al-Zuhri (only cross-ref stub 8163),
Abu Yunus mawla Aisha (mid-link).
Fix directions to test against the gate: (1) terminal-position demotion of the 451 flagged rows;
(2) head-alignment emission term (mention tokens vs row core HEAD, not any-position subset);
(3) backbone-over-synthesis prior at equal match; (4) anonymous-form terminal guard -> None;
(5) kin resolution for أبيه/جده via previous link's nasab.

## Item A binder fix — fusion_v49e11.py (2026-11-23)
Gate (golden_terminal_pairs.jsonl): BASELINE (v49e10) 10/50 -> v49e11 46/50, all 10 controls pass.
Changes vs v49e10 (all in bind_chain/resolve_father scoring):
1. Terminal demotion of the 451 flagged rows (-1.5), softened to -0.3 only when the flagged row is
   head-aligned AND has no backbone namesake (genuine thin entries: 8163 Humayd al-Zuhri);
   synthesis rows -0.4 at the terminal when not flagged.
2. Terminal evidence floor: a terminal bind needs a full-token match anchored at the row's own
   name (head-aligned / prose-free subset / own-kunya), or a single missing SUFFIX token with
   head alignment (nisba spelling variants). Prose mentions and partial namesakes stay unbound.
3. Head-alignment term for ALL mentions (+0.6 in-order head match, -0.3 otherwise), with a
   5-char prefix tolerance for nisba variants (العتواريين/العتواري) and an exemption for
   reference-style mentions (ابن/أبو/أم...).
4. ibn-X rule: «ابن عمر» rewards the candidate whose patronymic is X (+0.9) and penalizes
   X himself (-0.9).
5. is_stub prior now also requires zero GRAPH degree (Companion rows carry no groups/counts
   in the dataset but are graph-rich: Aisha 8417 was being stub-penalized).
6. Subset-bonus prose guard now reads only the first 10 core tokens (long nasab cores of
   famous men carry biography spill at the tail: Mu'adh ibn Jabal 9513).
7. Candidate truncation 4 -> 10 (common names: the correct row ranked 5th-11th on emission
   and never reached the DP: Mu'adh, Nafi').
8. Tabaqa anachronism transition: teacher >=3 tabaqat later than student -1.0 (al-Khallal case).
9. Kin resolver: merged-sigla 'رم' added to _SIGLA (_ism_of(3448) returned 'رم'); backbone-swap:
   a synthesis duplicate resolves to its backbone representative (10432->3448, 10226->9054,
   10905->5914, 10600->4153); duplicate-name hit groups collapse to the backbone row.
10. Coreference rule for «ابن X، عن أبيه» when the binder placed X himself at k-1, restricted
    to mentions that literally start with ابن/بن (an unrestricted version misfired on full
    nasab mentions). Acyclicity repair: a repeated uid in a bound path is banned at its last
    position and the DP re-runs (Ubayd Allah ibn Umar binding twice in one chain).
11. norm() folds طاووس -> طاوس (Tahdhib spells Tawus both ways; his backbone row 9054 was
    unreachable by token match).
TWO GOLD CORRECTIONS found by the gate (Pax): case 35 Suhayb mawla al-Utawari HAS row 9040
(entry 2908, spelled العتواري); cases 22/23 Amr ibn Umayya HAS backbone row 4153 (entry 4328)
— 10600 is his synthesis duplicate.
RESIDUALS (4, documented, not binder-fixable with current data):
- #23 جده (Khuzayma 4538): kin chain through a misbound antecedent (Ja'far ibn al-Fadl bound
  to Ja'far ibn Amr 901); needs antecedent repair upstream.
- #37 أبو الأحوص (Darimi 3378): bare-kunya ambiguity, al-Jushami (4327) vs al-Shami (6543,
  whose entry is kunya-headed); the distinguishing route (Shu'ba <- Abd al-Malik ibn Maysara)
  has no graph edge to either. Route-frequency evidence is the future fix.
- #38 ابن عمر (Khuzayma 1746): DATA DEFECT in row 3482 — death field 224 (Ibn Umar d. 73/74),
  taqrib tabaqa 9 (he is tabaqa 1), graph degree only 17. The corrupt death makes the era
  transition penalize the CORRECT row. -> Item E data-repair feed. (Case 43, the same pair,
  passes via the acyclicity repair.)
- #47 طريف (Muwatta 1469): Tarif father of Abu Ghatfan has no row; binder picks Tarif ibn
  Shihab 2599 (head-aligned namesake, era-plausible). No distinguishing signal in the mention.
DATA DEFECTS logged for Item E: row 3482 death/taqrib/graph thinness; graph lacks famous edges
(Urwa->Aisha 8417, Ubayd Allah ibn Umar 3623 -> Nafi' 5837, Abu al-Hawra' -> al-Hasan 1164);
synthesis duplicates of backbone rows (10432~3448, 10226~9054, 10905~5914, 10600~4153,
8275~5837 Nafi' mawla Ibn Umar).

## Churn audit (2026-11-23): 24 sampled Darimi non-terminal changes hand-judged
3,410 non-terminal position changes in Darimi. Sample verdicts: **14 clear improvements**
(nasab-substring captures repaired: شعبة→2432 ×2, الشعبي→8200 ×2, عروة→9148 not his son,
عبيد الله→3623 not a synthesis row, كريب→4687, حماد بن زيد→1375, معروف→5597, أبو خالد→6756
الدالاني, أبو الوليد الطيالسي→6024 هشام بن عبد الملك, عمرو بن دينار→9214 المكي not البصري,
القاسم أبو عبد الرحمن→4541, عاصم→2635 ابن بهدلة), **1 regression** (عبد الله بن يزيد head:
9731→9086 ابن إدريس nasab capture), **9 neutral** (both binders wrong or same identity:
الأوزاعي still missed, أبو الأحوص row-swap same man, هشام ambiguous, عمرو→طاوس picks
أبو إسحاق over ابن دينار ×2, أبو عاصم uncertain, أبو نعيم head → synthesis 10926 instead of
الفضل بن دكين ×3 samples — residual bare-kunya weakness). No case of e10-right/e11-wrong
besides the one regression. ITEM A CLOSED; v49e11 is the rescore binder.
