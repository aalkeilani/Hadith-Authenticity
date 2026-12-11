ROUND 106 — Item 3 ratified and logged (Daraqutni 75/92 now in BENCHMARKS.md as a permanent metric). Item 5 Step 1 executed — and the audit premise has a problem: graph_v49f's two list directions are independent noisy bindings, with gaps at a scale that swamps the pointer worklist. Scope ruling requested before Step 2/3.

STEP 1 RESULT (asymmetric list check): graph_v49f does NOT enforce bidirectional union.
- Edges via teachers lists: 69,525. Via students lists: 73,793. Intersection: only 15,470. Union: 127,848 — which is exactly the Layer-3 edge set: downstream has silently been running on the union all along.
- Era plausibility among dated pairs (sampled): teachers-direction 83%, students-direction 78%, intersection 92% — the uid space is correct, but each direction is an independent noisy binding of the raw روى عن / روى عنه lists.
- Gaps at scale: 1,668 rows have EMPTY graph students despite students_n > 0 (al-Zuhri's students list is empty; the dataset credits him 155 students); 1,230 rows have empty teachers despite teachers_n > 0; 544 rows have graph teachers < half of teachers_n; 951 rows likewise for students.
- Famous pairs absent from BOTH directions: Malik -> al-Zuhri, Hisham ibn Urwa -> Urwa, Ibn Uyayna -> al-Zuhri. (Shu'ba -> Qatada survives only via the students direction.) Hisham's graph teachers (29) mix true entries (al-Zuhri, Uthman ibn Urwa, Fatima bint al-Mundhir) with misbindings, and omit his father.
- The defect is long-standing: graph_rank2d (Phase-2 canonical) shows the identical pattern (al-Zuhri students 0, Malik teachers 9). The benchmarks tolerated it because the union + P_link machinery + scorer fallbacks are recall-robust; what it costs is attestation precision/recall inside Layer 3 and the Mode A/B name_attested paths.

STEP 2 PREVIEW: the >= 5 co-transmission worklist against the union is 3,717 pairs — dominated by these extraction gaps (Hisham -> Urwa alone co-occurs 1,059 times), not by the slicer truncations and short-form cases your Step 3 rules were written for. Case-by-case biographical verification of 3,717 pairs would spend the item certifying a broken binding.

SCOPE QUESTION — Pax recommendation is (b):
(a) Proceed as specified: pointer audit on the union as-is, biographical verification pair by pair (infeasible at 3,717; would need a co-occurrence threshold of ~50+ to be tractable, abandoning most of the list).
(b) Re-scope Item 5: first REBUILD the graph lists by re-binding the raw روى عن / روى عنه name lists with the current binding machinery (exact-core match, era gates, reciprocal confirmation — the methods proven in Items 1-2), producing graph_v49g with enforced bidirectional consistency by construction; then run your Step 2/3 pointer audit on the rebuilt graph's residue (expected to shrink to the genuine short-form/truncation cases your rules target); then re-gate (Layer-3 rebuild + Mode A/B + frozen Spearman + Daraqutni 75/92 must hold or improve), since the graph feeds everything downstream.
Under (b) every edge still traces to a name in the entry's own biographical list — co-occurrence never injects; the rebuild is your biographical-grounding rule applied at scale rather than pair by pair.

Q: Approve re-scope (b), or hold to (a) with a tractable threshold?
