# A Probabilistic Engine for Hadith Transmission Criticism

**Design paper — Hadith Authenticity Engine, rev. 2026-11-15**
Status: architecture validated (design round 50). Companion documents:
[README.md](README.md) (overview), [docs/DESIGN.md](docs/DESIGN.md) (decision log),
[docs/BENCHMARKS.md](docs/BENCHMARKS.md) (full results history).

## Abstract

Classical hadith scholarship evaluated the transmitters of a report individually —
their honesty, their memory, their opportunity to hear from their claimed teachers —
and summarized the evaluation in categorical grades. This paper describes a system
that performs the same evaluation computationally and probabilistically: it extracts
the verdicts of 171 classical critics from al-Mizzī's *Tahdhīb al-Kamāl*, calibrates
each critic as a fallible judge with fitted strictness and discrimination, fuses the
verdicts into two-axis latent scores (integrity and memory) for 9,704 narrators,
adds pair-specific penalties and per-teacher peer rankings, and scores whole chains
by a link model grounded in chronology, geography, transmission mode, and explicit
hearing evidence. Validation is deliberately adversarial: the engine is examined
against Ibn Ḥajar's *Taqrīb* grades, which it never sees in fitting, and against 337
hand-classified defect cases from Ibn Abī Ḥātim's *al-ʿIlal*. It achieves Spearman
0.48/0.58 on the held-out grades and 0.69 accuracy on rival-student disputes, and it
measures its own epistemic boundary: the class of defects that no single-chain
analysis can detect, where it scores at chance and says so.

## 1. Problem statement

A hadith is transmitted as a pair: a text (*matn*) and a chain of transmitters
(*isnād*). The classical discipline of *al-jarḥ wa-al-taʿdīl* produced, over
centuries, a large distributed literature of verdicts on individual narrators:
*thiqa* (trustworthy), *ṣadūq* (truthful but fallible), *ḍaʿīf* (weak), *matrūk*
(abandoned), *kadhdhāb* (liar), and many finer phrases, often scoped — a narrator
may be trustworthy in general yet weak *specifically in what he transmits from one
teacher*, or the strongest of one master's students yet mediocre elsewhere.

Three properties of this literature defeat naive digitization:

1. **The verdicts are ordinal phrases, not numbers**, and their meaning is
   critic-conditional: the same phrase is praise from one critic and faint
   condemnation from another.
2. **The evidence is radically uneven.** Famous narrators attract hundreds of
   verdicts; most attract one or none. Any honest system must return *uncertainty*,
   not just a score.
3. **Identity is unstable.** The same man appears under his name, his *kunya*
   (Abu X), his nisba, and in "distinguishing the namesakes" sections; different
   men share the same name. Attaching a verdict to the wrong namesake is the
   classical discipline's own oldest error, and a computational system will repeat
   it at scale unless identity is modeled explicitly.

The design goal follows: a system that (a) fuses many fallible judges with
calibration, the way one combines grades from teachers of known strictness;
(b) separates what a verdict is *about* — global integrity, global memory, one
specific teacher-student pair, a ranking among peers; (c) models whether a claimed
hearing could have happened at all; and (d) reports a probability, an uncertainty,
and the weakest link of any chain it scores.

## 2. Background: the classical discipline

Two classical sub-disciplines supply both the data and the validation standard.

**Al-jarḥ wa-al-taʿdīl** ("wounding and accrediting") is the criticism of
narrators. Its verdicts are preserved inside biographical dictionaries, above all
al-Mizzī's *Tahdhīb al-Kamāl*, which assembles for each narrator his teachers, his
students, his death date (often as competing candidates), and the verdicts of the
earlier critics, quoted with attribution. Ibn Ḥajar's *Taqrīb al-Tahdhīb* later
compressed each narrator to a single summary grade — which makes it an ideal
*held-out benchmark*: a master's summary the engine must reproduce without seeing.

**ʿIlal** ("hidden defects") is the criticism of transmissions: cases where a
chain looks sound but a specific hop is defective — the narrator confused one
teacher's material with another's, transmitted alone against the collective of a
master's students, or claimed a hearing that never occurred. Ibn Abī Ḥātim's
*al-ʿIlal* records ~2,000 such adjudicated cases, mostly rulings by his father
Abū Ḥātim and Abū Zurʿa. These cases are the engine's second exam: given the
chain, can it find the hop the master condemned, and for the right reason?

