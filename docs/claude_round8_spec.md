# Residue sweep — critic identification proposals (Item 2, Workstream B1)

## Your lane (unchanged)
Proposal tables only. You identify; Pax binds, verifies by sampling against the
source text, and applies. No dataset mutation, no design rulings. If a record
cannot be identified honestly, say so — an explicit "unidentifiable" is a
correct answer, not a failure.

## Input
`unresolved_all.jsonl` — 818 Stage-2 records from the Tahdhib backbone whose
critic was never resolved (critic_id = UNRESOLVED_RAW). Fields per record:
entry (the backbone entry number the verdict belongs to), class, phrases,
scope, scope_target_name, over_student_name, direction, doctrinal_label,
is_proselytizer, bleed_risk, note (an English working note; in ~266 records it
names the critic outright).

Class distribution: SCOPED_VERDICT 545, class still UNRESOLVED_RAW 210,
COMPARATIVE_RANK 54, LINK_ATTESTATION 5, DOCTRINAL_AFFILIATION 4.
44 records carry bleed_risk = True.

## The five-class contract (for class_check)
- SCOPED_VERDICT: a critic's graded verdict on the entry's narrator, possibly
  scoped (e.g. to one teacher's transmissions).
- COMPARATIVE_RANK: a ranking of the narrator against a named other
  (over_student_name), with direction.
- LINK_ATTESTATION: a statement about a transmission link (hearing / not
  hearing), not a grade.
- DOCTRINAL_AFFILIATION: a doctrine/sect label — never a grade.
- BIOGRAPHICAL_NOISE: narrative material with no verdict content.
Records whose class field is UNRESOLVED_RAW were never classified; propose a
class for those too.

## Your task, per record
1. Identify the critic (the speaker of the verdict) from phrases + note +
   entry context.
2. If the record's class looks wrong, flag it in class_check with the
   proposed class.
3. bleed_risk records: propose a critic ONLY if the speaker is named in the
   phrase or note; otherwise mark no_proposal with basis "bleed-risk,
   speaker elided".

## Output — one JSONL row per input record (all 818), fields:
- entry: echo
- phrases: echo (may be null)
- class_given: echo
- class_check: "agree" | "reclassify"
- class_proposed: required iff class_check = "reclassify" (or class_given is
  UNRESOLVED_RAW — then always propose)
- critic_name: the critic's full name as written in the books, or null
- critic_identity: nasab / kunya / nisba / death year, whatever pins the man
  down, or null
- in_backbone: "likely" | "unlikely" | "unknown" — your judgment whether this
  man has his own Tahdhib entry
- confidence: "high" | "medium" | "low"
- basis: one line — the evidence (quote the naming phrase or note fragment)
- no_proposal: true iff critic_name is null (anonymous speaker, elided
  speaker, or not-a-verdict)

Do NOT invent backbone row numbers — Pax binds names to rows and verifies.

## Labelled sample (Pax-verified expectations)
1. entry 102, COMPARATIVE_RANK, "الأثرم أحفظ من أبي زرعة الرازي وأتقن" —
   critic: Ibrahim ibn Awrama al-Asbahani. Pax has checked: he has NO
   backbone row of his own. Expected: critic_name given, in_backbone
   "unlikely", confidence high.
2. entry 113, COMPARATIVE_RANK, "هو أثبت منه يعني الرمادي أثبت من أبي بكر بن
   أبي شيبة" — speaker is an unnamed "brother of Khattab". Expected:
   no_proposal = true (anonymous), basis says so.
3. entry 142, SCOPED_VERDICT, "ما زال نعرفه بالخير منذ كان" — critic: Ayyub
   al-Sakhtiyani (Ayyub ibn Abi Tamima). He IS in the backbone. Expected:
   critic_name given, in_backbone "likely", high.
4. entry 142, SCOPED_VERDICT, "أول من أهلك أبان بن أبي عياش: أبو عوانة..." —
   critic: Affan ibn Muslim. In the backbone. Expected as (3).
5. entry 265, class UNRESOLVED_RAW, verdict "صيرفي الحديث" — critic:
   al-A'mash (Sulayman ibn Mihran), named in the note. Expected:
   class_proposed SCOPED_VERDICT, critic_name given, in_backbone "likely",
   high.
6. entry 5458, SCOPED_VERDICT, bleed_risk, bare "وقال: صدوق" — speaker
   elided; the segment sits inside the neighboring entry's text. Expected:
   no_proposal = true, basis "bleed-risk, speaker elided".
7. entry 103, class UNRESOLVED_RAW, phrases null — comparative by Ibrahim
   al-Asbahani (Ibn Awrama again). Expected: class_proposed
   COMPARATIVE_RANK, critic named, in_backbone "unlikely".

## Notes
- The same critic recurs across many records (Ibn Awrama alone accounts for
  a block of comparatives). Consistency matters: use the identical
  critic_name string for the same man every time.
- "Not in candidate sets" in a note means the per-entry Stage-2 candidate
  list lacked him — it does NOT mean he lacks a backbone entry (sample 3, 4).
