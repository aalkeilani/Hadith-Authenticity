# For Claude — F1: parsers for Musnad al-Tayalisi + Musnad al-Humaydi (golden-gate workflow)

Phase-4 corpus track, tranche F1 (Gemini round-112 ruling 9). Same contract and gate as Item 6, with rounds 11–13b lessons baked in from the start.

## Texts (in your G:\My Drive\Hadith books library; Pax's copies are the Phase-1 searchable texts)
- مسند أبي داود الطيالسي, al-Turki edition (catalog 1298): 2,856 numbered starts. Fully vocalized. 2,307 units open «حدثنا أبو داود» — the Yunus ibn Habib recension frame: DROP the frame, root chains at أبو داود الطيالسي (سليمان بن داود بن الجارود, d. 204, has a Tahdhib backbone row). Units that open directly with his shaykh root there.
- مسند الحميدي, Hasan Salim Asad edition (catalog 3002): 1,292 numbered starts, حدثنا dominant. Recension frame via Bishr ibn Musa where present («حدثنا بشر بن موسى قال حدثنا الحميدي» pattern): drop the frame, root at الحميدي (عبد الله بن الزبير, d. 219, backbone row exists).

## Output contract — identical to Item 6 as amended through round 13b
{book, seq, num, section, body, chains, balagha, an_subject?, notes?} with: seq = text-order index (never key on printed num); chains = harakat-stripped surface name strings, collector-first, one list per parallel chain; ح and same-level و split into parallel chains sharing the suffix; abbreviation expansion (نا/ثنا/أنا); Convention A attribution terminals (أنَّ-subject / audition-encounter frames append when the subject transmits his own word/act; participant subjects do not); named kinsmen appended, anonymous kin blocked (KIN_BLOCK_NAMED=False semantics); the an_subject side field exactly as round 13 ({name, kind: athar_source|participant|kin_named|kin_anon|reattributed, appended}); TERMINAL_GUARD behaviour ON (no bare verbs, transmission-mode notes like إملاء/وكتبته من أصله, anonymous or non-person أنَّ-subjects, or question-construction objects as chain links); unnamed narrators kept as one whole-phrase link («غير واحد», «رجل من الأنصار» pattern).

## Gate
Pax sends a 25-unit-per-book DEV golden set with this package's follow-up folder (hand-reviewed); the 25-per-book ACCEPTANCE set stays with Pax. Acceptance requires 100% on unit boundaries, root normalization, and ح/conjunction splitting, and full-gate scoring on the rest, as in Item 6. Deliverables: parse_tayalisi.py, parse_humaydi.py (stdlib-only, deterministic, CR/LF-invariant) + a short report (unit counts, frame/root statistics, contested units flagged with your reasoning) in a Drive folder named round-F1, per the new relay system.
