# Mutaba'at fusion (Item 2, round 68)

Per-hadith scores that pool every transmission chain of the same
hadith — inside a unit, and across units and books — instead of
scoring one chain at a time.

## Method
- All chains per unit are extracted and bound (Viterbi binder,
  stub suppression). A chain enters the graph only if its bound
  portion is a contiguous Companion-side suffix covering >= 50%
  of its mentions (Gemini's partial-chain rule).
- The unit's (or cluster's) chains form one DAG: narrators are
  nodes, transmissions are edges weighted
  plink x F x TH from the Layer-3 edge table / Pass-1 posteriors /
  Pass-2 pair deltas of the clean 7-book stack (v44e_clean).
- The fused score is the exact probability that at least one
  intact path runs from the Companion to a collector, computed by
  recursive edge conditioning with series/parallel reductions.
  Shared narrators are single nodes, so parallel chains through
  one weak common link cannot double-count.

## Verification
- A one-chain unit's fused score equals its chain score exactly,
  unless the chain repeats a narrator — then the graph counts
  that narrator's fidelity once (the product counts it twice).
- Common-link bound: the cluster whose two chains both pass
  through Mubarak ibn Fadala gains exactly 0.000 from fusion
  (0.146 = 0.146). Clusters where only some chains pass through
  him gain (median +0.075) from the independent chains only.
- Hadiths found in both Bukhari and Muslim (34 clusters) have a
  fused median of 0.44 vs 0.348 for all clusters.

## Headline numbers
- Within-unit fusion: 23,422 units scored; multi-chain units are
  concentrated in Muslim (175). Median gain among multi-chain
  units +0.073. (An earlier pass scored 214 degenerate units —
  chains collapsing to a single narrator — as 0.0; they are now
  excluded, which also corrected Muslim's fused median to 0.440.)
- Cross-unit fusion: 1,674 matn clusters (same Companion, matn
  token overlap >= 0.55); 1,112 fused; median gain over the best
  single chain +0.073, mean +0.091.

## Limits
Cluster recall is deliberately conservative: wording variants
below the similarity threshold and units whose chains did not
bind to a Companion are left unclustered. Precision over recall,
as everywhere in this project.

## Round 75 update — watch-item adjudication

The three queue-Item-7 suspects were adjudicated. (1) The Ibn Majah
bottleneck "Muhammad ibn Abi Bakr" (entity 4784, ×691) was a
**kunya-substring magnet**: Ibn Majah's chains open with his uncle
Abu Bakr ibn Abi Shayba, and the nephew's nasab literally contains
the uncle's kunya-name. A kunya rule in the binder (kunya-headed
mentions prefer the entity whose own recorded kunya matches) killed
it: 4784 bottlenecks 691 → 0; Abu Bakr ibn Abi Shayba (3537) now
bottlenecks 477 Ibn Majah units, as befits Ibn Majah's top shaykh.
(2) Ubayd Allah ibn Abi Bakr ibn Anas (3595) exposed a deeper
**graph-space magnet**: the transmission graph's order-blind
token-set binder had bound «مالك بن أنس» and «أنس بن مالك» mentions
to him (his nasab contains both names' tokens), inflating his graph
degree to ~295 and poisoning adjacency and fame priors. A surgical
order-aware repair (head-match moves only; 7,837 removals / 6,933
additions) produced graph_e6: his teacher count fell 293 → 98, the
'Ilal benchmarks are byte-identical (Mode A Top-2 0.72, Mode B
0.67), and Bukhari's first wahy isnad now binds Malik ibn Anas
correctly end-to-end. (3) The bare «أبو عبد الله» kunya-chapter
stubs bind ~90 mentions corpus-wide, mostly garbled terminal
fragments — a minor residual, accepted. The table above is the
round-75 run (graph_e6 + Layer-3 ent8).

## Round 76 addendum (2026-11-15) — corrected fusion run
The fusion scripts (six_books_fusion*.py through fusion3) loaded the Pass-1 posteriors POSITIONALLY (enumerate over the file), but that file is keyed by entry|header and holds only fitted entities (5,408 of 9,823) — so hop fidelities in the round-73/75 reruns drew on wrong narrators' posteriors or the footprint fallback. Layer 3 and both benchmark scorers always aligned by key and were unaffected. six_books_fusion4.py fixes the alignment and runs the full v47e stack (v47e_clean dataset, ent11 posteriors, Δ ent8, BT ent10, Layer 3 ent9, graph_e6): 27,311 units scored (83.9%, coverage identical); corrected fused medians — Bukhari 0.248, Muslim 0.444, Abu Dawud 0.215, Tirmidhi 0.192, Nasa'i 0.168, Ibn Majah 0.200 (all modestly above the misaligned run). Cluster layer unchanged at printed precision (1,164 fused, median gain +0.082, muttafaq median 0.521). Artifacts: six_books_fused_v47.json, six_books_cluster_scores_v47.json.
