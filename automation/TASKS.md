# Automated work queue

Rules: take the FIRST task with status `open` whose dependencies are done.
Set it to `in-progress <UTC timestamp>` in your first commit. If a task is
`in-progress` with a timestamp older than 3 hours, treat it as abandoned and
take it over. Mark `done <date>` with a one-line result when finished. Split
a task that will not fit in one run: finish part 1, add the rest as a new
`open` task directly below it. Add new tasks you discover at the end of the
right track, never at the top.

Ground rules: docs/IMPROVEMENT_PLAN.md §2 (never write data/, engine/,
golden/, library/, results/, archive/; acceptance goldens and Taqrib/Tirmidhi
grades never used for tuning; no sahih/da'if labels; tests green at the end).

## Track K — Sahih al-Bukhari first (owner priority, 2026-12-11)

Owner directive: fix Bukhari before any other book. Take tasks from this
track before all others. Background: docs/proposals/bukhari_chain_diagnosis.md
(Bukhari 1 bound 4 links of 6, two to the wrong person; 51% of Bukhari units
carry at least one unbound, synthesis or unfitted link).
Get the raw text without the 2.3 GB folder:
`git show HEAD:data/artifacts/bukhari.txt > /tmp/bukhari.txt` (partial clone
fetches just that blob). Outputs go to docs/proposals/bukhari/ and
tools/bukhari/; nothing under data/ or golden/ changes.

- [x] K1a Draft Bukhari gold set, part 1: 60 units = hadith 1–20 plus 40 sampled with seed 2026 across the book. For each: printed num, gold chain names as written (collector's shaykh first), the Tahdhib row uid of each by exact header-core match (no substring), confidence and a note for any doubt. Split by seed into `bukhari_gold_dev.jsonl` (30) and `bukhari_gold_heldout.jsonl` (30). Mark the file DRAFT: it needs human verification by the owner or Pax. Also write `tools/bukhari/measure.py`: scores any chain file against the gold (name-extraction recall, per-link binding precision, whole-chain exact rate) and report canonical v61's numbers. — done 2026-12-17: 60-unit draft gold (30 dev / 30 held-out); v61 recall 0.447, precision 0.549, exact 2/60
- [x] K1b-1 Gold set part 2, first half: 60 units drawn (seed 2027, tools/bukhari/sample_gold.py); draws #1–30 hand-read into bukhari_gold_dev2.jsonl (15) / bukhari_gold_heldout2.jsonl (15). — done 2026-12-17: v61 dev2 0.493/0.583/0 of 15, held-out2 0.507/0.683/0 of 15; v2.1 dev2 0.845/0.896/6, held-out2 0.880/0.882/5
- [x] K1b-2 Gold set part 2, second half: hand-read draws #31–60 of `sample_gold.py` (same format, append to dev2/heldout2), rerun measure.py on v61 and v2.1. — done 2026-12-17: gold set 2 complete (30 dev2 / 30 held-out2). v61 dev2 0.486/0.590/0, held-out2 0.477/0.605/0; v2.1 dev2 0.815/0.845/9, held-out2 0.848/0.866/10. New error classes listed in docs/proposals/bukhari/README.md
- [x] K3b Binder fix found by K1b-1: the matn cut drops a final Companion in the accusative («أنسًا», «أبا هريرة»), e.g. 139, 2293, 2871. Normalise accusative kunya/ism forms in extract.py; tune on dev + dev2 only. — done 2026-12-17: binder v2.2. Dev+dev2 exact 29→37 of 60 (recall 0.869→0.900, precision 0.888→0.894); held-out+held-out2 23→24 of 60 (0.844/0.849 → 0.837/0.848). Unbound links 2,268→889. See README.
- [x] K2 Isnad extractor v2 for Bukhari in tools/bukhari/extract.py: every transmission formula (حدثنا/حدثني/أخبرنا/أخبرني/أنبأنا/سمعت/سمع/أنه سمع/يقول/عن/أن), trims honorifics and circumstance (﵁, «على المنبر»), ح route switches as parallel chains, stops at the Prophet. Follow the Item-6 parser conventions in collaboration/claude_inbox/round-13b. Tune on the dev gold ONLY; report held-out once at the end. Output the extraction for all Bukhari units plus counts. — done 2026-12-17 (7,318 units, 7,540 routes)
- [x] K3 Binder pass for Bukhari in tools/bukhari/bind.py: exact header-core matching; nisba/kunya tokens (الحميدي) count; no match through «مولى X» or «ابن X» substrings; known synthesis duplicates mapped to backbone rows; graph teacher–student edges as tie-breakers. Reuse fusion_v49e11 rules where they apply (read engine/fusion_v49e11.py, do not edit it). Dev gold only for tuning; held-out reported. — done 2026-12-17: v2.1 dev recall 0.924 / precision 0.931 / exact 20/30; held-out 0.840 / 0.832 / 13/30 (v2 held-out 0.807 / 0.765 / 7/30). Matn-junk cut, no nasab cutting, namesake cue from Tahdhib lists. Two gold entries flagged (12, 876). See docs/proposals/bukhari/README.md.
- [x] K4 Bukhari text re-cut: remove editor front matter and page artifacts from unit bodies (Bukhari 1 shows the muqaddima). Count changed units; write candidate texts to docs/proposals/bukhari/. — done 2026-12-17: pages re-sorted per volume + front matter dropped; 904 of 7,318 unit bodies changed (382 regain pages, 578 lose foreign pages, 9 lose muqaddima), duplicate nums 28/62 gone, 208 candidate chains changed, gold scores unchanged. tools/bukhari/pages.py, docs/proposals/bukhari/bukhari_recut_units.jsonl
- [x] K5 Candidate Bukhari rescore (sidecar): score the K2+K3 chains with the canonical posteriors and Layer-3 edges, reusing engine scoring code read-only. Write `docs/proposals/bukhari/bukhari_candidate_scores.json` with a diff report vs v61. It is NOT canonical: Pax adopts or rejects. — done 2026-12-17: engine fuse_unit imported read-only; regression identity 5,832/5,832 v61 units exact. Candidate scores 6,842 units (v61 5,832); p50 0.269 vs 0.358. The fall comes from longer chains (v61 dropped the Companion hop): equal-length units +0.030 median. tools/bukhari/rescore.py
- [x] K6 Explorer: on every Bukhari hadith, show the canonical chain AND the candidate chain side by side, with the raw extracted name under each card and a chain-check flag (names in the text missing from the chain). Update both explorer/static and explorer/web, export and republish. — done 2026-12-17: Bukhari hadith pages show the canonical (v61) and candidate chains side by side, the extracted name under each card, a chain-check flag (7,131 units name a narrator the canonical chain lacks or binds to someone else) and both scores. Static + web builds; hosted copy updated.
- [x] K7 Thin evidence for Bukhari's narrators: rank unfitted and synthesis rows by how many Bukhari chains use them; propose synthesis→backbone duplicate merges (round-112 rule) and list what verdict sources (al-Jarh wa al-Ta'dil, Mizan) would cover the top 100. Report only. — done 2026-12-17: Shuʿba (uid 2432, 745 Bukhari units) has NO fitted posterior (v61 hides it by binding «شعبة» to Ibrāhīm b. Ṭahmān, 589 units). 319 thin rows used; 43 suspect bindings (binder errors) separated; 4 merge proposals; top 100: 73 have an entry in Jarḥ/Tārīkh/Mīzān/Kāmil/Lisān. docs/proposals/bukhari/thin_evidence.md

- [x] K8 Binder fixes from K7: suspect bindings onto fragment rows (uid 25 «الحميدي», 8144 «رأيت», 5949 «أبو الزناد»), «أيوب» → 9823 al-Sakhtiyānī not 615, «أبو قلابة» → 2871 al-Jarmī not 7159. Tune on dev + dev2 only. — done 2026-12-18: binder v2.3. Held-out+held-out2 0.837/0.848/24 → 0.864/0.875/29 of 60; dev 0.900/0.894 → 0.918/0.911 (exact 37). Units with a suspect binding 1,040 → 205. K5 scores and hosted Explorer refreshed.
- [x] K9 Report for Pax: Shuʿba's (uid 2432) missing posterior, with his al-Jarḥ and al-Tārīkh entries and the v61 «شعبة» → uid 212 / 8871 substring bindings (counts per book across the Six Books). Report only. — done 2026-12-18: row 2432 parsed empty (no groups, 0/0 teachers/students) → no posterior; Jarḥ idx 6620 (Abū Ḥātim «ثقة») UNMATCHED in strict links. v61 stored chains hold «شعبة» as 212 ×1,479, 8871 ×389, 528 ×90, 1872 ×47, 2432 ×2 (2,101 aligned mentions, Six Books). Today's binder would route to 2432 (754/797 Bukhari) but does not reproduce v61 (93/387). docs/proposals/bukhari/shuba_report.md

- [x] K10 Tārīkh al-Kabīr page order: apply the K4 page re-cut check (tools/bukhari/pages.py) to data/artifacts/tarikh_kabir.txt and the other Shamela exports; count out-of-order pages per book; report only. — done 2026-12-18: 10 of 16 Shamela texts out of order (incl. Abū Dāwūd 610 pages displaced, Tirmidhī 374, Nasāʾī 245, Ibn Mājah 174, Tārīkh 600, Lisān 875, ʿIlal IAH 1,160); al-Jarḥ, Kāmil, Mīzān clean; Muslim, ʿUqaylī, ʿIlal Tirmidhī need inspection (second page-number system?). docs/proposals/page_order_audit.md

Tracks A–D below wait until Track K is done, except quick fixes the
explorer needs.

## Track R — Six Books text re-cut (owner approved 2026-12-23; take before Tracks A–D)

Owner decision 2026-12-23: re-cut the other Six Books' texts before the rest
of the queue. Background: docs/proposals/matn_bleed_audit.md (B2: 5,901 of
32,566 units change under the page re-cut), docs/proposals/page_order_audit.md
(K10), docs/proposals/unscored_units_census.md (B5),
docs/proposals/canonical_invariants.md (C2: Muslim has 1,114 units counted
but not stored). Method and pattern: K4 (tools/bukhari/pages.py `recut`,
tools/bukhari/recut_report.py, docs/proposals/bukhari/). Get each raw text
with `git show HEAD:data/artifacts/<book>.txt > <scratch>`. All output is a
PROPOSAL under docs/proposals/<book>/; nothing canonical changes. One book
per run. For each book: changed-unit count, regained/lost pages, number
continuity before/after, 5 examples read by eye, changed units as
`<book>_recut_units.jsonl` + stats json, a README, and a generalised
`tools/recut/` script (do not break tools/bukhari).

- [x] R1 Muslim page numbering: inspect why 45.6% of units change under the re-cut (repeated page numbers are a second numbering system, numbers restart per kitāb). Decide and document a re-cut rule that is safe for Muslim; report only, with 10 examples read by eye. No re-cut output yet. — done 2026-12-23: no second numbering system; one page marker = one hadith record (7,495 records, 2,200 pages). `pages.recut` drops 413 hadith records in Muslim: do not use it there. True change 419 units (7.3%), not 45.6%. 1,114 units hold several records. Rule: drop nothing, order by page then number, cut at records. docs/proposals/muslim/README.md
- [x] R2 Abū Dāwūd re-cut (903 units change in B2). Read the 129 dropped chunks first: R1 showed the drop rule removes real text in Muslim. Same check for R3–R5. — done 2026-12-23: 895 of 5,206 units change (429 regain pages, 461 lose foreign pages, 81 lose introduction pages); 289 extracted chains change; no unit lost. The introduction has its own volume label, so tools/recut/recut.py drops it exactly; all 130 dropped pages checked. docs/proposals/abudawud/README.md
- [x] R3 Tirmidhī re-cut (736). Run `tools/recut/recut.py tirmidhi`, not `pages.recut` (R2). — done 2026-12-23: 737 of 4,249 units change (320 regain pages, 344 lose foreign pages, 167 lose introduction pages); 357 extracted chains change; no unit lost. Broken page joins 88 → 3 (all 3 false alarms). docs/proposals/tirmidhi/README.md
- [ ] R4 Nasāʾī re-cut (463). Run `tools/recut/recut.py nasai`, not `pages.recut` (R2). — in-progress 2026-12-23 20:29 UTC
- [ ] R5 Ibn Mājah re-cut (275). Run `tools/recut/recut.py ibnmajah`, not `pages.recut` (R2). — open
- [ ] R6 Muslim re-cut, using the R1 rule (depends on R1). Use `ordered()` in tools/recut/muslim_records.py, not `pages.recut`. Deliver (a) cleaned text of the existing 5,752 units and (b) a separate list of the ~1,600 records the engine never cut as units; match by record; ship a position map. — open
- [ ] R7 Explorer: show the re-cut text beside the canonical text for changed units in the five books, as the Bukhari comparison panel does (both builds; labelled proposal). — open

- [ ] R8 Explorer: show the right text on Muslim pages. `data/units/matn_units.jsonl` repeats one text for every unit sharing a printed number (4,147 of 4,638 Muslim units wrong; Abū Dāwūd 21, Ibn Mājah 4, Bukhari 2, Nasāʾī 2; found in R1). Take each unit's text by position from the source, using the engine's cut minus chainless units (tools/audits/no_chain_units.py reproduces the stored counts), keep canonical data untouched, label it, update both builds and text search; report how many of the clusters with Muslim members were built on a wrong text. — open

## Track A — Explorer

- [x] A0 Explorer v0: index build, hadith/narrator/bottleneck/text views — done 2026-12-11
- [x] A1 Per-hop link panel: for each hop of a chain show P_link and provenance from `layer3_edges_ent20h.jsonl` and the graph edge `prov`; highlight hops with no graph edge. — done 2026-12-21: collapsible «Links» table under every chain (canonical and candidate): P_link, fidelity, honesty (Layer-3 ent20h) and graph provenance per hop; no-graph-edge hops highlighted. Of 59,821 distinct chain hops, 15,107 have a Layer-3 edge. Static + web; hosted copy v5.
- [x] A2 Corroboration panel: from `eleven_books_clusters_fused_stem6.json` show the cluster a unit belongs to (books, per-book scores, fused cluster score vs best single) with links to sibling units. First establish how cluster ids map to units (check `data/units/item7_cluster_units.jsonl`). — done 2026-12-21: cluster id = union-find root = index into item7_cluster_units (verified: 3,666/3,666 roots index a member); item7 → explorer by position (Six Books, 31,063/31,063 num+fused), seq (Item-6) or num (Ahmad). Members: 8,002 unique + 496 exact roots, 68 ambiguous rows, 16 missing; ambiguous shown as such. Corroboration card on every clustered unit; static + web; hosted v6.
- [x] A3 Arabic normalisation for search: strip harakat/tatweel, unify alef/ya/ta-marbuta in a normalised column; narrator and text search use it. — done 2026-12-21: narrators.header_norm and units.body_norm (same folding as the web build's norm); server narrator and text search query them with a normalised term. «الصلاة» 106 → 4,823 hits; «إنما الأعمال بالنيات» 0 → 2. Web build already normalised; unchanged.
- [x] A4 Narrator ego-network SVG (teachers/students, edge provenance colours, node colour = memory posterior). No external JS libraries. — done 2026-12-21: plain-SVG «Network» on every narrator page (teachers right, students left, 24 most-used each; edge colour = provenance; node fill = memory posterior; nodes link). Same code in static + web; hosted v7.
- [x] A5 Calibration & benchmark view: Item G interval widths by book; engine memory posterior vs held-out Taqrib grade (display only, clearly labelled held-out). — done 2026-12-22: «Calibration» page (both builds): Item G interval width by book (median 0.046 Ibn Ḥibbān … 0.096 Muslim); memory posterior by Taqrīb rank, box plots, labelled held out; Spearman rank vs memory −0.532 over 5,057 narrators (all graded, not the frozen cohort; not comparable to 0.708 — C4). Hosted v8.
- [x] A6 Evidence card export: per-hadith permalink + JSON/Markdown download with score, interval, chains, bottleneck, critics' words. — done 2026-12-22: «Evidence card» bar on every hadith page: copy permalink (by position), download JSON (schema hadith-explorer-card/1) and Markdown, with score, interval, chains, each narrator's critics' words, corroboration and (Bukhari) the candidate chain. `/api/card` on the server; client-side builder in the web build. Hosted v9.
- [x] A7 One-command launch: `run_demo.sh` / `run_demo.ps1` that checks Python, builds the index, opens the browser; sparse-checkout instructions so users need only ~300 MB, not 3 GB. — done 2026-12-22: run_demo.sh (tested: this checkout, busy port → 8766, fresh light clone from GitHub: adds sparse folders, builds index, 6 tests pass) and run_demo.ps1 (written, NOT run: no PowerShell here). Light clone measured: 36 MB download, 320 MB files + 150 MB index.
- [x] A8 Arabic UI toggle (labels in Arabic, full RTL layout). — done 2026-12-22: «العربية / English» button in the header (both builds); page-level translation layer (131 labels, 30 patterns), dir=rtl with charts kept LTR, choice remembered. Labels, headings, tables, buttons, badges and the hadith page's main sentences are Arabic; long explanatory paragraphs (calibration, legends, How to read this) and provenance codes stay English. Hosted v10.

## Track B — Data-integrity audits (proposal reports → docs/proposals/)

- [x] B1 Key-uniqueness audit (findings F-1…F-4): counts per book and per artifact, the recommended unique key (book, position) and a migration note for Pax. — done 2026-12-22: 7 of 11 books repeat printed numbers (Muslim 4,494 of 4,638 units; Ibn Khuzayma 2,983; Muwaṭṭaʾ 1,753); three key conventions; Item D matches by position 60,842/60,842; cluster members cannot be keyed (Muslim 684 of 710); posteriors: 79 multi-row keys, 4 rows ambiguous; Tahdhib `entry` empty on 3,278 rows. Recommended (book, pos) and uid; 5-step migration note. docs/proposals/key_uniqueness_audit.md
- [x] B2 Matn-bleed audit (F-5): find units whose matn includes editor front-matter or runs past the next unit; counts per book, examples, repro script in tools/. — done 2026-12-22: 5,901 of 32,566 Six-Books units (18.1%) change under the page re-cut: Bukhari 904, Muslim 2,620 (needs inspection), Abū Dāwūd 903, Tirmidhī 736, Nasāʾī 463, Ibn Mājah 275. Five books interleave a separately paginated editor's introduction; pages.py now separates it (and keeps every chunk of a repeated page). Number continuity improves in every book. 11,495 units end with the next chapter heading (not fixed). docs/proposals/matn_bleed_audit.md
- [x] B3 Front-matter rows (F-6): list non-narrator rows in tahdhib_merged_v49ks; count chain bindings to them in all fused files. — done 2026-12-22: 947 non-narrator backbone rows (718 alias lists, 173 cross-references / error notes, 39 front matter, 17 bare fragments) + 17 broken-header rows with real data. 915 units (982 links) bind a non-narrator row; 529 units bind a broken-header row (row 116: 372 links). 620 non-narrator rows have graph edges, 13 have posteriors. docs/proposals/front_matter_rows_audit.md
- [x] B4 Bottleneck position study (F-7): distribution of bottleneck chain position; position-0 rate vs posterior; is it structural? Report only, no rescoring. — done 2026-12-22: structural. The stored bottleneck is the collector's shaykh in 58,228 of 58,703 single-chain units (99.2%), because `faithful` is cumulative from the Companion side. A per-hop weakest link sits at position 0 in 39.2%. docs/proposals/bottleneck_position_audit.md
- [x] A9 Explorer: relabel the bottleneck (B4). «Weakest link» is the collector's shaykh by construction; rename it to what it is (lowest cumulative point) on the hadith page, the narrator page and the «Weakest links» page, and show the weakest hop from the A1 hop table where Layer-3 values exist. Both builds. — done 2026-12-23, demo `automation/demos/2026-12-23-0300-A9.md`
- [x] B5 Unscored-unit census: why `fused` is None per book (unbound link, empty chain, balagha, ...), with counts. — done 2026-12-23, `docs/proposals/unscored_units_census.md`, demo `automation/demos/2026-12-23-0600-B5.md`
- [x] B6 Item-E tombstone candidates: synthesis rows (uid > 9830) duplicating backbone rows by the round-112 rule (≥2 shared graph neighbours OR ≥1 shared neighbour of degree < 20); proposal table. — done 2026-12-23, `docs/proposals/tombstone_candidates.md`, demo `automation/demos/2026-12-23-0900-B6.md`

## Track C — Reproducibility

- [x] C0 Explorer smoke/integrity tests (tests/test_explorer.py) — done 2026-12-11
- [x] C1 GitHub Actions workflow running the tests on the claude branch (sparse checkout of data/canonical + data/units only). — done 2026-12-23, `.github/workflows/tests.yml`, demo `automation/demos/2026-12-23-1200-C1.md`
- [x] C2 Canonical invariant tests: counts in README/BENCHMARKS (11,047 rows, 88,405 edges, 60,842 units, per-book medians) re-measured from data/canonical; any doc/artifact mismatch reported, not "fixed". — done 2026-12-23, `docs/proposals/canonical_invariants.md`, `tests/test_canonical_invariants.py`, demo `automation/demos/2026-12-23-1500-C2.md`
- [ ] C3 Provenance map: static scan of engine/ for which script writes which data/canonical file and reads which inputs; docs/PROVENANCE.md. — open
- [ ] C4 Read-only re-measurement of Spearman vs held-out Taqrib from the ent19 posteriors (frozen cohort definition from results/frozen_cohort_keys.json); compare to the 0.708 headline. — open

## Track D — Phase-4 drafts (Pax gate; dev goldens only)

- [ ] D1 F1b: revise collaboration/claude_inbox/round-F1 parsers for the 18 failure classes listed in docs/design-record/GOAL.md round 115; score on golden/golden_f1_*_dev.jsonl only; deliver to collaboration/claude_inbox/round-F1b with a report. Split into parts if needed. — open
- [ ] D2 A2 classifier fixes (round 116): HUKMAN formula gaps, Hibban 2925 speech frame, يرفعه/يبلغ به = explicit attribution; deliver to collaboration/claude_inbox/round-A2b. — open