Two further classical notions structure the model. *Samāʿ* is explicit hearing:
a statement that narrator A did (or did not) hear from B is the strongest
single-hop evidence in the system. *Tadlīs* is concealment — a narrator using an
ambiguous "from" (*ʿan*) to imply a hearing that did not occur — graded by
Ibn Ḥajar into tiers of severity. *Wahm* is an inadvertent slip; *wahm al-thiqāt*,
a slip by an otherwise trustworthy narrator, turns out to define the system's
measured epistemic ceiling (§6.3).

## 3. Architecture

The system is a five-layer pipeline. Layers 1–2 build the evidence base; Layer 3
calibrates the judges and scores the narrators; Layer 4 prices each transmission
link; Layer 5 scores chains.

### Layer 1 — Extraction (two stages)

The parser is licensed for one book's layout: *Tahdhīb al-Kamāl*. Other rijāl
books are treated as entity-linking tasks against the backbone it produces, not
as parser inputs — al-Mizzī's layout regularity is what makes high-precision
extraction possible at all.

- **Stage 1 (deterministic).** Entry segmentation at biography header lines;
  section splitting (teacher lists, student lists, verdict zone); clause-level
  verdict-tuple extraction with scope operators (global / pair / time /
  global-except-pair); an anaphora register for attribution ("he also said…");
  relator disambiguation (a verdict quoted *through* a critic's student is
  credited to the critic, with the relator kept as provenance); and pooling at
  **(Critic, Narrator, Scope)** — multiple quotations of one opinion count once,
  before any modeling.
- **Stage 2 (constrained LLM).** The residue Stage 1 cannot resolve — anecdotes
  that are not verdicts, nested attributions, ambiguous scopes — is classified
  under a strict contract: the model receives the segment with a three-segment
  window and candidate lists, must choose identifiers *only* from the candidates,
  and may return UNRESOLVED_RAW rather than guess. Doctrinal labels (a narrator's
  theological leanings) are classified separately and **never** enter the
  reliability scale. After merging, the pooling reducer runs again over the
  Stage-1 ∪ Stage-2 union, so no verdict is counted twice for being captured by
  two extractors.

Output: per narrator, a set of pooled verdict groups with a two-axis ordinal
observation (integrity tier 0–2, memory tier 0–4) derived from a phrase lexicon
with per-critic phrase overrides; teacher/student list counts; death-date
candidate multisets with source snippets (never winner-take-all); samāʿ notes;
comparative statements routed to Layer 3's peer machinery.

### Layer 2 — The entity graph

Raw entries are not narrators. The dataset's 11,579 rows are projected onto
**9,704 entities** by span collisions (rows sharing one biography span),
identical entry + name-core, Taqrib numbering, kunya-stub resolution, shell
suppression (empty duplicate rows merged into a unique populated namesake), and
a small number of hard overrides (the Qatada twins). All downstream tables —
verdict groups, transmission graph, samāʿ, tadlīs tiers — are projected into
entity space and **re-pooled after projection**; dedup happens after projection,
never before, because projection is exactly where cloned evidence appears.

The transmission graph is rebuilt from the biography spans themselves: each
entry's teacher and student name lists are extracted and bound to entities under
era gating, with a kunya-prefix guard (a bare single name must not bind to an
"Abu/Ibn + name" compound). The final graph carries **60,009 directed edges**.
Two of the book's properties are respected rather than repaired away: al-Mizzī's
student lists are selective (edge reciprocity is ~5% and that is the source's
property, verified by sampling), and absence of an attestation is **not**
evidence against a link (see §4, attestation).

### Layer 3 — Critic calibration and narrator scores

**The graded-response model (Pass 1).** Each pooled verdict group is an ordinal
observation of a narrator's latent state on one or both axes. The model is a
two-axis ordinal graded-response model in canonical slope-intercept form,

P(Y ≤ c) = logit⁻¹(τ̄_c − β_k − α_k · η_i),

