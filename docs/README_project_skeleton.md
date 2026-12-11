# The Hadith Authenticity Engine

A probabilistic engine for re-examining the authenticity of hadith transmissions —
built from the classical discipline of narrator criticism (ʿilm al-rijāl), and
validated against the classical masters' own casebooks.

> **A research instrument, not a fatwa machine.** Every score this engine produces
> is a probability under stated assumptions, delivered with its uncertainty and a
> trail back to the evidence that produced it. It issues no religious rulings.

> **Status (2026-11-16): the engine is complete; Phase 2 in progress.** Rank 2 (backbone repairs) landed: dataset v48e, fusion v51 — see docs/BENCHMARKS.md. The full improvement queue
> agreed with the project's design collaborator has been executed and ratified:
> the isnad stack is locked (9,823 narrator entities; 27,311 Six-Books units
> scored) and the firewalled matn layer is built. See `docs/ROADMAP.md` for the
> final state and the agreed Phase-2 list, and `docs/ONBOARDING.md` for the
> collaborator brief.

## The problem

A hadith reaches us through an *isnād*: a chain of people, each claiming to have
heard the report from the previous one. For over a millennium, scholars of
*al-jarḥ wa-al-taʿdīl* ("wounding and accrediting") investigated those people —
their honesty, their memory, whether they could actually have met the man they
quote — and compressed the result into a single categorical label: Ṣaḥīḥ (sound),
Ḥasan (good), Ḍaʿīf (weak), and so on.

A single label hides everything that matters for further work. It does not say how
much evidence stood behind it, which link in the chain is the weak one, or whether
"weak" means *the evidence condemns this transmission* or merely *we know almost
nothing about these men*. Two hadiths can carry the same label for opposite reasons.

## The approach, in plain language

You cannot judge a student from one teacher's grade. Some teachers are strict —
when a strict teacher writes "excellent," it means a great deal, because he almost
never says it. Some are lenient — their praise is cheap, but when a lenient teacher
criticizes a student, you sit up, because he criticizes almost no one. Averaging
the grades raw would be nonsense: first you learn each teacher's habits — how
strict, how consistent, how sharp his eye is — and only then do you combine the
grades into a fair picture of the student.

This engine does exactly that with the classical critics. The "teachers" are
**171 medieval critics** — Ibn Maʿīn, Abū Ḥātim, Abū Zurʿa, Aḥmad ibn Ḥanbal,
al-Bukhārī and their peers — each of whom spent a lifetime grading narrators. The
engine first learns each critic's habits from thousands of his verdicts, then fuses
those verdicts probabilistically. And a chain itself is like a message passed down
a line of people: what arrives at the end depends on every person in the line —
above all on the weakest one. The engine's job is to find that weakest person and
say so, with the evidence shown.

## What is built

Starting from al-Mizzī's *Tahdhīb al-Kamāl* (19,002 pages of narrator biographies),
the pipeline currently produces:

| Component | Scale |
|---|---|
| Narrator entities (resolved from 11,579 raw biographies) | **9,704** |
| Pooled critic-verdict groups, from 171 critics | **18,529** |
| Directed teacher→student transmission edges | **60,009** |
| Narrators with fitted two-axis scores | **5,335** |
| Pair-specific edge penalties (Δ) | **222** |
| Teachers with ranked student tables (Bradley–Terry) | **78 hubs** |

Each narrator carries **two separate latent scores** — *integrity* (ʿadāla) and
*memory* (ḍabṭ) — each with an uncertainty, because the classical critics themselves
distinguished an honest man with a failing memory from a liar. Each chain scored by
the engine returns a triple:

**(score, uncertainty, bottleneck hop)** — the weakest link is named, not buried.

## Validation (summary)

- **Held-out exam:** Ibn Ḥajar's *Taqrīb al-Tahdhīb* grades were never used in
  fitting. The engine's narrator rankings correlate with them at Spearman
  **0.48 overall** (n = 3,078) and **0.58** for narrators with ≥ 3 verdicts —
  and, just as designed, the engine assigns its *widest* uncertainty exactly to
  the narrators Ibn Ḥajar could only label *maqbūl/mastūr* ("acceptable/unknown").
- **Classical casebook exam:** 337 hand-classified defect cases from Ibn Abī
  Ḥātim's *al-ʿIlal*, never trained on. On rival-student disputes (Mode B) the
  engine sides with the classical ruling **0.69** of the time (up from 0.41 across
  five versions — every gain from repairing data, none from tuning). On
  single-chain defect localization (Mode A), the true defective hop is in the
  engine's top 2 in **0.75** of cases; on defects carrying any biographical
  signal its top-1 accuracy is **0.46**.
