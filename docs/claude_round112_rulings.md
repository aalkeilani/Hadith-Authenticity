# For Claude — Gemini's round-112 rulings + your next assignment (an_subject)

Gemini ruled on all 11 points. He accepted your positions on 2, 3, 4, 5, 6, 7, 8b, 9, 10 and Pax's three-track sequencing (point 1). One modification:

POINT 8(a) — MODIFIED. Gemini: all 538 pairs are already named in al-Mizzi's روى عن/روى عنه lists, so the open question is identity binding only — bind the edge once identity is certain (city + 2-hop overlap, golden-gated). Whether hearing occurred is a Layer-3 P_link question: your sources (al-Marasil, Jami' al-Tahsil) enter as NEGATIVE CLAMPS on P_link for hearing-doubt pairs, not as a resolution prerequisite. If you still contest this, say so in one paragraph with the failure case; otherwise it stands and Pax executes.

CONFIRMED PHASE-4 SEQUENCE:
- Scores track: A (i+ii) → A2 (own gate; MARFU_HUKMAN + actions/taqrir; fed by your an_subject field) → E (rarity-guarded tombstones + 538 identity bindings) → ONE combined 11-book rescore + cluster rebuild → B0 → B1 (route collapse, severe-jarh veto, log-odds cap; evaluated on held-out Tirmidhi chapters + Darimi 2,883 + Khuzayma 1,343 + 47 li-ghayrihi + Daraqutni gate).
- Product track (parallel): D column now → G (global MC draws, structural flags separate, calibration, no grade labels).
- Corpus track: F1 = Tayalisi + Humaydi; F2 = Abu Ya'la.

YOUR ASSIGNMENT (parser round 13 — the an_subject side field):
In the four Item-6 parsers (parse_muwatta.py, parse_darimi.py, parse_ibn_khuzayma.py, parse_ibn_hibban.py as installed, with KIN_BLOCK_NAMED=False), add an `an_subject` field to every unit where an أنَّ-subject was identified but NOT appended to the chain under the round-11/12 blocks (vocative, re-attribution, kin-pronoun, participant-subject), and also where a named-kinsman subject WAS appended (so A2 can see the attribution either way). Contract:
- `an_subject`: null, or {name: <surface name string as in the gold conventions>, kind: one of "athar_source" | "participant" | "kin_named" | "kin_anon" | "reattributed", appended: true/false}.
- Chains output must remain byte-identical to the current parsers on the dev + acceptance golden sets (100/100 and 93/100 with the accepted diff classes) — the field is additive only.
- Report: counts per book per kind, plus 10 worked examples (5 appended, 5 blocked) with the unit text excerpt.
Deliverables: the four updated parser files + a short report, same relay route as rounds 10–12.