with shared cutpoints τ̄, a per-critic shift β_k (strictness) and discrimination
α_k (fitted for critics with N ≥ 50 groups; others share the global mean ᾱ).
A robust likelihood floor (ε = 0.05) keeps any single verdict from being
infinitely informative. Hyperparameters are fitted on the subgraph of narrators
with ≥ 2 observations. The two axes are fitted separately, each with its own
phrase lexicon: integrity is a 3-level scale (upright / accusation class /
fabricator), memory a 5-level scale.

**Pair-specific penalties (Pass 2).** Verdicts scoped to one teacher ("weak in
what he transmits from al-Zuhrī") fit a per-edge residual Δ_pair against the
**frozen** Pass-1 posteriors — the global score is never allowed to move to
absorb a pair effect. Δ exists for 222 (student, teacher, axis) pairs.

**Peer rankings (Bradley–Terry).** Comparative statements ("the most precise of
al-Zuhrī's students", "X is stronger than Y in Z's material") are *rankings, not
grades*: they are excluded from the GRM likelihood and fitted separately as a
baseline-anchored Bradley–Terry model, producing a global π per narrator and
scoped π per hub teacher (78 hub tables; π coverage 1,069 entities). Superlatives
expand at solver time into degree-weighted synthetic wins. π feeds chain scoring
in two places only: as a dominance weight in divergence disputes, and as a
bounded positive edge modifier.

**Priors where evidence is structurally absent.** Companions (ṣaḥāba) receive a
dedicated prior — integrity Beta(99,1), memory Beta(19,1) — because the verdict
literature contains essentially no memory criticism of them, and "estimable"
would silently mean "unknown." Narrators known only by being *listed* in
Ibn Ḥibban's *Kitāb al-Thiqāt* receive a fixed weak prior (integrity
N(+0.50, 0.85²), memory N(+0.15, 0.90²)); see §4 for why listings are not evidence.

### Layer 4 — The link model

For each directed edge (teacher u → student v):

**P_link = P_time × P_space × P_mode**, clamped by explicit hearing evidence.

- **P_time** is a feasibility gate, not a contact probability: era centers per
  generation (ṭabaqa) with a feasible window, death-date candidate multisets
  where they exist, and lifespan imputation (truncated normal, μ = 68, σ = 12)
  where they do not. Measured honestly: raw P_time does *not* separate attested
  hearings from denied ones (denials target contemporaries), so it is never
  interpreted as evidence of contact.
- **P_space** rewards shared city (from header nisbas), mildly.
- **P_mode** prices transmission mode: an attested non-concealer scores 0.97;
  concealment tiers price ʿanʿana (ambiguous "from") at {tier 2: 0.75,
  tier 3: 0.40, tiers 4–5: 0.15}.
- **Samāʿ clamps:** an explicitly attested hearing drives P_link to ~0.99; an
  explicit denial ("he did not hear from him") to ~0.01–0.02.

Attestation itself is three-state: **+1** listed in the teacher/student lists,
**0** unlisted (neutral — al-Mizzī's lists are selective, so absence carries no
signal), **−1** explicit prose denial. Per-hop fidelity and honesty terms then
map the student's latent scores, his Δ_pair on this teacher, and his scoped π
into the chain scorer's currency.

### Layer 5 — Chain scoring

A chain is scored hop by hop. For hop (u → v) the loss decomposes additively:

L(u→v) = −ln P_link − ln F(u→v) − ln θ^hon(v),

with F the hop fidelity (a bridge function of the student's memory score, his
pair penalty on u, and his scoped peer standing). The chain's output is the
design's contract with its user:

**(posterior mean μ, epistemic variance σ², diagnostic vector, bottleneck node)** —
a number, its uncertainty, the decomposition, and the name of the weakest link.

Divergence disputes (several students of one hub transmitting differently) are
scored by a specialist function combining the same terms with signed π
differences and a collective-consensus term: when the casebook says "the people
transmitted it otherwise," the collective is modeled as what it is — many
witnesses, not one.

## 4. Key design decisions, and why

**Pool before fitting.** A critic quoted ten times in one biography said one
thing. Pooling at (Critic, Narrator, Scope) before the GRM prevents quotation
density from masquerading as independent evidence. The same reducer re-runs
after Stage-2 merging and after entity projection.

**Ibn Ḥibban's listings are priors, not evidence.** 96.5% of his "verdicts" in
the corpus are listings in a book *of* the trustworthy. Fitted naively, the
listing stream's fitted discrimination exploded (α = 5.12 — a constant response
looks hyper-consistent), giving it ~240× the Fisher weight of real critics and
drowning them. Listings were removed from the ordinal likelihood entirely;
listing-only narrators carry the fixed weak prior above.

