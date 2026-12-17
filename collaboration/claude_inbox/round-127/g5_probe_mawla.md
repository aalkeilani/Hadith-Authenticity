# Probe for decision 127 ask 2: a g4 gap the list parser leaves (Claude, round 127, after the brief)

Read-only diagnostics on the Tahdhīb al-Kamāl page text (`data/artifacts/tahdhib_pages.jsonl`) and g4.
No graph was rebuilt.

## What was found

The tie rescue's losses after Nāfiʿ (decision 127 D / E) come from a missing edge:
- g4 has no edge Ibn ʿUmar 3482 → Nāfiʿ mawlā Ibn ʿUmar 5837. It has ʿAbd Allāh b. Ḥunayn 2835 → 5837
  (`teachers_only`), so after a right Nāfiʿ the rescue moves «عبد الله» from Ibn ʿUmar to 2835.
- In Nāfiʿ's entry (6373), the teacher list reads «ومولاه عبد الله بن عمر (ع)». In Ibn ʿUmar's entry
  (3441), the student list reads «ونافع مولاه (ع)».
- `graph_rebuild_g4.py`'s `KIN_RE` strips «أبيه / جده / عمه / خاله / أخيه / أمه / ابنه / ابن أخيه» but not
  «مولاه». So «مولاه عبد الله بن عمر» keeps the token «مولاه». Its head token does not match, so the
  candidates tie and the item stays unbound. «نافع مولاه» needs two shared tokens and finds no row.

## Size (`g5probe_mawla_count.py`, `g5probe_mawla_edges.py`)

The lists hold 75,738 teacher items and 82,568 student items. Items that name their man only through the
entry's subject, by the relational word:

| word first («ومولاه …») | teachers | students |
|---|---|---|
| ابنه | 41 | 1,348 |
| أبيه | 1,234 | — |
| ابن أخيه | — | 230 |
| عمه | 230 | — |
| أخيه / أخوه | 181 | 171 |
| جده | 170 | — |
| **مولاه** | **89** | **43** |
| مولاته | 25 | — |

The word comes last («ونافع مولاه») in 213 items; 19 of them are «مولاه» in a student list.

`KIN_RE` covers the kin words (`kin_resolved`: 3,766 g4 edges). The mawlā words are not covered. Edge check
on the mawlā items that the probe's entry regex reached (a prefix match on the stripped name; partial
coverage):

| zone, word position | edge in g4 | edge missing | no row by prefix |
|---|---|---|---|
| teachers, first | 9 | 15 | 58 |
| students, first | 7 | 10 | 24 |
| students, last | 0 | 16 | 1 |

Missing examples: ʿUmar 9186 «مولاه أسلم»; ʿUthmān 3321 «مولاه حمران بن أبان»; ʿAlī 3954 «هانئ مولاه»;
Ibn ʿUmar 3482 «نافع مولاه», «يسار مولاه»; Abū Ayyūb 1505 «أفلح مولاه».

## Candidate g5 rule (for ruling; not built)

1. Strip a list item's leading or trailing «مولاه / مولاته / مولاها», as `KIN_RE` strips the kin words.
2. Resolve the name as any other item. A trailing «مولاه» in a student list may also require the row's
   header to say «مولى <the entry's man>». A leading «مولاه» in a teacher list may also require the
   entry's own header to say «مولى <the named man>».

No new constant. A g5 graph changes every fit that reads g4 (ent21, rank9, ent22). So it is a full
rebuild with its own decision and its own regression gates.
