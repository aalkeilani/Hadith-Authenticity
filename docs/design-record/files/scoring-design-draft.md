# Hadith Authenticity Scoring — Design Draft v0.1

**Status:** DRAFT — written up from the brainstorm on 2026-11-13. Nothing here is decided; open questions are listed at the end. Phase 1 (book collection) is still running; this design is for Phase 2.

## 1. The problem with the classical system (user's framing)

Traditional authentication, as Abdulwahab summarized it:

1. Relied heavily on the سند (chain).
2. Relied on علم الرجال to judge each transmitter's reliability.
3. Relied only to a small degree on the متن (text).
4. Final output was binning into categories: صحيح، حسن، ضعيف، موضوع، مرسل، غريب…
5. The process was not standardized across scholars.

Goal: do better by fusing multiple evidence streams into **one numeric score per hadith** — plus an uncertainty interval — instead of a bin.

## 2. Core idea: Bayesian sensor fusion over the isnad graph

Inspired by the Kalman filter: several sensors report on the same object, and the filter combines them into a likelihood. Here each narrator is a relay that receives a signal and re-transmits it, adding noise. The isnad is a chain — across the corpus, a directed acyclic graph (DAG) — of such relays. The score is the posterior probability that the hadith was authentically transmitted, given all the evidence, computed over the whole graph at once rather than one chain at a time.

Output per hadith: **a score (e.g. 0.83) and a confidence interval (e.g. ±0.05)**. Classical categories can be recovered as thresholds on the score whenever wanted, but the number and its interval are the primary output. Two hadiths both classically حسن might be 0.61±0.05 and 0.79±0.30 — different objects; the old system could not say so.

## 3. Evidence streams (the user's list, sharpened)

### 3.1 Narrator reliability (علم الرجال)
- Every narrator in the chain gets a reliability estimate from what scholars of الجرح والتعديل said about him.
- **Weight a critic's verdict higher when that critic actually interacted with / met the narrator** (direct knowledge beats hearsay).
- Two failure modes, different math:
  - *Noisy sensor* — e.g. صدوق يخطئ (honest, weak memory): degrades a real transmission gradually.
  - *Spoofed sensor* — e.g. كذاب / متهم (fabricator): can generate signal that was never there; should nearly zero the chain unless corroborated around him.

### 3.2 Dates and contemporaneity
- Birth/death dates of each narrator → who could plausibly have lived with whom, and whether direct hearing (سماع) is plausible.
- Supporting checks: is the student listed among the teacher's تلاميذ? Were they ever in the same city (رحلة data)? Age of the student at the teacher's death?
- Transmission wording is itself evidence: حدثنا / سمعت = direct reading; عن from a known مدلس = degraded, discounted. A مرسل chain is a chain with a missing relay — the model handles it as a gap with wide uncertainty, not a binary rejection.

### 3.3 Multiple paths and breadth per طبقة
- More independent paths → higher score; more narrators per طبقة → stronger.
- **Crucial correction:** paths are not independent evidence just because there are many of them. Ten chains passing through one common narrator are one signal copied ten ways (the "common link" problem). Corroboration counts only where paths are genuinely independent — aggregate over the DAG, don't count chains.

### 3.4 Matn (text) consistency
- Higher weight when the meaning does not contradict the Qur'an or other hadiths with higher weights.
- This makes every score depend on other scores — a system of equations, solved iteratively over the whole corpus until scores settle (same family of computation as PageRank / belief propagation).
- The Qur'an sits at the top as fixed, weight 1.0, never updated.
- **Guard against circularity:** a large cluster of mutually reinforcing fabrications could bootstrap itself. Isnad evidence must remain the backbone; matn consistency is a modifier, not the foundation.

### 3.5 Further criteria — OPEN
The user is still thinking about additional grading criteria. This section is deliberately empty pending his list.

## 4. The critics are sensors too (calibration)

- Every critic has a measurable bias: some famously strict (متشدد — e.g. شعبة، يحيى القطان), some lenient (متساهل — e.g. ابن حبان, توثيق المجاهيل). Estimate each critic's strictness from the data itself: a "ثقة" from a strict critic counts more than the same word from a lenient one.
- **Trap:** critics' reports are not independent. Later scholars copy earlier verdicts verbatim. Ten books saying "ثقة" may be one observation echoed ten times. Fusion with correlated sensors double-counts evidence — detect who is quoting whom (the text corpus can literally find this) and count independent testimony only.

## 5. Unknowns are uncertainty, not weakness

A hadith carried by one مجهول narrator with no verdicts is not "weak" — it is *unknown*. The model must say so via a wide interval. Absence of evidence ≠ evidence of weakness.

## 6. How we know it works: calibration anchors

We have something close to labeled data:
- **High anchors:** the متفق عليه corpus.
- **Low anchors:** works like ابن الجوزي's الموضوعات.

Fit the model's parameters so it reproduces consensus where consensus exists; then its disagreements with individual scholars on contested hadiths become the interesting output. Because every scholar's verdicts are also in the system, we could even score *the scholars*: which classical critic's calls the evidence most supports.

## 7. Prerequisite: structured extraction layer

None of this runs on raw book text. Between the library being collected now and the model sits an extraction layer — narrator records, dates, places, teacher–student edges, and every verdict attributed to its critic — pulled out of تهذيب الكمال, ميزان الاعتدال, and the rest. That is where building starts once the collection finishes.

## 8. Honest caveat (stated once)

The number means "probability of authentic transmission **under this model's assumptions**." The assumptions (how much a مدلس's عنعنة discounts, how harshly a lone كذاب kills a chain) are scholarly choices we set explicitly and publish alongside the score — still a large improvement over choices that were implicit and per-scholar. This is a research tool, not a fatwa machine.

## 9. Suggested build order

1. Finish Phase 1 collection; re-run to pick up failed fetches.
2. Extraction layer: narrator/date/place/verdict records from the rijal books.
3. Single-chain prototype: score one well-known contested hadith by hand-tracing what the model needs (user to pick a test case).
4. Graph model over a small corpus subset; calibrate against anchors.
5. Scale to the full corpus; iterative joint solving for matn consistency.

## 10. Open decisions (need the user)

- [ ] Criterion list #5+: what other grading criteria?
- [ ] A first test-case hadith with a contested grading, to trace by hand.
- [ ] Which books anchor the extraction layer first (تهذيب الكمال? ميزان الاعتدال?).
- [ ] Whether to include الغريب والمعاجم (135 books) in Phase 1 — still an open scope question.
- [ ] How to publish assumptions alongside scores (format/audience).

---
*Sources: brainstorm in chat 2026-11-13 (user's five points + Kalman-filter analogy); Pax's reply sharpening each stream. Goal record: `~/workspace/goals/hadith-authenticity-re-examination-project/GOAL.md`.*