**Taqrīb is an exam, never a textbook.** Ibn Ḥajar's summary grades embed
canonical-corroboration reasoning and survivorship effects; training on them
would teach the engine to imitate the summary instead of the evidence. They are
used only as entity backbone (identity, generation, death, concealment tier)
and as the held-out benchmark — split in two: dense grades (rank correlation)
and the *maqbūl/mastūr* class, where success is defined as **high posterior
variance**, since that is where the summary interpolates beyond the evidence.

**Attestation absence is neutral.** The closed-world assumption — "not in the
list, so it didn't happen" — is false for this corpus and was the single most
productive error to eliminate: early scorers taxed unattested hops so heavily
that the link term manufactured defect predictions. The three-state A_uv and
the feasibility-gate reading of P_time are the corrections.

**Famous-name gravity is a defect class, not an inconvenience.** Verdicts scoped
to "ʿAbd Allāh ibn Muslim ibn Shihāb, *brother of* al-Zuhrī" were bound to
al-Zuhrī himself on a tied name match, manufacturing a false pair penalty
against Maʿmar, one of al-Zuhrī's most celebrated students. The fix is a general
rule (a relational qualifier in a scope name restricts binding to entities whose
header opens with the pre-qualifier name), not a hand deletion — see
CONTRIBUTING.md on evidence discipline.

**The matn is firewalled, last.** Content checks (contradiction with the Qurʾān
or stronger-attested hadiths, anachronism) are planned as a separate layer and
must never contaminate the chain evidence: a report is not more likely to have
been *transmitted* by these men because its content is plausible.

**The wahm ceiling is a finding, not a failure.** See §6.3.

## 5. Validation methodology

Two independent exams, neither used in fitting:

1. **Taqrīb split.** Subset A (dense grades): Spearman rank correlation between
   engine posterior means and Ibn Ḥajar's grades. Subset B (*maqbūl/mastūr*):
   posterior-variance separation, evaluated unconditionally and matched on
   observation count (to prove the width is about evidence thinness, not a
   fitting artifact).
2. **The ʿIlal benchmark.** Cases extracted from Ibn Abī Ḥātim's *al-ʿIlal*
   (2,358 numbered cases; 1,270 with parseable chains), classified under a strict
   schema — a case is usable only if Abū Ḥātim or Abū Zurʿa actually rules the
   transmission defective or prefers an alternative — with a supporting quote
   that must name a chain narrator. 337 usable cases (228 Mode A single-chain,
   108 Mode B divergence; scored subsets 93/89 after binding). Chains are bound
   to entities by a label-blind max-sum Viterbi binder (name match + prominence
   prior; attested-edge and era-feasibility potentials). Mode A scores Top-1 /
   Top-2 defective-hop recall and category recall (chance ≈ 0.25 / 0.50);
   Mode B scores branch-side accuracy (chance 0.50).

## 6. Results

### 6.1 Held-out grades (Pass 1, entity dataset v35e)

Spearman **0.482 overall** (n = 3,078), **0.579 at n ≥ 3 observations**
(n = 1,106). Subset B separates as designed: posterior sd 0.829 (B) vs 0.714 (A);
matched on thin evidence, listing-only B sd 0.900 vs explicit-verdict A sd 0.775.
The round-25 design targets (0.68 overall / 0.80 well-observed) were **not met**
and are reported as unmet; §7 discusses the gap.

### 6.2 The ʿIlal benchmark (final build, v2.6/v2.7)

- **Mode B: 0.69** (61/89). Progression across versions: 0.41 → 0.54 → 0.58 →
  0.63 → 0.69. Every step of that climb is attributable to a data-integrity
  repair (span relocation, a death-date parse fix, entity consolidation,
  collective-consensus modeling), not to scorer tuning; ablations are recorded
  in docs/BENCHMARKS.md.