- **The honest ceiling:** 28% of the casebook's defects are one-off slips by
  otherwise excellent narrators (*wahm al-thiqāt*). No single-chain analysis can
  see those — the engine scores **0.13** there, i.e. chance, and reports that
  openly. The classical masters caught such slips only by comparing parallel
  chains; the benchmark measures exactly where that boundary lies.

Full methodology and the complete results history, including the failures, are in
[docs/BENCHMARKS.md](docs/BENCHMARKS.md). The design paper is
[WHITEPAPER.md](WHITEPAPER.md).

## Repository map

```
README.md          this file
WHITEPAPER.md      the design paper (architecture, decisions, validation)
CONTRIBUTING.md    evidence discipline and collaboration conventions
LICENSE            MIT (code); classical texts are public-domain heritage
docs/
  DESIGN.md        condensed decision log (50 design rounds)
  DATA.md          corpus provenance and data artifacts
  BENCHMARKS.md    benchmark construction + full results history
  GLOSSARY.md      Arabic terms for newcomers
  PIPELINE.md      file-by-file map and end-to-end run order
  ROADMAP.md       the improvement queue (under active discussion)
src/
  library/         Phase-1 book collection (Shamela v4 -> Drive library)
  extraction/      Stage-1/Stage-2 extraction, span repair, graph rebuild
  entities/        row -> entity resolution and projection
  model/           Pass-1 GRM, Pass-2 Delta_pair, Bradley-Terry, Layer-3 links
  benchmark/       'Ilal case extraction, chain binding, Mode A/B scorers
data/              data is NOT committed; see data/README.md
results/           headline validation outputs of the current build
```

## Quickstart (pipeline order)

The data artifacts are large and are not in this repository (see
[docs/DATA.md](docs/DATA.md)); with them in a working directory, the canonical
run order is:

```bash
pip install -r requirements.txt

# 1. Extraction (Tahdhīb al-Kamāl)
python src/extraction/stage1_extract.py        # -> tahdhib_stage1 rows
python src/extraction/merge_stage2.py          # Stage-2 merge + re-pooling
python src/extraction/stage1_assemble_merge.py # waves 1+2 assembly
python src/extraction/stage1_assemble_v32.py   # -> v32f
python src/extraction/stage1_assemble_v33.py   # precedence lock -> v33
python src/extraction/death_date_fix.py        # -> v33f

# 2. Graph integrity
python src/extraction/span_repair.py
python src/extraction/span_repair_order_constrained.py
python src/extraction/graph_rebuild.py         # -> graph_uid3.jsonl
python src/extraction/tadlis_scan.py
python src/extraction/sama_link.py
python src/extraction/sama_repair.py

# 3. Entities
python src/entities/entity_map.py              # row -> entity map
python src/entities/build_entity_dataset.py    # -> v35e + graph_e2 (60,009 edges)

# 4. Model
python src/model/fit_pass1_grm.py              # global two-axis GRM (frozen baseline)
python src/model/fit_pass2_delta.py            # pair-specific Delta_pair
python src/model/fit_bradley_terry.py          # peer rankings (pi)
python src/model/layer3_links.py               # per-edge P_link / fidelity / honesty

# 5. Benchmark (validation only — never training data)
python src/benchmark/ilal_extract.py
python src/benchmark/ilal_bind.py
python src/benchmark/ilal_score_mode_a.py
python src/benchmark/ilal_score_mode_b.py
```

See [docs/PIPELINE.md](docs/PIPELINE.md) for what each file consumes and produces.

## Status and honest limitations

The architecture is settled and validated (design round 50, 2026-11-14: both
design reviewers judged the system robust). What remains is coverage, not design:
peer-ranking tables are uneven (78 hubs; al-Zuhrī's own table bound only 2
students because comparative statements inside students' biographies resolve
their teacher poorly); explicit hearing evidence (*samāʿ*) is only 31% bound —
809 records await a re-extraction wave, including 197 "he did *not* hear from
him" rulings; the fitted pair penalties do not yet intersect the casebook's
disputes (0 of 89); concealment (*tadlīs*) tiers are known for 107 narrators
against ~152 in Ibn Ḥajar's dedicated list; the global correlation (0.48) sits
below the 0.68 design target; and the whole engine still reads one backbone
book — *Mīzān al-Iʿtidāl*, *al-Kāmil*, and *al-Jarḥ wa-al-Taʿdīl* are digitized
but not yet linked into the verdict pool. The queue is in
[docs/ROADMAP.md](docs/ROADMAP.md).

## A note on sources

The classical texts are the shared heritage of a scholarly tradition and are in
the public domain; the digital corpus used here is the Shamela v4 text corpus
(see [docs/DATA.md](docs/DATA.md)). If you build on this work, cite the classical
sources — al-Mizzī, Ibn Abī Ḥātim, Ibn Ḥajar — and this repository.