- **Mode A:** Top-1 0.35 / Top-2 **0.75** / category 0.51 (n = 93). The headline
  is a mixture and is reported decomposed (§6.3).
- Signal coverage on Mode B cases: global π fires in 65/89 cases, scoped π in
  5/89, Δ in 0/89 — the pair layers are real (222 Δ records; 78 scoped tables)
  but do not yet intersect this casebook's long-tail pairs.

### 6.3 The wahm split — the epistemic boundary, measured

Splitting Mode A by whether the defect carries any biographical signal
(blamed narrator's memory score < +0.5, or a pair penalty, or a link break):

- **Identifiable defects (n = 63): Top-1 0.46.**
- **Pure *wahm al-thiqāt* (n = 30, 28% of Mode A): Top-1 0.13 — chance.**

A trustworthy narrator's one-off slip leaves no trace in any static biographical
record; Abū Ḥātim caught such slips only by comparing the narrator's version
against parallel chains. The benchmark therefore does not merely grade the
engine — it prices the boundary of what isnād-only analysis can know, and the
engine's honest response at that boundary is an *even spread of suspicion*,
which the worked examples in the README's companion demo show directly.

### 6.4 Unprompted findings

On the repaired graph, the engine surfaced Jarīr ibn Ḥāzim → Qatada Δ_mem =
−0.951 — a pair-specific weakness the classical literature does discuss — without
being asked; and the Sufyan ibn Ḥusayn regression case (Δ_mem on al-Zuhrī
≈ −0.64, sd 0.53, from 2 observations, against a globally near-neutral memory
score) reproduces Ibn Ḥajar's held-out summary «ثقة في غير الزهري باتفاقهم»
("trustworthy in everyone except al-Zuhrī, by consensus") through the pair
channel alone.

## 7. Limitations

Stated plainly, with their measurements (details in docs/BENCHMARKS.md):

- **Peer-ranking coverage is uneven.** 78 scoped hub tables, but celebrity hubs
  whose comparative statements live inside *students'* biographies bind poorly:
  al-Zuhrī's own scoped table holds 2 entries, and two obscure namesakes
  absorbed inflated tables (ʿAṭāʾ ibn Dīnār 147, ʿAlī ibn Ṣāliḥ al-Madanī 95).
- **Samāʿ is 31% bound.** 358 of 1,167 hearing records are bound; 809 await a
  re-extraction wave against the current text segmentation, including 197
  negative clamps — the strongest single-hop evidence the scorer has.
- **Death-date quality is the measured Mode A bottleneck.** Rank-2 diagnostics
  show link-term noise (era gates on thin or wrong dates) dominating the
  residual Top-1 misses.
- **Thin narrators stay thin.** 1,518 narrators rest on a single observation;
  5,335 of 9,704 entities carry fitted posteriors at all. Cross-book verdict
  linking is the largest single remedy (docs/ROADMAP.md).
- **One backbone book.** *Mīzān al-Iʿtidāl*, *al-Kāmil*, and *al-Jarḥ
  wa-al-Taʿdīl* are digitized in the library but not yet linked into the verdict
  pool; the engine's verdicts are al-Mizzī's quotations of the critics, with
  the quotation-selection effects that implies.
- **Tadlīs coverage:** 107 narrators tiered vs ~152 in *Ṭabaqāt al-Mudallisīn*.
- **The 0.68 correlation target is unmet** (0.48). Part of the gap is known to
  be compositional — the best-fitting earlier model owed some of its score to
  excluding a hard cohort of 151 narrators whose held-out correlation is at
  chance; that cohort is an audit target, not an exclusion.

## 8. Glossary

See [docs/GLOSSARY.md](docs/GLOSSARY.md) for isnād, matn, jarḥ wa-taʿdīl, ʿilal,
samāʿ, tadlīs, wahm, thiqa, ṭabaqa, kunya, and the other terms used here.

## 9. Provenance of this design

The architecture was converged over 50 recorded design rounds (2026-11-13/14)
between the implementer and an external design reviewer, with every disputed
claim settled by measurement against the corpus before entering the spec; the
condensed decision log is [docs/DESIGN.md](docs/DESIGN.md), and the evidence
discipline that governed the process is written down in
[CONTRIBUTING.md](CONTRIBUTING.md) so that future collaborators inherit it.
