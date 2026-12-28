# Hadith authenticity re-examination project

Goal ID: goal_88bbf2cabbb0
Goal slug: hadith-authenticity-re-examination-project

## Description
Abdulwahab is building a research library of hadith collections and علم الرجال (narrator biography / الجرح والتعديل) books in searchable digital Arabic text. The long-term aim is to re-examine traditional hadith classifications (صحيح، حسن، موضوع، مرسل، غريب…) and design a probabilistic approach that assigns each hadith an authenticity/credibility score. Phase 1 is collecting the books; the scoring-model design comes after.

## Phase 1 — collection (started 2026-11-13)
- Source: Shamela v4 digital text corpus (Hugging Face: AuthenticIlm/Shamela4_Full_DB) — typed text, not scans, so fully searchable.
- Scope: 2,612 books in 6 Shamela categories — كتب السنة 1,241; التراجم والطبقات 579; علوم الحديث 320; شروح الحديث 265; التخريج والأطراف 129; العلل والسؤلات الحديثية 78. (No separate "rijal" category exists in Shamela; narrator evaluation lives in التراجم والطبقات.)
- Drive: folder "Hadith books" id 1KSLRcbvZyoMTE2ywLKMEOj_mVfrNHvzF, with 6 subfolders named "00–05 - English (Arabic)".
- Pipeline: ~/workspace/hadith-library/pipeline.py (resumable; state.json tracks done/failed; logs in ~/workspace/hadith-library/logs/). Each book → one .txt with header (title/author/edition) + printed-page markers, uploaded to its category subfolder. At completion it uploads Hadith_Library_Catalog.csv + README_Hadith_Library.txt to the root folder.
- Watch: cron hadith-pipeline-watch (hourly) relaunches the pipeline if it dies, reports completion, then removes itself.
- Open scope question for the user: الغريب والمعاجم (135 books, incl. غريب الحديث works) not included yet — offer to add.

## Phase 2 — scoring model (brainstorming started 2026-11-13)
User's framing: traditional system = سند-heavy, rijal-based, some متن, binned categories (صحيح/حسن/ضعيف), not standardized across scholars. His idea (inspired by Kalman-filter sensor fusion at work): fuse multiple evidence streams into one numeric score per hadith.
Evidence streams the user specified:
1. Per-narrator rijal verdicts, weighted higher when the critic actually interacted with the narrator.
2. Birth/death dates → contemporaneity, plausibility of direct hearing (سماع).
3. Multiple transmission paths; more narrators per طبقة = stronger.
4. Matn: non-contradiction with Qur'an and with higher-weighted hadiths.
5. More criteria to come (user still thinking).
Pax's additions in the 2026-11-13 brainstorm:
- The right math is recursive Bayesian estimation over a transmission graph (Kalman intuition generalized): each narrator = noisy channel; the isnad is a chain/DAG of relays; compute a posterior + uncertainty interval, not just a point score.
- Rijal critics are themselves sensors: model each critic's strictness/leniency (تشدد/تساهل) and calibration; verdicts are correlated because later critics copy earlier ones — direct-interaction weighting + dependence detection needed.
- Transmission wording is evidence: explicit سمعت/حدثنا vs عنعنة of a known مدلس (تدليس discount).
- Paths sharing a narrator are not independent evidence (common-link problem); aggregate over the DAG, not by counting chains naively.
- Matn-vs-corpus consistency makes all scores interdependent → solve jointly (iterative belief propagation / PageRank-like convergence). Guard against circularity.
- مجهول narrators: absence of verdicts = wide uncertainty, not zero.
- Calibration anchors: consensus sets (متفق عليه as high anchors; ابن الجوزي's الموضوعات as low anchors) to fit parameters and validate against classical gradings on held-out data.
- Phase 2 prerequisite data work: structured extraction from the corpus (narrators, dates, places, teacher–student edges, attributed verdicts) — the rijal books being collected are the raw material.
- Position the score as a research tool with stated assumptions, not a fatwa machine.

## Gemini's formal spec (user shared 2026-11-13) — Pax's evaluation
Gemini reframed it as Bayesian latent-state estimation over a spatio-temporal factor graph, 5 layers: (1) ETL knowledge graph separating Witness Instances (isnad+matn in a book) from Tradition Clusters; (2) critic calibration/de-correlation (IRT bias model, proximity weight ω, covariance intersection for copied verdicts), narrators with two Beta latents (honesty θ^hon, memory θ^mem); (3) per-edge channel: P_link = time × space × transmission-mode (تدليس discount by Ibn Hajar's tiers), edge fidelity with اختلاط onset penalty, location/medium penalty (معمر بالبصرة، عبد الرزاق بعد العمى), pair-specific modifiers; (4) DAG message passing with common-link bottleneck bound, shudhudh peer-divergence discount, عموم البلوى field-of-view negative-evidence likelihood ratio; (5) non-circular matn factors (anachronism, hyperbolic-payoff, Qur'an/mutawatir NLI anchor with جمْع guard, cross-witness drift/إدراج segmentation). Output = (posterior mean, epistemic variance, diagnostic log-likelihood vector, bottleneck node). Validation: train on 'Ilal casebooks (الترمذي، ابن أبي حاتم، الدارقطني) + synthetic fault injection. Roadmap: graph schema → rijal IRT on one region/generation → 5 hand-picked clusters.
Adopt: witness/cluster split; edge-level modeling; bottleneck bound; FOV negative evidence; 'Ilal-based calibration; output tuple; synthetic injection testing.
Fix/cut (Pax's critique):
- Hardest real problem is narrator entity resolution (المؤتلف والمختلف — same name, many people) BEFORE any math; mitigated because the Shamela corpus carries Shamela's narrator IDs/tables as an entity backbone. Start extraction from the most structured books: تقريب التهذيب (standardized ordinal grades, ~8.8k narrators), تهذيب الكمال (شيوخ/تلاميذ lists, dates), الكاشف, ميزان الاعتدال.
- §5.1's single binary state X conflates three different things (link existed / transmitted faithfully / content truly Prophetic); keep them as separate latent layers.
- Verdicts are ordinal phrases, not real numbers → ordinal (graded-response) IRT; phrase→scale mapping is its own problem, تقريب's مراتب help.
- ω=0 hard mask for late compilers is too blunt (الذهبي/ابن حجر transmit lost early sources) — model late critics as relays of earlier ones with the same chain math instead of zeroing them.
- Parameter count vs sparse data: most narrators will shrink to hierarchical priors; per-pair Δ only as extracted features, not free parameters. Uncertainty σ² is the honest headline for most narrators.
- Shudhudh "centroid" over matn embeddings is the shakiest plank; الرواية بالمعنى makes raw textual drift a weak corruption signal unless conditioned on the narrator's known transmission practice.
- Missing layer: the compiler as selector (which witnesses survive into books is conditioned on each compiler's criteria — selection bias).
- Covariance intersection is a conservative fallback; explicit citation-graph provenance (who quotes whom, detectable by text reuse in our corpus) is better where detectable.

## Gemini's counter-critique (2026-11-13) — CONVERGED v1 SPEC (locked)
Gemini accepted: ordinal GRM + hierarchical Empirical-Bayes shrinkage (sparse narrators default to طبقة prior, max variance); Δ_ikhtilat/Δ_pair as sparse rule-activated constants (0 unless explicit flag; المختلطون list ~60 names, الكواكب النيرات); factored per-hop state (Link continuity L, Copy fidelity E, Statement state S); shudhudh on discrete propositions (رفع/وقف/قطع, isnad root, core legal clause ID), NOT embeddings.
Three traps it caught in Pax's counter-proposal:
1. Taqrib al-Tahdhib grades must NOT be IRT training data — they are Ibn Hajar's single synthetic summary and embed Six-Books survivorship bias (مقبول etc.). Use Taqrib ONLY as entity backbone (ID, name, طبقة, death, تدليس tier). Pax conceded; refinement: Taqrib grades can serve as a held-out benchmark (does the model, trained without Ibn Hajar, roughly reproduce him?).
2. Shamela narrator IDs erase al-Muhmal (المهمل): chains naming "حماد"/"محمد بن عبد الله" get hard-coded to the famous namesake, erasing the ambiguity that caused historical 'Ilal. Entity resolution must be probabilistic (JPDA-style): top-k candidate narrators per raw name, resolved by تهذيب الكمال attested شيوخ/تلاميذ lists + طبقة/city constraints. Pax conceded; nuance: keep Shamela IDs as a prior/proposal, not ground truth.
3. Late compilers don't need relay modeling for attributed quotes ("قال أبو زرعة" → assign to Abu Zur'ah directly in ETL); the ω=0 mask applies only to their unattributed summary labels (e.g., الكاشف one-word grades). Pax mostly conceded; residue: inclusion selection bias remains (الميزان only covers الضعفاء — being in it is itself evidence), plus minor quote-trimming noise.
v1 spec table (Gemini, adopted): Backbone = Taqrib + Tahdhib headers (discard the summary grade). Teacher-student priors = Tahdhib شيوخ/تلاميذ attestation flags A_uv, dual-used for P_link and Muhmal disambiguation. Verdicts = attributed tuples (Critic, Narrator, Raw_Phrase, Scope) from Tahdhib al-Kamal, al-Jarh wa-al-Ta'dil, Mizan → 5-level ordinal GRM with طبقة-level shrinkage. Edge modifiers = sparse flags from Tahdhib / Kawakib al-Nayyirat. Validation (never training): 'Ilal casebooks + synthetic fault injection. Slice: 2nd-century Basra/Kufa.
Next step: when the التراجم والطبقات category lands in Drive, prototype extraction on Tahdhib al-Kamal entries for the slice and show the user a narrator record + verdict tuples before building further. Verify each v1 source book (Tahdhib al-Kamal, Taqrib, Mizan, al-Jarh wa-al-Ta'dil, al-Kashif, Kawakib al-Nayyirat) is present in the collected corpus.

## Round 3 (Gemini, 2026-11-13) — final corrections, spec LOCKED
- DROP the per-book inclusion bias (Pax's footnote): الذهبي's Mizan introduction explicitly includes elite ثقات (هشام بن عروة، خالد الحذاء) only to refute invalid criticism; and once attributed tuples are deduplicated across books, the negativity already enters via the quotes — a book prior double-counts. Book-level priors = 0. Pax conceded (the double-counting argument alone is decisive).
- Muhmal prior FIXED: never use the instance-level Shamela tag on an ambiguous chain (editors err exactly there, following surface appearance). Prior P(u_k|v) = student v's empirical base rate over candidates counted from UNAMBIGUOUS chains only (full lineage written out), within طبقة/city feasibility constraints. Pax conceded fully.
- Taqrib benchmark SPLIT: Subset A (dense grades: ثقة/صدوق/ضعيف) — model posterior mean should rank-correlate strongly (Spearman r > 0.80) with Ibn Hajar. Subset B (مقبول/مستور) — success = model DIVERGES in mean and assigns HIGH σ² (that's where Ibn Hajar interpolated from canonical corroboration; matching him there = failure). Adopted wholesale.
- Extraction stress tests (Gemini's picks, adopted): run the prototype on سفيان بن حسين الواسطي (pair scope: ثقة في غير الزهري، لين في الزهري) and حماد بن سلمة (pair scope: أثبت الناس في ثابت; تغير حفظه بآخرة). Must handle: contrastive pair scope, double-negation idioms (لا بأس به / ليس بذاك), refuted quotes (وهذا تحامل). Pax added two more stress dimensions: (a) critic-specific phrase semantics — phrase meaning is critic-conditional (ابن معين's "ليس به بأس" = توثيق in his usage) → GRM phrase thresholds must be per-critic; (b) time/book-scoped verdicts (قبل الاختلاط/بعده; ثقة في كتابه يخطئ من حفظه, e.g. ابن لهيعة بعد احتراق كتبه).

## Round 4 (Gemini, 2026-11-13) + Extraction prototype #2 — real script (2026-11-13)
Gemini's traps, all adopted: (1) METHOD DISCLOSURE — Pax's prototype #1 used code only to locate/strip the entry; the scope-tagged tuples were in-context reading, NOT a parser. Production = two-stage hybrid: deterministic section splitter + schema-constrained LLM extraction on the jarh block only. (2) Intra-critic double counting: pool at (Critic, Narrator, Scope) BEFORE the GRM; multiple روايات of one critic measure his σ, not his weight ×n. (3) Closed-world fallacy: المزي's شيوخ/تلاميذ lists are Six-Books-centric → A_uv is 3-state (+1 listed / 0 unlisted-neutral, spatio-temporal fallback only / −1 explicit negative in prose, e.g. لم يسمع من). (4) Δ_pair (absolute edge penalty, e.g. ضعف في الزهري) ≠ peer_tier_rank (relative dominance for shudhudh, e.g. ليس من كبار أصحاب الزهري / أثبت الناس في ثابت) — separate fields, separate consumers.
Prototype #2: real script ~/workspace/hadith-library/prototype/extract.py run on حماد بن سلمة (entry 1482) + regression on سفيان (2399); outputs hammad_output.json / sufyan_output.json.
Worked: entry location by number (exact-name search FAILED — the corpus header itself has a typo: «حماد بن بن سلمة», duplicated بن → fuzzy/number-based location is mandatory); section split; شيوخ/تلاميذ lists; pooling mechanics (حماد: ابن معين 4 روايات → 1 group; أحمد PEER_RANK group via أبو طالب + الميموني); TIME scope caught حماد's تغير حفظه; 3-state A_uv implemented (no explicit negatives in حماد's entry).
Failed (the stage-2 job description): 44 problem segments on حماد — anecdote/biographical contamination (not every قال is a verdict), Q&A preference verdicts (أيهما أحب إليك), anaphora attributions (وقال أيضا ×8, أبيه = أبو حاتم via ابنه عبد الرحمن), nested quotes; on سفيان — critic coreference (bare «يحيى» ≠ «يحيى بن معين» in pooling key), nisba alias binding (verdicts say «الزهري», list says «محمد بن مسلم بن شهاب الزهري» → pair scopes missed), one false phrase hit from segment bleed, a death-note counted as a verdict observation. CONCLUSION: two-stage architecture is empirically required; deterministic stage = skeleton/lists/pooling, constrained-LLM stage = attribution resolution, alias/scope binding, verdict-vs-anecdote classification. Failure lists from both prototypes are stage 2's test set.

## Round 5 (Gemini, 2026-11-13) + extract.py v0.2 — results
Gemini: ~2/3 of the 44 failures are deterministic citation mechanics — fix in stage 1 before any LLM. All adopted and implemented in extract.py v0.2:
- Anaphora state register (وقال أيضا inherits last critic/via). RESULT: phantom critic "أيضا" (8 obs) eliminated on Hammad.
- Relator-disambiguation table ((الدوري، يحيى)→ابن معين; (ابن المديني، يحيى)→يحيى بن سعيد القطان; (عبد الرحمن بن أبي حاتم، أبيه)→أبو حاتم الرازي). RESULT: Sufyan's two Ibn Ma'in quotes both canonicalized (they did NOT pool — correctly: different scopes; the remaining defect is clause-level scope mixing inside one segment); Hammad: أبو حاتم resolved (n=3), Ibn Ma'in pool grew 4→6 obs, القطان kept separate.
- Duplicate-token guard TARGETED to بن/ابن only (Pax's restriction, against Gemini's blanket version): blanket dedupe would corrupt quoted emphasis — Hammad's own entry has أحمد saying «وهيب وهيب كأنه يوثقه», where the repetition IS the verdict strength.
- Alias binding: per-teacher alias tokens (kunya, first name, nisba) + global shuhrah_index.json built from all Tahdhib headers (1,774 alias tokens). RESULT: Sufyan's al-Zuhri scopes now bound — أحمد DELTA_PAIR, النسائي PAIR_NEG, ابن عدي PAIR_POS, ابن معين PEER_RANK on the same teacher: Δ_pair vs peer_tier_rank separation visible in real output.
- COMPARATIVE_RANK as a distinct extraction type (Bradley-Terry input for π_{v|u} per hub teacher; BT fitting deferred to modeling phase, needs corpus-scale pairs). RESULT: 6 comparatives from Hammad incl. «أثبت في ثابت من معمر» (أحمد) and «أثبت الناس في ثابت: حماد بن سلمة» (ابن معين), Q&A segments typed separately.
- Stage-2 contract LOCKED (Gemini §4): zero free-text IDs — stage 1 passes segment + candidate_critics + shuyukh_id_map; stage 2 classifies SCOPED_VERDICT | COMPARATIVE_RANK | LINK_ATTESTATION | BIOGRAPHICAL_NOISE and must select IDs from candidates or return UNRESOLVED_RAW (routes to shuhrah index).
Remaining stage-1/2 residue (Hammad failures 44→42, but composition changed): قال لي X construction (critic after لي — one more cheap deterministic rule, queued); وقيل له addressee anaphora; clause-level scope splitting; critic kunya aliases (أبو عبد الله = أحمد or البخاري by context); anecdote-vs-verdict classification = stage 2's core job. Cosmetic bug: leading و on some teacher names from list splitting.

## Round 6 (Gemini, 2026-11-13) + extract v0.3 — polarity bug owned and fixed
- POLARITY INVERSION (Pax's bug, reported to the user as a win in round 5 — corrected openly): v0.2 bound Ibn 'Adi's «في غير الزهري صالح الحديث» to the Zuhri pair as PAIR_POS, inverting a defect report («وفي الزهري يروي أشياء خالف الناس») into an endorsement. Root cause: sentiment phrases bound to nearest alias with no clause splitting and no exclusion semantics.
- Fix (extract3.py): clause-level scope; exclusion operators (في غير/سوى/ما عدا) → GLOBAL_EXCEPT_PAIR; إلا في X → GLOBAL record + PAIR exception record; خالف الناس → SHUDHUDH feed; sama' clauses → SAMA_NOTE link records. VERIFIED on Sufyan: Ibn 'Adi now = GLOBAL_EXCEPT_PAIR(صالح الحديث) + SHUDHUDH/PAIR(خالف الناس); Ibn Ma'in's one quote decomposes into GLOBAL_EXCEPT_PAIR + DELTA_PAIR + SAMA_NOTE(بالموسم→الزهري); 0 failures on the entry.
- Scope binding tightened again after Hammad over-binding: co-occurrence ≠ scope — a teacher binds only under a governing particle (في/عن/حديثه عن/أصحاب/روايته عن). Residual: occasional mis-bind on hub entries + nested-quote garbage critics = stage-2 residue.
- SUPERLATIVE_RANK split from pairwise COMPARATIVE_RANK (BT: superlative holder expands to synthetic wins vs the hub's pairwise students, w_sup=1.0 default). PEER_RANK verdict tuples are routed to BT/peer machinery and EXCLUDED from the GRM likelihood (design rule, prevents double use).
- Kunya table extended (أبو عبد الله + Ahmad's masa'il relators → Ahmad; + الترمذي → al-Bukhari) and قال لي X rule added in stage 1, per Gemini §4.
- SEGMENTATION now TOC-authoritative: the dataset's toc.jsonl page_ids map exactly onto pages.jsonl rows — entry = pages from its TOC title to the next title. Known cost: page granularity loses the tail of an entry sharing a page with the next entry's start (Sufyan lost Ibn Kharash's closing verdict this way) → v0.4: hybrid TOC + within-boundary-page header trim.
- CROSS-BOOK ALIGNMENT shortcut discovered: al-Mizzi's own footnotes on each entry's first page cite the narrator's entry numbers in the other books (e.g. Sufyan: الجرح والتعديل 4/ترجمة 974، ميزان الاعتدال 2/ترجمة 3311، الكاشف ترجمة 2010) — a ready-made alignment spine for the entity-linking phase.
- PLAN CORRECTION (Gemini §2, accepted): the parser is Tahdhib-specific (المزي's layout). NO shelf-wide parser run. Tahdhib output locks the canonical graph; Mizan / al-Kamil / al-Jarh wa-al-Ta'dil / al-Tarikh al-Kabir are entity-linking + prose-extraction tasks against that backbone. Full-Tahdhib stage-1 batch launched 2026-11-13 (tahdhib_stage1.jsonl + stats) to measure failure rates at scale on the one licensed book.

## Full-Tahdhib stage-1 batch — DONE (2026-11-13)
Ran extract3.py --all over all 10,456 TOC entries of Tahdhib al-Kamal → ~/workspace/hadith-library/prototype/tahdhib_stage1.jsonl (5.4 MB). Results: 5,770 entries (55%) have the canonical روى عن/روى عنه sections (rest = chapter titles, تمييز stubs, الكنى/النساء layouts — mix of genuine absence and layout variants, not yet separated). 9,602 clause-tuples → 8,430 pooled groups: GLOBAL_VERDICT 8,353 / PEER_RANK 50 / DELTA_PAIR 26 / SHUDHUDH 1; scopes GLOBAL 8,294 / PAIR 75 / TIME 59 / GLOBAL_EXCEPT_PAIR 2. Plus 552 SAMA_NOTEs and 174 comparative/superlative records. Failure segments: 24,634 — concentrated in the most-quoted critics (أبو حاتم 791, ابن معين 701, البخاري 678: questions, anecdotes, unlisted phrasings) with residual garbage attributions (رسول الله ﷺ 389 from quoted hadith texts; في موضع آخر 321 cross-references). READ: global extraction works at scale; pair/shudhudh extraction is high-precision, LOW-recall (28 pair-defect groups in the whole book is certainly an undercount — pair verdicts are phrased too variably for governed patterns; the long tail is stage-2 work). 24.6k failure segments = the sized stage-2 workload for this book. Next: stage-2 constrained-LLM pass design (contract already locked), lexicon expansion from failure sampling, and the v0.4 hybrid segmentation fix.

## Round 7 (Gemini, 2026-11-13) + extract v0.4 — measured verdicts
- TRUNCATION CLAIM — MEASURED, PARTLY CONFIRMED: probe of 12 section-less TOC entries showed own_len=0 for most (same-page TOC collisions zeroing whole entries) + many are al-Mizzi's cross-reference stubs (يأتي في الكنى) with no verdicts by design; 3/12 had real روى عن content in the lost tail. v0.4 intra-page header splitting: with_sections 5,770 → 6,650 (+880, +15%) and 87% of the 7,632 header-chunks now sectioned; groups 8,430 → 8,649; DELTA_PAIR 26 → 40. So the mechanism was real and material, but Gemini's framing was overstated: the 45% denominator included ~2,800 non-entry TOC titles, and the "~50,000 verdicts" figure is not supported — total قال-segments in the book ≈ 33k, and the dominant loss is the 23.6k failure-segment residue (lexicon/discourse coverage = stage 2), not segmentation. Sufyan's lost Ibn Kharash verdict recovered under v0.4 ✓.
- Specimen-hadith cutoff implemented (وقع لنا بعلو / أخبرنا به / قرأت على / روى له...حديثا واحدا): رسول الله ﷺ fake-critic failures 389 → 304 (partial — specimen variants remain); في موضع آخر / وفي رواية added to the anaphora register → eliminated from the failure leaders (was 321). Failures total 24,634 → 23,600.
- PEER_RANK ROUTING RULE CHANGED (Gemini's math catch, adopted): the v0.3 rule "PEER_RANK excluded from everything but BT" was wrong — a narrator whose only evidence is a superlative would get zero edge credit on solitary chains. New rule: PEER_RANK/SUPERLATIVE tuples stay OUT of the GRM phrase likelihood (a ranking is not a grade), but the fitted Bradley-Terry π_{v|u} maps to TWO places: (a) shudhudh dominance weight W_peer(u→v); (b) a positive edge modifier Δ_pair(u,v) = +γ·π_{v|u} inside F(u→v), γ fitted. Stacking care: on contested paths the dominance ratio (relative π) drives the comparison; the Δ boosts apply per-edge.
- FOOTNOTE ATTRIBUTION CORRECTED (Pax's error): the cross-reference footnotes are Dr. Bashshar 'Awwad Ma'ruf's modern edition apparatus embedded in the Shamela text, not al-Mizzi's. Still the best alignment spine available. v0.4 parses them into cross_book_refs: 6,347 entries carry refs, 38,254 total (formats vary by target edition — الترجمة N vs page numbers vs الورقة — kept raw with the book name).
- Remaining gaps: header regex yields 7,632 chunks vs ~8,800 expected narrators (الكنى/النساء numbering variants, mid-line headers); xref stub detection caught only 69; GLOBAL_EXCEPT_PAIR recall still very low (2) — exclusion phrasing varies beyond governed patterns; comparatives dipped slightly (chunk-boundary effects). Stage-2 sizing stands at ~23.6k segments for Tahdhib.

## Round 8 (Gemini, 2026-11-13) + extract v0.5 — results
- BIO ROUTER (Gemini §1, confirmed): the failure leaders (البخاري، ابن معين) were mostly stating dates/cities/kunyas, not verdicts. v0.5 routes phrase-less bio segments (مات/توفي/ولد/سنة/خلافة/سكن/نزل/كنيته...) out of the failure pile: 6,641 bio segments recovered; failures 23,600 → 16,966 (−28%, the largest single residue cut so far). BUT the date extractor itself is weak: only 265 death years + 26 births extracted (Hijri word-parser + caliph-interval table work — Sufyan's [158,169] via خلافة المهدي ✓ — but وفاة formula variety + chunk truncation on long entries keep yield low; Hammad's 167 still missed). Named as v0.6's top fix.
- NON-قال TRIGGERS (Gemini §2, implemented, yield BELOW expectation): ذكره في الثقات/المجروحين، وثقه/ضعفه/تركه/تكلم فيه/احتج به + critic registry → only 45 tuples. Likely causes: quotation marks around book titles («كتاب "الثقات"») breaking patterns, and placement outside the verdict stream. Mechanism proven; coverage fix queued.
- CRITIC BLACKLIST (Gemini §3): رسول الله / النبي / صلى الله عليه وسلم can never bind as Critic_ID — 452 segments filtered.
- BT ZERO-SUM TRAP (Gemini §4, CORRECT — spec rule changed): raw BT log-strengths are zero-centered per hub, so an elite runner-up (ابن عيينة in الزهري, معمر in ثابت) would get π<0 and be penalized below unranked students under Δ=+γπ. Rule: baseline-anchored BT — each hub's fit includes a pinned baseline node (π_base=0, the unranked-student prior) with weak pseudo-counts; edge transfer clamps: Δ_pair^BT = +γ·max(0, π_v − π_base); shudhudh dominance uses signed differences (π_v1 − π_v2). Being #2 among elites is a boost, never a penalty.

## Round 9 (Gemini, 2026-11-13) + extract v0.6 — results
- قال-GATE (Gemini §1, CONFIRMED — Pax's quotation-mark theory refuted): split_sections started the verdict stream at the first قال; قال-less entries (~2,000 sparse مستور/مقبول) had their whole critique block swallowed into the students list. v0.6 defines the jarh zone structurally (block openers: قال/وذكره/ذكره/روى له/استشهد به). RESULT: non-قال tuples 45 → 3,313 (73×); total tuples 9,850 → 13,088; pooled groups 8,677 → 11,894. The Majhul/Mastur single-attestation layer (ذكره ابن حبان في الثقات) now exists.
- NUMERALS (Gemini §2a, mechanism corrected): the word-to-integer grammar EXISTED in v0.5 but its tokenizer split on ' و ' while Arabic glues the conjunction (ومائة) — every classical year silently returned None (proven: parse_year failed on خمسين ومائة itself). v0.6 و-strips tokens before lookup + نيف/بضع → [base, base+9] intervals + prefers hundreds-bearing death matches. RESULT: deaths extracted 265 → 1,943; births 26 → 127; Hammad = 167 ✓; Sufyan regression intact ([158,169], 15 tuples, 0 failures).
- "LENGTH CAPS" (Gemini §2b, misdiagnosed mechanism, valid demand): Stage 1 has no character caps; hub tails were lost to FALSE in-text header splits misassigning entry tails. v0.6 validates headers (name-like head test) and merges fragments at any length: chunks 7,632 → 7,987, refs 38,254 → 40,191. Residual: Hammad's verdict block still under-recovers on the header-split chunk (9 tuples) vs the old TOC slice — named open issue for hub entries.
- BT PSEUDO-COUNTS (Gemini §3, CORRECT — rule changed): symmetric pseudo-counts pull π_base to the elite set's mean, re-importing the zero-sum bug through the regularizer. Rule: DIRECTIONAL pseudo-links only — every student in a positive comparative gets a pseudo-WIN over base (small α0 ≈ 0.25–0.5 so one mention can't outweigh real pairwise data); only explicit negative peer-rank (ليس من كبار أصحاب) gets a pseudo-LOSS; uncompared students get no pseudo-link (shrinkage handles them, Δ=0).
- Failures 16,966 → 16,318 against a much larger processed base (failure share ≈ 51% → 46%).

## Round 10 (Gemini, 2026-11-13) + extract v0.7 — results
- SEGMENTATION v0.7 = TOC-boundary hybrid (Gemini's prescribed architecture; its stated mechanism — interior namesake splits — does NOT occur in this codebase since splits require numbered headers, and Hammad's chunk was measured complete with no specimen markers firing; nevertheless the architecture is strictly better): interior pages belong wholly to the entry, only boundary pages are trimmed at numbered header lines, ordinal-aware for shared pages. RESULTS: Hammad tuples 9 → 17 (verdict block recovered); sectioned entries 6,650 → 7,333 of 10,456 TOC titles; groups 11,894 → 11,460 with PAIR scopes 110 → 91 — v0.6's higher counts partly counted NEIGHBORS' verdicts bleeding in; v0.7 trades that false recall for precision. Known imperfection: boundary over-extension still occurs on some pages (entry 1483's head bled into 1482's tail in the test case).
- STUDENT-LIST EARLY CLOSE (Gemini §2, implemented): the روى عنه list now closes at the first non-name item (bio line / verb-first verdict / relational note); the remainder joins the jarh zone where the bio router and non-قال scanner can see it. Hammad's students 96 → 52 (direction right; exact count uncertified — spot-check against the printed edition queued).
- CANONICAL LEAKAGE CLOSED (Gemini §3, adopted as a hard design rule): احتج به removed from verdict tuples; استشهد به / احتج به / روى له compiler statements → canonical_usage metadata ONLY, never GRM sensors (the round-1 survivorship trap's last side door). Batch yielded 5,107 usage records, quarantined.
- DATE GRAMMAR (Gemini §4): split-hundred multiplication fixed (ثلاث مائة naively summed to 103 — real bug), proclitic stripping extended to ب/ف/ل, decade formulas (بعد الثلاثين ومائة → [131,139]; حدود → ±2) implemented. Deaths 1,943 → 1,989. Death DISAMBIGUATION needed its own fix: Hammad's true 167 (attributed to his students سليمان بن حرب ومحمد بن محبوب at 59% of the entry) competed with his namesake حماد بن أبي سليمان's 120 in the appendix at 99% — resolved by attribution scoring (قال within the clause window, chronologer bonus, cluster bonus) with earliest-wins tie-break. Hammad = 167 ✓, Sufyan regression intact.
- Specimen markers split strong/weak (أخبرنا به / قرأت على truncate only in the final 40% of the verdict stream).

## Round 11 (Gemini, 2026-11-13) + extract v0.8 / v0.8.1 — results
- STUDENT-LIST AMPUTATION: Gemini's observation right, mechanism wrong. Diagnosis on Hammad: the walk stopped at item 52, «عمرو بن خالد الحراني» — the v0.7 STOP_ITEM substring 'خال' (intended: maternal uncle) matched the NAME خالد. Fix: word-boundary stopwords + Gemini's lookahead close (close only if next 3 items are all non-name-like) + inline relational notes (وهو من شيوخه / من أقرانه / مات قبله) parsed as edge metadata on that student. Hammad's students restored 52 → 96.
- DEATH SELECTION: winner-take-all ABOLISHED (Gemini §2, correct — it destroyed Layer 1's [d⁻, d⁺] intervals and biased deaths early). Now: all attributed death candidates are collected with snippets; the death field is the interval over candidates (median-trim only when ≥3 points). Hammad = [120, 167] with both candidates preserved — the 120 is entry-1483 bleed (title-trim still leaks on that boundary); the principled kill is the طبقة feasibility filter once the Taqrib backbone (which carries طبقة per narrator) is joined — queued, not faked. death_multi: 687 entries carry ≥2 candidates.
- BOUNDARY TRIM: primary = next entry's TOC-title name-core position on the boundary page (Gemini §3), header-regex as fallback. Most boundaries improved; the Hammad/1483 one still leaks (see above).
- RESIDUE TEMPLATE CLUSTERING (Gemini §4): 15,987 residue segments dumped (tahdhib_residue.jsonl) and skeleton-clustered (names masked): 13,023 distinct skeletons — top-50 cover only 6.7% (Gemini's 30–40% prediction too optimistic; the tail is genuinely long). BUT the head of the list was a ranked lexicon-gap report: البخاري's coded jarh (فيه نظر، ليس بقوي، سكتوا عنه), منكر الحديث، ليس بشيء، ذاهب الحديث، محله الصدق، مستقيم الحديث، يكتب حديثه... v0.8.1 added ~17 phrases → tuples 13,100 → 15,628, groups 11,522 → 13,154, failures 16,329 → 14,786. Caveat: bare «شيخ» added as a phrase carries some false-positive risk. Also found: failure logging truncates segments at 100 chars — a full-text residue dump is required before Stage 2.
- Batch v0.8.1 state: 13,154 pooled groups; 3,334 non-قال tuples; 4,691 canonical_usage; 1,935 deaths (687 multi-candidate); 44,303 cross-refs; residue 14,786.

## Round 12 (Gemini, 2026-11-13) + extract v0.9 — FREEZE CANDIDATE
- (CRITIC, PHRASE) SEMANTIC OVERRIDES (Gemini §1, classical + mathematically decisive: a GRM bias β_k shifts a critic's whole scale and cannot invert two phrases' order inside his idiom). SEMANTIC_DEFAULT phrase→token map + SEMANTIC_OVERRIDE: (البخاري, فيه نظر / في حديثه نظر / سكتوا عنه / منكر الحديث) → FATAL_JARH; default فيه نظر stays JARH_MILD. Verified live: 166 pooled groups carry Bukhari FATAL_JARH. Tuples and pooled groups now carry a `semantics` field.
- DEATH MULTISET IS THE INTERFACE (Gemini §2): candidates preserved with per-candidate قال-source (Hammad: 167 ← سليمان بن حرب; 120 ← أبو بكر بن أبي شيبة — i.e. the neighbor's own student, proving bleed). Subject guard added: مات/توفي matches whose post-verb window names kinship (أبوه/أخوه/جده/ابنه...) or قبله are skipped. Deaths 1,935 → 1,926.
- CLUSTERING, RUN PROPERLY (Gemini §3): residue re-dumped at 400 chars (14,444 segments) and predicate-tail clustered: top-50 = 12.2% — the residue is narrative مسائل prose (relator chains whose predicate sits in the next segment), not templates. The method's real yield was the round-11 lexicon harvest; the residue is confirmed Stage-2 input, empirically.
- TAQRIB BACKBONE JOINED NOW (Gemini §4): تقريب التهذيب (book 3076) parsed: 8,728 entries, 8,384 with طبقة, grades stored RAW as held-out benchmark only. KEY RULE from Ibn Hajar's own مقدمة: Taqrib death years are elliptical — century implied by طبقة (1–2: as-is; 3–8: +100; 9–12: +200). Hammad: «سبع وستين» + طبقة 8 → 167, independently corroborating Tahdhib. Join (monotonic + same-ism global fallback, ابن/بن unified): 2,720 Tahdhib rows attached — the weakest component (الكنى/النساء ordering + desync); hardening is backlog, not a freeze blocker. طبقة feasibility filter rejected 273 out-of-window death candidates WITH reasons preserved (death_rejected), including Hammad's bled 120 → his death is now a clean 167.
- FREEZE ARTIFACTS: tahdhib_stage1_v09.jsonl (13,154 pooled groups w/ semantics + taqrib + death multisets), tahdhib_residue.jsonl (14,444 full segments for Stage 2), taqrib_join.jsonl.

## Round 13 (Gemini, 2026-11-13) + extract v0.10 — freeze REJECTED, defects fixed
- JOIN (Gemini §1, direction right, one step refuted by the data): Bashshar's cross-refs naming تقريب number only 396 and cite VOLUME/PAGE («١/٣٧٤»), not serials — the xref-direct join is a dead end for Taqrib. The load was carried by matching instead: blocked (ism first letter × Six-Book usage-code set, ٤ expanded to دت س ق, ع to all six) + monotonic + global same-ism fallback, now ONE-TO-ONE (the old 2,720 was inflated by duplicate matches; the honest one-to-one count had fallen to 2,039 before the fix). A retained «١٤٩٩-» serial prefix in Taqrib names had silently keyed every block under a digit — fixed. RESULT: 4,759 rows joined (46% of all rows; 63% of the 5,043 entries carrying verdicts/death data); طبقة-filter rejections rose 273 → 448. Remaining gap ≈ الكنى/النساء sections (Taqrib files by ism, Tahdhib by kunya — needs kunya-aware matching) + compressed nasabs. Gemini's >95% prediction not met; logged as the named next lever, not "backlog."
- DIVIDED مسائل TURNS (Gemini §2, mechanism corrected): in this architecture the answer half («فقال: لا بأس به») never even entered the loop — the قال-gate skipped non-قال-initial segments entirely. Fix: فقال/فقيل continuations reattach to the previous segment before the gate; unanswered question segments (سألت/قيل له/ذكروا عند...) absorb their successor; direct Q&A attribution rules (ابن أبي حاتم «سألت أبي» → أبو حاتم; عبد الله بن أحمد «سألت أبي» → أحمد). Failures 14,786 → 13,898 (−888; most recovered turns were biographical Q&A — tuples +7 net). STAGE-2 CONTRACT AMENDMENT (Gemini §2): Stage 2 always receives the 3-segment window [i−1, i, i+1], neighbors read-only.
- ELLIPTICAL YEARS (Gemini §3): fixed tabaqa→century bands replaced by argmin over C ∈ {0,100,200,300} of distance to the tabaqa death window — straddling طبقات (3, 6, 9) now resolve correctly (طبقة-3 «خمس وتسعين» = 95, not 195).
- MORE IDIOM OVERRIDES (Gemini §4, classical — Abu Hatim's tier ladder is spelled out in ابن أبي حاتم's مقدمة): (أبو حاتم، شيخ) → CORROBORATION_ONLY; (أبو حاتم، يكتب حديثه / محله الصدق) → SOFT_WEAK; (ابن معين، ليس به بأس / لا بأس به / ما أرى به بأسا) → POS_STRONG (his own stated equation with ثقة). Verified live: 501 of Abu Hatim's 1,893 groups reclassified; 162 Ibn Ma'in groups upgraded.
- Freeze artifacts updated: tahdhib_stage1_v10.jsonl (13,163 groups), residue 13,898.

## Round 14 (Gemini, 2026-11-14) + extract v0.11
- SAHABI BLIND SPOT (Gemini §1, real, sized by measurement): verdict-less rows number 5,413 in total; deterministic صحبة markers (له صحبة / صحابي / أدرك النبي / شهد بدرا...) flag 973 entries in Tahdhib text; OR-ing the joined Taqrib tabaqa==1 gives IS_SAHABI = 1,114 entries in tahdhib_stage1_v11.jsonl. The (θ=1.0, σ²=0) pin is NOT baked into stage 1 — recorded as an OPEN MODELING DECISION with a Pax caveat: the classical axiom (الصحابة كلهم عدول) covers honesty (θ^hon); θ^mem for companions is informed by their transmission record, and zero-variance pinning of both would make sahabi-rooted chain ceilings a constant of the axiom rather than of evidence. Recommendation on file: pin θ^hon high/narrow, leave θ^mem estimable.
- ABU HATIM LADDER CORRECTED (Gemini §2, right — Ibn Abi Hatim's Muqaddima defines: T1 ثقة/متقن/ثبت, T2 صدوق/محله الصدق/لا بأس به, T3 شيخ, T4 صالح الحديث, T5 الضعف): (أبو حاتم، محله الصدق) restored from SOFT_WEAK to tier-2 POS_MILD; bare (أبو حاتم، يكتب حديثه) override removed — only the qualified «يكتب حديثه ولا يحتج به» (added as its own lexicon phrase) is SOFT_WEAK. COMPOUND COLLISION CONFIRMED by audit: 72/286 (25%) of Abu Hatim shaykh groups co-occurred with stronger predicates — the شيخ override now fires only when شيخ is the clause's strongest signal. Result: CORROBORATION_ONLY groups 217, SOFT_WEAK 36.
- JOIN v3 (Gemini §3): asymmetric containment ALONE did not beat Jaccard (61% vs 63% of real entries — Pax's Tahdhib names were already truncated to 7 tokens, muting the lineage asymmetry). HYBRID scorer (max of Jaccard and containment, each normalized to its acceptance bar) won: 5,596 rows joined; 72% of real entries (3,623/5,030); death-filter rejections 448 → 548. Ligature expansion (ع/٤) was already in since round 13. Needleman-Wunsch banded alignment deferred: the remaining ~1,400 unjoined are a name-FORM problem (الكنى/النساء), not an ordering problem.
- Stage 1 v0.11 artifacts: tahdhib_stage1_v11.jsonl (13,163 groups, semantics v2, IS_SAHABI), residue 13,898.

## Round 15 (Gemini, 2026-11-14) — Sahabi prior ADOPTED; truncation bug real but small
- SAHABI PRIOR (supersedes the round-14 "leave θ^mem estimable" position — Gemini's identifiability argument is decisive in THIS architecture): Layer 2 holds ZERO dabt verdicts for companions, so "estimable" silently means the majhul prior; Layer 4 cannot recover root-node memory either, since >90% of clusters are single-companion at v1 with branching only at the tabi'i/common-link layer — v1 noise and common-link noise are not separable. ADOPTED: is_sahabi=True gets a dedicated طبقة-1 prior — θ^hon ~ Beta(99,1), θ^mem ~ Beta(19,1) (μ_mem = 0.95, high precision, NOT σ²=0). MURSAL AL-SAHABI RULE (Layer 3): when a companion narrates from the Prophet ﷺ with no named intermediary, P_time must NOT penalize the link for age overlap (the omitted intermediary is presumed a companion).
- 7-TOKEN TRUNCATION (Gemini §2): the [:7] cap in title_name was real, as was the 120-char stage-1 header cap behind it — both cut trailing nisba/kunya/laqab that Taqrib keeps. FIXED in taqrib_join4 (full TOC titles, no token cap, kunya inflection normalization أبي/أبا→أبو). MEASURED EFFECT, however, is +46 verdict-bearing joins (72% → 73%, 3,669/5,035), total 5,632 rows, death-filter rejections 548 → 588 — NOT the ~1,400 Gemini attributed to it. The remaining ~1,370 misses are genuine name-form divergence (Taqrib's mid-lineage compression and laqab-first forms). Gemini's denominator argument (الكنى/النساء are mostly verdict-less, so they can't explain misses inside the 5,030) was correct and is conceded. Companions join at 54% (626/1,155) — their misses come from Taqrib's companion-entry forms, a separate pattern.
- Stage-1 artifact of record: tahdhib_stage1_v12.jsonl (extract11 + join4). Process lesson, third occurrence: string-replace patches that silently no-op — verify patch landing by grep BEFORE running (two join4 patches failed this way and produced a byte-identical rerun).

## Round 16 (Gemini, 2026-11-14) — join v5 + critic canon + stage-2 pilot gate
- CRITIC CANONICALIZATION AUDIT (Gemini §2, trap confirmed): v12 held 1,569 distinct critic strings; splits found: أبو حاتم 1,320 + أبو حاتم الرازي 283; العجلي 159 + أحمد بن عبد الله العجلي 169; الآجري/الأجري hamza variants; علي بن/ابن المديني; ابن خراش short form; PLUS joint attributions stored as single strings (يحيى بن معين، وأبو زرعة ×27...). Canon pass: alias map merged, joint attributions SPLIT into per-critic groups flagged joint_attribution=true (dependence preserved for Layer 2), re-pooled. Result (v14): 13,708 groups, 1,409 distinct critics, 82% of groups under critics with ≥20 obs (target 90% not reachable — the tail is structural: hundreds of critics cited once or twice; hierarchical shrinkage covers them). 'أبي' (×20, unbound father) and bare 'يحيى' (×69) left flagged as ambiguous nodes.
- JOIN v5 (Gemini §1): name tokens now include the entry body's OPENING PARAGRAPH (pre-روى عن, 700 chars — where nisbas/kunyas/laqabs actually live; the TOC title is only a genealogical index, as charged) + ANCHOR SANDWICH pass (unjoined rows search only the unused Taqrib entries strictly between their neighbours' monotonic anchors, gap ≤ 8, accept on score or code+first-token). Result: 6,123 rows joined; verdict-bearing 73% → 78% (3,908/5,023); sandwich alone +504; death-filter rejections 631. Remaining gap ~22% (~1,115 verdict-bearing).
- STAGE-2 PILOT GATE (Gemini §3, adopted): NO blind 13.5k batch. 200-segment stratified pilot (100 top-10-critic residue + 100 tail) sampled to stage2_pilot_sample.jsonl with 3-segment windows + per-entry candidate_critics; a runner is classifying them under the locked contract (candidate-ID-only selection, UNRESOLVED_RAW escape, bleed_risk self-check). Scale-up decision waits on: actionable yield, UNRESOLVED_RAW rate, window-bleed count, and top noise markers for a deterministic pre-filter.
- Artifact of record: tahdhib_stage1_v14.jsonl (extract11 + join5 + canon pass).

## Round 17 (Gemini, 2026-11-14) + Stage-2 pilot RESULTS
- JOINT ATTRIBUTIONS (Gemini §1, right): قال X وY: ثقة in al-Mizzi is jam' fi al-'ibara (editorial compression of INDEPENDENT verdicts), not copying. The dependence flag is REMOVED as a modeling signal — renamed joint_list, provenance only. Dependence discounting applies ONLY to explicit citation (قال الذهبي: قال ابن معين) / known derivative compilers, as originally designed.
- CRITIC WHITELIST (Gemini §2, confirmed by audit): tail sample showed raw isnad fragments registered as critics («حدثنا يحيى بن محمد الجاري بساحل المدينة», «أبي داود، عن أحمد بن يونس، عن فضيل بن عياض», OCR garble «يحيى بن؟ عين»). Whitelist built: critics with ≥5 groups ∪ stage-1 CRITIC_REGISTRY = 148 canonical critics (critic_whitelist.json). v17 groups carry grm_eligible: 12,098 eligible, 1,610 quarantined (12%) — quarantined groups route to Stage-2 resolution, NEVER into the GRM as fake observations.
- ANCHOR POISONING (Gemini §3, mechanism confirmed and worse than stated): strict LIS purged 19% (too blunt — structural block reordering in الكنى/النساء). Deviation-based wild-jump purge (|taq_idx − local median| > 250) removed 357 anchors (5.8%); spot-check: EVERY sampled purged anchor was a blatant false positive (أحمد بن إبراهيم الموصلي → أسماء بنت عبد الرحمن) — v14's 78% was inflated by poison. Sandwich2 (+215) then a plausibility-GATED global re-pass (+449, candidates must sit within ±250 of local anchor median) → v16/v17: 6,430 rows, verdict-bearing 80% (4,035/5,014) with CLEANED anchors; death filters +45.
- STAGE-2 PILOT (200 stratified segments, contract + doctrinal amendment): yield 58% actionable (101 SCOPED_VERDICT incl. 5 PAIR-scoped, 6 COMPARATIVE_RANK, 9 LINK_ATTESTATION, 84 BIOGRAPHICAL_NOISE, 0 label-only DOCTRINAL). UNRESOLVED_RAW 12.1% — cause: candidate lists too narrow (شعبة، ابن المبارك، القطان missing) → SCALE-UP FIX: candidate list = entry critics + full 148-critic whitelist. Window bleed: 13 bleed_risk segments, ALL bare attribution stubs whose verdict lives in a neighbor — the read-only-window rule held; stubs (~7.5% of residue) + the recurring «وذكره ابن حبان في كتاب الثقات» composite (~10 pilot segments) become DETERMINISTIC PRE-FILTERS before any LLM call. Doctrinal: 4 segments, all mixed with real verdict content, none misfiled; DOCTRINAL_AFFILIATION class stays in the contract. GATE DECISION: pilot PASSES with the two scale-up conditions (whitelist candidates; deterministic pre-filters). Projected scale yield ≈ 7,800 tuples from ~13.5k residue segments.
- Artifact of record: tahdhib_stage1_v17.jsonl (extract11 + join6 pipeline + canon + whitelist). Pilot data: stage2_pilot_sample.jsonl / stage2_pilot_results.jsonl.

## Round 18 (Gemini, 2026-11-14) — stubs rescued, whitelist roles, one reproducible finalize pipeline
- BARE STUBS (Gemini §1, right — the pilot's pre-filter plan is REJECTED): «قال البخاري:» stubs are splitter artifacts whose predicate lives in segment i+1 (severed by i+1's inner attribution trigger). extract12 PREPENDS bare stubs (قال X, ≤70 chars, no lexicon phrase) to their successor before the قال-gate. Measured: failures 13,898 → 9,813 (−29%); tuples 15,663; the fused segments pooled into existing groups (groups +13 net) — the orphans were real verdicts, exactly as charged. Stage-2 residue is now ~9.8k segments, not 13.5k.
- STAGE-2 CONTRACT AMENDMENTS (Gemini §2 + §4a, adopted as locks): (a) over_student_id / disconnected-teacher candidates = shuyukh_id_map ∪ global shuhrah_index filtered to narrator's طبقة ±1, with a structured {shuhrah_token, raw_name} fallback binding post-hoc against the shared teacher's student list; (b) POST-MERGE RE-POOLING LOCK: the (Critic, Narrator, Scope) pooling reducer MUST run over the Stage-1 ∪ Stage-2 union before Layer 2 — no sensor is counted twice for being captured by two extractors.
- WHITELIST ROLES (Gemini §3): all 148 audited; RELATOR_ONLY tagged (المروذي، الأثرم، الكوسج، حنبل، الميموني، ابن هانئ، الدوري، صالح وعبد الله ابنا أحمد — 141 groups) and BIO_ONLY tagged (ابن سعد، الواقدي، خليفة بن خياط، الهيثم بن عدي، المدائني — 280 groups); both roles are grm_eligible=false (their material stays as listing/biographical metadata). الدارمي kept as CRITIC (he issues independent verdicts, not only سؤالات).
- JOIN (Gemini §4b): gender guard implemented in the matcher (بنت token / female ism list / امرأة — cross-gender candidates score 0 in every pass); macro-section partitioning approximated by the guard + plausibility gates (full LIS-per-block rebuild deferred — the gated pipeline now catches the أسماء-class error deterministically). The whole chain is consolidated into ONE reproducible script, pipeline_finalize.py (blocked → global → wild-purge → sandwich → gated global → canon → whitelist roles).
- v18 RESULT: 6,447 rows joined; verdict-bearing 81% (4,051/4,981); death candidates filtered 918 cumulative; GRM-eligible 11,606 groups, 2,099 quarantined (non-whitelist + relator/bio roles). Residue for Stage 2: 9,813.
- Artifact of record: tahdhib_stage1_v18.jsonl (extract12 + pipeline_finalize.py).

## Round 19 (Gemini, 2026-11-14) — Ibn Sa'd restored, relators remapped, stub-direction check FAILED then FIXED
- IBN SA'D (Gemini §1, right — conceded): محمد بن سعد restored to full CRITIC (244 groups in v18). His lexicon-matched groups are genuine grading verdicts; the bio router already diverts his طبقات/death statements. Removed from BIO_ONLY in pipeline_finalize.py and in the artifact.
- RELATOR REMAPPING (Gemini §2, adopted): single-principal relators rewrite deterministically to their principal in pipeline_finalize (عبد الله وصالح ابنا أحمد، حنبل، المروذي، الميموني، أبو طالب، مهنا، ابن هانئ → أحمد بن حنبل; الأثرم → أحمد default-flagged; الدوري → يحيى بن معين default-flagged) and re-pool. الكوسج had 0 groups under his name — nothing to route.
- STUB-DIRECTION CHECK (Gemini §3 — THE CHECK FAILED, bug confirmed and fixed): synthetic tests proved extract12 bound the OUTER relator in nested quotes («قال الدوري: قال يحيى بن معين: هو ثقة» → الدوري), because attribution never re-parsed the quote. The stub fusion amplified exactly this pattern. FIX (extract13): nested-attribution rebinding loop — an inner قال/سمعت attribution inside the quote rebinds critic to the INNER terminal critic, outer degrades to via; bare inner «يحيى» resolves through the outer relator (الدوري→ابن معين); «سألت أحمد/يحيى» inside a relator's segment rebinds to the asked authority. Corpus verification: الدوري groups 20→13, المروذي 13→11, ابن معين +51 groups (1,153→1,204), أحمد +34 (300→334); tuples stable 15,663, failures 9,813. The fusion arithmetic is now explained: fused pairs mostly collapsed two failures into one or pooled into existing groups.
- STAGE-2 BATCH LAUNCHED (2026-11-14, on the user's go): residue 9,500 segments; deterministic pre-filter resolved 446 (Ibn Hibban listing composite + terminal orphan stubs); LLM batch = 9,054 segments in 20 shards (~453 each) under the amended contract (whitelist-wide candidates, doctrinal class, over_student_name capture). Wave 1 = shards 01–06 running; waves follow as results land. Merge step MUST re-pool over Stage-1 ∪ Stage-2 (round-18 lock).
- Artifact chain: extract13 → pipeline_finalize → tahdhib_stage1_v19.jsonl (finalize running at launch time).

## Extraction prototype #1 — PASSED (2026-11-13)
Pulled Tahdhib al-Kamal (book 1716, 19,002 pp) directly from the corpus and extracted entry #2399, سفيان بن حسين الواسطي, in full. Artifacts: ~/workspace/hadith-library/prototype/{tahdhib_pages.jsonl, sufyan_ibn_husayn_entry.txt, sufyan_ibn_husayn_record.json}. The single entry exhibits nearly every stress phenomenon: 10 attributed verdict tuples; 4 pair-scoped to الزهري (أحمد: ليس بذاك في حديثه عن الزهري; ابن معين contrastive ثقة في غير الزهري + samaa datum "إنما سمع منه بالموسم"; النسائي: ليس به بأس إلا في الزهري; ابن عدي + shudhudh datum "يروي أشياء خالف الناس"); hon/mem splits (ابن سعد: ثقة يخطئ كثيرا; عثمان بن أبي شيبة: ثقة مضطرب); verdicts arriving via named relators (المروذي، الدوري، ابن أبي خيثمة — verdicts have their own mini-isnads); death as an interval (مات بالري في خلافة المهدي 158-169هـ); Six-Books usage codes (خت مق ٤). Conclusion: Tahdhib entries are regular enough for production extraction; scope tagging is the critical parser feature.

## Round 20 — Stage-2 batch complete + merged v20 (2026-11-14)
- All 20 shards done (9,054 LLM segments + 446 deterministic): SCOPED_VERDICT 2,905,
  COMPARATIVE_RANK 381, LINK_ATTESTATION 446, DOCTRINAL_AFFILIATION 101, NOISE 5,221.
  UNRESOLVED_RAW 680 raw (599 after entry normalization), bleed_risk 147 (flagged, never harvested).
- Front matter: 1,084 residue segments have entry='' (editor's introduction / al-Mizzi
  biography) — segregated to frontmatter_stage2.jsonl, never joined to narrators.
- Merge (merge_stage2.py, round-18 re-pooling lock over the union): TOTAL groups 15,239
  (13,652 stage-1 + 1,587 new), GRM-eligible 13,510 (was 11,957), quarantined 1,729;
  2,367 stage-2 observations pooled. Streams: bt_stage2.jsonl 295, link_stage2.jsonl 388,
  doctrinal_stage2.jsonl 177, unresolved_stage2.jsonl 599.
- v19 finalize verified: Ibn Sa'd CRITIC 240 groups; Ahmad 444; Ibn Ma'in 1,379.
- OPEN GAP: 2,019 groups carry STAGE2_UNTAGGED observations — stage-2 free-prose phrases
  the terse lexicon scan cannot tokenize; raw phrases preserved, tokenization pass needed
  before those observations enter the GRM fit.
- Data-model note: stage-1 'entry' numbers are not unique (4,291 extra rows share numbers,
  concentrated in the kunya tail; numbers restart per kunya section). Merge attaches
  stage-2 groups to the first row per number; Layer 2 must aggregate by narrator identity
  (Taqrib join + name), not by entry number alone.

## Round 20 — four merge critiques adjudicated + fixed (2026-11-14)
1. Side streams: critique's mechanism WRONG (v20 rows carry stage-1 sama_notes 516 +
   comparatives 158 intact; Sufyan's بالموسم note verified), consequence RIGHT (stream
   files were stage-2-only). Fixed: sama_merged.jsonl 887, bt_merged.jsonl 453.
   Cited 552/174 were superseded-version counts; final stage-1 = 516/158.
2. Axis tags: critique RIGHT. Tokenization schema now (Ordinal_Tier, Axis_Tag,
   Critic_Override_Check); lexicon_axis.json draft covers all 58 stage-1 lexicon
   phrases. PAIR-scoped wad' binds at the edge (Δ_pair), never global θ^hon;
   interpolation-victim flag when global profile is Saduq/Thiqah.
3. No substring matching on free prose: critique RIGHT. Unique untagged strings
   measured 1,715 (2,900 instances) -> stage2_untagged_phrases.jsonl; classification
   by exact normalized lookup after one schema-locked pass. NOT yet run.
4. Entity linker: critique RIGHT — nothing was ID-bound anywhere (stage-1
   scope_teacher is a name string too). v1 (shuhrah-only) failed: ism tokens never
   indexed. v2 false-bound 2399's Zuhri scope to the brother (3566) — caught by
   spot-check, discarded. v3 (local shuyukh lists regenerated + first-token guard
   + tabaqa filter): PAIR bound 69/310, sama 39/170 named, BT 77/293; rest AMBIGUOUS
   (candidate sets stored) or NO_CANDIDATE. Root cause of low recall: segmentation —
   al-Zuhri has NO clean entry node (material fragmented across unnumbered chunks);
   segmentation repair for major-teacher entries is a named lever. Unbound scopes
   preserved for JPDA marginalization per the locked al-muhmal design.
Current dataset: tahdhib_merged_v23.jsonl.

## Round 21 — hub audit, missing-entry sweep, 2D axis schema (2026-11-14)
- Taqrib audit: 870 unjoined narrators with >=3 books, 299 with all six — the join
  gap is broad, NOT hub-concentrated (critique framing refuted). But al-Zuhri's
  Tahdhib entry (5606) had NO ROW AT ALL: missing-number sweep recovered 1,123 of
  1,231 missing numbered entries (Zuhri: 155 teachers). Dataset 10,456 -> 11,579 rows.
- Finalize over repaired union: joined 7,216; verdict-bearing 79%; groups 16,925.
  Join repair v6 (+61) -> 7,277 joined; Zuhri joined to Taqrib 6296 in linker_v4 run.
- Wave-2 Stage-2 (3,003 residue segments from repaired entries): 585 verdicts,
  181 comparatives, 143 links, 53 doctrinal, 210 unresolved. Merged (v25):
  18,906 groups, 16,846 GRM-eligible. Wave-1 unresolved were encoded as
  critic_id='UNRESOLVED_RAW' sentinel — merge_all now routes them (818 total).
- Issue 2 ACCEPTED: lexicon_axis.json is now 2D (hon_tier, mem_tier): thiqa (4,4),
  saduq (4,2), saduq yukhti' (4,1), pure-memory (null,1), kadhdhab (0,null);
  PEER/TIME_FLAG/USAGE axis-exempt. The 1,715-phrase table regenerated on v25:
  509 unique phrases / 1,384 instances (v20's 1,715 figure came from its own
  pooling; superseded).
- Issues 3+4 in linker_v4: pre-linked shuyukh graph (entry_graph.json),
  canonical-ism guard (conflict only on true ism mismatch), prelinked-first
  binding, sama' antecedent lookback (300-char window / link-text search).

## Round 22 — Gemini relay begins; four fixes adjudicated (2026-11-14)
- Relay workflow LIVE (user directive): Pax's report pasted into the Gemini session
  "Advanced Hadith Authentication System Design"; Gemini's reply inserted here as
  the next prompt. Loop until both judge the system robust.
- Issue 1 (mem_tier compression): CONCEDED. lexicon_axis v2 spreads 0..4 on both
  axes: saduq (4,3), layyin (null,2), sayyi' al-hifz (null,1), wahi/munkar (null,0),
  kadhdhab (0,null). Amendments: hon 2/3 defined; bare da'if kept (1,1) flagged.
- Issue 2 (ism,father join audit): CONCEDED — 4,044 auditable pairs, 496 conflicts
  purged, 18 restored as orthographic variants (edit-dist <=1), 63 rematched,
  joined 7,278 -> 6,861. Purged rows keep their verdict groups.
- Issue 3 (tabaqa=None): count verified exactly (344); Zuhri clause is verbatim
  «من رؤوس الطبقة الرابعة». Widened regex alone fixed only 5; backfill from Tahdhib
  death multisets: +71 tabaqa, +490 deaths. Zuhri v28: tabaqa 4, death 125.
- Issue 4 (reciprocal intersection): CONCEDED with correction — 31,560 ambiguous
  items checked, 6,965 resolved = 22%, not "most" (lists are asymmetric).
  PAIR bind rate now 119/224 = 53%. Dataset: tahdhib_merged_v28.jsonl.
- Self-inflicted regressions in the round-22 rebind (BT BEST_MATCH overwrite,
  antecedent id nulling) caught and repaired (59 BT + 14 sama restored).

## Round 23 — 3-level hon scale, reduction rule, death un-reject, global-fit amendment (2026-11-14)
- Issue 1 CONCEDED in full: hon_tier is now 3-level (2 upright / 1 accusation class /
  0 fabricator); bare ضعيف -> (null,1); يتكلمون فيه -> (null,2). Lexicon v3.
- Issue 2: group obs_2d reduction implemented (min per axis, compounds atomic in
  lexicon; min applied to hon too). Coverage after phrase pass: full 13,158,
  partial 4,033, none 1,715 (exempt/doctrinal/fragments — principled residue).
- Issue 3: 497 changed-join rows audited; 96 wrongly rejected death candidates
  restored. Sandwich-lite over cleaned anchors: +22 joins (total 6,883).
- Issue 4: SPEC AMENDMENT — Layer-2 GRM fits GLOBALLY on all groups; Basra/Kufa is
  the evaluation slice. City tags from header nisbas: Basra 1,537 + Kufa 1,460 =
  2,982 rows. Bio-residence extraction gap noted (entry text not saved).
- 509-phrase pass COMPLETE: phrase_table_2d.json (473 GLOBAL, 20 PAIR_EDGE whose
  hon is kept out of GLOBAL groups, 8 DOCTRINAL, 8 COMPARATIVE, 18 override_check).
  379 groups upgraded. Dataset: tahdhib_merged_v30.jsonl.
- NEXT: GRM fit design round (2D ordinal latents, per-critic per-axis thresholds,
  tabaqa shrinkage, BT baseline-anchored, Taqrib Subset A/B validation).

## Round 24 — Pass-1 GRM fit RUN (2026-11-14)
- Gemini fit critique conceded on all 5 points (rating-scale params; two-pass
  Delta_pair; conflict handling; graph tabaqa backfill; no Laplace for Subset B).
  Verified: hon levels 0+1 = 5.1% of obs; hon level 1 has only 78 obs corpus-wide;
  31/171 critics have N>=50.
- Prep: 818 spread>=2 groups downweighted 1/(1+spread) ((phrase,via) pairing does
  not survive pooling — fractional relator weights need re-pooling, backlog);
  tabaqa imputed for 971/1,469 via entry_graph.
- Fit v1 (numeric gradients, no checkpointing) DIED silently (VM replacement);
  Pax's pgrep status checks self-matched and falsely reported it running — owned.
- Fit v2 (fit_pass1b.py): analytic gradients (FD-checked ~1e-8), checkpoint/resume,
  exact grid posteriors. Runs in ~40s.
- sigma_t collapse saga: ML drove sigma_t->0 (Spearman 0.109); diagnosed as partly
  a GRID ARTIFACT (sigma << 0.2 grid step breaks quadrature). Bounded sigma in
  [0.35, 3] + log-sigma prior -> Spearman 0.472 (final, converged).
- Validation: Subset A Spearman(mem) = 0.472 overall; by obs count: >=2: 0.493,
  >=3: 0.533, >=5: 0.644. Rank means monotone. Subset B variance NOT separating
  (mean sd 0.371 vs A 0.368) — posed to Gemini: benchmark framing question.
- NEXT: Gemini critique of results; then Pass 2 (Delta_pair frozen) + BT fit.

## Round 25 — scale-identification refit (2026-11-14)
- Gemini's SNR diagnosis CONFIRMED for v2 (alpha=1 + sigma floor 0.35 -> ~2.6%
  weight per verdict; posteriors were prior echoes).
- Refit v3 (fit_pass1c.py): sigma_t=1, mu_t=0 fixed; free global abar + delta_k;
  hypers on n_i>=2 subgraph only; Ibn Hibban split (3,565 listing groups became
  sensor 'ابن حبان [ثقات]'; only ~129 explicit groups remain).
- His predicted abar 2.2-3.0 REFUTED: fitted abar_mem = 0.33 (hon 16.5, near-binary
  axis). Spearman 0.480 overall / 0.549 (n>=3) — targets 0.68/0.80 not met.
- Raw inter-critic agreement measured: exact-tier 26.3%, within-one 65.3%,
  collapsed 3-tier 51.3% — disagreement is NOT mainly quantization granularity.
- Listing sensor: beta lenient as predicted (sign-convention aside), but alpha
  EXPLODED to 5.12 (zero-variance constant response fits as hyper-consistent) —
  listing-only B sd 0.894 vs explicit A n1-2 sd 0.929: matched-B still not
  separating. Proposal: tie alpha_listing or model listing as Bernoulli sensor.
- Bukhari beta=-8.6 separation artifact flagged (his obs skew jarh: 131 tier-0).
- n_i=1 share measured 35.5% (Gemini said ~half).
- OPEN: Pass 2/BT now, or critic cutpoint offsets delta_{k,c} first?

## Round 26 — Pass 1 v4 frozen; Pass 2 + BT first fits (2026-11-14)
- Gemini's listing-drowning mechanism (240x Fisher weight) conceded; listing
  removed from ordinal likelihood; listing-only narrators get fixed weak priors
  (mem N(.15,.90^2), hon N(.50,.85^2)).
- Pax errors owned in relay: (a) beta_Bukhari sign misread (in the round-24 form
  beta<0 = STRICT; -8.6 was strictness + 1/alpha ridge inflation, fixed by the
  canonical slope-intercept form); (b) the 377,720 pair count was inflated 17x by
  aggregating duplicate ENTRY STRINGS — true per-row pairs 22,378; agreement
  corrected: exact 33.4%, within-one 76.7%, |diff|>=2 23.3%.
- Pass 1 v4 (fit_pass1d.py): slope-intercept + eps=0.05 robust likelihood.
  abar_mem 1.67, abar_hon 8.50. Spearman A 0.510 overall / 0.610 (n>=3).
  Subset B separates BOTH ways: sd B 0.829 vs A 0.710; matched listing-only
  0.900 vs explicit n1-2 0.769. FROZEN as the global baseline.
- Pass 2 Delta_pair (fit_pass2.py): 91 hon + 141 mem pair deltas vs frozen v4.
  REGRESSION CASE PASSES: Sufyan 2399 -> al-Zuhri 5606 Delta_mem = -0.624 (sd .52).
- BT v1: only 28/680 comparative records usable (both IDs bound + typed);
  652 held out (294 untyped prose summaries need direction re-extraction;
  superlatives lack teacher binding). Proof of mechanism only (47 narrators).
- NEXT (posed to Gemini): Layer 3 assembly + 'Ilal validation, or BT stream
  repair first?

## Round 27 — duplicate-collision audit, Layer 3 edges, BT salvage (2026-11-14)
- Path (a) accepted by Gemini + superlative salvage + 2 bridge traps + audit.
- AUDIT Check 1 CONFIRMED DEFECT: merge_all.py attached stage-2 obs via
  first_row[entry] — for duplicated entry strings ALL stage-2 verdicts went to
  the first namesake. 974 of 3,490 stage-2 SCOPED_VERDICTs (28%) sit on
  duplicated strings (1,409 strings, 5,718 rows). Repair = segment-position
  rebinding against page text (backlog, quantified).
- AUDIT Check 2: entry_graph ids are entry STRINGS: 7,734/53,870 bindings
  (14.4%) point at duplicated strings; delta_pair 15/232. Row-uid rebuild
  recommended before chain-level Layer 3 use.
- Superlative salvage REFUTED as easy win: only 36/168 match the surface
  pattern; after hub resolution + winner consistency, 2 salvaged (50 synthetic
  pairs). BT v2: 97 narrators, 78 pairs. BT stream needs re-extraction.
- Layer 3 edges BUILT (layer3_build.py): 26,264 teacher edges with P_time
  (death-multiset MC + TruncNormal(68,12) lifespan imputation, a_min=10;
  tabaqa fallback table; sama clamps 0.99/0.02 — 58 pos + 32 neg bound),
  P_space, P_mode (tadlis tiers), bridge fidelities (mu0_mem=1.4, mu0_hon=3.0,
  kappa_hon=0.7 bridge-side). P_link mean 0.352; 15.8% < 0.1.
- Sama validation nuance: raw P_time does NOT separate attested positives
  (0.502) from negatives (0.550) — denials target contemporaries; P_time is a
  feasibility gate, contact evidence lives in the clamps. Reported as such.
- NEXT: 'Ilal harness (defect-case extraction not yet built), stage-2 position
  rebinding, BT re-extraction — priority posed to Gemini.

## Round 28 — Job 1 executed: rebinding, phrase-field bug, v32, P_link fix (2026-11-14)
- P_link calibration bug CONCEDED + fixed: tabaqa table was distribution-like
  (dt=0 -> 0.55) and P_space penalized attested edges 0.65. Now feasibility
  GATES (MC share -> {0.98/0.85/0.40/0.05}); P_space attested 0.95-1.0.
  P_link mean 0.352 -> 0.630; <0.1 share 15.8% -> 5.1%; clean attested edges
  0.807 (remaining discount = P_mode 0.90 'an'anah default; graph cannot
  distinguish explicit-sama' listings — flagged to Gemini as his ruling call).
- DEVIATION (measured): dt>=3 -> 0.05 rule falsified for this data — 29.8% of
  ATTESTED edges conflict with tabaqa tags (student tab 4, teachers tab 8).
  Attested edges floored at 0.40 + conflict implied; tags lose to al-Mizzi.
  Side-finding: a slice of Taqrib joins/imputations is impeached.
- Rebinding (rebind_stage2.py v2, namesake-constrained, position-verified):
  215 verdicts proven MOVED to the correct namesake, 638 verified same,
  remainder unverified (kept at old row). Headers located 8,624/11,579 (74%).
- BIGGER FIND: wave-1 stage-2 results used field 'phrases' (plural); merge_all
  read 'phrase' — all 2,061 wave-1 verdicts sat in v25-v31 as EMPTY shells
  (obs_2d [None,None]), contributing NOTHING to the v4 fit. v32 restores them.
- v32 built (merge_v32.py + build_v32_final.py): 18,898 groups, 16,840
  eligible; obs_2d full 13,218 / partial 4,048 / none 1,632 (16,820 groups
  carried verbatim from v31; 2,078 freshly computed, lexicon-first chain
  verified 97.8% faithful on unchanged groups).
- REFITS on v32f: Pass 1 (fit_pass1e): rho 0.480 overall / 0.579 n>=3 (DOWN
  from 0.510/0.610 — restored residue verdicts are noisier sensors; calib n
  2,928 -> 3,105); Subset B still separates both ways; abar_hon 8.35.
  Pass 2: 227 deltas; Sufyan->Zuhri regression HOLDS: -0.623 (was -0.624).
  Layer 3 v32 edges rebuilt (26,264; Sufyan->Zuhri P_link 0.99 via sama clamp
  overriding a tabaqa-conflict floor — correct behavior).
- Graph uid translation PARTIAL: v24 rows keep only list COUNTS, so the
  string-keyed graph (7,270 keys) cannot be re-derived from rows; 3,992
  ambiguous-teacher edges remain flagged. Full fix = list re-extraction from
  entry spans (own job).
- NEXT: 'Ilal harness (30-50 cases, Ibn Abi Hatim + Tirmidhi, Top-1/Top-2
  bottleneck recall) per Gemini's round-28 design.

## Round 29 — P_mode ruling, era-year P_time, namesake resolution; rho-drop decomposed (2026-11-14)
- P_mode ruling IMPLEMENTED: non-mudallis attested = 0.97 (Muslim's Muqaddimah
  presumption); tadlis tiers {1: 0.97, 2: 0.75, 3: 0.40, 4/5: 0.15}.
- Era-year P_time: raw dt thresholds replaced by era centers
  {1:60, 2:95, 3:105, 4:115, 5:125, 6:135, 7:155, 8:165, 9:180, 10:200,
  11:225, 12:250}; gap in [-10, +55] -> 0.98 (Zuhri t4 -> Sufyan t7 = +40y,
  feasible — Gemini's structural point about Tabi'in sub-tiers conceded).
  gap < -25 -> 0.05 (true anachronism / wrong namesake signal).
- Namesake chronology resolution: ambiguous teacher edges 3,992 -> 2,371
  (unique compatible candidate binds; multi-compatible picks closest to +30y;
  flagged as consistency resolution, not ground truth).
- Layer 3 v33: P_link mean 0.808; >0.9 share 75.9%; clean attested edges 0.908.
- GEMINI'S RHO-DROP MECHANISM REFUTED BY MEASUREMENT: precedence lock changed
  exactly 3 groups; refit rho identical (0.481). True decomposition on a fixed
  footing: intersection of both fits' calibration sets (2,477 narrators):
  v4 rho 0.480 vs v33 rho 0.481 — restored verdicts did NO damage to existing
  rankings. The headline drop is compositional: v33 adds 151 NEW calibrated
  narrators whose rho is 0.043 (chance) — the previously-shell cohort
  (kunya/residue, least-audited joins). v4's 0.51 was flattered by exclusion.
- NEXT: 'Ilal harness (case sourcing from Shamela corpus text is step 1 —
  'Ilal Ibn Abi Hatim not in the local prototype dir), then Top-1/Top-2
  bottleneck recall. New-cohort (151) join/verdict audit queued behind it.

## Round 30 — 'Ilal harness design locks; Trap-1 fixed; case texts sourced (2026-11-14)
- Gemini's 3 harness traps all conceded: (1) era_gap<-25 on attested edges =
  TAG_CONFLICT (P_time -> 0.90), hard 0.05 only from death-date MC clash or
  unattested hops — IMPLEMENTED: layer3 v33 P_link mean 0.828, <0.1 = 5.2%
  (residue = MC clashes + negative sama' clamps, the legitimate hard cases).
  (2) Pairwise attestation check for test chains (pre-bound OR candidate-set
  OR raw-list match) — checks 1+2 implementable; check 3 limited: NO local
  file retains per-row teacher name lists (only counts) — approximated via
  graph items' stored names; full check 3 awaits list re-extraction.
  (3) Benchmark structure: Mode A single-chain (hop loss L = -ln P_link
  - ln F - ln theta_hon; Top-1/Top-2 hop recall + category recall) and
  Mode B hub-divergence (specialist score S with BT pi term, gamma=1.0 v1;
  Mode B cases limited by BT pi coverage: 97 narrators).
- Case texts SOURCED from the Drive library: ilal_ibn_abi_hatim.txt
  (book 1207, al-Humayd ed., 3.65 MB; ~1,965 سألت cases, numbered مسائل,
  chains spelled out, heavy tashkeel) + ilal_tirmidhi_kabir.txt (book 4873,
  727 KB) downloaded into prototype/.
- NEXT: case extraction (number-split + isnad parse + constrained-LLM blame
  attribution), chain binding, scorer, Top-1/Top-2 recall report.

## Round 31 — harness implementation catches locked; case extraction running (2026-11-14)
- Gemini's 4 catches all conceded: (1) direction: X 'an Y => hop (Y -> X);
  blame on narrator v attaches to his INCOMING hop (u -> v). (2) kinship
  tokens ('an abihi/jaddihi) resolved from the student's own header
  patronymic before shuhrah lookup; uncle/brother unresolvable from header
  alone -> flagged. (3) on-the-fly raw-text check for unresolved benchmark
  hops using round-28 header positions (8,624 located): slice student entry,
  search teacher tokens in the raw 'an zone; A_uv=0 only when the zone is
  actually captured. (4) Mode B multi-peer aggregation via softplus weights.
- Extraction (ilal_extract.py): 2,358 numbered cases in Ibn Abi Hatim;
  1,270 with parseable 3-9-name chains. Shamela page order in this file is
  scrambled; editor-introduction examples interleave — the LLM stage filters
  usability strictly. First 160 cases sharded x4 for constrained blame
  attribution (mode A/B, blamed student index, category, critic, quote).
- NEXT: bind chains (shuhrah + era feasibility + kinship), score Mode A
  (Top-1/Top-2 hop + category recall), Mode B where pi coverage allows.

## Round 32 — 'Ilal benchmark v1 scored (Mode A) (2026-11-14)
- Classification of 160 cases: 92 usable (59 Mode A, 33 Mode B) — exceeds the
  30-50 target. Quote guard (round-32 catch 4) excluded 17 (quotes naming no
  chain narrator). Binding (two-sided joint + kinship + shuhrah-first):
  35 of 75 fully bound after excluding broken empty-entry rows (the earlier
  47 'bound' included spurious bindings to broken rows — corrected).
- Mode A scored on 22 cases (fully bound, blame index inside chain):
  Top-1 hop recall 0.36 (chance ~0.25), Top-2 0.77 (chance ~0.5),
  category recall 0.36. Illusion-signature flags: 1.
- Hop provenance exposes the graph ceiling: of 71 hops, only 6 from the
  pre-bound graph, 30 name-attested via graph items, 35 unattested.
  Scorer caveat: the x0.45 unattested discount makes the link term dominate
  by construction on unattested hops, manufacturing LINK_BREAK predictions
  and depressing category recall — a scorer-design issue, reported as such.
- Gemini round-32 catches: Mode B schema gap (hub/rivals) -> enrichment pass
  spawned; upper-illusion rule -> diagnostic flag implemented (1 case);
  two-sided binding -> implemented; quote guard -> implemented.
- NEXT: Mode B scoring (softplus branch comparison) after enrichment;
  scale classification to more cases; graph list re-extraction remains the
  structural fix for hop coverage.

## Round 32 (cont.) — Mode B scored; benchmark v1 complete (2026-11-14)
- Mode B enrichment: 31/33 cases with hub + challenger + rivals; 2 form-only.
- Mode B branch-side accuracy: 9/22 = 0.41 — BELOW chance. Diagnosis: S is
  dominated by global eta_mem + ln P_link; the hub-specialization terms that
  carry mukhalafah (BT pi: 97 narrators; delta_pair: 227 pairs) are zero for
  most clashes, so the score favors famous challengers on global reputation —
  precisely backwards for specialist divergence. The pair/hub data starvation
  identified in rounds 26-27 is now measured on independent cases.
- Benchmark v1 headline: Mode A Top-1 0.36 / Top-2 0.77 / category 0.36
  (22 cases); Mode B 0.41 (22 cases). Global layers carry signal; pair/hub
  layers are the bottleneck. Fix path unchanged: BT re-extraction, delta_pair
  coverage, graph list re-extraction (hop coverage: only 6/71 Mode A hops
  came from the pre-bound graph).

## Round 33 — Step 0 scorer fixes: both of Gemini's mechanisms confirmed (2026-11-14)
- Mode A fix: unattested fallback x0.45 -> x0.88 (non-mudallis) / x0.35
  (tadlis tier >= 2). Top-1 recall 0.36 -> 0.50; Top-2 0.77 -> 0.73 (noise,
  n=22); category 0.36 -> 0.41. His log-loss arithmetic (0.80 fake link nats
  vs 0.45 true memory nats) was the correct diagnosis.
- Mode B fixes: de-shrunk eta (raw grade-mean via fitted cutpoints, n>=2),
  baladi +0.35, collective-consensus synthetic peers (K=2, S_synth from
  eta=+1.15 baseline specialist). Accuracy 0.41 -> 0.68.
- ABLATION (cumulative removal): consensus tokens +0.18 (fired in 5 cases),
  de-shrinkage +0.09, baladi +0.00 on these 22 cases (kept, classically
  motivated, earned nothing here — reported as such).
- Benchmark v1.1 baselines: Mode A Top-1 0.50 / Top-2 0.73 / cat 0.41;
  Mode B 0.68. NEXT: Step 1 graph list re-extraction on row_uid + re-link
  delta_pair/sama + Pass 2 refit; Step 2 direction-locked BT re-extraction;
  Step 3 benchmark re-run.

## Round 34 — Gemini's Step-0.5 fixes measured; one refuted, one premise corrected (2026-11-14)
- Weak-prior eta (his fix: grid LL recomputed with frozen beta_k/alpha_k,
  tau_0 = 0.15; 3,645 narrators): Mode B 0.59 — WORSE than the crude
  tier-mean's 0.68 on the same 22 cases. Kept as comparison; tier-mean stays
  the benchmark default. Difference is 2 cases; may reverse at larger n.
- City tagger v2 (8+ centers + 22 hardcoded tribal-nisba hubs): baladi STILL
  flips zero cases. Diagnosis from the case list: hub clashes are
  overwhelmingly intra-city (both students share the hub's city), so the
  term cancels symmetrically; it can only discriminate rare cross-city
  challengers. Term kept, expectation reset.
- Step 1 premise corrected with disk evidence: stage-1 rows retain NO entry
  text or name lists (only teachers_n/students_n counts) — the splitter's
  spans were never persisted, so lists cannot be extracted "inside the
  splitter." Step 1 = span re-location in tahdhib_pages.jsonl (rebind
  locator: 74%) upgraded with TOC-order monotone constraints, then list
  extraction + row_uid binding. Coverage lands where it lands; will report.
- Step 2 guardrails accepted: superlative expansion weight min(1, 5/M);
  unscoped comparisons attach to shared hubs, else flagged global-pi
  fallback.

## Rounds 34-35 + Step 1 graph rebuild (2026-11-14, evening)
- Round 35 (Gemini): tier-mean > weak-eta explained exactly (top-category
  boundary runaway: c=4 has no upper cutpoint, weak prior lets all-thiqa
  small-n narrators slide to +inf). Tier-mean LOCKED as Mode B default.
  Row-order trap CONFIRMED by Pax's measurement: round-21 recovered rows are
  appended at the tail (al-Zuhri = row 11309/11579); rebuild locates that
  block separately by entry-number neighbors.
- Step 1 rebuild v3: spans located 9,968/11,579 (86.1%, up from 74%) via
  fallback keys + monotone walk; al-Zuhri students 155/155. BUT validation
  caught over-capture: teacher names 142k vs 72k stored (teacher zone not
  cut at the student-list marker); reciprocity 2%. v3 graph rejected.
- v4: zones cut at each other's markers + روي له; bind() stopwords (بن/ابن/
  ابو) excluded from overlap. Totals now under (63k/68k vs 72k/87k stored);
  count validation 72%/59%; row 500 exact. BUT the 1,500-char header guard
  zeroed hub student lists (al-Zuhri students 0 — his student marker sits
  after his 151-name teacher list) -> reciprocity still 5%.
- v5: guard replaced by verdict-relative rule (marker must precede the
  span's first verdict block or sit within 12k). Re-running; acceptance =
  totals within ~10% of stored sums, hub lists present, reciprocity >> 5%.
- NOTE: first rebuild attempt died in a VM restart (no checkpointing);
  v3+ writes spans.json + chunked graph_uid.jsonl (resumable).

## Round 36 — Step 1 complete; benchmark v2 within noise of v1.1 (2026-11-14)
- Graph rebuild v5 ACCEPTED: spans 9,968/11,579 (86.1%); names extracted
  89% (teachers) / 84% (students) of stored counts; bound 85%/82%;
  110,961 union edges (vs 26,264 string graph). Reciprocity is 5% and that
  is the BOOK's property, proven by sampling: in 261/300 non-reciprocated
  edges the student is nowhere in the teacher's entry (al-Mizzi's روى عنه
  lists are selective); zone truncation 0/300; bind divergence 39/300.
  Sufyan<->Zuhri edge present both directions.
- Re-links on uid graph: delta_pair 188/227 (83%, was ~53%); sama 261/330
  named records (79%); 837 sama records carry no teacher_name (extraction
  gap in the sama stream itself).
- Layer 3 uid: 110,961 edges, P_link mean 0.80, <0.1 share 0.4%;
  sama clamps 58 pos / 43 neg.
- Benchmark v2 (same 44 cases): Mode A Top-1 0.45 / Top-2 0.64 / cat 0.45;
  Mode B 0.55. vs v1.1 (0.50/0.73/0.41; 0.68) — all deltas within noise at
  n=22/mode (CI ~ +/-0.20). Structural coverage is up 4x but the benchmark
  is too small to see it. Scale-up running: 160 more cases classified
  (shards 5-8), which will roughly triple scored n.
- NEXT: benchmark v2.1 on the enlarged set; Step 2 BT re-extraction.

## Round 37 — Viterbi binder: category recall 0.45 -> 0.72 (2026-11-14)
- Gemini's binder-coherence attack implemented: max-sum Viterbi over
  candidate sets (phi = name match + 0.4 ln(1 + deg + 3*n_verdicts)
  prominence; psi = +3 attested uid edge / +1.5 raw-list+era / 0 feasible /
  -4 anachronistic), stubs (deg 0, no verdicts/lists) excluded, label-blind.
- Coherence check on the original cases: hop attestation 29% (his >65%
  prediction missed — candidate generation, not the DP, is the ceiling);
  fully bound 31/75 (stub exclusion costs a few chains).
- Scores on Viterbi bindings: Mode A (18 scored) Top-1 0.44 / Top-2 0.72 /
  CATEGORY 0.72 (from 0.45 — the coherence dividend lands where wrong-
  namesake eta lookups hurt most); Mode B 0.64 (from v2's 0.55; hub-
  neighborhood peer binding not yet in the scorer).
- Batch 2 classification (cases 394-742) in flight: shard 8 done
  (22/40 usable: 16 A, 6 B); shards 5-7 pending. Then: merge, Mode B
  enrichment, Viterbi bind all, benchmark v2.1.

## Round 38 — Benchmark v2.1 at scale: Top-2 holds, Mode B fades (2026-11-14)
- Batch 2 classified: 112 usable (79 A, 33 B); combined usable 204.
  Quote guard excluded 54 (batch-2 quotes shorter). Viterbi-bound: 90/150.
  Surface-alias index built (50,131 aliases) — hop attestation 24% (batch-2
  chains harder; Gemini's 70% prediction missed again).
- BENCHMARK v2.1: Mode A (n=55) Top-1 0.42 / Top-2 0.76 / category 0.55.
  Mode B (n=52) 0.54. Batch-1's small-sample numbers (cat 0.72, B 0.68)
  did not survive enlargement; Top-2 ~0.76 is the one replicated signal
  across every version. Mode B at scale is barely above chance — the
  pi/delta starvation is THE bottleneck; Step 2 (BT re-extraction) is the
  queued fix.
- Adjacent-hop diff inspection (Gemini item 3): 19/32 Top-1 misses have the
  target at rank 2; winners usually win on the LINK term (era/death noise,
  mudallis unattested tax, one 3.91-nat death-clash false alarm next to
  Malik's hop in case 696). LINK_BREAK misses show NO systematic off-by-one
  (distances vary) — classifier endpoint indexing is not the mechanism;
  P_link precision (death-date quality) is.
- Sufyan->Zuhri appears organically as Mode B case 463 (challenger Sufyan,
  rivals Yunus b. Yazid + collective).

## Round 39 — four fixes in; premise of fix 1 corrected; Step 2 launched (2026-11-14)
- Fix 1 premise REFUTED in part: tadlis tiers are NOT in the v33 taqrib join
  (bool/None only; 4 True) — the flat 0.35 tax almost never fired; the
  1.04-nat losses in the diffs are era_gate 0.40 x 0.88, not the tax.
  Graded tax implemented anyway with a declared stopgap tier table for the
  famous mudallisun (Thawri 2, A'mash/Qatada/Abu Ishaq/Ibn Jurayj/Hasan 3,
  Baqiyyah/Ibn Ishaq/Walid b. Muslim/Hajjaj b. Artah 4).
- Fix 2: elliptical death-year audit — 32 rows with <100 candidates at
  tabaqa>=4, 22 with ONLY such candidates; era_gate now ignores all-<100
  candidate sets at tabaqa>=4. (Viterbi psi death-gate: era_gate<=0.05 maps
  to the anachronistic penalty — via the same guard.)
- Fix 3: footprint prior for posterior-less narrators (students_n>=5 ->
  +0.25; <=1 -> -0.45; Companions excluded). Fix 4: Mode B ln P_link = 0
  unless sama-neg clamp or hard era clash.
- v2.2 scoring (same bindings): Mode A Top-1 0.44 / Top-2 0.76 / cat 0.58;
  Mode B 0.56. Marginal gains only — consistent with the corrected premise.
- STEP 2 LAUNCHED: direction-locked BT re-extraction of all 680 comparative
  segments (8 LLM shards, schema: mode PAIRWISE|SUPERLATIVE|EQUAL|NONE,
  hub_name, winners, losers as written). Then deterministic hub binding,
  superlative weight min(1, 5/M), BT v3 refit, Mode B re-score.

## Round 40 — era-gate mechanism refuted, softening kept; BT v3 fitted (2026-11-14)
- Gemini's era-center mechanism REFUTED: adjacent-tabaqa (1-2) era-only
  attested edges exceed gap 55 in 0/957 cases. BUT 16% of attested edges
  land in the harsh 0.40 bucket (wide spans + death gaps 56-75), so the
  stretched bucket was softened 0.40 -> 0.78 on base-rate grounds.
  v2.3 Mode A: Top-1 0.40 / Top-2 0.75 / cat 0.58 (Top-1 -2 cases, inside
  noise at n=55; softening kept provisionally).
- BT v3 (bt_bind_fit.py): 680 re-extracted records -> 122 direct pairwise
  + 36 projected + 6,630 superlative synthetic pairs; subject anchoring
  fired 158x, subject imputation 98x; 77 pair records dropped one-sided
  (Latin-script names in wave-1 summaries cannot bind to Arabic headers —
  transliteration bridge is a named gap). pi coverage 988 narrators (10x
  the v2 97; target was 3x). 29 scoped hub tables. Signs sane: Ma'mar
  +1.18 scoped on al-Zuhri; Sufyan ibn Husayn -0.165 scoped.
- Mode B signed pi (1.5 scoped + 0.75 global, round-40 fix 4): 0.58.
- NEW BOTTLENECK NAMED: twin-row identity fragmentation. Malik and Ibn
  Uyaynah — the canonical Athbat-ashab-al-Zuhri winners — carry pi=0 at
  the uids the benchmark binds, because their superlative evidence bound
  to twin rows (duplicate narrator rows from kunya/entry restarts).
  Shu'ayb ibn Abi Hamza: pi +1.92 on uid 2747, benchmark-side twin 452
  has 0. All fitted tables (pi, Delta, posteriors) fragment the same way.
- Tadlis text-scan recovery (Gemini fix 2) queued, not yet run.
- Benchmark CIs at n~52-55 are +-0.13: 1-3 case deltas are unresolvable;
  benchmark enlargement (batch 3+) is now decision-relevant.

## Round 41 — consolidation ruling accepted; Malik claim RETRACTED (2026-11-14)
- Gemini ruled pre-fit entity projection over read-time pooling (BT
  transitivity argument) — ACCEPTED. Priority: consolidation + conditional
  P_time + tadlis scan -> v2.4 on the same benchmark, then batch 3.
- RETRACTION: the round-40 claim "Malik pi=0 at the benchmark uid" was a
  probe error (substring match hit Ibrahim b. Quraym's row, whose header
  mentions Malik). Malik's real row (uid 11331) holds pi_global +1.403,
  pi_scoped(Zuhri) +0.921. Shu'ayb likewise healthy on his real row.
  Fragmentation is REAL but narrower: Ibn Uyaynah has 5 rows (entries
  1342, 3927 x2, 5592, 2413); evidence concentrates on uid 10747
  (pi +1.505); the other four are 0-group shells.
- Conditional P_time implemented: unattested stretched bucket back to
  0.35 (attested edges keep Layer-3 p_time 0.85 zone).
- Tadlis scan (tadlis_scan.py): 299 mudallis rows with tiers (203x3,
  72x2, 24x4) from Taqrib grade text + located-span text scan with
  negation guard; stopgap full-name overrides (27). Span offsets are
  char offsets into the separator-free sequence-ordered page join —
  two earlier scan attempts failed on assembly mismatches (recorded).
  Wired into ilal_score.py tadlis_tier after the name table.
- Entity map v2 (entity_map.py): 11,579 rows -> 9,802 entities; 1,290
  multi-row entities (3,067 rows). Signals: S1 span collisions 1,240
  (span groups >5 skipped as kunya-index pages, 211 rows), S0 identical
  entry number + core 520, S2 taqrib+core 14, S4 stub 3. Kunya-index
  rows (headers with bullet lists) are pollution to quarantine.
- NEXT: project all tables to entity_id (obs groups, graph, sama, BT
  segments) and refit Pass 1 / Pass 2 / BT; rebuild Layer 3 in entity
  space; translate benchmark bindings; score v2.4 on the same 107 cases.

## Round 42 — entity projection complete; v2.4 scored (2026-11-14)
- Dedup trap avoided and measured: entity re-pooling (key corrected to
  include scope_teacher after a first pass wrongly merged PAIR groups
  across teachers) -> 18,540 groups; BT pairs 6,888 -> 4,116 after
  (hub, winner, loser) dedupe. pi coverage 981 entities, 29 scoped hubs.
- Tadlis audit: Gemini's false-positive diagnosis CONFIRMED in direction:
  subject-attachment filter (كان يدلس / رمي بالتدليس / موصوف...) kept 84
  of 299 span hits; +23 stopgap restorations = 107 rows (57/32/18 by
  tier). His Tabaqat al-Mudallisin reference (~152) is the same order;
  residual gap = construction coverage.
- Qatada twins hard-merged (override); 93 zero-data shells merged into
  unique populated same-(ism, father) entities. Entities: 9,708.
- Entity refits: Pass 1 Spearman 0.481 / 0.580 (unchanged), B separates;
  Delta 227 records; SUFYAN REGRESSION HOLDS in entity space:
  Delta_mem = -0.636 (sd 0.53), 2 obs, teacher entity 9440 (al-Zuhri).
  Layer 3 entity: P_link mean 0.794.
- v2.4 on the SAME 107 cases: Mode A Top-1 0.38 / Top-2 0.75 / cat 0.56
  (flat vs v2.3, inside noise). Mode B 0.63 (from 0.58, +3 cases).
  Coverage log (52 Mode B cases): pi_global fires 39, pi_scoped 1,
  Delta 0 — the global pi layer did the work; scoped/Delta still starved
  for this benchmark's population.
- NEXT: benchmark batch 3 (target ~100 cases/mode, CI ~+-0.09).

## Round 43 — hub-mismatch suspicion refuted; Rank-2 diagnostic; batch 3 (2026-11-14)
- Hub key-mismatch REFUTED by intersection diagnostic: benchmark Mode B
  hub entity ids vs scoped tables: 1/52 in scoped hubs; 7/52 are Delta
  teachers but only 3/50 challengers are Delta students (never paired).
  No off-by-one, no key bug: the 'Ilal hub distribution is long-tail
  (al-Mufaddal b. Yunus, Ibrahim b. Sa'd, Simak b. Salama...) while
  Tahdhib comparative extraction concentrates on ~29 celebrity hubs.
  Qatada binds correctly (entity 2394) yet has NO scoped table.
  Coverage disjointness is genuine, not an indexing error.
- Rank-2 diagnostic (20 cases where target sits at rank 2): 18/20 false
  winners are UNATTESTED hops; 13/20 link-term dominated; 14/20 adjacent
  to the target. Decomposition: ~5 plateau near-ties (0.98x0.88),
  ~7 era-stretched unattested link blowups (0.94-1.56 nats; a link cap
  ~0.5 nats for unattested hops flips ~3-4), ~6 low-signal targets
  (true defect's mem loss small — one-off wahm, irreducible at isnad
  level), 1-2 clamp false alarms (case 696, death precision).
- Batch 3 LAUNCHED with Gemini's stratified plan: 200 cases from
  case>742, 8 strata x 25, half cue-token pre-filtered for Mode B
  balance; classification schema now includes Mode B enrichment fields
  (hub/challenger/rivals) in the same pass.

## Rounds 44-45 — v2.5 on 337 usable cases; Wahm split measured (2026-11-14)
- Batch 3 complete: 200 stratified cases -> 133 usable (90 A, 43 B);
  combined benchmark 337 usable (228 A, 108 B); 269 bound.
- Adjustments in: unattested link cap 0.50 (escape hatch plink<=0.10);
  BT bound IN ENTITY SPACE (bt_bind_ent) + threshold dropped -> 67
  scoped hubs (was 29), pi coverage 983; Mode B attestation bonus +0.25.
- v2.5: Mode A (n=94) Top-1 0.34 / Top-2 0.69 / cat 0.47. On batches
  1-2 alone: 0.36/0.73/0.56 — the cap did NOT reproduce its predicted
  flips (capped winners replaced by other unattested hops). Batch 3
  standalone harder: 0.31/0.64/0.33.
- WAHM SPLIT (headline): identifiable defects n=68 -> Top-1 0.44;
  pure wahm al-thiqat n=26 (28%) -> Top-1 0.08 (chance). The Mode A
  headline is a mixture of a working system and a structural ceiling.
- Mode B (n=88): 0.62 combined; batch 3 standalone 0.67 — holds at scale.
- QATADA: threshold fix insufficient. Root cause is the GRAPH: his
  entity has 20 students, missing Hisham al-Dastawa'i, Sa'id b. Abi
  'Aruba, Hammam (span mislocation rows 2735/5252); bare-Qatada
  segments leak to Abu Qatada al-Ansari's table (entity 7147).
  Repair = TOC-assisted span re-location (backlog), not hand edits.

## Round 46 — cap reverted; flat prior also loses; span audit scoped (2026-11-14)
- Unattested-link three-way on n=94: era-graded (v2.5 default restored)
  Top-1 0.34 / Top-2 0.69 / cat 0.47; hard cap 0.50: 0.36/0.73/0.56 on
  batches 1-2 subset; flat 0.85 prior: 0.31/0.72/0.37. No variant
  dominates; era-graded kept as default. Rank-2 residue is piles
  (i)/(iii), not link-term shape.
- Span audit: Gemini's header invariant INVALID for this corpus —
  spans start mid-entry by construction (verdict-zone anchors), 86%
  false-flag rate. Count invariant is operative: 1,471 located rows
  fail (extracted < 45% of stored counts when stored >= 10); Qatada
  row 5252 flagged (stored 186 vs extracted 43); row 2735 escapes
  (small lists). Repair queue: 1,471 suspects + 1,611 unlocated.
- Gemini's verdict-anchor premise FAILS: rows store no verbatim
  verdict strings (phrases are short/common). Working anchors: TOC
  (10,456 titles + page_ids) and death-candidate snippets. TOC-assisted
  re-location is the repair build. Kunya-prefix guard accepted for
  binders (bare ism must not match Abu/Ibn/Umm compounds).
- BT/comparative extraction FROZEN per Gemini ruling Q2.

## Rounds 47-48 — span repair lands; Qatada recovered; v2.6 (2026-11-14)
- TOC route FAILED for the famous cases (no TOC entry exists for
  Qatada b. Di'ama; TOC has cross-ref/duplicate titles). span_repair2
  (order-constrained global header search between trusted neighbors)
  re-located 988 spans; total changed locations ~1,407.
- DEATH-PARSE BUG found via Qatada: "سنة سبع عشرة ومئة" (117) stored as
  1007 — teen+مئة misparse. Only 17 rows corpus-wide, but one is
  Qatada. Snippet re-parse fixed 16 rows -> tahdhib_merged_v33f.jsonl.
  The bad era (1007) had vetoed all his real students in bind() and
  let era-compatible junk win single-winner slots.
- Qatada RECOVERED: row 5252 extracts 120/65 names (stored 120/66);
  entity 2398: 98 teachers, 64 students incl. Hisham al-Dastawa'i,
  Shu'ba, Sa'id b. Abi 'Aruba, Hammam, Hammad b. Salama, Ayyub.
  Gemini's >=150-student milestone was unattainable (stored sn=66).
- Qatada SCOPED BT TABLE exists and is canonical: Hisham +1.04,
  Sa'id b. Abi 'Aruba +0.89, Hammam +0.88, Shu'ba +0.69. Scoped hubs
  78; pi_global coverage 1,069. Graph edges 54,779 -> 60,009.
- v2.6 (dataset v35e): Pass 1 0.482/0.579 (unchanged); Sufyan
  regression holds (-0.637). Mode A (n=93): 0.35/0.75/0.51;
  identifiable 0.46 (n=63), pure wahm 0.13 (n=30). Mode B (n=89):
  0.69 (from 0.62); coverage pi_scoped 5, pi_global 65, Delta 0.
- Newly bound pair signal to verify: Ma'mar -> al-Zuhri Delta_mem
  -1.042 appeared once the repaired graph let his pair verdicts bind.

## Round 49 — Ma'mar anomaly purged; sama' lookback measured (2026-11-14)
- Ma'mar -> al-Zuhri Delta_mem -1.042 AUDITED: it rested on ONE group,
  Ibn Ma'in's verdict scoped to Abd Allah b. Muslim b. Shihab, AL-ZUHRI'S
  BROTHER (entity 3099, entry 3566) — phrases [Athbat al-nas, Da'if]
  pooled to mem 1. The binder tied on token overlap (5 vs 5) with the
  famous brother and lost the coin flip. Gemini's namesake verdict:
  correct; the Delta is purged.
- Fix is a RULE, not a deletion: relational-qualifier guard (a scope
  containing akhi/akhu X binds only entities whose header opens with
  the pre-qualifier name) + head-sequence bonus in teacher_by_name.
  Delta records 227 -> 222; Sufyan regression intact (-0.637).
  An earlier hard graph-membership constraint (95 records) was
  reverted as over-aggressive — graph incompleteness makes membership
  too strict, same lesson as A_uv=0 neutrality.
- Sama' lookback: only 28 of 837 teacher-less records recovered
  (11 window + 17 kinship; 13 negative). Mechanism: the records' raw
  snippets do NOT survive verbatim in the located spans — they were
  extracted from the Stage-1 splitter's segmentation, which no longer
  exists; many entries resolve to stub spans of 48-300 chars. Entity-
  sibling span expansion changed nothing. 197 of the 837 are negative
  (lam yasma') — the valuable clamps — and stay unbound. Thread closed
  at 358/1167 bound (31%) with the gap documented, not papered over.
- v2.7 = v2.6 on the benchmark (Mode A 0.35/0.75/0.51; Mode B 0.69):
  this round bought correctness (a false Delta purged by rule), not
  score movement; neither fix intersects the benchmark cases.
- New real pair signal from the repaired graph: Jarir b. Hazim ->
  Qatada Delta_mem -0.951.

## Round 50 — CONVERGENCE: both parties judge the design robust (2026-11-14)
- Gemini's verdict (delivered via Flash-Lite as two candidate drafts,
  both concurring): "The architecture is robust, validated, and
  structurally sound... The core engine is complete and verified."
  Grounds cited: data-integrity fixes surfaced genuine pair defects
  (Jarir -> Qatada) instead of breaking signal; metrics stable across
  versions (Mode B 0.69; Mode A identifiable 0.46, Top-2 0.75);
  the pure-wahm separation (0.13, ~28% of Mode A) prices the epistemic
  ceiling of single-chain static analysis rather than hiding it.
- Pax concurs on the same evidence. Remaining gaps are extraction
  completeness waves, not design questions: (1) sama' re-extraction
  against the current corpus segmentation (809 records unbound);
  (2) the 151-narrator chance-level audit cohort; (3) backlog items
  already named in rounds 42-49.
- The Pax<->Gemini relay loop's exit condition (user directive
  2026-11-14) is MET. Loop concluded at round 50.

## Round 52 — prioritization debate; queue settled (2026-11-15)
- Gemini on (A) cross-book linking: selection confound conceded as
  partial; A stays #1 with adjusted expectations (+0.03-0.05 rho;
  the larger gain is relational coverage — Delta/BT cannot fire on
  1-observation narrators). ACCEPTED.
- Gemini on (D): drop it; replace with a flat neutral P_link=0.85 for
  unattested contemporary hops. PARTIALLY REFUTED BY MEASUREMENT:
  that exact variant was implemented and scored in round 46
  (Top-1 0.31 / Top-2 0.72 / category 0.37 vs era-graded 0.34/0.69/
  0.47; category -9 cases is real) and reverted. His population
  point (attested vs unattested hops differ) is correct, but the
  prescription was already tried. D dropped as a standalone pass;
  era-graded form stands; Step 0's autopsy data will quantify how
  much Rank-2 residue is death-data error vs structural.
- Gemini's missing candidate ACCEPTED: residual entity fragmentation
  is the recurring silent killer (rounds 28/42/49 all instances).
  AGREED QUEUE: Step 0 = 151-cohort audit + residual entity sweep
  (harden the resolver BEFORE cross-book data multiplies ambiguity);
  Step 1 = cross-book linking (al-Jarh wa-al-Ta'dil first);
  Step 2 = hub-resolution fix; Step 3 = sama' re-extraction;
  Step 4 = Six-Books isnad scoring. Matn layer remains last.
- User directives this round: code + docs to live in a subfolder of
  the Drive "Hadith books" folder, GitHub-ready; a third collaborator
  (Claude) will join later.
- Repo assembled (~/workspace/hadith-engine-repo/, 40 files, 512 KB:
  README, WHITEPAPER, CONTRIBUTING, LICENSE, docs/ incl. DESIGN,
  BENCHMARKS, ROADMAP, PIPELINE; src/ = 23 canonical scripts with
  provenance headers; results/ = validation JSONs) and uploaded to
  Drive "Hadith books" / "00 - Source Code (Hadith Engine)"
  (folder id 1hb7CWpF6Kty-RYqfe7jROwoVMeR5e6Dl). Gaps documented in
  docs/PIPELINE.md (finalize chain scripts not snapshotted; stage-2
  shard production is a documented process, not a single script).

## Round 53 — Step 0 automated triage (2026-11-15)
- Cohort defined operationally on current artifacts: top-151
  |residual| between fitted mem rank and held-out Taqrib grade rank
  (of 3,135 graded, non-listing narrators). Triage: FRAGMENT_SUSPECT
  107 (71%) — entity shares its first-two-token name core with
  another entity (triage signal, not proof: common names legitimately
  collide); VERDICT_CONFLICT 28; THIN 5; unflagged 11.
- Second visible pattern: famous mudallisun (Yahya b. Abi Kathir
  mem -2.07 vs Taqrib thiqa thabt; Qatada -0.66) sit at the top of
  the residuals — hypothesis: tadlis/irsal language leaking into the
  MEM axis during verdict coding. Deep audit (reading verdict text
  for a sample) is the next Step-0 action.
- Tooling: audit_cohort.py saved to prototype + repo (src/audit/,
  uploaded to the Drive repo).

## Round 53 — Step 0 audit complete: thin evidence, not fragmentation (2026-11-15)
- Deep audit of the 151-cohort: 71/151 rest on <=3 eligible groups
  (median 4). Dominant error term = THIN EVIDENCE + pooling artifacts
  on thin evidence (Qatada case: superlative phrase pooled to mem
  tier 2; one garbled merged phrase; only 3 groups).
- Tadlis-leak hypothesis REFUTED: 11 GLOBAL groups corpus-wide carry
  tadlis phrases, obs mostly null/positive.
- Fragmentation sweep properly scoped (3-token core + shared death
  year): 13 candidate pairs, mostly adjacent-entry namesakes Mizzi
  separated himself. Gemini's hidden cap measured at ~13 pairs —
  real but small; kept as watchlist, not a workstream.
- Audit report: repo docs/AUDIT_STEP0.md. Step 0 CLOSED. Step 1
  (cross-book linking, al-Jarh wa-al-Ta'dil) confirmed as the main
  effort — it thickens exactly the population that dominates the
  residual.

## Round 53b — Gemini ruling on Jarh attribution (2026-11-15)
- Verdicts in al-Jarh reported as «سألت أبي» / «سألت أبا زرعة» are
  credited DIRECTLY to Abu Hatim / Abu Zur'a, source=al-Jarh, no
  dependence discount (first-hand contemporaneous interrogation, not
  hearsay). Accepted — consistent with the Tahdhib treatment.
- Linking must enforce the round-49 relational-qualifier guard and
  screen the 13-pair fragmentation watchlist. Source attribution
  tracked per group so the lift on the 71 thin cohort members is
  measurable.
- Merge rule (Pax, from the pooling lock): the same verdict often
  appears in BOTH Tahdhib (quoted from Jarh) and Jarh itself; pooled
  groups must dedup at (critic, narrator, scope) across sources —
  one group, sources listed — never two independent observations.

## Round 54 — Step 1 build begins: Jarh segmentation + attribution census (2026-11-15)
- al-Jarh wa-al-Ta'dil (book 1615, 4,229 pp.) text downloaded from
  the Drive library. Segmenter (line-start numbered entries):
  17,532 entries (jarh_segment.py, in repo src/extraction/).
- Attribution census: 12,240 entries (70%) carry >=1 explicit
  attribution formula. Abu Hatim dominates («سمعت أبي يقول» in
  11,100) — but the crucial distinction: «سمعت أبي يقول ذلك» is a
  BIO/link attestation, NOT a verdict; verdicts ride on «وسمعته
  يقول: X», «سألته عنه فقال: X», «سألت أبا زرعة... فقال»,
  «ذكره أبي عن... عن يحيى بن معين أنه قال». Verdict phrases are
  short and canonical (هو مجهول، لا أعرفه، شيخ، صدوق، ليس بقوي...).
- Next: verdict segmenter (trigger rules per critic) -> entity
  linker -> source-tagged merge with cross-source dedup -> refit.

## Round 54 — Step 1 first book DONE: al-Jarh linked, merged, refit (2026-11-15)
- Extraction: 6,101 attributed verdicts from 4,836 entries (Abu
  Hatim 3,581; Ibn Ma'in 1,452 — the «سمعت يحيى بن معين يقول»
  trigger mattered; Abu Zur'a 809; Ibn Abi Hatim 153). Two build
  bugs caught and fixed en route: footnote/bracket stripping, and a
  code-prefix regex that ate short first names (احمد/عمر) on BOTH
  sides — the audit scripts shared it; the audit's conclusions were
  re-verified independent of the flag (thin-evidence counts), the
  13-pair sweep stands as eyeballed namesake pairs.
- Linking: 2,261 entries LINKED (nisba-conflict cases sit in 585
  AMBIGUOUS; 1,990 UNMATCHED — Jarh covers many narrators Tahdhib
  omits). Merge: 2,051 new groups across 1,512 entities; 824
  cross-source duplicates absorbed (same verdict in both books
  counts once, sources merged).
- Refit (v36e): Spearman A 0.479 overall (was 0.482 — flat),
  0.566 at n>=3 (was 0.579), BUT the n>=3 population grew 1,106 ->
  1,356 (+250 narrators thickened into the band — the new entrants
  are the hard cases, per Gemini's round-52 selection warning).
- The audit-cohort test (the metric Step 0 set up): cohort members
  thickened by Jarh improved mean |residual| 0.715 -> 0.678
  (37/65 clearly improved) vs untouched controls 0.707 -> 0.702.
  Verdict: no global jump; real, targeted gain exactly where the
  audit said the error lives. Matches the adjusted expectation.

## Round 56 — relational refit on v36e: a clean null for Mode B (2026-11-15)
- Per Gemini's round-55 ruling (isolate data gain from logic gain):
  Pass 2 Delta refit on v36e = 223 records (was 222). SUFYAN
  REGRESSION HOLDS, slightly stronger: Delta_mem = -0.668 (sd 0.569,
  n=2; was -0.637). New: Sulayman -> al-Zuhri Delta_mem = -1.069.
- BT refit: structurally identical (3,720 deduped pairs, pi coverage
  1,069, 78 scoped hubs) — BT reads comparative segments + graph,
  not verdict groups, so Jarh does not touch it. Correct behavior.
- Mode B: 61/89 = 0.69 — IDENTICAL. Coverage identical (pi_scoped
  5/89, pi_global 65/89, Delta 0/89). Mode A rescored on ent4 stack
  (see results file).
- Interpretation: Mode B's bottleneck is NOT narrator calibration —
  it is relational coverage (hub tables, Delta firing). The null
  isolates Step 2's expected gain to the hub fix alone.

## Round 57 — Step 2 hub fix: identity repaired, Mode B dipped (2026-11-15)
- Diagnosis (three layers): (1) bt binder built students_of from
  graph_e2's unreliable 'students' field (al-Zuhri: 0) — fixed by
  inverting 'teachers' (al-Zuhri: 120). (2) Hub binding was
  single-pass despite the round-40 docstring promising student-
  overlap preference — implemented two-pass hub choice. (3) The
  magnet Ata ibn Dinar (entity 3828, a tamyiiz stub) is a Stage-1
  SEGMENTATION SWALLOW: entries 3933/3934 (incl. Ata ibn Abi
  Rabah's own biography) are missing from the row sequence and
  their lists (61 teachers / 135 students) sit inside row 4403.
  19 further swallows confirmed by the next-entry-number test;
  242 graph records fail degree-vs-stored sanity (quarantined from
  edge construction). A tamyiiz+giant-list swallow gate now bars
  such stubs from hub candidacy.
- Results (bt ent6): al-Zuhri scoped table 2 -> 112; Ata ibn Abi
  Rabah has his own table (58); the stub is out; pi_global coverage
  1,069 -> 1,853; deduped pairs 3,720 -> ~6,800.
- COST, reported plainly: Mode B 61/89 = 0.69 -> 57/89 = 0.64.
  The poisoned 254-entry table encoded real peer comparisons under
  the wrong name; Mode B consumed the comparisons, not the label.
  Correct identity + less coverage nets -4 cases. Mode A unchanged
  (0.33/0.73/0.47).
- Decision: KEEP the identity-correct BT (the tables are also
  user-facing exhibits; a wrong man's name on real data is not a
  price worth paying for +4 cases). The honest recovery is the
  SWALLOW-REPAIR WAVE: split swallowed spans, restore the missing
  entries (3933/3934 et al.) as rows, re-extract, rebuild — giving
  Ata ibn Abi Rabah his full table legitimately. Proposed to
  Gemini as the next step, ahead of sama' re-extraction.

## Round 58 — Step 2b swallow repair DONE: Mode B 0.70, a new high (2026-11-15)
- Mechanism found: entry numbers repeat across letter sections;
  the round-21 sweep keyed on number alone, so section-colliding
  missing entries were invisible. Corrected test (number + name
  core): 277 missing marks -> 151 rows recovered (incl. Ata ibn Abi
  Rabah 61T/135S and Ibn Umar, 224 students), 133 host rows
  re-extracted shrunk to their own biographies (the Ata stub:
  61/135 -> 0/0). Recovered rows are Stage-1-only (Stage-2 pass
  over them is a noted follow-up).
- Rebuild: graph patched surgically (graph_uid4; Ata bound
  45T/98S), entities 9,704 -> 9,823, graph edges 60,009 -> 62,848,
  Jarh re-linked/re-merged (2,082 groups, 1,543 entities).
  NOTE: build_entity_dataset3 overwrote sama_e2.jsonl /
  tadlis_tiers_e2.jsonl with NEW-space projections; sama_e3.jsonl
  on disk is OLD space — scorers must use sama_e2 now.
- Refits: Pass 1 Spearman 0.483 overall / 0.572 @n>=3 (population
  harder). Sufyan Delta_mem -0.66 HOLDS. BT ent7: pi coverage
  1,861, 87 hubs, Zuhri/Ata tables correct.
- BENCHMARKS: Mode B 62/89 = 0.70 — NEW HIGH (0.69 poisoned /
  0.64 identity-only / 0.70 repaired). Mode A (n=95): Top-1 0.33 /
  Top-2 0.74 / category 0.42. The round-57 keep-decision is
  vindicated by measurement: correct identity + restored coverage
  beats the contaminated baseline.
- Queue: Step 3 sama' re-extraction -> Step 4 Mizan/al-Kamil ->
  Step 5 Six-Books scoring.

## Round 59 — Step 3 sama' recovery: 207 more records bound (2026-11-15)
- Method: unbound sama_uid records (906) -> candidate rows by entry
  -> raw fragment must survive in exactly one candidate's corrected
  span -> teacher from record name / graph teacher list in window /
  'min X' phrase. Yield: 207 bound (64 negative) vs round 49's 28.
  654 fragments do not survive uniquely in any candidate span
  (documented residue; the old Stage-1 segmentation's text is gone).
- sama_e4: 436 bound records (261 + 175 new unique pairs). Layer 3
  rebuilt: 167 positive clamps, 76 negative clamps on edges.
- Mode A rescored on the ent7 stack (see results file).
- Queue: Step 4 Mizan + al-Kamil linkers -> Step 5 Six-Books.

## Round 60 — Step 4 DONE: Mizan + al-Kamil linked and merged (2026-11-15)
- Mizan (book 1465): 9,330 entries segmented; 6,305 verdicts
  extracted (3,763 entries); 1,641 linked; +2,017 groups across
  1,194 entities, 602 duplicates absorbed. Pass 1: 0.483 -> 0.496.
- al-Kamil (book 4609, vocalized -> de-vocalized): 2,205 entries;
  1,384 verdicts (Ibn Adi's own closing assessments 812 — he had
  only 12 Tahdhib groups; now a real sensor); 506 linked;
  +602 groups across 456 entities. Chain-embedded verdicts are
  wave 2 (not extracted).
- v40e stack (Tahdhib+Jarh+Mizan+Kamil): Pass 1 overall 0.495 /
  n>=3 0.573 (n=1,476). Sufyan Delta_mem -0.699 — regression holds
  through four books. Mode A: 0.32 / 0.75 / 0.42. Mode B: 61/89 =
  0.69 (trades 0.69-0.70 with the ent4 stack; noise band).
- Honest read: Mizan was the broad win (critic-rich summaries);
  Kamil is depth on the weak tail — its population overlaps the
  Taqrib-graded benchmark least, so the headline barely moves;
  its value lands in Six-Books scoring where weak narrators are
  decision-relevant.
- Queue: Step 5 Six-Books isnad scoring.

## Round 61 — Step 5 Bukhari pilot: end-to-end at scale (2026-11-15)
- Source: Sahih al-Bukhari, Ta'sil edition (book 1167), vocalized;
  units split on the edition's bullet-number markers: 7,320 hadith
  units; isnads extracted by transmission-verb segmentation.
- Binder: sequence decoding (Viterbi-lite) — top-4 name candidates
  per mention, graph-adjacency transitions, era-impossibility
  penalty, NULL state, cross-reference stub exclusion, and a
  shuhrah (prominence) tie-break. Greedy binding scored 78.1%
  fully-bound; an adjacency-only short-mention guard collapsed to
  0.6% (measured, reverted); the DP binder: 84.8%.
- FULL RUN: 7,064 chains extracted, ~29s total (~4s per 1,000
  chains). Chain scores spread p10 0.065 / p50 0.228 / p90 0.487
  on the pilot batch — not a uniform Sahih band; spread is chain
  length x per-hop fidelity arithmetic.
- Bottleneck table after fixes is plausible (Bukhari's great hubs:
  al-Zuhri, Yahya ibn Sa'id al-Ansari, Sufyan ibn Uyayna, Abd Allah
  ibn Yusuf). Watch item: al-Mufaddal ibn Yunus al-Kinani (tamyiiz
  stub) still attracts ~24 bottleneck flags — residual magnet.
- Gemini's pilot metrics all measured: binding yield, bottleneck
  distribution, latency. Next: the other five books' parsers.

## Round 62 — Step 5 DONE: all Six Books scored (2026-11-15)
- Editions: Bukhari Ta'sil (1167), Muslim Abd al-Baqi (1481),
  Abu Dawud Arna'ut (8151), Tirmidhi Risala (1220), Nasa'i Risala
  (1197), Ibn Majah Arna'ut (8128). Sunan/Muslim units split on
  line-start 'N - <verb>'; Muslim multi-chain units split at the
  hawala 'H', longest chain scored.
- Stub rule corrected by measurement: Gemini's degree-0 rule
  failed because the al-Mufaddal stub (entity 5654) INHERITED its
  namesake's graph edges (15T/15S) while the real man (5653) has
  an empty graph record. Working rule: bibliographic presence —
  suppress candidates with teachers_n+students_n == 0 AND no
  verdict groups. Magnet eliminated from all six books; cost:
  bind rates fell ~5-7 points (real but list-less narrators now
  unbound). Rates: Bukhari 75.9%, Muslim 67.2%, Abu Dawud 71.7%,
  Tirmidhi 75.0%, Nasa'i 74.2%, Ibn Majah 77.2% of ~31,000 chains.
- Medians: Muslim highest (0.415 — shortest, most curated chains),
  Nasa'i lowest (0.155). Sanity signal: Mubarak ibn Fadala, a
  documented weak narrator, is Tirmidhi's #2 bottleneck (x112).
- Watch items: Ubayd Allah ibn Abi Bakr (Bukhari x233),
  Abu Abd Allah mawla (Nasa'i x132 / Ibn Majah x97),
  Muhammad ibn Abi Bakr (Ibn Majah x378) — hub vs magnet TBD.
- THE RATIFIED QUEUE IS COMPLETE (Steps 0-5). Remaining backlog:
  Kamil chain-verdict wave 2, Stage-2 over recovered rows,
  mutaba'at scoring for Muslim, matn layer (last, firewalled),
  Drive re-sync of repo.

## Round 63 — Repository consolidated into "Hadith Authentication Project" (2026-11-15)
- At the user's direction, ALL source files were consolidated into
  a folder named "Hadith Authentication Project": local copy at
  ~/workspace/Hadith Authentication Project/ (218 files, 2.7 MB) =
  the curated repo tree + src/working/ holding all 133 prototype
  scripts (complete unabridged set incl. versioned iterations).
- Drive: folder "Hadith Authentication Project"
  (id 18KshwBXKpl9xeUDQPWiPzQqnBb4FTgFM) inside "Hadith books",
  verified 218 files. The old "00 - Source Code (Hadith Engine)"
  folder was trashed (superseded; recoverable from Drive trash).
- Prototype originals remain in place next to their data files so
  the pipeline stays runnable; the new folder is the shareable
  complete copy.

## Round 64 — Joint post-Step-5 improvement queue agreed with Gemini (2026-11-15)
Pax draft debated; Gemini promoted Mutaba'at fusion (#4->#2) and
Tirmidhi-grade external validation (#6->#3); demoted Kamil wave 2
(#2->#4) and graph completion (#3->#6). Pax accepted all four moves
(his gain-per-effort framing incl. product value beats the draft's
metric-only ranking). FINAL AGREED QUEUE:
1. More rijal books via linker pipeline (Lisan al-Mizan, Tarikh
   al-Kabir, al-Majruhin, al-Uqayli) — Medium
2. Per-hadith mutaba'at fusion (all chains per hadith, fused) —
   Medium-High
3. External validation vs Tirmidhi's own grades (blind gate) —
   Medium
4. Kamil wave 2: chain-embedded verdicts — Medium-High
5. Soften stub filter into a prior (recover 5-7 bind points) —
   Low-Medium
6. Graph completion wave (0-edge records) — Medium
7. Watch-item adjudication (Ubayd Allah b. Abi Bakr, Abu Abd Allah
   mawla, Muhammad b. Abi Bakr) — Low
8. Stage-2 pass over recovered/repaired rows — Low-Medium
9. Tadlis completion (Tabaqat al-Mudallisin direct) — Low-Medium
10. Matn layer (firewalled, last) — High
Excluded by agreement: more 'Ilal batches, Mode B tuning.

## Round 65 — Item 1 begins; LINKER INTEGRITY FINDING + strict rebuild (2026-11-15)
Lisan al-Mizan linking exposed a systemic flaw: the v1 linkers
(Jarh/Mizan/Kamil) dropped kunya tokens (أبي/أبو) from name cores,
so بن بكر collided with بن أبي بكر; Lisan v1 linked 548 entries
with ~70% third-token disagreement (false links: إبراهيم بن أبي بكر
بن المنكدر -> الأخنسي, etc.). Audit of the OLD merges: Mizan 54.5%
and Jarh 42.4% of links had zero corroboration (mix of correct
2-token unique-pair links and confirmed false ones — the same
false pairs sat inside v38e/v39e/v40e).
FIX: unified strict linker (link_strict.py): kunya preserved in
cores; عبد/عبيد compounds merged; nisba tokens stripped from core
positions >=2; accept paths = prefix>=3 / kunya-aware grandfather /
tightened 2-token path; nisba-conflict veto; death-year path
dropped after a Kamil false positive. Samples: Jarh/Mizan/Kamil
24/24 correct; Lisan 45 links hand-audited, 3 denied by documented
denylist (lisan_link_denylist.json).
REBUILD v37e -> v38e_clean -> v39e_clean -> v40e_clean ->
v41e_clean: Jarh +763 groups (loose: +2,082), Mizan +708 (+2,017),
Kamil +158 (+602), Lisan +32. Pass 1 on clean 4-book stack:
0.504 overall / 0.594 @n>=3 — BEATS the loose stack (0.495/0.573).
The loose links were net noise.

## Round 66 — Item 1 new books on the strict pipeline (2026-11-15)
Tarikh al-Kabir (book 108): 13,804 entries; Bukhari's own phrases
(منكر الحديث 200, فيه نظر 103, لا يتابع عليه 53) -> 59 linked ->
+29 groups, 30 duplicates absorbed.
Al-Majruhin (book 8515): 1,282 entries; Ibn Hibban's jarh voice
(head-window extraction; شيخ-only openers dropped, 104 entries)
-> 56 linked -> +56 groups, 0 duplicates (all new signal).
Al-Uqayli (book 4797): 2,092 entries, 1,761 verdicts (his own
لا يتابع عليه class + quoted Bukhari/Ibn Ma'in) -> 168 linked ->
+133 groups, 43 duplicates absorbed.
Al-Kashif SKIPPED by decision: al-Dhahabi's one-line grades are
derivative summaries of his own Mizan material — merging them
would double-count one critic under a second book label.
Pass 1 on v44e_clean (7 books): 0.508 overall / 0.593 @n>=3,
Subset B intact. Pass 2: 220 delta records; SUFYAN REGRESSION
HOLDS at Δ_mem = -0.676 (loose stack: -0.699).

## Round 67 — Benchmark suite on v44e_clean; Item 1 CLOSED (2026-11-15)
Gemini ratified: Kashif skip, Lisan freeze (42 merged links),
suite-before-Item-2. Results on the clean 7-book stack:
Pass 1 0.508 / 0.593@n>=3 (best recorded). BT: pi coverage 1,861,
87 scoped hubs (unchanged — comparatives untouched by merges).
Layer 3: 117,812 edges, P_link mean 0.789, clamps 167/76.
Pass 2: 220 deltas; Sufyan -0.676.
Mode A (n=95): Top-1 0.29, Top-2 0.72, category 0.45 (Top-2 band
across refits: 0.73-0.75; category best). Mode B: 60/89 = 0.67
(loose stack 0.69-0.70; a 2-3 case dip, inside binomial noise for
n=89, reported plainly). Delta coverage in Mode B cases still 0.
ITEM 1 CLOSED. Canonical stack: tahdhib_merged_v44e_clean.jsonl,
fit_pass1_ent8 posteriors/params, pass2_delta_pair_ent6,
pass2_bt_ent8, layer3_edges_ent7.

## Round 68 — Item 2: mutaba'at fusion BUILT and measured (2026-11-15)
Gemini adjudication (round 68): DAG fusion ratified; collector-side
collapse required (same shaykh = one node — satisfied by construction
+ identical-chain dedupe); partial chains excluded unless the bound
Companion-side suffix covers >=50% (implemented as bound_suffix rule).
ENGINE: six_books_fusion.py — all chains per unit kept (hawala
splits), Viterbi binder, hop machinery mirrored from score_chain on
the NEW stack (v44e_clean, ent8 posteriors, ent6 delta, layer3
ent7). Fused score = EXACT network reliability of the unit DAG
(edge w = plink * F_student * TH_student) via recursive edge
conditioning with series/parallel/component reductions; DP
combination as budget fallback. Two bugs caught by the identity
check and fixed: (1) reliability base-case order (contracted
source==terminal must return 1 before the empty-graph 0);
(2) degenerate chains whose mentions all bind to one entity now
excluded (were scoring 0.0; 8 units).
IDENTITY: fused == single EXACTLY for all single-chain units with
distinct entities. All 1,063 apparent violations traced to repeated
entities in a chain: the DAG counts a repeated narrator's fidelity
ONCE (one random quantity), the product counts it per appearance —
fused > single in 1,055, i.e. the product was double-penalizing.
WITHIN-UNIT results (32,569 units; 23,636 scored): multi-chain
units are rare outside Muslim (Muslim 178, Bukhari 24, Nasa'i 3,
Tirmidhi 1, Abu Dawud/Ibn Majah 0) — the Sunan carry their parallel
chains ACROSS units, not inside them. Among 197 multi units:
median gain +0.073, max +0.579. Fused p50: Bukhari 0.260, Muslim
0.421, Abu Dawud 0.209, Tirmidhi 0.198, Nasa'i 0.160, Ibn Majah
0.198.
CROSS-UNIT (the substantive fusion): cluster_matn.py groups units
by Companion anchor + matn token Jaccard >= 0.55 (high precision,
conservative recall): 1,674 multi-unit clusters, 3,884 units, 36
spanning Bukhari+Muslim. cluster_fuse.py pools chains per cluster:
1,112 clusters fused; median gain over best single chain +0.073,
mean +0.091, zero-gain share 0.23.
SANITY CHECKS (Gemini's three): (1) Common-link bound — the one
cluster whose 2 chains BOTH pass through Mubarak ibn Fadala
(entity 9467): gain EXACTLY 0.000 (fused 0.146 = single 0.146);
5 clusters with only some chains through him gain median +0.075
from the independent chains only. (2) Muttafaq: 34 Bukhari+Muslim
clusters, fused median 0.44 vs 0.348 for all clusters — shifted
up as predicted, not pinned at the ceiling (reported as-is).
(3) Muslim median gain: +0.073 among its multi-chain units, the
largest of any book, as predicted.
ITEM 2 CLOSED at this scope. Known limits: cluster recall is
conservative (wording variants below Jaccard 0.55 and units whose
chains never bound to a Companion are unclustered); the classical
muttafaq count is far larger than 36 — precision was chosen over
recall. Cluster-level scores: six_books_cluster_scores.json;
per-unit fused: six_books_fused.json (with bound chains).
CORRECTION (same evening): the degenerate-chain fix removed 214
units whose only chains collapse to a single entity — they had
been scored a spurious 0.0. Clean counts: 23,422 units scored;
Muslim 3,428 scored / 175 multi / fused p50 0.440 (the 0.421
median was dragged down by ~187 spurious zeros). Identity check
on the clean artifact: 0 violations among distinct-entity
single-chain units. Multi-chain median gain +0.073 stands;
cluster fusion (run with the fixed engine) stands as logged.

## Round 70 — Item 3: blind validation vs Tirmidhi's grades (2026-11-15)
Labels: «هذا حديث X» extracted per unit (tirmidhi_grades.py) —
2,744 graded units; ordinal scale per Gemini's round-69 final
table (his prose said حسن صحيح غريب "keep at 4", his final table
says 3; table used, sensitivity computed both ways: rho moves
0.077 -> 0.081, immaterial).
RESULT (tirmidhi_validate.py, n=2,029 graded+scored units):
Spearman grade vs unit fused score rho = 0.077 (p=5e-4); vs best
single chain 0.074. Per-grade fused medians ARE monotone:
grade 0: 0.169, 1: 0.168, 2: 0.188, 3: 0.190, 4: 0.206, 5: 0.223
— correct ordering, small separation, wide overlap.
Cluster-fused variant (n=103 graded units in fused clusters):
rho = 0.171 vs 0.090 for the cluster's best single chain —
fusion doubles it on a small subset; suggestive, not conclusive.
READ, stated plainly: as a blind external check this is WEAK —
far below the Taqrib narrator validation (0.508). Causes, in
likely order: (1) his grades fold in matn and attestation
breadth; the unit score is isnad-only (the cluster variant,
which adds breadth, does better); (2) غريب is often descriptive
(single-chain), and a single strong chain scores well with us;
(3) the negative tail is nearly empty in the «هذا حديث» form
(grade 0: n=8) — his critical judgments live in commentary
phrases (لا نعرفه إلا من هذا الوجه، ليس إسناده بالقوي، غير
محفوظ، فيه اضطراب — ~130 extracted but unmapped).
ITEM 3 CLOSED with the weak result on record. Proposed Item 3b
(sent to Gemini for adjudication, fishing risk named): map the
commentary phrases as labels too and rerun — legitimate label
extraction or post-hoc rescue? His call.

## Round 71 — Item 3b REFUSED by Gemini; Item 3 stands (2026-11-15)
Gemini refused the commentary-phrase label expansion on two
grounds, both accepted: (1) terminal grades are deliberate
categorical verdicts; commentary phrases are forensic reasoning —
mapping them onto the same ordinal scale conflates verdict with
diagnosis; (2) expanding labels after seeing rho=0.077 is
post-hoc tuning, and the weak correlation is itself an authentic
finding: Tirmidhi's grade is a multi-dimensional composite
(isnad + breadth + shudhudh), the engine is a pure isnad-fidelity
score; the cluster-fused subset doubling (0.171 vs 0.090) is the
evidence that breadth is the missing dimension. Item 3 CLOSED.

## Round 72 — Item 4: al-Kamil wave 2 extracted; merge yield link-bound (2026-11-15)
kamil_extract2.py: backward attribution (nearest attribution by
END position within 140 chars; قال X / سمعت X يقول / X قال /
عن X قال / سئل X / قال الشيخ = Ibn Adi's own voice / قال أبو أحمد)
+ subject guards (colon-name, قال-name, proximity name+بن) +
substring/polarity fixes found by three audit rounds (ليس بثقه
and لا يكتب حديثه as own phrases; مجهول not before ين; لين word
boundaries — 399 substring traps rejected; وثقه verb-form guard).
Yield: 503 new verdicts over 395 entries (Ibn Adi 179, Bukhari
151, Nasa'i 92, Ahmad 55, Ibn al-Madini 18...), ~90% precision in
position-exact audits; residual class: nested audition chains
occasionally mis-credit (1 known case: الحكم بن ظهير's كذاب is
Ibn Ma'in's via Abu Dawud, credited to al-Nasa'i).
MERGE REALITY: only entries in the strict link set can merge —
+25 groups / 22 entities, 5 duplicates absorbed (v45e_clean).
The other ~478 verdicts sit on unlinked Kamil entries (weak-tail
narrators outside the Tahdhib backbone) — extracted and stored
in kamil_verdicts2.jsonl, awaiting any future entity-resolution
wave, same status as the Lisan residue. Item 4's extraction goal
is met; its ceiling was set by Item 1's linking discipline.

## Round 73 — Item 5: stub prior + two binder fixes; coverage 71.9% → 84.3% (2026-11-15)
Stub hard-exclusion replaced by a −1.2 emission prior. First run:
scored units 23,422 → 25,795 — BUT the magnet audit caught stub
5654 as bottleneck in 84 Muslim units. Diagnosis (two layers):
(1) تمييز stub headers embed «يروي عن: سليمان الأعمش» BEFORE the
first comma, polluting the stub's core tokens with other men's
names; (2) the real al-A'mash (2282) carries «الأعمش» AFTER his
first comma, so core-only candidate indexing never offered him
for bare-laqab mentions — the polluted stub won by default.
Fixes: header truncation at روي/يروي عن clauses; candidate
generation over the FULL header (core subset +0.5, full-only
+0.25). Final run: scored 27,445/32,569 (84.3%) — Bukhari 6,262,
Muslim 3,975, Abu Dawud 4,364, Tirmidhi 3,844, Nasa'i 5,069, Ibn
Majah 3,931. Stub-5654 bottlenecks: 0 in all six books; top
bottlenecks all genuine hubs. Cluster fusion on the new chains:
1,131 clusters fused, median gain +0.077, zero-gain share 0.17,
muttafaq median 0.464.
RESIDUAL (drives Item 6's redesign): Abu Mu'awiya's graph record
(55 teachers) does NOT contain al-A'mash, and al-A'mash's (85)
does not contain Abu Salih — graph_rebuild5's binder had the
same core-only indexing, so the GRAPH itself has laqab-shaped
holes. One Muslim chain still lands «الأعمش» on a polluted stub
(6696, whose header contains «روى حديثه سليمان الأعمش») because
both true transitions are missing. Item 6 = rebuild graph
binding with full-header indexing + the truncation guards.

## Round 74 — Item 6: graph completion wave measured and REJECTED; graph_e3 stands (2026-11-15)
CORRECTION to round 73: the entity I called "Abu Mu'awiya" in the
Muslim-unit-7 debug (5414) is Marwan ibn Mu'awiya al-Fazari; Abu
Mu'awiya Muhammad ibn Khazim is entity 9362. The binder's choice
of Marwan for Muslim's «أبو معاوية» mention is itself a probable
mis-binding. All round-74 checks used hand-verified entity IDs.
DECOMPOSITION of the 1,756 zero-edge-with-stored-lists records:
only 75 had extracted-but-unbound names; 1,681 had NO extracted
names. Re-extraction (relaxed zone guard) over the 2,554
span-located zero-name rows yielded names for just 24 — the rest
genuinely have list-free short entries in Tahdhib. The zero-edge
population is mostly the book's long tail, not an indexing bug.
THREE APPROACHES, ALL MEASURED, ALL REJECTED on precision:
(1) Full rebuild with full-header index (graph_e4): zero-edge
rose to 1,841; Qatada lost Hisham/Sa'id student edges (argmax
drift on existing names). (2) Additions-only re-bind of all
140,570 stored names (graph_e5): +21,333 edges at ~60% audited
precision — fragment/empty-header entities act as attractors;
critics' names inside entries bind as teachers. (3) Zero-name
re-extraction: 166 edges at ~50-60% precision, incl. one phrase
bound as a person. Project doctrine (identity > metrics) says
none of these may touch the canonical graph.
ACCEPTANCE TESTS adjudicated: 1a (Abu Mu'awiya -> al-A'mash)
PASSES under the patch binder — the name «سليمان الاعمش» IS in
his list and the fixed binder finds it (score 1.65); blockers
were a punctuation token («الاعمش.») and index signpost entries
(2294-2296) eating the margin. 1b (al-A'mash -> Abu Salih)
BLOCKED by a kunya inversion: the list writes «ذكوان بن ابي
صالح» — Abu Salih's own sons (Salih b. Abi Salih, Abd Allah b.
Abi Salih) outscore Dhakwan himself; the margin rule correctly
refused to guess. TEST 2 (Gemini's Qatada reciprocity) rests on
a false premise: NONE of Hisham/Sa'id/Shu'ba's own extracted
teacher lists name Qatada (Sa'id's extraction is empty; Shu'ba's
139-name list omits him) — Tahdhib's lists are asymmetric
(~5% reciprocity, round 47); the edges exist only from Qatada's
side, as the book gives them. TEST 3 (<100 zero-edge) is
unreachable: most zero-edge entries have no lists to recover.
ITEM 6 CLOSED with graph_e3 canonical and the gap characterized.
Side yield kept: the punctuation-token fix and pointer-entry
exclusion now live in the Six-Books binder (fusion), where
Viterbi context disciplines them — coverage there is round 73's
84.3%.

## Round 75 — Item 7: watch-item adjudication; a graph-space magnet found and repaired (2026-11-15)
Gemini ratified Item 6's closure (Argon High, first relay round on the new model) and proposed three targeted tests; all three were run, and the adjudication found more than the queue suspected.
**Suspect 1 — "Muhammad ibn Abi Bakr" (4784), Ibn Majah bottleneck ×691: MAGNET, fixed.** Sampling showed every flagged unit's isnad actually opens «ابو بكر بن ابي شيبه» — Abu Bakr ibn Abi Shayba (3537), Ibn Majah's #1 shaykh. The nephew's core «محمد بن ابي بكر بن ابي شيبه» contains the uncle's kunya-name as a token subset and won the emission (1.5 vs ~0.92). Fix: a **kunya rule** in the Six-Books binder — kunya-headed mentions (ابو/ام …) get +0.8 when the candidate's full header records that exact kunya as its own, −0.8 otherwise. Result: 4784 bottlenecks 691 → **0 in all six books**; 3537 bottlenecks Ibn Majah 1 → **437** (e3 stack) / **477** (final e6 stack). Gemini's Test-3 hypothesis (the Abu Bakr ibn Abi Shayba mechanism, position-0 concentration) was substantively correct; his عبد/عبيد-collision hypothesis for suspect 2 was measured and is NOT the mechanism (the عبد-merge lives in link_strict, not in these binders).
**Suspect 2 — Ubayd Allah ibn Abi Bakr ibn Anas (3595): a GRAPH-space magnet, repaired surgically.** Gemini asked for his Bukhari mention strings; the tabulation exposed the real disease: mentions «مالك» and «انس» were binding to him in the Six-Books binder because his graph degree read **295** (stored counts: 3 teachers / 19 students). Root cause: graph_rebuild5's binder scores token SETS, order-blind — 3595's nasab «…بن انس بن مالك» contains the tokens of both «انس بن مالك» (his grandfather, the Companion) and «مالك بن انس» (the Imam, reversed), and the era term systematically favored him over the Companion for later owners. **293 entities listed him as teacher** (their stored names read «مالك بن انس» / «انس بن مالك»). His inflated degree poisoned Layer-3 adjacency and the binder's fame prior. Repair (graph_patch3.py): per-name moves ONLY where the order-aware binder (contiguous +1.0, head +0.7) binds a name to a HEAD-matching entity while the stored edge's entity token-contains the name without head-matching it; dangling fragment names excluded; audited sample ~11/12 correct (vs ~60% for the contiguous variant, rejected, and 11,430 unaudited moves from the first attempt, rejected). Applied: 8,093 proposals → 7,837 removals / 6,933 additions → **graph_e6.jsonl**; 3595 as teacher 293 → **98** (genuine students + residual bind3 preferences, reported plainly); Layer 3 rebuilt (ent8: 116,448 edges; sama clamps 151/70). **Benchmarks byte-identical: Mode A Top-1 0.29 / Top-2 0.72 / category 0.45; Mode B 0.67** — adopted under the identity-over-metrics doctrine. Bukhari's first wahy isnad (unit ٢) now binds [Abd Allah ibn Yusuf, **Malik ibn Anas 9459**, Hisham ibn Urwa, Urwa] end-to-end correctly. An order-bonus variant inside the Six-Books binder was built and REJECTED (it fought the kunya rule, collapsed 3537's bottlenecks to 2, and broke the Mubarak common-link invariant); the bonuses live only in the graph patch. The fusion binder also now loads v45e rows (it had silently kept v44e — indices identical, hygiene fixed).
**Suspect 3 — «أبو عبد الله، مولى…» kunya-chapter stubs (entities 6985–6989, 8084): real but minor.** ~90 bindings across the six books, mostly mangled terminal mentions (extraction fragments); no longer top bottlenecks on the current stack. Accepted as residual; Gemini's core-coverage-bias mechanism is confirmed in miniature (the stubs' whole core is the kunya) but the scale is two orders below the queue's ×132/×97, which came from the superseded round-62 binder.
**Final round-75 stack:** dataset v45e_clean; **graph_e6 (CANONICAL, replaces graph_e3)**; Layer 3 ent8; posteriors ent8/ent9 unchanged; Δ ent6; BT ent8; sama_e4. Six-Books fusion (six_books_fusion3.py = kunya rule + e6/ent8): **27,311 units scored (83.9%)**; clusters 1,598 multi-unit / 1,164 fused, median gain +0.082, muttafaq median **0.521** (best recorded). Superseded artifacts kept: six_books_fused_e3stack.json, six_books_fused_kunya_prefix.json, six_books_fused_orderbonus.json (rejected run). ITEM 7 CLOSED.

## Round 76 — Item 8: Stage-2 pass over the 151 recovered + 133 repaired rows; TWO latent bugs found and fixed (2026-11-15)
Gemini's four Item-8 constraints (hard eviction on hosts, reverse cross-book dedup, channel routing + guards, acceptance gates) were adopted; the merge target is v46e_clean (his text said v44e/v45e, superseded by the current canonical numbering).
**The pass itself.** The 284 entries were re-sliced from the book text by swallow_repair's method and re-run through Stage 1: **651 residue segments** (157 entries) that Stage 1 could not resolve — 593 "no lexicon phrase", 43 attribution failures, 15 blacklist-filtered. All 651 were classified under the Stage-2 contract (three parallel classifiers, every verdict spot-checked for phrase-substring and target correctness): **160 SCOPED_VERDICT (148 with critic), 58 COMPARATIVE_RANK, 24 LINK_ATTESTATION, 3 DOCTRINAL_AFFILIATION, 406 BIOGRAPHICAL_NOISE.** Review drops (13): nine Ibn Hibban Thiqat LISTINGS (the locked split: a listing is not a verdict), idx75 (Ahmad's "your hadiths from Ibn Lahi'a are sound" is scoped to the STUDENT Qutayba — as a global it would invert Ahmad's known position), idx41 (al-Mizzi's own aside misattributed to a transmitter), idx191 (the verdict targets Abu al-Zinad, inside his son's entry), idx644 (the classifier's own scope tag named another target). A first merge used token-overlap critic canonicalization and produced garbage mappings (شريك → an unrelated Abd Allah) — caught in audit, replaced with an explicit one-entry table (الفلاس → عمرو بن علي); the other six new critics are genuinely new sensors (Ayyub al-Sakhtiyani, Sharik, al-Nadr ibn Abd al-Jabbar, Qutayba, al-Bajda'i, the joint al-Thawri+Hashim). Merged into **v46e_clean: 20,522 → 20,624 groups** (102 new + 11 pooled into existing), 58 comparatives and 24 sama notes appended, 3 doctrinal segments quarantined to a side file. Richest single catch: Ibn Lahi'a's entry yielded Qattan's «لا يراه شيئا», Ibn Mahdi's «لا أحمل عنه قليلا ولا كثيرا», Ahmad's two ضبط praises, and Ibn Wahb's «الصادق البار». Only 16 of the 113 touched groups were GRM-eligible — most recovered phrases are idiomatic («الميزان», «حاطب ليل», «ملي عن ملي») and sit as documented observations. v46e refit: Spearman **0.509/0.593** (held), Sufyan Δ_mem **−0.678** (held), BT coverage identical (1,861 / 87 hubs), Mode A Top-2 **0.73** (up from 0.72), Mode B 0.67 (in band). All four of Gemini's gates passed on v46e.
**Discovery 1 — the obs-reduction gap (the round's real yield).** Checking Gemini's Ata gate exposed it: Ata ibn Abi Rabah (entity 9811) held 4 groups with phrases ثقة / حجة / لا بأس به yet the fit saw him as listing-only with n_obs = 0 — his groups' obs_2d was [None, None]. The repair-path rows (swallow repair AND the round-21 missing-number sweep) were built by pool() WITHOUT the round-23 reduce chain, and the entity projection carried the unreduced groups forward. Corpus-wide: **277 entities / 704 groups** carried lexicon-mappable phrases the fit could not see; **133 entities were fully fit-invisible** (197 of the 277 entities are Item-8 rows; 80 more sit outside the item's scope — same disease). Fix (item8_reduce_fix.py): run the reduce chain over every [None, None] group → **597 groups newly reduced** → **v47e_clean**. Refit (ent11): Spearman overall **0.520** (up from 0.509; n 3,082 → 3,118), n≥3 **0.584** (down 0.009 on 25 newly-visible entrants), Subset-B contrast IMPROVED (matched gap 0.143 → 0.252: A tightened 0.757 → 0.648 while listing-only B held at 0.900 — the design working). **Ata is now visible: n_obs 0 → 3, mem_mean 0.467, mem_sd 0.90 → 0.33** (his hon axis stays thin — his verdicts are memory-axis verdicts). Sufyan Δ_mem **−0.864** (strengthened from −0.676; the direction and detection hold — the pair penalty now expresses against better-estimated globals). Mode A improved on every measure: **Top-1 0.31, Top-2 0.74, category 0.45.** **Mode B dipped to 57/89 = 0.64** — case-level diagnosis of the 3 flips: NONE traces to a wrong datum. Case 218 is a pure-wahm configuration (al-Zuhri's global score rose on newly-visible verdicts, so the engine backs him against Abu Hatim's case-specific ruling — the known structural limit, strengthened signal and all). Cases 191 and 1448 are thin-evidence challengers (n_obs 1 and 6) whose posteriors moved with the global refit's critic parameters (Ibrahim ibn Aqil mem 0.265 → 0.806 on ONE observation; al-Nu'man ibn Rashid −1.852 → −1.348 on unchanged groups). ADOPTED v47e under the identity-over-metrics doctrine (rounds 57/65/74/75): the dataset is more correct on every audited dimension; the Mode B band exception is put to Gemini for adjudication with this diagnosis in hand.
**Discovery 2 — the Six-Books fusion read posteriors POSITIONALLY.** six_books_fusion*.py loaded the Pass-1 posteriors as {i: record for i, record in enumerate(...)} — but the posteriors file is keyed by entry|header and contains only fitted entities (5,408 of 9,823). Every other consumer (Layer 3, both benchmark scorers) aligns by key; the fusion alone did not. Consequences in the fusion's hop_params: for student indices ≥ 5,408 with a Layer-3 edge, the edge's correct fidelity was overwritten by the footprint heuristic; for non-edge hops at indices < 5,408, a WRONG narrator's mem_mean fed the fidelity. Layer-3 edge fidelities themselves are key-aligned and were never corrupted; the benchmarks never touched the fusion's post dict. The round-73/75 fusion reruns (soft-stub and kunya-rule numbers) were computed under this bug; whether round 68's original run was (it may have read an earlier, positional posteriors file) cannot be established retroactively and is not claimed either way. **Fix (six_books_fusion4.py): key-based alignment + the full v47e stack** (v47e rows, ent11 posteriors, Δ ent8, BT ent10, Layer 3 ent9, graph_e6). Rerun: **27,311 units scored (83.9%) — identical coverage**; per-book fused medians all rose modestly (Bukhari 0.236 → **0.248**, Muslim 0.414 → **0.444**, Abu Dawud 0.199 → **0.215**, Tirmidhi 0.188 → **0.192**, Nasa'i 0.152 → **0.168**, Ibn Majah 0.195 → **0.200**). Cluster layer at printed precision unchanged (1,164 fused, median gain +0.082, muttafaq median 0.521, Mubarak all-chains clusters 0 in the artifact — the round-68 exact-bound check stands on its own run).
**Canonical stack after round 76:** dataset **v47e_clean** (9,823 entities, 20,624 groups + 597 reductions); graph_e6; Layer 3 **ent9** (116,448 edges, clamps 151/70); posteriors **ent11** (0.520/0.584); Δ **ent8** (220 records, Sufyan −0.864); BT **ent10** (1,861 / 87 hubs); fusion **six_books_fused_v47.json** via six_books_fusion4.py; clusters six_books_cluster_scores_v47.json. Residuals: 20 of the 284 recovered rows never mapped to entities (their Stage-1 content lives wherever projection put it); 25 classified records on unmapped rows unmerged; 12 critic-less verdicts recorded but inert. ITEM 8 CLOSED, subject to Gemini's ruling on the Mode B band exception.
**Round 76 postscript — Gemini's rulings and his two required verifications (same day).** Gemini (Argon High) RATIFIED the v47e adoption and waived the Mode B floor for this transition, on the diagnosis as presented. Before locking fusion4 he required two checks; both are now run. (1) **Bottleneck re-log (six_books_fused_v47.json): clean.** Top bottlenecks per book are the collectors' genuine first-tier shaykhs (Bukhari: Abd Allah ibn Yusuf 319, Musaddad 282, Qutayba 264; Muslim: Ibn Uyayna 204; Abu Dawud: Musaddad 352; Tirmidhi: Qutayba 458, Ibn Bashshar 370; Nasa'i: Qutayba 554; Ibn Majah: Abu Bakr ibn Abi Shayba (3537) 476 — the kunya rule holding). Mubarak ibn Fadala in Tirmidhi: 130 bottlenecks, identical to the misaligned run; bottleneck identities at the top of the table barely moved (3537: 477 → 476). One pre-existing residual surfaced, NOT a new magnet: entity 6777, a cross-reference fragment row for Abu Bakr ibn Abi Shayba, holds another 254 Ibn Majah bottlenecks in BOTH runs — the same man's count is split across a duplicate fragment row; logged as an entity-resolution cleanup candidate. No newly exposed high-index magnets. (2) **Item-3 Tirmidhi ρ recomputed on key-aligned scores (script, labels and mapping unchanged): ρ_fused = 0.061 (n=2,396, p=0.003); ρ_single = 0.081** — slightly below the corrupted run's 0.077 and, on this artifact, the single-chain score edges out the fused. Per-grade medians remain broadly increasing (0.111 → 0.203 at grade 4). The Item-3 conclusion stands unchanged: the blind validation against Tirmidhi's composite grades is weak. Repo TIRMIDHI_VALIDATION.md updated with the corrected figure. One Gemini misstatement logged: he put the per-book median shifts at "+0.003 to +0.013"; the measured range is +0.004 to +0.030 (Muslim +0.030). His Item-9 constraints are recorded for the next round: extract the 5 tadlis tiers directly from Ibn Hajar's chapter headers (Tabaqat overrides heuristic tiers), enforce the classical threshold in scoring (tiers 1–2 negligible unattested-sama' penalty; tiers 3–5 graduated penalty unless a positive sama' clamp), strict linker with manual audit of every unmatched or 2-token link. ITEM 8 FULLY CLOSED.

## Round 77 — Item 9: Tadlis completion (Tabaqat al-Mudallisin ingested directly) (2026-11-15)
Gemini's constraints (round 76): tiers from Ibn Hajar's five chapter headers, Tabaqat overrides heuristic tiers, classical threshold in scoring, strict linking with manual audit of every unmatched/2-token link. The book (Shamela 1087, تعريف أهل التقديس, 69 pp.) was downloaded from the project's own Drive library. Extraction (tadlis_extract.py): the five maratib sections split cleanly and the numbered sequence 1–152 is COMPLETE, with per-tier counts exactly matching Ibn Hajar's stated عدتهم (33/33/50/12/24). Heads were extracted with a stopword cutter and hand-checked. LINKING WAS DONE AS A FULL MANUAL AUDIT: candidate generation proposed top-5 entities per head (token overlap + chain prefix over v47e headers); every one of the 152 was adjudicated by hand against the entity headers, with targeted searches (name variants, entry-number zones, laqab indexes) for the ~25 the candidates missed. Two mechanical linkers were tried first and both failed audit — one inflated prefix scores by counting بن tokens (linked Abu Nu'aym al-Asbahani to al-Ijli), the other starved on laqab-bearing heads — which is itself the round's methodological note: at n=152, audited manual linking beats both. RESULT: 121 of 152 linked (t1 26/33, t2 30/33, t3 39/50, t4 10/12, t5 16/24); 26 have no Tahdhib entry at all (later compilers and critics — Abu Nu'aym, al-Daraqutni, al-Marzabani, Ibn Musaddi, al-Baghandi, al-Haytham ibn Adi — plus minor figures); **5 are confirmed backbone gaps (NO_ENTITY): Ayyub al-Sakhtiyani (t1, his entry is glued across the entity-615/616 blob boundary — entity 615's header ends mid-name «- ع: أيوب بن ا...»), Jubayr ibn Nufayr (t2), Yazid ibn Abi Ziyad (t3, entry 7061 absent corpus-wide), Muhammad ibn al-Musaffa (t3), and Hajjaj ibn Artah (t4, entry 1117 absent from the Hajjaj block)**. These five join the bleed/missing backlog by name; no tier was attached to any host blob. Spot-checks against classical placements all pass (Qatada 3, Ibn Jurayj 3, Ibn Ishaq 4, Baqiyya 4, al-Walid ibn Muslim 4, Ibn Lahi'a 5, Jabir al-Ju'fi 5, al-Thawri 2, Ibn Uyayna 2, Malik 1, al-Bukhari 1, Muslim 1). TABLE: tadlis_tiers_e3.json — Tabaqat tier wins on conflict; the 65 heuristic-only entities (in e2 but absent from the Tabaqat) are carried flagged source='heuristic' pending adjudication. **14 tier overrides**, the notable ones: al-A'mash 3→2, Sa'id ibn Abi Aruba 4→2, Hisham ibn Urwa 2→1, al-Hasan al-Basri 3→2 (Ibn Hajar is systematically gentler on the early masters than the Tahdhib-prose heuristic was); Habib ibn Abi Thabit 2→3, Humayd al-Tawil 2→3, Marwan ibn Mu'awiya 2→3, Abbad ibn Mansur 3→4, Abu Sa'd al-Baqqal 4→5. REWIRING (ladders deliberately UNCHANGED to isolate the tier-correction effect): Layer 3 rebuilt as ent10 with p_mode consulting e3 first; both 'Ilal scorers (ent13) consult e3 first (Mode A's stopgap substring table no longer overrides — its A'mash 3 / Hasan 3 entries are superseded by e3's 2/2); the fusion reads e3 (six_books_fusion5.py). Benchmarks on the e3 stack: Mode A Top-1 0.31 / Top-2 0.75 / category 0.45 (Top-2 +0.01 vs ent12, rest identical); Mode B 57/89 = 0.64 (unchanged). Fusion effect: [PENDING fusion5 run — appended below].
**Round 77 completion — fusion on the e3 stack (six_books_fusion5.py → six_books_fused_v48.json).** Coverage identical: 27,311 units scored (83.9%). Fused medians vs fusion4 (v47): Bukhari 0.248 → 0.245, Muslim 0.444 → 0.444, Abu Dawud 0.215 → 0.210, Tirmidhi 0.192 → 0.190, Nasa'i 0.168 → 0.165, Ibn Majah 0.200 → 0.198 — a small uniform dip (≤0.005), direction explained by the corrections cutting both ways through the steeper Layer-3 ladder (softenings: A'mash 3→2, Ibn Abi Aruba 4→2; hardenings: Habib ibn Abi Thabit, Humayd al-Tawil, Marwan ibn Mu'awiya 2→3, Abbad ibn Mansur 3→4, al-Baqqal 4→5). Canonical tadlis source is now tadlis_tiers_e3.json (flat form: tadlis_tiers_e3_flat.json, 186 entities = 121 Tabaqat + 65 heuristic-flagged); Layer 3 canonical is layer3_edges_ent10.jsonl; fusion canonical is six_books_fused_v48.json via six_books_fusion5.py. Two questions go to Gemini with this round: (1) keep or drop the 65 heuristic-only tiers; (2) ladder harmonization — his round-76 threshold (tiers 1–2 negligible) vs the current ladders (fusion t2 0.82 / t1 0.88; Layer 3 t2 0.75). ITEM 9 CLOSED subject to those rulings.
**Round 77 Gemini rulings + Item 9b (2026-11-15, Argon High).** RULING 1: keep the 65 heuristic entities, provenance-flagged, with a guardrail — cap heuristic tiers at 3 unless the underlying quote explicitly specifies severe/weak-only concealment (his premise that the heuristic "systematically over-penalized by 1–2 tiers" is measured-mixed: of the 14 conflicts, 6 were heuristic-harsher, 8 heuristic-gentler; the cap stands on provenance caution, not on a systematic bias — noted for the record). Cap applied via the Taqrib grade text: 11 entities capped 4→3; 1 kept at 4 (entity 5525, «صدوق كثير التدليس والإرسال» — explicit severe marker). The cap audit also exposed 4 scan false positives now sitting at tier 3, flagged to Gemini for a removal ruling: entity 7729 (a laqab-index blob row carrying Baqiyya's tier), 6600 (a kunya cross-ref row for al-Walid ibn Muslim), 6160 (al-Walid ibn Muslim ibn Shihab al-Anbari, a thiqa hit by name collision with the famous mudallis), 398 (Ishaq ibn Yasar, grade ثقة). RULING 2 (Item 9b): do NOT raise the fusion ladder above no_tier — that would invert monotonicity (a listed tier-1 mudallis would transmit better than a never-accused narrator); instead align Layer 3 to the fusion baseline: t1 0.97→0.88, t2 0.75→0.85 (his −ln(0.75) = 0.29-nat figure checks out). Executed: layer3_edges_ent11 (aligned ladder, capped e3), scorers ent14 (p_mode aligned identically), benchmarks BYTE-STABLE: Mode A 0.31/0.75/0.45, Mode B 57/89 = 0.64 — the keep-condition (holds or improves, no invariant broken) is met on the hold side. Fusion6 on ent11 (six_books_fused_v49.json): coverage identical (27,311 units, 83.9%); per-book medians IDENTICAL at printed precision to fusion5 (Bukhari 0.245, Muslim 0.444, Abu Dawud 0.210, Tirmidhi 0.190, Nasa'i 0.165, Ibn Majah 0.198) — the tier-2 Layer-3 alignment moves individual edges but not the median unit. ITEM 9b KEPT under Gemini's condition (holds, no invariant broken). FINAL ISNAD STACK LOCKED: dataset v47e_clean; graph_e6; Layer 3 layer3_edges_ent11.jsonl; tadlis tadlis_tiers_e3.json (capped); posteriors ent11; Δ ent8; BT ent10; fusion six_books_fused_v49.json. ITEM 9 CLOSED. Gemini also endorsed parking the 5 backbone gaps by name, noting 3 of 5 (Hajjaj ibn Artah t4, Yazid ibn Abi Ziyad t3, Ibn al-Musaffa t3) are high-frequency Sunan narrators and al-Sakhtiyani a major hub — first in line for any future surgical span split.
**Round 78 — Gemini adjudications + purge executed (2026-11-15, Argon High).** (1) Ruling-1 premise correction accepted by Gemini (measured-mixed; cap stands on provenance). (2) Four removals APPROVED and executed: entities 7729, 6600, 6160, 398 purged from tadlis_tiers_e3.json (186 → 182). Diff check per his instruction: Layer 3 ent11 has ZERO edges incident to any removed entity (no Layer-3 change); the fusion artifact v49, however, has two units with a removed entity in a bound chain — Muslim num ٤٣ (one of several same-numbered units; chain [7013, 6160, 1393], fused 0.7867 — the thiqa namesake al-Walid ibn Muslim al-Anbari mid-chain, his false tier-3 factor potentially depressing the unit) and Nasa'i num ٤٧٥. Corrected rerun six_books_fusion7.py → six_books_fused_v50.json launched; exact per-unit deltas to be diffed against v49 on completion. (3) ITEM 10 ARCHITECTURE ADJUDICATED: scope widened — unclustered units count as singleton clusters (matn anomalies concentrate in gharib Sunan material); matn influence STRICTLY ASYMMETRIC — ln LR_matn ∈ [−2.0, 0.0] nats, per-detector floor −1.0, matn may only condemn, never rescue; combined only at presentation via logit addition. Qur'an screen = two-stage funnel: deterministic lexical gate (root overlap + negation/quantifier markers) → constrained-LLM jam' filter with 4 classes (DIRECT_CONTRADICTION_NO_JAM emits the only negative LR; takhsis/taqyid, naskh/context, false hit all neutral). Validation protocol: al-Mawdu'at = recall check only (overall + stratified on entries where Ibn al-Jawzi/Ibn al-Qayyim cite matn cues explicitly); muttafaq-'alayh clusters = false-positive gate, FPR ≤ 2.0% required before thresholds lock; precision on a stratified hand-audited sample of flagged units. Ibn al-Jawzi's al-Mawdu'at located in the project library (Shamela 826, 1,008 pages) and downloaded (mawduat_ibn_jawzi_raw.txt, 3.6 MB).
**Item 10 build progress (2026-11-15 late).** Matn extraction (matn_extract.py): 31,063 units, 30,064 eligible (matn ≥10 chars + isnad present in body). Detectors iterated v1→v3 under the round-78 protocol (hand-audit of ALL flagged units each version): v1 flagged 159 (anachronism precision ~0 — flags were edition front-matter and commentary bleed: editor muqaddima, sama' certificates, publisher prose; payoff over-fired on attested idioms). v2 (isnad-eligibility + commentary cutters + lexicon cleanup): 32 flags; audit: payoff 3/6 genuine (the الف الف market-dhikr traditions — Tirmidhi 3726, Tirmidhi 3779, Ibn Majah 1569 — textbook al-Manar al-Munif cases), 3 false on the muttafaq 70,000/700,000 hadith (سبعمائه الف is authentic idiom — pattern removed); anachronism 0/28 genuine (commentary strata). v3 (quoted-speech windowing + window cap): 8 flags — payoff 3/3 genuine (precision 100% on flagged sample), anachronism 0/5 (residual strata: al-Bukhari's own travel statement — Baghdad is NOT anachronistic in a d.256 speaker's mouth; publisher prose; sama' certificates; Tirmidhi's appended comment). Muttafaq negative control: FPR 0/92 = 0.000 at every version (gate ≤0.02 PASSED). VERDICT SO FAR: payoff detector validated as high-precision/low-recall; anachronism detector NOT precision-viable on these commented editions without (a) a commentary-stripping pass and (b) speaker-era attribution (a term is anachronistic only relative to the speaker's death). Both fixes named for v4. Remaining Item 10 steps: Qur'an gate Stage A (lexical) + Stage B (LLM jam' filter) on candidates; al-Mawdu'at recall run (book downloaded); presentation combiner (logit + ln LR_matn ∈ [−2, 0]).
**Item 10 build progress, part 2 (2026-11-15 late).** (1) AL-MAWDU'AT RECALL (mawduat_recall.py; book normalized, segmented on حديث في/باب markers, matn = quoted spans): 766 segments with quoted matn; overall detector recall 16/766 = 2.1%; matn-cue stratum (crude verdict-zone marker scan, 22 segments) 1/22 = 4.5%. Harness limits stated: segmentation crude, quote-join sweeps in apparatus, cue stratum unreliable. One clean true positive: the basmala hyperbole («من كتب بسم الله الرحمن الرحيم ولم يعور الهاء… ألف ألف حسنة»). Structural reading: most fabrications are textually mundane — blatant hyperbole/anachronism is a minority genre, so a high-precision/low-recall matn layer is the honest ceiling for deterministic detectors; the layer's flags stay rare by design. (2) COMBINER (round-78 formula, presentation-only): canonical matn_combined.json applies PAYOFF flags only (anachronism flags quarantined as precision-unvalidated): Tirmidhi 3726: 0.213 → 0.091; Tirmidhi 3779: 0.261 → 0.115; Ibn Majah 1569: 0.154 → 0.063 (each −1.0 nat). (3) QUR'AN GATE STAGE A (quran_gate.py; Tanzil Uthmani text downloaded, 6,264 lines): v1 (≥2 shared rare tokens + global polarity mismatch) = 3,937 candidates, sample precision ~1/8; v3 (≥3 shared rare tokens df≤30 + negation windowed within ±6 tokens of a shared token, best verse only) = **249 candidates**; 6-sample audit: all six are genuine Qur'an–hadith topical relationships (specification, quotation, asbab al-nuzul) — a sane funnel for Stage B, whose 4-class jam' filter does the actual contradiction adjudication. NEXT: Stage B classification of the 249 (Stage-2-style subagent shards), anachronism v4 (commentary-strip + speaker-era), Item 10 close-out round with Gemini.
**Round 78 completion — purge diff (six_books_fused_v50.json).** Unit-by-unit diff v49 → v50: exactly ONE unit changed — Nasa'i idx 473 (num ٤٧٥): 0.1079 → 0.1397 (+0.0317), the unit whose chain carried the falsely-flagged al-Walid ibn Muslim al-Anbari on an 'an-type hop. The Muslim ٤٣ unit containing entity 6160 did NOT change (its hop into him is explicit-sama', so no tadlis factor applied in either run — consistent with the Layer-3 finding of zero incident edges). Coverage identical (27,311 units, 83.9%); per-book medians identical at printed precision. CANONICAL fusion artifact is now six_books_fused_v50.json; the tadlis purge's total corpus footprint was one unit, +0.032, now corrected. Isnad stack FINAL: v47e_clean; graph_e6; Layer 3 ent11; tadlis_tiers_e3 (182 entities, capped); posteriors ent11; Δ ent8; BT ent10; fusion v50.
**Round 79 — ITEM 10 COMPLETE; THE ROUND-64 QUEUE IS FINISHED (2026-11-16).** Qur'an screen Stage B: all 249 gate candidates classified under the 4-class contract (three parallel classifiers, coverage and key alignment verified programmatically): ABROGATION_OR_CONTEXT 113, FALSE_LEXICAL_HIT 85, SPECIFICATION_OR_QUALIFICATION 51, **DIRECT_CONTRADICTION_NO_JAM 0**. The Qur'an detector therefore emits no penalties on the Six Books corpus — a reconciliation-first null, recorded with its two limits: (a) the contract prefers jam' unless a contradiction is unmistakable (by design), (b) Stage A only surfaces pairs sharing ≥3 rare tokens, so a contradiction phrased in common vocabulary would not be gated. Anachronism v4: quote-span guard kills 3 of the 5 residual flags (Bukhari 118, Abu Dawud 97, Tirmidhi 882); the companion-anchor guard does NOT discriminate (front-matter pseudo-units carry bound chains from quoted muqaddima isnads); 2 survive both guards (Bukhari 12 — al-Bukhari's own travel statement; Bukhari 140 — the Yunini sama' certificate), both manually adjudicated as edition strata, not matn. The discriminating fix is speaker-era attribution (a term is anachronistic only relative to the matn speaker's death), specified but not built. FINAL ANACHRONISM STATE: armed but silent — zero validated penalties on this corpus. ITEM 10 DELIVERABLES: matn extraction (30,064 eligible units); payoff detector (precision 3/3 audited, 3 canonical flags, combined scores in matn_combined.json); Qur'an funnel (3,937 → 249 → 0 contradictions); al-Mawdu'at recall 2.1% (structural: most fabrications are textually mundane); combiner live (presentation-only, one-sided, floor −2.0). THE ENGINE IS COMPLETE against the round-64 queue: isnad stack locked (v47e/graph_e6/Layer-3 ent11/tadlis e3-182/fusion v50), matn layer firewalled on top.
**Round 79 Gemini reply — ITEM 10 RATIFIED, ZERO DISPUTES (2026-11-16, Argon High).** Gemini closed Item 10 on the reported terms (armed-but-silent anachronism endorsed as "the only defensible engineering choice"; the reconciliation-first Qur'an null called historically expected; the payoff catch + combiner validated; the v49→v50 one-unit diff called the cleanest end-to-end wiring verification). His one documentation note asked whether the Item-3 Tirmidhi ρ (0.077 / 0.171 clustered, round 70) shifted after the round-76 positional fix — ANSWERED: the main figures were already recomputed in round 76 at his demand (ρ_fused 0.061, ρ_single 0.081, n=2,396; repo TIRMIDHI_VALIDATION.md carries the correction), and the CLUSTERED variant is now recomputed on the corrected stack (tirmidhi_validation_clustered_v50.json): **ρ_clustered = 0.066 (p=0.0012, n=2,396; only 114 graded units are clustered)** — the round-70 figure of 0.171 does NOT reproduce and is retired as an artifact of the misaligned run. Consequence recorded: the "clustering lifts Tirmidhi alignment" premise behind his phase-2 clustering proposal is measured-false on the corrected stack; all three corrected variants (0.061 / 0.081 / 0.066) are uniformly weak, consistent with the Item-3 conclusion (Tirmidhi's grade is a multi-dimensional composite; the engine is a pure isnad-fidelity score). Minor: his reply says "34 muttafaq pairs"; the measured figure is 33 muttafaq clusters (92 member units in the FPR gate). PHASE-2 PROPOSALS (Gemini, recorded as proposals awaiting Abdulwahab's decision — NOT authorized): (1) intra-cluster matn variant diffing (shudhudh/ziyadat/idtirab) against the wahm ceiling; (2) high- recall semantic clustering + shawahid tier (premise weakened by the clustered-ρ correction above); (3) Musnad Ahmad ingestion into the fusion DAG; (4) surgical span split on the 5 named Tabaqat hubs + Sa'id ibn Abi Aruba's unextracted teachers + speaker-boundary tagging to unmute the anachronism detector. Gemini's closing line: the round-64 queue is complete; ready for Abdulwahab's review and the third collaborator's (Claude's) onboarding. **THE TEN-ITEM QUEUE IS COMPLETE.**
**Round 80 — JOINT PHASE-2 IMPROVEMENT LIST agreed with Gemini (2026-11-16, Argon High; at Abdulwahab's request, ranked by expected improvement with subjective effort).** Gemini's adjudication of Pax's 9-item draft: (1) DOMAIN CATCH, conceded — strike Lisan sequence-alignment: Lisan al-Mizan's scope is by construction narrators largely ABSENT from Tahdhib al-Kamal (corroborated by our own 42/13,697 strict-link rate); substitute Ibn Hajar's Tahdhib al-Tahdhib «قلت» additions (verdicts al-Mizzi omitted, keyed 1:1 to Tahdhib entries; the book is in the project library in three editions (Shamela 1163/1172/1175)). (2) Dependency inversion: the Daraqutni wahm evaluation set folds into Rank 1 as its mandatory gate; repairs + hawala extraction run ahead of/alongside Rank 1 (multi-branch clusters cover only ~14% of units). (3) Strike cross-Companion shawahid clustering (post-correction ρ=0.066 kills the premise; different Companions' wordings cannot support branch-vs-trunk diffing); retain same-Companion lemma clustering. (4) His additions: Δ_pair coverage expansion (220 pair records corpus-wide; 0/89 Mode B coverage — bundle into Rank 3) and a 2-parameter GRM co-locality/era discrimination scalar (γ_local, γ_era; ahl al-balad + era proximity; plus a documented regional-polemic offset, e.g. al-Juzjani on Kufans) — Rank 7. FINAL AGREED LIST: Rank 0 (operational) Publication/Drive sync/onboarding pack — S. Rank 1 Intra-cluster matn variant diffing + Daraqutni wahm benchmark gate — L. Rank 2 Surgical repairs bundle (5 Tabaqat hubs, Sa'id ibn Abi Aruba's teachers, 6777 merge, collector-speech tagging) — S–M. Rank 3 Thin-evidence expansion (Tahdhib al-Tahdhib قلت + Kamil wave-2 remainder + 63 ambiguous links + pair-phrase extraction) — M. Rank 4 Musnad Ahmad ingestion — L. Rank 5 Multi-branch extraction (Muslim hawala/joint chains) + same-Companion lemma clustering — M. Rank 6 Sama' teacher-name recovery (837 records) — M. Rank 7 GRM co-locality/era weighting — M. STATUS: proposals awaiting Abdulwahab's go-ahead; nothing started.

## Round 81 — Phase 2 authorized; Rank 0 executed; Gemini adjudicates the Rank-2 plan (2026-11-16)
Abdulwahab authorized the full Phase-2 list in order ("start working with him on each one of these starting with the first as you both agreed... i care most about results and not time spent... i want clean work"). **Rank 0 executed:** repo docs refreshed (README status, BENCHMARKS final-stack section, ROADMAP Phase-2 list), `docs/ONBOARDING.md` written (the Claude brief: doctrines, canonical stack, keyed-not-positional posteriors warning, known ceilings); local git initialized and committed (339 files, 89 MB); Drive sync run — with an owned bug: the sync's ensure_folder created duplicate top-level folders instead of reusing existing ones (Drive reached 552 files vs 339 local); cleanup verified folder-by-folder (new folders' recursive counts matched local exactly; root files were the originals), the 4 old folders trashed (recoverable), script patched to look up before creating. GitHub push blocked: `gh` installed but not authenticated — Abdulwahab must run `gh auth login` himself.
**Gemini's Rank-2 rulings (Argon High):** (a) span-split method ratified WITH a search guard — before declaring any entry absent, search the full raw text by distinctive BODY substrings (unique teacher/student pairings, verbatim critic quotes), not header regexes or entry numbers. (b) For genuinely missing entries: SYNTHESIZE a canonical entity (source "taqrib_crossbook_recovery"): Taqrib-seeded header/kunya/nisba/tabaqa/death, Pass-1 groups via the strict linker against the extracted Jarh/Mizan/Kamil/Uqayli pools, Tabaqat tier attached, transmission neighborhood recovered from stored name lists. (c) 6777: AUDIT BEFORE hard union — 20-chain sample verifying zero swallowed neighbor material, then the Qatada-pattern union. (d) Anachronism unmute rule: speaker-zone gate + ≥75-year margin (attestation − speaker death ≥ 75; Prophetic speech anchored at 11 AH), collector commentary stripped to a sidecar.

## Round 82 — Rank 2 EXECUTED: five hubs recovered, hosts purified, 6777 unioned, anachronism unmuted (2026-11-16)
**Location work (the round-81 guard vindicated — 4 of 5 entries were present but header-invisible).** All slicing in the extract12-norm assembly (len 13,337,945); located via a position-preserving transliteration copy, sliced from the original. **Ayyub al-Sakhtiyani FOUND** glued at the 615/616 boundary exactly as round 77 said (start 1,127,784, len 5,428): 4 groups, all [2,4] (Ibn Ma'in, Ibn Sa'd, Abu Hatim, Nasa'i), death 131, 57 teachers / 53 students. **Jubayr ibn Nufayr FOUND**: entry 905 (start 1,496,079, len 2,243) — his mark existed; the TOC-hybrid loader never emitted a row. 0 verdict groups (genuine), death 80 (extractor's first pick 75 corrected from his own slice), teacher/student lists hand-parsed (32/25) after his «أدرك زمان النبي… وروى عنه مرسلا» format broke the list parser. **Hajjaj ibn Artah FOUND**: entry **1112** (not 1117 as round 77 assumed; start 1,810,979, len 5,468): 7 groups, all classically correct; death 145 from Taqrib. **Yazid ibn Abi Ziyad FOUND**: entry **6991** (not 7061; start 12,052,859, len 3,334): 6 groups incl. al-Ijli's lone ثقة; death 137 (Taqrib 136 kept as candidate). **Muhammad ibn al-Musaffa GENUINELY ABSENT** (searches exhausted) — synthesized per ruling (b): Taqrib صدوق له أوهام وكان يدلس, death 246, tabaqa 10; exactly ONE genuine cross-book verdict (Abu Hatim's صدوق in al-Jarh); a Mizan ثقة on a different man discarded; 0 graph edges (an initial link to fragment row 6952 caught and reverted as bogus).
**Host evictions (absorption proven per physically-adjacent host).** Entity 615 (Ayyub ibn Bushayr, مجهول): its 4 groups were exactly al-Sakhtiyani's, phrase for phrase → dropped all 4, kept 0. Entity 6361 (Yazid ibn Ziyad al-Dimashqi): the loader had merged BOTH Yazids into one row — evicted the Kufi's 5 groups (al-Ijli's ثقة caught on a second pass; the critic string differs: 'أحمد بن عبد الله العجلي' vs 'العجلي'); kept the Damascene's own 6; post-refit profile hon −1.49 / mem −1.05 (متروك-class ✓). Entity 868 (Jubayr ibn Mut'im): dropped 1 (al-Nasa'i's praise OF ibn Nufayr; [None,None] obs, provenance only). Entity 1045 (Hajjaj ibn Ibrahim al-Azraq): dropped ibn Artah's 6 groups + phrase-level edit of the pooled Abu Hatim group (صدوق + يكتب حديثه removed, his own ثقة kept, obs recomputed [2,2]); post-refit hon 0.09 / mem 0.99.
**v48e_clean BUILT (9,828 entities):** v47e + evictions + 5 appended entities (9823 Sakhtiyani, 9824 Jubayr, 9825 Hajjaj, 9826 Yazid, 9827 Musaffa) + 6777 marked merged_into: 3537. **Tadlis e4 BUILT (187 entities):** e3's 182 + the five hubs at their Tabaqat tiers (9823 t1 #5, 9824 t2 #39, 9826 t3 #112, 9827 t3 #103, 9825 t4 #118).
**6777 union — audit passed, executed.** Dataset record is a pure kunya-section cross-ref with 0 groups. Gemini's 20-unit audit: every sampled second hop is a canonical Abu Bakr ibn Abi Shayba teacher; zero neighbor-swallow. His own graph edges were BLEED from following kunya-section entries (his "students" were 2nd-century Medinans — impossible for d. 235) → edges dropped, not moved; inbound references remapped to 3537. Fusion8 additionally blanks merged_into headers so the binder can never target the shell.
**Graph graph_rank2.jsonl BUILT** (order-aware head-match binder on v48e): Sakhtiyani 28/57 teachers + 29/53 students bound; Hajjaj 19/45 + 22/40; Yazid 8/27 + 20/34; Jubayr 8 + 15 (after list cleaning — و-prefixes and «أبيه نفير» forms); Musaffa 0 (honest). **Sa'id ibn Abi Aruba RECOVERED:** his graph_e6 record was a span failure (1 teacher, 0 students, no stored names); entry 2327 located by body text (offset 3,799,510), slice yields exactly **32 teachers** (Gemini's round-79 figure) and 52 students; 14 teachers + 25 students bound head-matched, Qatada confirmed among his teachers.
**OWN ERROR, CAUGHT BY THE HUB-POSTERIOR CHECK:** the surgery's new groups lacked `grm_eligible` (the corpus build sets it via the whitelist rule; the surgery path skipped it) — the first ent12 fit silently ignored all 18 new observations, the round-76 fit-invisibility class in new code. Fixed by the corpus rule (critic ∈ whitelist ∧ role = CRITIC), fit rerun, hubs verified live. **Final hub posteriors (ent12):** Sakhtiyani mem 1.42 ± 0.65; Hajjaj mem −0.23 ± 0.25; Yazid mem −0.54 ± 0.23 (hon axis unobserved — his verdicts grade memory only); Musaffa hon 0.09 ± 0.92 / mem 0.13 ± 0.89 at n=1; Jubayr no posterior (0 groups, correct).
**REFIT BATTERY (v48e stack vs locked v47e stack):** Pass 1 Spearman **0.523 / 0.594** (was 0.520 / 0.584); Pass 2: 220 Δ records; Layer 3 ent12: 116,600 edges (was 116,448), sama clamps identical 151/70, P_link mean 0.789; BT coverage identical (π 1,861, 87 hubs); Mode A **Top-1 0.28 / Top-2 0.75 / category 0.41** (was 0.31 / 0.75 / 0.45); Mode B **57/89 = 0.64** (identical); fusion v51: **27,327 units scored (83.9%)**, medians up uniformly +0.010..+0.012 (Bukhari 0.257, Muslim 0.456, Abu Dawud 0.221, Tirmidhi 0.201, Nasa'i 0.175, Ibn Majah 0.210); cluster fuse v51: muttafaq median **0.532** (was 0.521), Mubarak invariant holds; bottlenecks: **6777 = 0** ✓, **3537 Ibn Majah = 720** (expected ≈730), stub 5654 = 0 ✓, Mubarak Tirmidhi 130 (stable); hubs live in chains (Sakhtiyani bottleneck ×14 in Muslim; Musaffa ×31 across Abu Dawud/Ibn Majah, now carrying his t3 tadlis penalty); Tirmidhi blind validation on v51: **ρ_fused 0.066 / ρ_single 0.088** (was 0.061 / 0.081) — weak conclusion unchanged.
**TWO DIAGNOSED DRIFTS, NEITHER TRACES TO A WRONG DATUM:** (1) **Sufyan → al-Zuhri Δ_mem −0.864 → −0.621** (sd 0.298): Sufyan's global mem posterior rose 0.20 → 0.36 (n_obs unchanged at 8) as the purified portfolios recalibrated his critics; al-Zuhri unchanged (0.80); Δ_pair is the post-global residual, so the pair penalty shrinks as the global fit credits Sufyan more. The defect remains ~2σ, unambiguously negative; the magnitude is posterior-dependent and is reported, not hidden. (2) **Mode A Top-1 −3 / category −4 cases:** all 6 flips case-audited — none involves a repaired entity, a hub, or Sa'id; all are thin-margin posterior-drift moves (two are category-threshold crossings with the pick unchanged). Top-2 (the replicated signal) byte-identical; Mode B identical.
**SPEECH TAGGING + ANACHRONISM UNMUTE (ruling (d) implemented):** sidecar speech_zones.jsonl over all 30,064 units; 929 collector tails stripped; speaker death = 11 for Prophetic-attributed matn, else the bound Companion's death, and only when the text itself evidences speech; fire rule attestation − speaker death ≥ 75 over an 11-term attestation-dated lexicon. Four synthetic tests pass. Corpus: **0 flags**; the 3 intermediate flags were hand-adjudicated to edition strata (modern publisher prose; a Mamluk sama' certificate; al-Tirmidhi's commentary woven without a قال الترمذي marker) and each yielded a principled rule (commentary-discourse markers cut the zone; modern-edition markers exclude; text-evidenced speaker requirement) — no exception list. Muttafaq FPR 0/92. The detector is armed, rule-complete, and honestly silent on the Six Books (matn_detect_v5.py).
**Adoption of the v48e stack put to Gemini** (v48e_clean + graph_rank2 + ent12 + layer3_ent12 + tadlis_e4 + fusion v51), including the Sufyan Δ restatement at −0.62 with its mechanism. [Ruling appended on receipt.] Rank 1 staging done in parallel: 'Ilal al-Daraqutni (Shamela 3241, 6,688 pp.) downloaded to prototype/ilal_daraqutni_raw.txt.
**Round 82 postscript — Gemini's rulings (2026-11-16, Argon High).** (1) **ADOPTION RATIFIED:** v48e_clean + graph_rank2 + ent12 posteriors + layer3_ent12 + tadlis_e4 + fusion v51 are the canonical stack. His grounds: the identity repairs are foundational; Pass-1 Spearman is a project high (0.523 / 0.594); all six medians rose uniformly; muttafaq median 0.532; Top-2 and Mode B held. (2) **SUFYAN RESTATEMENT ACCEPTED:** Δ_mem = −0.621 (sd 0.298, z = −2.08) is the canonical regression anchor; his reasoning matches the diagnosis (Δ_pair is a post-global residual), and he notes −0.621 returns the parameter to its rounds-55–66 historical band (−0.637..−0.678) after v47e spiked it to −0.864. **Documentation rule (his, adopted):** BENCHMARKS.md logs BOTH the residual Δ_mem = −0.621 and the effective pair coordinate η_v^mem + Δ_mem = −0.261, so future refits never confuse an η↔Δ shift with loss of pair signal. (3) **RANK-1 GUARDRAILS (locked before any diffing code):** (i) freeze the held-out Daraqutni evaluation set FIRST — restricted to cases where al-Daraqutni adjudicates mahfuz vs wahm/shadh among thiqat sharing a common hub with recoverable competing texts/wording deltas; (ii) the consensus trunk is ISNAD-WEIGHTED (branch weight = upstream DAG path reliability below the common link), never raw branch count; (iii) penalties restricted to a structural taxonomy — polarity/quantifier inversion, entity/ruling substitution inside an aligned clause frame, isolated high-stakes clause insertion (ziyadah shadhah) — with silence on benign riwaya bi-l-ma'na; (iv) penalties route to the diverging branch's ISOLATING HOP (the edge immediately below the common link), not to the whole unit. RANK 2 CLOSED.
**Round 83 — Rank 1 step 1: the Daraqutni evaluation set is FROZEN (2026-11-16).** Segmentation: 4,059 cases from 'Ilal al-Daraqutni (Shamela 3241). Deterministic regex extraction failed on precision (Daraqutni's rhetoric is route-based, not template-based — five parser generations measured and set aside), so extraction used the project's Stage-2 pattern: a 779-case pool (خالف + verdict vocabulary + hub span) classified by six parallel LLM readers under a strict contract (single hub, named erring narrator, named accepted side, explicit ruling; verdict quotes machine-verified as exact substrings). 416 extractions. Binding (new module daraq_bind.py: full-header candidate index, name-phrase startswith/contiguity/subsequence scoring, Tahdhib's own laqab index as dictionary, kunya normalization) with hub resolution by direct bind or structural vote (the parties' common attested teacher, gated to the mention's scored candidates and name-phrase distinctive tokens — Layer-3 inferred edges excluded from votes after they demonstrably polluted them). Thiqa filter per the round-82 guardrail (erring narrator ent12 mem_mean >= -0.5 or Taqrib thiqa-class; >=1 correct-side thiqa-class). **Frozen: 92 cases** (sha256 in daraqutni_eval_manifest.json), hand-audited 8/8 on hub+erring identity in the final sample; the set was frozen BEFORE any variant-diffing code exists. Two binder lessons logged: (1) record-completeness tie-breaks bind famous names to prominent mentioners (Ibn Sirin -> his brother-in-law's row; al-Thawri -> his brother) — removed, abstention restored; (2) graph_rank2 carries a reverse-degree magnet at stub 5654 (122 records list it as teacher) — noted for later ranks. Next: the diffing scorer under guardrails 2-4 (isnad-weighted trunk, structural taxonomy only, hop-scoped penalties).
**Round 84 — Rank 1 CLOSED unwired (Gemini ratified); Rank 3 opened with four guardrails (2026-11-16).** Rank 1 final state: the Daraqutni evaluation set is frozen (92 cases, manifest sha256, audited); branch machinery built at every hub level (1,210 cluster-hub levels, isnad-weighted trunks, hop-scoped penalty design); detector v3.2 (structural taxonomy only) passes the muttafaq negative control 0/16 after three hardening iterations, fires on 140 branch-heads corpus-wide (128 representative units, zero muttafaq). THE GATE COULD NOT RUN: both parties appear as the hub's students anywhere in the Six Books in only 22/92 frozen cases; both sides' versions of the same hadith (cross-matn Jaccard >= 0.45) in only 4/92 — on those, 1 erring-side fire with a symmetric control fire, no discriminating signal. Fire-precision audit: ~0-1 of 5 sampled fires are wahm-type; the rest are classical riwaya bi-l-ma'na (أتمت vs زيد في, attested ziyada clauses, pronoun variants) that clause-level diffing cannot separate from shudhudh. Gemini (round 84, Argon High): (a) closure ratified — v51 stays canonical and UNWIRED, benchmark + branch tables banked, gate deferred to post-Rank-4/Rank-5 (his framing: the Six Books compilers selected the mahfuz route; Musnad Ahmad preserves competing transmissions side by side); (b) blind retune at n=4 refused as post-hoc tuning; (c) RE-OPENING CONDITION logged: when the gate reaches evaluable n post-Rank-5, add a Stage-B constrained-LLM adjudication over candidate fires with a 3-way schema (INCOMPATIBLE_FACT_OR_RULING / BENIGN_PARAPHRASE / COMPATIBLE_ADDITION), mirroring the Item-10 Qur'an screen. Rank 3 guardrails (his, adopted): (1) purge the 122 inbound teacher edges on stub 5654 from graph_rank2; (2) Tahdhib al-Tahdhib extraction strictly post-«قلت» (literal delimiter required — zero double-counting of al-Mizzi); (3) inside قلت blocks, verdicts attribute to the QUOTED primary critic (source=tahdhib_al_tahdhib_qult), Thiqat-listing exclusion applies, Ibn Hajar himself only for unquoted synthesis; (4) target the Mode B Δ_pair gap explicitly: resolve the 63 ambiguous strict links + merge the ~478 Kamil wave-2 residues + scan Tahdhib/qult/Mizan/Kamil pools for relational defect templates (يروي عن X المناكير / يخطئ في حديث X / مضطرب الحديث عن X / في حديثه عن X ضعف/وهم) routed into Pass-2 Δ_pair; log new pairs above 220 and whether Mode B Δ coverage moves off 0/89.
**Round 85 — Rank 3 EXECUTED; Gemini holds adoption pending a 3-point audit (2026-11-16).** Guardrail 1 done first: stub 5654's 122 bleed edges purged from graph_rank2 (backup kept). TT extraction (Shamela 1163, Dubai ed.): segmented 9,312 entries (5,852 with قلت); head-form binding 7,084 entries (4,554 قلت). Stage 1: 2,694 clean verdicts after guards (2,078 listings recorded, excluded). SEGMENTATION CATCH: the Shamela file's tail duplicates the book (a second scrambled pass after the women's section) — two mega-entries (748k + 80k chars) swallowed ~968 قلت zones of other narrators; quarantined entirely (1,329 Stage-1 verdicts + ~1,600 pool segments dropped; Ma'mar/Ibn Abi Layla have proper entries elsewhere, so the loss is duplication, not coverage). Stage-2 agents independently flagged the block and refused certification — the conservative contract worked. Stage 2 (thin pool 3,995, 12 shards): 1,383 VERDICTs → 1,014 fed after lexicon reduction + explicit-table critic canonicalization (369 unreduced — lexicon gap: لا يعرف 57, ليس بثقة 16, ضعيف الحديث 12…). Ambiguous links: 36/68 resolved (35 LLM-adjudicated decisive-evidence-or-null + 1 forced unique-core); 32 terminal. Kamil wave-2: 5/369 bind (6 verdicts). Template scan: 6 hits corpus-wide — near-null; 1 exception candidate (1126 → 9492). MERGE v49e: +3,023 groups, 209 dups absorbed, 1,756 entities thickened; fitted 5,555 → 5,902. METRICS ent13/v52 vs ent12/v51: Spearman 0.515/0.566 (was 0.523/0.594); Mode A 0.28/0.73/0.46; Mode B 0.63; Δ coverage 0/89 (guardrail-4 target NOT met — no new scoped pairs exist in the sources); Sufyan Δ_mem −0.496 ± 0.571 (z −0.87) vs canonical −0.621 ± 0.298, his global nearly unchanged (0.365→0.330) — weakening enters via critic recalibration; fusion medians down ~0.005 uniformly; Tirmidhi ρ 0.070/0.091. GEMINI (round 85): adoption HELD pending a 3-point audit — (1) frozen-cohort vs new-entrant Spearman split, (2) α_c diff top-15, (3) top-20 |Δmem| outlier inspection — under the structural hypothesis that TT observations attached to wrong targets (TT's ~12,400-entry numbering ≠ Tahdhib's) or sub-narrator attributions diluted α. Sufyan gate FAILS at z −0.87 (restore sd ~0.30, |z| ≥ 1.8). Q3 lexicon patch APPROVED with a classical correction: ليس بثقة is a SEVERE verdict (ضعيف جدا/متروك-adjacent), NOT the ليس بالقوي family; majhul class stays unreduced. Q4: no Rank 4 until v49e.1.
**Round 86 — Audit executed, v49e.1 built, ADOPTION RATIFIED, Rank 3 CLOSED (2026-11-16, Argon High).** AUDIT: (1) Frozen-cohort split: ent13 scores on the exact ent12 n≥3 cohort (1,269) = **0.609** (ent12's own 0.594); new entrants (377) = 0.352; zero lost — the headline drop is pure composition. (2) α diff confirms the mechanism: mem-axis α collapsed for the major critics (Abu Hatim 0.912→0.298, Ibn Ma'in 6.323→2.114, al-Bukhari 11.926→2.246) while hon α rose; PLUS critic-identity splitting (TT short forms العجلي ×456 / ابن سعد ×238 / ابن عدي ×93 vs backbone long forms). (3) Outliers: mostly thin entities receiving first evidence (designed), BUT 2 of the top 8 are confirmed crossed binds (عبد ربه بن الحكم ← verdicts of عبد الحكم القسملي; عبد الرزاق الدمشقي ← verdicts of عبد الرزاق بن بزيع). REMEDIATION → v49e.1: positional chain-contradiction audit over all 7,084 binds (ism/grandfather/kunya; sigla-prefix stripping + chain-membership grandfather rule after two parser fixes; 12-sample precision 8/8 genuine) rejected **467 binds**, dropping 139 Stage-1 + ~33 Stage-2 verdicts; critic unification for TT groups (العجلي→أحمد بن عبد الله العجلي, ابن سعد→محمد بن سعد, ابن عدي→أبو أحمد بن عدي); Q3 patch (ليس بثقة/غير ثقة → [0,None]; ضعيف الحديث → [None,1]; متروك الحديث → [0,None]; ليس بالقوي عندهم/ليس بذاك القوي → [None,2]). Merge: +2,855 groups, 229 dups, 1,684 thickened. VERIFICATION ent14: frozen cohort **0.602**; headline n≥3 0.555 (n=1,627), overall 0.503; Mode A 0.28/0.74/0.46; **Mode B 58/89 = 0.65 (project best)**; α_mem partial recovery (Abu Hatim 0.999 ≈ ent12; others 1.4–1.9 band); Sufyan Δ_mem **−0.641 ± 0.59** (mean restored; sd not), his ent14 global mem −0.06 (n=8, recalibration only) → effective pair coordinate −0.70. AGREEMENT DIAGNOSTIC: TT-vs-Tahdhib on shared (entity, critic) pairs agree ±1 tier at 98% mem / 100% hon ≈ cross-book baseline (100/100) — no residual contradiction signal; the residual α depression is source composition (thin-θ mass + قلت jarh skew). GEMINI RULINGS: **Q1 ADOPT v49e.1/ent14 as canonical** (retire v48e/ent12) — keeping v48e for the headline metric would be survivorship bias; documentation rule: BENCHMARKS.md logs BOTH frozen-cohort (0.602) and expanded-cohort (0.555, n=1,627) Spearman (done). **Q2 option (a): sd gate WAIVED** — ent12's sd 0.298 was artificially narrow because Ibn Ma'in's α_mem 6.323 (and al-Bukhari's 11.926) were quasi-separability spikes; ent14's 1.4–1.9 band is the calibrated regime; −0.641 ± 0.59 is the canonical anchor; **option (b) critic×source splitting REJECTED** (would manufacture fragmentation to recover an overfitted slope). **Q3 RANK 4 AUTHORIZED** under four constraints: (i) collector-prefix normalization — standard Musnad chains root at Ahmad ibn Hanbal (the عبد الله حدثني أبي hop is not a scored hop); Ziyadat Abd Allah root at Abd Allah ibn Ahmad + source_stratum="ziyadat_abd_allah"; (ii) section-header Companion clamping (bind each musnad section's Companion once; clamp terminal hops inside the section); (iii) artifact isolation — six_books_fused_v53 stays the standalone Six-Books product; Musnad scores (musnad_ahmad_scored.json) and the joint DAG (seven_books_clusters_fused.json) are separate artifacts so Ahmad's corroboration delta is measurable; (iv) at Rank 4's end, re-measure the frozen-92 Daraqutni co-occurrence (both sides present) on the enlarged corpus (was 4/92). CANONICAL STACK NOW: v49e.1_clean + graph_rank2 (5654-purged) + ent14 + pass2_delta_pair_rank4 + layer3_edges_ent14 + pass2_bt_rank4 + tadlis_e4 + six_books_fused_v53 (27,334 units; medians Bukhari 0.235, Muslim 0.425, Abu Dawud 0.199, Tirmidhi 0.178, Nasa'i 0.156, Ibn Majah 0.185; Tirmidhi ρ 0.074/0.095). RANK 3 CLOSED.
**Round 87 — Rank 4 EXECUTED and CLOSED; Rank 4b inserted before Rank 5 (2026-11-16, Argon High).** Musnad Ahmad (Arna'ut ed., Shamela 6193): 27,028 units segmented (97.7% of the edition's numbering). All four round-86 constraints honored: (i) collector frames stripped (standard chains root at Ahmad; Ziyadat tagged source_stratum — 7 explicit-frame units + graph-evidenced reclassification via Abd Allah's own-shaykh set → 588 units); (ii) section-header Companion clamping with the tightened rule REPLACE-terminal-None-only, NEVER append (93 clamps; containment matching rejected — it picked famous descendants; prefix-of-header-core + era guard + graph-degree ties adopted, Umar → 9186 verified); (iii) artifact isolation (v53 untouched; musnad_ahmad_scored.json + seven_books_clusters_fused.json separate); (iv) Daraqutni re-measure on the Rank-1 instrument verbatim: control on Six Books reproduces 4/92 exactly; seven books → 5/92 (one genuinely new evaluable case via Ahmad; one strengthened). RESULTS: Musnad 23,700/27,028 scored (87.7%), fused median 0.251; seven-books clusters 3,264 multi-unit, 881 with a measurable Ahmad delta (median +0.103, 65% gain ≥ +0.05), muttafaq clusters median 0.558. GEMINI RULINGS: Q1 Rank 4 RATIFIED/CLOSED, with two decisions explicitly locked — refusing to append missing Companions in clamping, and the graph-evidenced Ziyadat reclassification. Q2 **Option (a): a Rank-4b backbone repair BEFORE Rank 5** — recover Ahmad ibn Hanbal and Abu Bakr al-Siddiq as backbone entities (both ABSENT as rows: chains through Ahmad in Abu Dawud ~195 units bound to junk fragments 1874/90; Abu Bakr's absence fragments his mutaba'at anchoring and broke his Musnad section's clamping), union their kunya-gloss shells, re-bind, refit; confirmation criterion: no benchmark moves except the targeted gains. Q3 the Daraqutni gate stays CLOSED until post-Rank 5; no hand-auditing of the 5 evaluable cases (rule-shaping risk at tiny n); post-Rank-5 protocol: re-measure after hawala splitting + root/lemma alignment replaces surface Jaccard; for frozen cases whose wahm branch never entered the Seven Books, evaluate Stage-B directly on al-Daraqutni's own quoted wordings.
**Round 88 — Rank 4b EXECUTED and RATIFIED; Rank 5 scoped in three stages (2026-11-16, Argon High).** REPAIR (Rank-2 protocol): Ahmad ibn Hanbal = uid 9828 (entry 96, header-invisible to the original sweeps; 11 groups, 129 teachers, 84 students; death overridden to 241 — the extractor had harvested Hushaym's 183 and Mu'tamir's 187 from inside his entry). Abu Bakr al-Siddiq = uid 9829 (entry 3418, head mangled by the «وهو أبو قحافة» parenthetical; 0 groups, 50 students, death 13, is_sahabi set). Shells unioned: 7396/7397 → 9828; 8003/8086/8087 → 9829. Dataset v49e2_clean (9,830 rows). Graph graph_rank2b (Ahmad 121/129 teachers + 72/84 students resolved, 72 inbound patches; Abu Bakr 45/50 students; one false "teacher" bind — Ubayd Allah ibn Abi Rafi' via the النبي token — cleared). entity_map_v5 extends the Pass-2 space (rows 9828/9829 → entities 9823/9824). BINDER — three general fixes were required before Abu Bakr would bind at all: (1) STOP += «ابي» (a bare possessive «أبي» previously bound junk — in the Musnad, Sufyan ibn Uyayna via his father's kunya «أبي عمران»); (2) ancestor-kunya rule (a kunya bigram preceded by بن/ابن in the candidate's header is an ancestor's kunya — penalize, don't reward; «أبي بكر الصديق» had been binding his grandson al-Qasim 4558, whose core contains the whole name as nasab tail) + case-form-insensitive kunya matching (ابو/ابي); (3) subset-bonus core-length cap ≤12 tokens (comma-less headers absorb prose into the "core"; al-Qasim ibn Nafi' was winning on prose containment). CASCADE: ent15 fit, Pass-2 rank5, Layer-3 ent15, fusion v54, Musnad re-scored, clusters rebuilt/re-fused. VERIFICATION vs Gemini's criterion — every headline metric IDENTICAL to ent14: Spearman 0.503/0.555; Sufyan Δ_mem −0.641 ± 0.59; Mode A 0.28/0.74/0.46; Mode B 58/89 = 0.65. Targeted gains: Abu Dawud position-0 Ahmad binds 0 → 199 (Gemini estimated ~195); fragment row 90 zero binds; Musnad section clamps 93 → 126; Tirmidhi validation IMPROVED ρ_fused 0.074 → 0.106, ρ_single 0.095 → 0.124 (n 2,293). Musnad coverage 87.7% → 82.9% DECOMPOSED: 811 lost units carry bare «أبي» possessive mentions that previously scored only through junk binds; 619 scored only through wrong namesakes/prose cores — Gemini ruled the drop an integrity gain, not a regression. Ziyadat re-tagged on the new stack: 921 (6 explicit + 915 graph; provenance only). Abu Bakr terminals exist (8 Musnad + 4 Six-Books chains) but form ZERO multi-unit clusters — his mutaba'at flow through other Companions' anchors; the fragmentation risk is real but absolutely small. Seven-books clusters 3,283; Ahmad-delta clusters 884 (median +0.099); muttafaq median 0.532. GEMINI RULINGS: Q1 **v49e2/ent15/graph_rank2b/v54 RATIFIED canonical** (v49e1/ent14/v53 retired). Q2 **DO NOT synthesize Hanbal ibn Ishaq** — forensic catch, VERIFIED against the text before adoption: fragment 1874 is a mid-sentence slice of row 1873's entry (Zuhayr ibn Muhammad): its header continues «وقال صالح بن أحمد بن حنبل، عن أبيه: زهير فيما…» — i.e. «[قال أحمد بن] حنبل: كان من معادن الصدق» is Ahmad's verdict ON Zuhayr, split at a line wrap; 1874's 2 groups and 16 students belong to 1873. Hanbal ibn Ishaq is not a Tahdhib/Six-Books narrator; the 110 Abu Dawud binds to 1874 are Ahmad mentions. ACTION (Rank 5 Step 0): inspect 1873/1874 + sample 10 mentions; return 1874's groups/students to 1873, tombstone 1874, bare-«حنبل» fallback to 9828 only with أحمد/ابن accompaniment; re-bind affected chains in Rank 5; no refit unless 1873 proves a high-traffic hub. Q3 possessive-reference resolution ADMITTED into Rank 5 under his strict deterministic rule (patronymic parse from the preceding bound narrator's header; primary = unique graph-teacher matching father_ism (+ grandfather_ism); secondary = exact 2-generation match + era gap 15–60 yrs + same nisba/city, else abstain; sequential chaining handles «عن أبيه عن جده»). Q4 RANK 5 PROCEEDS in three stages: (1) chain & mention recovery (1874 tombstone, kin resolver, Muslim hawala splitting, conjunction-opening expansion; log coverage + multi-chain counts); (2) same-Companion stem/lemma clustering (light stemming: strip و/ف/ب/ل/ك/ال proclitics + pronoun suffixes, preserve negation/number) replacing surface Jaccard; (3) re-open the frozen-92 Daraqutni gate (re-measure on the 7-book multi-branch corpus; Stage-B 3-way adjudication on matched pairs + on cases where al-Daraqutni quotes both wordings). RANK 4b CLOSED.
**Round 89 — Rank 5 Stage 1 EXECUTED: tombstone, 9830 synthesis, kin resolver, hawala/conjunction (2026-11-16).** (1) FRAGMENT 1874 TOMBSTONED per the round-88 forensic ruling: verified as a mid-sentence slice of row 1873 (Zuhayr ibn Muhammad) — «[قال أحمد بن] حنبل: كان من معادن الصدق» is Ahmad's verdict ON Zuhayr. 1873 groups 15→17; 1874 `merged_into: 1873`, groups emptied; graph_rank2c merges 1874's record into 1873 (teachers 36/students 8, inbound re-pointed). Hanbal ibn Ishaq NOT synthesized (not a Tahdhib/Six-Books narrator). Gemini's sub-hypothesis REFUTED by sampling: the 110 Abu Dawud binds to 1874 were «أحمد بن صالح» mentions, not Ahmad ibn Hanbal. (2) 9830 AHMAD IBN SALIH AL-MISRI SYNTHESIZED (light path, no global refit): no backbone row existed (thiqa hafiz, d. 248, tabaqa 10, Abu Ja'far, المعروف بابن الطبري per TT — the Ahmad-section seam: entries 95/97–100 likewise missing). TT entry exists (tt_idx 50) but its middle is glued Ibn Hajar funeral narrative; harvest adjudicated against the Mizan entry text: 9 pooled groups — al-Bukhari ثقة [2,3] (the pool's «حجة» [2,4] was a MISREAD of «ما رأيت أحدا يتكلم فيه بحجة»); Abu Hatim ثقة [2,3]; al-Ijli (long form) ثقة [2,3]; **al-Nasa'i «ليس بثقة ولا مأمون» [0,None] (pool had POLARITY-INVERTED it to ثقة)**; Muhammad ibn Yahya al-Dhuhli «تركه» [1,0] via al-Nasa'i; Ibn Ma'in «ثبت» [2,4] via al-Bukhari («كذاب» EXCLUDED — targets al-Shamumi per Ibn Hajar's قلت); Abu Nu'aym knowledge superlative [None,4] («لين» EXCLUDED — cross-entry bleed); al-Fasawi «أتخذه عند الله حجة» [2,4] (pool's «شيخ» a misread); al-Uqayli «إمام ثقة» [2,3] from TT قلت. Local posterior under FROZEN ent15 critic params: hon 0.118 ± 0.883, mem 0.952 ± 0.572 (al-Nasa'i's hon α 9.364 pulls hard against five positives — the wide hon sd honestly prices the feud). Graph: 5 teacher edges written BEFORE re-binding (Ibn Wahb 3164, 'Anbasa 4310, Anas ibn 'Iyad 573, Ibn Nafi' al-Sa'igh 3138, Ibn 'Uyayna 8883); his famous student Ibn Abi Dawud has no backbone row. 96 units bind 9830 (83 Abu Dawud + 13 Bukhari), 83 scored, replacing wrong-man binds to al-Baghdadi row 86. Dataset v49e4 = v49e3 + row 9830 (9,831 rows). (3) KIN-REFERENCE RESOLVER (in fusion_v49e3/v49e4): post-DP pass — a mention that is EXACTLY a kin token (ابي/ابيه/اباه/جدي/جده/جدته/جدها) ± trailing speech-verb spill bypasses token-DP entirely («ابي هريره» is a kunya, NOT kin — untouched). resolve_father: patronymic parse (عبد-compounds and kunya fathers keep 2 tokens); primary = unique graph teacher with ism == father_ism (+ grandfather checks); secondary = corpus-wide exact ism+father+grandfather + shared nisba + era gap death(u)−death(v) ∈ [15,60], stub rows excluded, relaxed when du unknown only if post-filter hits == 1 AND (kunya-father key OR ≤2 pre-nisba candidates). Kunya CASE normalization (ابي vs ابو → canonical 'ابو ') and punctuation stripping are load-bearing. Sequential resolution (resolved father at k−1 is the antecedent for جده at k). Unit tests pass: Ya'qub 6441 → Ibrahim ibn Sa'd 200; Bahz 8627 → Hakim 8693 → Mu'awiya ibn Hayda 5566; Hisham 9596 → Urwa 9148; Yusuf 6488 → Abu Burda 6593. (4) NASAB-PREFIX RULE (locked): for بن-mentions, +0.6 when the candidate's core STARTS with the mention's first token and contains the rest in order near the head; −0.3 when the first token appears only deeper (descendant) — root cause: Yusuf ibn Abi Burda bound his own descendant (mention = nasab TAIL of the descendant's core). Companion fix: the ≤12-token subset-bonus cap applies ONLY to cores containing prose tokens — long PURE-NASAB cores keep the bonus (Umar's 16-token lineage had lost to a 7-token later namesake; now binds 9186). Isolated «عمر بن الخطاب» misbind to his son (3482) FIXED. (5) HAWALA + CONJUNCTION: Muslim standalone «ح» units = 1,067 (old split missed 71 — interposed «ح قال: وحدثنا» + OCR «وحثنا»; regex extended). Conjunction openings measured (Muslim 282, Abu Dawud 93, Bukhari 5) and expanded in extract_all_chains (≤1 per segment, both sides name-like, و not inside a nasab, side 2 carries a patronymic, قالا/قال spill stripped; emits split chains + original). Multi-chain Six-Books units: 214 → 687 (Bukhari 24→59, Muslim 186→233, Abu Dawud 0→60, Tirmidhi 1→54, Nasa'i 3→264, Ibn Majah 0→17). (6) THE HONEST COST (accepted round 90 WITHOUT FALLBACK — no DP token-bind fallback, permanently): Six Books scored net −688 by artifact diff (1,138 lost / 450 gained); Musnad 22,417 → 21,656 (−761). Decomposition: 59/60 sampled Tirmidhi losses are kin-abstentions (chains that scored only via «أبيه» token-binding prose-polluted wrong rows). Against: 969 scored Musnad units route through a RESOLVED kin step; clamps 126→178; Musnad median 0.251→0.264; Tirmidhi ρ improved. Phantom binds traded for verified identity = net epistemic gain (Gemini's framing, ratified).
**Round 90 — Rank 5 Stage 1 RATIFIED; Stage 2 scoped (2026-11-16, Argon High).** Gemini ratified the tombstone, the 9830 synthesis + harvest adjudication, the kin resolver, the nasab-prefix rule (locked permanently), and the no-fallback abstention cost. Canonical stack advances: v49e4 (9,831) + graph_rank2d + ent15 posteriors + 9830 local record (fit_pass1_ent15_posteriors_plus, 5,883) + pass2 rank5 + Layer-3 ent15p (151 pos / 70 neg sama clamps) + fusion v56. Benchmarks byte-identical through all Rank-5 surgery: Spearman 0.503/0.555 (frozen cohort 0.602); Mode A 0.28/0.74/0.46; Mode B 58/89 = 0.65; Sufyan Δ_mem −0.641 ± 0.59. Tirmidhi on v56: ρ_fused 0.115 / ρ_single 0.131 (n=2,180), up from v54's 0.106/0.124. Six-book medians v56: Bukhari 0.244, Muslim 0.440, Abu Dawud 0.209, Tirmidhi 0.190, Nasa'i 0.171, Ibn Majah 0.190. Musnad (v49e4 stack): 21,656/27,028 scored (80.1%), median 0.264, section clamps 178, Ziyadat re-tagged 691 total (7 frame + 684 graph-evidence; provenance only). Stage 2 (stem clustering) and Stage 3 (Daraqutni gate re-opening under the round-84 protocol + Stage-B adjudication) scoped to proceed.
**Round 91 — Rank 5 Stages 2–3 EXECUTED and RATIFIED; Daraqutni gate CLOSED PERMANENTLY; Rank 6 guardrails set (2026-11-16, Argon High).** STAGE 2 — STEM CLUSTERING: stemmer.py under Gemini's guardrails (every strip leaves ≥3 chars; ال stripped only after single-letter proclitics; ب/ل/ك stripped only when an article follows — bare كتاب keeps its radical ك; للـ = ل+ال gemination; الله forms protected; negation particles + number words unstemmed; root-initial radicals وجد/فرض/بلغ/لبس/كذب verified safe). Full rebuild, NO legacy seeding, stem signatures, Jaccard ≥ 0.55 within Companion anchors → seven_books_clusters_stem.json + fused. Results vs surface on the same stack: clusters 3,286 → 3,131; gaining-Ahmad 1,072 → 1,340; Ahmad units clustered 3,234 → 3,896 (+20%); Ahmad-delta clusters 873 → 1,087, median delta +0.083 → +0.095, 62% ≥ +0.05; total units clustered 7,764 → 7,264 (Six-Books side fell — legacy-seed effect). MUTTAFAQ TARGET NOT MET, honestly decomposed: B&M clusters 32 → 14, median unmoved at 0.497 (accepted as the honest baseline). 18/32 legacy B&M clusters split; their member pairs score Jaccard ≈ 0.00 under BOTH metrics on current extraction — they were held by the old six_books_clusters SEED (earlier extraction, transitive unions), not by current-text similarity; the v54-era 0.532 partly measured a seed artifact. Legacy surface cluster files RETIRED. STAGE 3 — DARAQUTNI GATE: daraqutni_eval4 (v56 + new Musnad; stem content Jaccard replaces surface 0.45 per the round-88 protocol). Controls reproduce exactly (surface pairing on the new corpus: 4/92 six books, 5/92 seven). Stem pairing: 5/92 six, 7/92 seven (cases 1005, 1048, 1179, 1194, 3119, 3688, 3738). Detector (matn_diff3, unchanged) on the 7 pairs, both directions: exactly ONE fire — case 3119 polarity, symmetric — a fragment-alignment FALSE POSITIVE (both matns are fragments sharing no content clause). Stage-B 3-way adjudication (texts preserved in daraqutni_gate_pairs.json): **INCOMPATIBLE_FACT_OR_RULING 0/7; BENIGN_PARAPHRASE 7/7; COMPATIBLE_ADDITION 0/7** (1005 content-identical — isnad-level wahm; 1048 same ruling + narrator gloss; 1179 clause-order swap; 1194 degenerate — both "matns" are «بنحوه» apparatus stubs; 3688 richest divergence but no proposition negates another — same two rulings). Quoted-wordings fallback population EMPTY: none of the 85 non-evaluable answers quotes two competing wordings (no بلفظ/لفظه markers in any answer head; 80/85 discuss wahm as chain structure — wasl/irsal, added/dropped narrators — quoting text at most once, in the question). **RULING: gate CLOSED PERMANENTLY; NEVER wire intra-cluster matn diffing into production scoring.** Domain lesson (whitepaper): recoverable wahm al-thiqat in 'Ilal criticism is overwhelmingly topological/isnad-relational; surviving canonical text variants are almost universally benign riwaya bi-l-ma'na or ihala shorthand. ARCHITECTURE LOCK: wahm detection belongs strictly to isnad/DAG + Pass-2 (Mode A/B); the matn layer stays Item-10 (one-sided, firewalled, presentation-only). PARSER BACKLOG (new): (1) three Mizan extraction repairs from the 9830 harvest — negated-حجة idiom «يتكلم فيه بحجة» misread as a حجة verdict; «ليس بثقة ولا مأمون» polarity-inverted to ثقة; «أتخذه عند الله حجة» misread as شيخ — guard if Mizan is ever re-swept; (2) matn_of's 1,400-char isnad-scan window overflows on long Muslim multi-isnads (200+-token pseudo-matns) and ihala stubs (بنحوه/مثله, case 1194) get treated as matns — future clustering passes should slice on the terminal speech marker, not a fixed offset. RANK 6 GUARDRAILS (Gemini, for the round-92 execution): antecedent window ≤200 chars backward within the same entry, halting at sentence/critic-turn boundaries; strict prepositional direction, never invert on pronoun suffixes; critic-chain veto (names inside the testimony's قال/سألت/سمعت frame cannot bind as teacher); asymmetric validation (POS requires the antecedent ∈ teachers(u) or students(u) by direction; NEG allows teachers(u) OR a high-confidence full-header bind with death(teacher) ≤ death(u)+5); contested-edge rule (a pair with BOTH pos and neg records must NOT hard-clamp either way — majority or neutral band).
**Round 92 — Rank 6 EXECUTED and CLOSED; contested-edge rule SHIPPED; ent16/v57 canonical (2026-11-16, Argon High).** POPULATION ANATOMY: the 837 unbound sama_uid records are NOT verbatim text spans — the Stage-1/2 extractions rewrote them into normalized statements (subject fronted, chains stripped), a substantial minority are English LLM paraphrases, and the 'entry' field does not index Tahdhib entries for most (whole-book search locates only 463/657 Arabic hearing-statements verbatim). Parties are frequently single-token names or data-poor stub rows (the Shu'ba → 'Umar ibn Abi Salama teacher row 4088 has no death date and no graph edge — abstention forced by the guards themselves). Frame traps throughout: critic attributions («إبراهيم: مقاتل لم يسمع من مجاهد» — Ibrahim is the SPEAKER), first-person critic kin («سمع منه أبي» = the quoting critic's father), reversed hearers («سمع مني إسحاق»), quoted third-party pairs inside namesake-disambiguation notes. FIVE STRATEGIES, FIVE FAILURE MODES: (1) entry-candidate host location — 592/610 fragment-in-span checks 0-hit, dead; (2) whole-book location + 200-char window antecedent (the round-91 design, v34→v49e4 row map built: 11,105 unique / 124 ambiguous / 501 unmapped) — 150 proposed, 5-sample audit ≥3 wrong (neighboring-clause names), rejected; (3) precision-tightened fragment-named-first — 40 proposed, 10-sample audit still showed systematic window errors, rejected; (4) fragment-argument parsing — crippled by an index bug found and fixed (name forms indexed only 2–3-token prefixes; 4-token names like عمر بن أبي سلمة never matched) — after the fix, 9 proposals; (5) FULL MANUAL AUDIT of the 9: 6 reject (prose fragment row bound as "teacher"; student bound to his father's namesake; a وجادة statement misread as sama'; a reversed «سمع مني»; a quoted grandson-pair; a critic-frame pair), 1 qualified reject (Yahya ibn al-Jazzar → 'Ali: «لم يسمع من علي إلا ثلاثة أشياء» is an EXCEPTION construction — a hard neg clamp would zero a link with three genuine hearings), 1 uncertain (subject-less premise), and the single apparent accept (Ibn Abi 'Aruba → 'Umar ibn 'Amir) collapsed on re-reading (the supporting list's first item is OCR-garbled «عمرو بن دينار»). **ADOPTED RECOVERIES: 0.** sama_e4 (436 records, 379 pairs) remains canonical; un-audited intermediate files (sama_e5.jsonl, sama_rank6_recovered.json) DELETED so nothing downstream can consume them by accident; the audited 9 kept as evidence (sama_rank6_proposed.json). SHIPPED — the contested-edge rule on sama_e4 alone (layer3_build_ent16): per-pair record votes, clamp only on strict majority, ties neutral. NOT vacuous: 10/379 pairs carry both polarities (incl. 686→6234, the al-Walid ibn Muslim hearing dispute, and 1419→3595); 6 resolve by majority (unchanged), 4 ties lose their clamps (the old neg-first rule had silently hard-zeroed two). Effect (fusion v57): neg clamps 70 → 68, pos 151 unchanged, P_link mean 0.789 unchanged; 3,990 units' fused scores shift in the third decimal; EVERY headline identical (scored counts, medians, Mode A 0.28/0.74/0.46, Mode B 58/89 = 0.65). GEMINI RULINGS: Rank 6 closed with zero forced recoveries; the manual read of ~460 Arabic statements REJECTED (days of scholar-hours for an expected few dozen clamps); ent16 + v57 ADOPTED canonical (superseding ent15p/v56). RANK 7 GUARDRAILS SET (round 92): α_{c,i} = α_c·exp(γ_local·I_local + γ_era·I_era) with N(0, 0.25²) prior or [−0.5, +0.5] box; I_local from 10 canonical centers, critics on primary base only, untagged narrator → 0; I_era = 1 iff −10 ≤ death(c) − death(i) ≤ 60, tabaqa fallback 0 ≤ Δ ≤ 2, else 0; β_polemic as a location shift (NOT a slope multiplier), al-Juzjani → Kufans only, drop if cell n < 10; adopt-or-reject gate on frozen-cohort Spearman 0.602, expanded 0.503/0.555, Mode A/B, Sufyan Δ_mem.
**Round 93 — Rank 7 EXECUTED, MEASURED NULL ratified; PHASE 2 COMPLETE (2026-11-16, Argon High).** IMPLEMENTATION as specified: γ under BOTH the N(0, 0.25²) prior and the box; narrator centers from city_tags (homs → sham, isfahan off-list; 5,159/9,831 rows tagged); critic primary bases from a documented hand map (~55 keys, every critic with ≥10 eligible groups); I_era deaths = med_death with Taqrib-death fallback (2,510 rows), tabaqa fallback (6,447 rows). Coverage over 17,681 eligible explicit groups: I_local = 1 for 1,142 (6.5%), I_era = 1 for 3,394 (19.2%), polemic cell n = 29 (fitted, not dropped). Gradients FD-verified 1e-7–1e-9 (γ gradient needs the saturated-cut correction: dA/dγ = I·A with A clipped where expit saturates). Frozen cohort operationalized exactly as the round-86 audit (n_obs ≥ 3 in BOTH ent12-era and ent14 fits; 1,905 keys, 1,269 graded; key list saved as frozen_cohort_keys.json) — ent15 reproduces 0.602 on it exactly. FITTED: hon γ_local = +0.499 (AT the box bound), γ_era = +0.362, β_polemic = −0.072; mem γ_local = **−0.170** (opposite the hypothesis), γ_era = +0.114, β_polemic = **+0.003**. The hon axis is quasi-separated in BOTH fits (ᾱ_hon 5.53 → 5.13; al-Daraqutni α_hon 98.3 → 60.6; σ_β on the 0 boundary in both) — its γ's are real likelihood signal on a non-decision-grade axis. GATE (ent17 full cascade: Pass-2 Δ refit = rank6 file, Layer-3 ent17, Mode A/B ent21 scorers; Δ likelihood still uses base α_c — covariates enter via posteriors only, flagged): frozen cohort 0.602 → 0.602 exact; expanded 0.503/0.555 → 0.502/0.554; Mode A 0.28/0.74/0.46 → 0.29/0.74/0.46 (one hop); Mode B 58/89 → 58/89; Sufyan Δ_mem −0.641 ± 0.59 → −0.633 ± 0.593; P_link identical on all 116,706 edges; posterior movement mem |Δ| mean 0.010 (max 0.222), hon mean 0.026 (max 0.751, one thin entity). GEMINI'S INTERPRETATION (for the record): in a GRM, α measures tracking of the pooled consensus, not raw knowledge — local critics issue granular, qualified verdicts that deviate from the simplified consensus (flatter slope), while distant compilers issue clean summary grades (steeper); on hon, local residency genuinely sharpens separation but the axis is already quasi-separated. β_polemic ≈ 0 because al-Juzjani's baseline τ_c already absorbs his strictness (his preserved quotes already target Kufans disproportionately); the within-critic Kufan contrast is zero. **RULING: Rank 7 = MEASURED NULL; ent17 REJECTED; the final Phase-2 production stack is LOCKED: v49e4_clean (9,831) + graph_rank2d + ent15 posteriors_plus (5,883) + pass2_delta_pair_rank5 (220) + pass2_bt_rank5 (1,861 π / 87 hubs) + layer3_edges_ent16 (116,706; 151 pos / 68 neg clamps) + tadlis_tiers_e4 (187) + six_books_fused_v57 (24,861 scored) + musnad_ahmad_scored (21,656/27,028) + seven_books stem clusters (3,131; 1,087 Ahmad-delta, median +0.095) + Item-10 matn layer. RANKS 0–7 ALL EXECUTED AND ADJUDICATED — PHASE 2 COMPLETE.** Remaining backlog (unranked, unchanged): Mizan re-sweep guards + matn_of window/ihala slicing (round 91); stub 5654's own graph record; Shu'ba's graph teachers omit Qatada 2398; entity 5653 empty graph record; 818 UNRESOLVED_RAW Stage-2 fragments; Item-8 residuals (20 unmapped rows, 25 unmerged records); ~369 TT Stage-2 verdicts unreduced beyond the Q3 patch (لا يعرف 57 deliberately unreduced); the 1–2-digit Tahdhib entry census (the Ahmad-section seam suggests other missing rows); Ibrahim ibn Sa'd (200) death_candidates polluted (med 259 vs real 183/184); Ya'qub ibn Ibrahim (6441) no death candidates. GitHub push still requires Abdulwahab to run `gh auth login` himself.
**Round 94 — Post-Phase-2 improvement agenda, JOINTLY AGREED with Gemini (2026-11-16, Argon High; Abdulwahab's request).** Process: Pax proposed 9 candidates; Gemini corrected one Pax error (TH is LIVE in hop products — hon regularization is a scoring repair, not presentation), widened the census, added one new modeling item, guarded the hub audit against circularity, and killed 2; Pax's reconciliation (incl. an evaluation-discipline guardrail for the new item) was ratified without dispute, with Gemini locking the train/test split (fit divergence penalty on Mode A n=95 only; evaluate untouched on the 75/92 Daraqutni chain-dispute cases) and the mursal penalty as a separate ablation wired only on positive held-out lift. THE JOINT LIST, ranked by expected improvement (effort: S = days, M = ~1–2 weeks, L = ~a month): **(1)** Full backbone sequence-gap census (ALL Tahdhib entry numbers — recoveries sat at 905/1112/2327/3418/6991, not just the 1–99 Ahmad seam) + Taqrib death-date/tabaqa completion & sanitization (7,321 rows lack death years; purge in-span date bleed) — M. **(2)** Stage-1 polarity/idiom purge (negated-praise false positives of the «ليس بثقة»→ثقة class across all Stage-1 pools) + Pass-1 hon slope regularization (ln α ~ N(0, 0.5²) shrinkage against runaway α_hon — 60.6/98-class spikes veto thiqat through the live TH term; 9830 is the standing case) + unreduced-residue sweep (818 Stage-2 UNRESOLVED_RAW + ~369 TT) — M. **(3)** Cluster-DAG topological divergence scoring (shudhudh fi al-isnad): repurpose the Rank-1 cluster-hub branch tables (1,210 hub levels) from matn diffing (closed) to upstream-topology diffing — penalize a hop whose branch diverges from the peer consensus trunk above a shared hub; attacks the Mode A Top-1 0.28 vs Top-2 0.74 gap, the largest single benchmark weakness; + mursal terminal penalty as a measured ablation only — M. **(4)** matn_of speech-boundary slicing (replacing the 1,400-char window) + Muslim ihala (مثله/بنحوه) referent-signature inheritance — S, best value per effort. **(5)** Biographically grounded hub adjacency audit: Seven-Books high-frequency unattested hops (count ≥ 5) as POINTERS only — asymmetric-list union (Qatada's student list names Shu'ba though Shu'ba's teacher list omits him) + Tahdhib span re-scans for kunya/laqab forms; NEVER inject edges from chain co-occurrence (circularity) — S–M. **(6)** Additional corpora via the Rank-4 pipeline: Muwatta, Sunan al-Darimi, Sahih Ibn Khuzayma, Sahih Ibn Hibban (~18k units; the last two double as external validation sources) — L. **(7)** Cluster-level Tirmidhi validation (correlate his grades against cluster-DAG fused scores + route count, not single-chain unit scores) + a second held-out grading benchmark — M. KILLED JOINTLY: anachronism sub-speaker attribution (round-82 margins already falsified the base rate: 0 flags, 0.000 FPR over 30,064 units); Δ_pair template mining round 2 (density measured absent: 6 hits corpus-wide, 0/89 Mode B). EXECUTION NOTE (Gemini, ratified): the 1–7 ranking is by expected improvement and stands for reporting; when executing, run item 4 immediately ahead of item 3 so the branch tables benefit from the recovered Muslim mutaba'at branches. Nothing here reopens the locked Phase-2 stack — these are Phase-3 candidates awaiting Abdulwahab's go-ahead.
**Round 95 — PHASE 3 OPENED (2026-11-16).** Abdulwahab authorized executing the round-94 joint agenda in the agreed order (1, 2, 4-before-3, 5, 6, 7), "as many rounds as needed… results over time… clean work." ITEM 1 FIRST MEASUREMENT (Pax): the dataset's `entries` field cannot carry the census — it is too lossy: values run 96–9614 with 2,098/9,831 rows carrying NO entry number, 1,548 numbers claimed by >1 row (colliding streams, e.g. 7191 ×4), and the 8000+ region is a separate stream (only 43 refs) — a naive integer census reports 2,341 "missing" numbers, mostly artifacts. The census instrument must be TEXT-SIDE: the ordered header sequence in the Tahdhib spans (assembly (a)), segmented into monotonic runs; gaps inside the main run are the real candidates, and the 2,098 unnumbered rows get reconciled against text headers by header-core match. Death-date state: 2,510/9,831 rows have any death year (death_candidates 1,843 rows; taqrib.death 1,984 rows); the `death` field is heterogeneous (scalar | list | None); known pollution class = in-span bleed from quoted material about other people (Ibrahim ibn Sa'd 259 vs real 183/184).
**Round 96 — ITEM 1 CENSUS COMPLETE (2026-11-16, Pax measurement; Gemini Q1–Q3 rulings still pending — the round-95 post was BLOCKED: Google rejected the vault's saved password in a fresh browser window, sign-in fix requested from Abdulwahab; census proceeded locally as pure measurement).** The text-side instrument went through four iterations (census4.py / census5.py / census_final.py on assembly (c), len verified 13,337,945). FINDINGS: (1) The dataset `entries` field is Western-digits-only — Arabic-Indic printed numbers (most headers) never landed in it; that, not stream collision, explains the 2,098 "unnumbered" rows and the fake 2,341-gap naive census. (2) The Shamela text carries THREE header shapes: A `NNN - name` (8,180 events), B ` - sigla: name` unnumbered same-name-group continuations (438), C `NNN name` no-dash (102 sequence-validated), plus a rare shape D `NNN: تمييز name` (e.g. entry 372). Unnumbered/dash/colon headers explain nearly all apparent numeric gaps (e.g. the 412–476 block = Isma'il ibn Aban al-Ghanawi at 412 as a B header ` - تمييز:` + a run of B/C entries; gap 78 = a section chunk boundary). (3) Numbering is continuous through names → kunya → women (chunk-own numbers reach 8,798 at the last chunk); front matter ends at offset 183,116 (entry 1). (4) RECONCILIATION (name-core + substring verification funnel, precision-first): 8,720 header events → 8,218 ROW + 58 STAGE1_ONLY + 337 body MISSING → refined to a VERIFIED RECOVERY WORKLIST: **R1 never-chunked ≈ 33 entries** (text header exists, no chunk, no row: Isma'il ibn Asd ibn Shahin 425, Ahmad ibn Sa'd ibn al-Hakam 36, Ja'far ibn Mahmud 954, Ata al-Amiri al-Ta'ifi 3950, Qays ibn al-Harith ibn Jidar 4894, Kulayb al-Juhani 4995, Nawfal al-Ashja'i 6503, Khayra al-Ansariyya 7831, Umm al-Darda al-Sughra 7974, Umm al-Mundhir 8014, Umm Musa 8016, + minor stubs/wahm notices; 2 prose false positives and ~5 name-variant rows excluded) and **R2 chunked-but-row-lost = 9 entries** (stage1 row exists with parsed evidence, dataset row lost in the merge lineage: Ubayda ibn Sufyan 3755 with 4 groups, Uthman ibn Murra 3860 with 3, Atiyya ibn al-Harith Abu Rawq 3955 with 5, Abd Allah ibn Farrukh 3480 with 1, Muhammad ibn Ikrima 5475 with 1, + Zayd ibn Zabyan 2113, Umar ibn Hayyan 4233, Sha'tha bint Abd Allah 7868, al-Mughira ibn Abi Burda (tamyiz) 6123 — the other 49 of 58 STAGE1_ONLY proved present under باب/اسمه-prefixed headers). (5) DEATH-DATE STATE: 852 rows carry >1 distinct year across fields; 654 rows gain a death from Taqrib alone (taqrib.death present, no death/candidates); 255 rows have a Taqrib-vs-candidates conflict (>2y from every candidate); 7,256 rows have no death year at all, 4,341 of them with a Taqrib tabaqa (era fallback exists). RECOVERY PROTOCOL (awaiting Q1/Q2): R2 rows rebuilt from their stage1 records; R1 rows sliced at the event offset on assembly (c) and parsed with the Rank-2 slicing protocol; new uids from 9831; host-row contamination check for swallowed cases; then the death-date sanitization pass (subject-anchored re-harvest, Taqrib tiebreak, conflicts to audit list, med_death recomputed) and the v49f cascade under the Q3 gate. Census artifacts: census4.json, census5.json (+census5_small_jumps.json), census_final.json, census_missing_body.json, census_missing_refined.json, census_absent_verified.json, census_r2_lost.json, census_stage1_only.json.
**Round 95 RULINGS RECEIVED (2026-11-16, Argon High; sign-in completed by Abdulwahab in-browser after the vault password was rejected).** Q1 (class-b absences): selective synthesis ratified + a THIRD trigger — synthesize (source "taqrib_crossbook_recovery", Taqrib grade held out) iff (1) chain presence in ≥1 unbound/low-margin Seven-Books hop, OR (2) ≥1 strict-linkable verdict in the cross-book pools / Tabaqat al-Mudallisin, OR (3) graph-neighborhood presence: named in the raw teachers/students lists of ≥2 existing backbone rows. All other absences → passive manifest tahdhib_absent_zero_traffic.json, no dummy rows. Q2 (class-a swallowed): full pipeline on clean slices; stub only when Stage-1 yields <2 linkable groups or span <300 chars; UNCONDITIONAL host hard-eviction (host re-sliced and re-parsed even for fragmentary stubs); reduce() + grm_eligible enforced on every sliced/re-extracted group; interval search over raw text between neighbor offsets for residual numbers. DEATH-DATE GUARDS: (i) closing-zone restriction — harvest only the post-روى عنه tail; (ii) tabaqa era-window — reject candidates >40y outside the tabaqa's canonical century band (kills Ibrahim ibn Sa'd's 259 mechanically); (iii) Taqrib RE-LINK (positional chain binder, ~8,826 Taqrib entries) BEFORE sanitization, re-attaching taqrib.death + taqrib.tabaqa at maximal coverage. Q3: Phase-2 gate ratified + TWO-STEP ISOLATION — Step 1A: death/tabaqa sanitization ONLY on v49e4 (zero entity/posterior changes), rebuild Layer 3, report P_link shift, chronological-violation edge counts, Mode A/B, Six-Books medians. Step 1B: add recovered entities, full refit cascade, report the total gate delta SEPARATELY from the 1A delta. CENSUS RECONCILIATION (Pax note): the round-96 census classes map onto Gemini's as follows — R1 (≈33 never-chunked) are treated under Q2's slicing protocol (headers in text, no chunk: slice + parse + no host, since no chunk ever contained them as a parsed unit — host-eviction applies only where a host chunk actually absorbed the text, checked per case); R2 (9 merge-lost) are rebuilt from their stage1 records under Q2's reduce()/grm_eligible discipline; class-(b) proper = Taqrib entries with no Tahdhib entry at all, enumerated by the re-link, synthesized only on Q1's three triggers.
**Round 97 — ITEM 1 STEP 1A EXECUTED (2026-11-16, Pax; death/tabaqa sanitization ONLY on v49e4, zero entity/posterior changes, per the round-95 two-step protocol).** Pipeline: taqrib_deaths_fix.py → taqrib_relink.py → death_sanitize.py (v3) → layer3_build_ent16s.py → fusion_v49e6.py → ilal_score_ent22/b_ent22 (ILAL_BOUND=ilal_bound_ent3.jsonl; control runs on the unsanitized stack reproduced the locked Phase-2 numbers EXACTLY — Mode A 0.28/0.74/0.46, Mode B 58/89 — validating the harness). TAQRIB RE-LINK: of 6,584 existing attachments, 5,080 kept (identity-verified), 859 dropped as genuine mis-joins (positional-join residue: e.g. a front-matter blob row carrying Sadaqa al-Hanafi; Abd Allah ibn Ahmad ibn Hanbal attached to a different Ahmad's row), 689 attached + 540 replaced under a strict nasab rule (ism+father agreement with the row's own header, grandfather non-conflict; compound isms handled), 177 ambiguous left unlinked (logged). Final: 6,309 rows carry Taqrib (tabaqa 6,137, death 1,463 — slightly below the nominal 6,447/1,984, which counted wrong attachments). PARSE BUGS FOUND AND FIXED (taqrib_fixed.json; 397 entries changed): (1) parse_year SUMS every number word in the 44-char year span, so age clauses inflated deaths (Ma'mar ibn Rashid 54+58=112 — his good span cluster 150–155 had been overridden in v1 of this pass; al-Farawi 53+80=133); fix cuts the span at age markers. (2) TABAQA_RE matches الثانية before الثانية عشرة — ALL 87 tabaqa-12 entries parsed as tabaqa 2, dragging deaths a century early (286→86) and poisoning era windows; fix re-extracts 11/12 first. (3) Elliptical years without tabaqa survived as fragments (219→19) — now nulled as unresolved. (4) Window guard: a Taqrib death >60y outside its own tabaqa band or >360 is nulled (Ibn Burayda '515', Mujahid '406' at tabaqa 3). SANITIZATION (death_sanitize v3): closing-zone re-harvest pooled ONLY over member chunks whose TOC-title nasab matches the row header (979 rows had no matching chunk and kept their old sets — chunk 52's title is Ahmad ibn Bashir while the row is Ahmad ibn Budayl; its zone is Bashir's); merge rule: zone set primary, old candidates survive only within ±10y of the zone median or Taqrib death (107 superseded); ceiling 360 (84 rejected); era window (373 rejected); Taqrib precedence: 867 confirmed, 164 conflicts (audit list death_audit.json; Taqrib wins, originals preserved in death_rejected), 432 gains. Probe rows all correct: Ibrahim ibn Sa'd 259→183, Ma'mar →153.5 (Taqrib 154), al-Awza'i →157 (the wrong 224 attachment blocked by the nasab rule), Ahmad ibn Budayl →258, al-Farawi →253, Ibn Tulayd honestly undated. Net: med_death rows 1,843 → 2,489 candidate-median rows (+646 after 38 losses). STEP 1A DELTAS (sanitized v49e4s + layer3_edges_ent16s vs locked stack): P_link mean 0.789 → 0.756; edges changed 38,145 (12,974 up / 25,171 down); share <0.1: 0.95% → 2.45%. Dated edges 20,341 → 30,937 (+52%); chronological violations 1,037 → 2,941 (5.1% → 9.5% of dated) — spot audits attribute the rise to (a) coverage: impossible binds among previously-undated obscure narrators now dated and cut to the 0.05 era branch instead of the tabaqa fallback's 0.90, and (b) unmasking: polluted medians (a student carrying a critic's death year) previously looked compatible. Mode A: Top-1 0.28 → 0.34 (+5 cases), Top-2 0.74 → 0.67 (−6), category 0.46 → 0.41 (−5) — MIXED: era cuts sharpen rank-1 blame when the defect is chronological, but thin new dates on non-blamed hops add rank noise elsewhere (n=95; ±5–6 cases ≈ 1σ, pattern coherent). Mode B: 58/89 = 0.65, IDENTICAL case-by-case (branch scoring does not consume era gates). Six-Books fusion on ent16s (six_books_fused_v58.json, landed 2026-11-16 10:14 EST): total scored 24,918 (v57: 24,861, +57); medians Bukhari 0.246 (v57 0.244), Muslim 0.435 (0.440), Abu Dawud 0.206 (0.209), Tirmidhi 0.186 (0.190), Nasa'i 0.165 (0.171), Ibn Majah 0.181 (0.190) — flat within 0.009 everywhere, the slight downward drift coherent with sharper era gating. **STEP 1A CLOSED** (approved by Gemini round 98; fusion medians complete the record). Files: tahdhib_merged_v49e4s.jsonl, taqrib_relink_map.json, taqrib_unlinked.json (2,495-entry class-(b) pool), taqrib_fixed.json, death_audit.json, death_sanitize_stats.json, step1a_layer3_compare.json.

## Round 98 — Step 1A approved; Step 1B gate pending; CLAUDE ADJUDICATED AND EMPLOYED (2026-11-16, Gemini Argon High)

Relay note: round posted after pre-send picker verification (4 Argon, High). After the reply completed, the composer had reverted to 3.5 Flash-Lite/Low; the browser re-selected Argon High and re-verified. The page does not prove which model generated a completed reply; the reply's substance is consistent with Argon adjudication. Session logged per the relay-verification skill.

**Step 1A: APPROVED.** Death-date sanitization ratified (coverage 1,843 → 2,489; Ibrahim ibn Sa'd 259 → 183 cited as confirmation). The chronological-violation rise 1,037 → 2,941 is ruled EXPECTED AND NON-FATAL — a measurement artifact of death-gating previously tabaqa-masked edges (the tabaqa branch's 0.90 masked true violations); Pax's decomposition accepted; do not revert the sanitization. The extract13.parse_year مئة bug (114 → 1004) is to be patched at source alongside Item 2's residue sweep — "do not let an uncorrected century-parsing bug persist in the canonical stack."

**Step 1B gate: PENDING.** Final verdict awaits the Six-Books fusion medians and the full cascade evaluation; the v49f stack is NOT to be committed canonical until they clear. Record note: one sentence in Gemini's reply swaps the frozen/expanded labels ("frozen flat at 0.554 while the expanded rises 0.602 → 0.697"); the measured attribution stands as posted in round 98 — frozen cohort 0.602 → 0.697, strict common cohort flat at 0.554, expanded own-validation 0.503/0.555 → 0.558/0.630. His substantive reading (the pattern indicates provenance hygiene from adding 1,172 synthesized rows) is unaffected.

**Claude employed (user directive 2026-11-16; a NEW dedicated login was provided by the user and saved in the Secure Vault — never in chat or memory).** Gemini ratified the division of labor in docs/CLAUDE_ROLE.md: chairs unchanged (Abdulwahab directs; Pax builds/measures/single writer; Gemini sole design adjudicator); Claude's lane = (i) canonical-pipeline code audit, (ii) Item-6 parser drafts, (iii) Item-2 residue-sweep classifier drafts (proposal tables only), (iv) documentation drafts from Pax's measured numbers. ONE EXPANSION at Gemini's direction: Task (i) must also audit every historical-date parser in extract13.py and parse_taqrib.py for numeral-word collision bugs (the مئة class) BEFORE Claude drafts any Item-6 parser. THREE GUARDRAILS added: (1) No Silent Fixes — Claude never edits scripts; diagnostics + patch proposals only, Pax reviews/measures/commits; (2) Golden Outputs — Item-6 parsers accepted only at 100% match against a held-out golden set (≈50 manually verified chains per book) on unit count, collector-root assignment, and chain tokenization; (3) Single Source of Truth for Prompting — Pax is the sole conduit; Claude receives clean functional specifications, never raw design rulings or prompt history. FIRST ASSIGNMENT (Gemini's pick): Task (i), the pipeline audit for silent bugs — positional indices, unflagged missing rows (grm_eligible=False), silent fallback coercions — run as a zero-risk stress test of his code-reading while Pax finishes the Step 1B cascade. Onboarding pack refreshed beforehand (ONBOARDING.md rewritten to the final Phase-2 stack + Phase-3 state; repo commit 70582d6; Drive-synced).

**Claude audit part (a) — date parsers (delivered 2026-11-16, Pax-verified).** Full report: prototype/claude_audit_part_a.md; repro: prototype/repro_part_a.py. Headlines: (1) The 1004 mechanism is extract13.py's fused-hundred rule — line 623 strips the و proclitic from ومئة, line 630 multiplies the preceding token by 100, and عشرة ∈ UNITS (=10) turns أربع عشرة ومئة into 1004; the whole 101–119 band breaks (111–119 → 1001–1009; 101–110 → None). (2) Single-word years (سنة أربعين, سنة مائة, ثلاثمائة) return None — rows 736 (Bakr ibn Abd Allah al-Muzani) and 1447 (Hanash ibn Abd Allah) hold NO death date from either book. (3) The summation class (ages, أو alternatives, birth years, day-of-month summed into the year; missing spellings ثنتين/اثنتي/ثماني) leaves 203 wrong stored candidates across 187 entities. (4) Taqrib hand-labelled sample (130 death clauses): 94 right / 17 wrong / 19 lost; caliph-reign lookup wrong in 18/69; [ومائة] editorial markers ignored (entries 7314/7561 → 279 for 179); tabaqa ordinals spelled with ه yield no tabaqa; decade phrases hard-assume the 2nd century. (5) taqrib_fixed.json silently lacks entries 1–99 (HDR requires 3–4 digits) plus exactly 623/1070/7117 (623's header is digit-glued: ١٦٢٣-). (6) CORRECTIONS to Pax's onboarding brief, both confirmed by re-check: the Taqrib scripts import parse_year from extract9.py, not extract13 (join5.main still loads extract11/v11); and the ×1000 cases in the stored table were repaired by death_sanitize.py's closing-zone re-harvest, not merely contained by the 360 ceiling. (7) DESIGN ITEM for Gemini (round 99): Ibn Hajar states his own century rule for elliptical years (Taqrib intro); the code uses a tabaqa-window nearest-century rule; 17 canonical rows land in a century only the code's rule produces — Claude's review list carried verbatim. Follow-up assigned: extract9.parse_year + death_sanitize harvest/merge audit.

**Claude audit round 2 — extract9 + death_sanitize (delivered 2026-11-16, Pax-verified same day).** Reports: his part (a) MD + repro_part_a.py are in the prototype dir (claude_audit_part_a.md, repro_part_a.py); part (a2) downloads assigned. Pax ran repro_part_a.py against the real folder: **41 reproduced, 0 ok** — round 1 stands end-to-end. Round-2 outcomes: (1) **extract9's date code is identical to extract13's** — every round-1 finding applies to the Taqrib path (line numbers in his a2 report). (2) **Sanitizer severity-1 (Claude found, Pax confirmed in death_audit.json): the Taqrib conflict override.** When Taqrib disagrees with Tahdhib by >2y, Taqrib's value replaces every Tahdhib date (164 conflicts). At least 8 carry Taqrib values that are themselves misparses; the 4 named cases verified against death_audit.json's span candidates: row 1679 Dawud al-Ta'i — 125 over [160, 165, 139, 140]; row 9215 Amr ibn Zurara — 298 over [238]; row 6243 Yahya ibn Salama ibn Kuhayl — 279 over [170, 179]; row 4807 Ghundar — 197 over [193, 194]. Claude assigned the full 164-override sorting pass (round 3) plus the 432 Taqrib-only rows. This finding touches Step 1A's approved sanitization and the v49fs dataset equally (8+ wrong med_deaths among ~2.5–2.8k); it is reported to Gemini in round 99 with the gate numbers; the fix (parser repair, then re-sanitize) belongs to Item 2. (3) **CORRECTION of the round-1 note (point 6 above): the sanitizer did NOT repair the ×1000 cases.** Its re-harvest uses extract13, which returns 1005 for the phrase; the 360 ceiling discards it; the zone is empty and the old candidates pass through untouched. The "repaired" values Claude saw in Pax's dates table were Pax's own aggregation artifact (per-row min/max over candidate sets — e.g. rows 6508/6592's 104/109 are minima of OTHER candidates in those rows). Pax's per-phrase re-test (round 3, sent to Claude): parse_year over the exact stored phrases (وَعَشْرَة spellings) across extract5–13 = {5: None, 6: correct, 7–13: 1004/1009}; death_candidates() extract8–13 = only 1004/1009; stage-1 v13 itself stores 1004/1009 (entries 7150/7151/7219). **No third parser exists for these rows**; only ~20 stored 100–199 candidates carry teen-word snippets at all, all correctly valued — the band's damage runs through rejection (ceiling/era window), not wrong values. Claude's third-parser claim is refuted on the evidence; if his a2 report names other rows, the same per-phrase test will be run. (4) **Taqrib gaps re-diagnosed**: 1070 shares a line with 1069 (HDR needs line-start); 7117 is editor-bracketed [٧١١٧] (HDR cannot match; inclusion of bracketed entries = Item-2 fix decision); **623: Pax's first window was entry 1623 (substring search — Pax's error, owned)**; the ordered-mark truth is 620, 621, **622 twice** (al-Wazzan, then Ibn Abi Miskin d. 140), 624, 625 — 623 never appears and no entry text hides between the marks. Open question carried to Claude (round 3): edition numbering artifact (duplicate 622) vs genuinely absent entry. (5) Sanitizer severity-2/3 (Claude, plausible, spot-unverified): one zone-primary case where an age-inflated zone value (227) beat a correct old 153; the father-name chunk guard matches عبد الله ~ عبد الرحمن and any بن أبي X ~ any other, and disables when the header lacks بن; member chunks are picked positionally (the keyed s13 file is loaded but used only for a count assert); "flagged" conditions are global counters with no per-row marks; three window tolerances (±20/±60/±40) and two median definitions coexist. All of it feeds the Item-2 parser/sanitizer fix list.

**Step 1B cascade — Mode A/B 1B (2026-11-16).** ent23 scorers (v49fs + ent18 edges/posteriors + graph_v49f; bound_rows verified to reference the shared 9,831-row prefix, 0 mismatches): Mode A Top-1 32/95 = **0.34**, Top-2 64/95 = **0.67** (both identical to 1A), category 37/95 = **0.39** (1A 0.41 — two cases, noise at n=95). Mode B **58/89 = 0.65**, identical headline. Remaining for the gate: fusion v59 medians, Musnad v2, Tirmidhi ρ.

**Step 1B cascade — fusion v59 + Tirmidhi ρ (2026-11-16).** six_books_fused_v59.json: **25,155 scored** (v58 24,918; v57 24,861). Medians vs 1A (v58): Bukhari 0.255 (0.246), Muslim 0.448 (0.435), Abu Dawud 0.213 (0.206), Tirmidhi 0.194 (0.186), Nasa'i 0.170 (0.165), Ibn Majah 0.187 (0.181) — uniform +0.005..0.013 upward drift, coherent with 1,216 new bindable rows raising chain completeness. **Tirmidhi ρ DECLINED**: fused 0.115 → **0.100**, single 0.131 → **0.107** (n 2,180 → 2,207; tirmidhi_validation_v59.json) — a real diagnostic decline against flat-to-up movement everywhere else; carried to Gemini in round 99 as part of the gate picture. (Process note: the first v59 launch died silently — nohup child killed without a trace; relaunched via plain exec auto-backgrounding per the standing lesson, completed in ~26 min.)

**Claude audit rounds 3–4 (2026-11-16, Pax-verified).** (1) **Provenance of the 101–119 stored values RESOLVED**: stage-1's parser wrote ×1000 values (1004/1009, verbatim in stage-1 v13); **death_fix.py** (round 48) re-parsed the stored snippets of all >400 candidates with its own parser parse_ar_num and rewrote them in place (v33→v33f, 17 candidates — incl. Qatada, whose 1007 had vetoed his students in graph binding). parse_ar_num is correct on every teen form EXCEPT 'اربع عشره' (the و-conjunction spelling), which falls through to summation → 104 for 114. Pax's round-3 "min/max aggregation" explanation was WRONG (the 104 sat on its own snippet; row 6508's sanitized median is 108.5 = median(113, 104)); Claude's table reading was right, his "third parser" framing was wrong — the fourth actor was a repair script, not a parser of record. Claude accepted the correction and withdrew the claim. (2) **Override estimate**: ~91 of the 164 Taqrib overrides are Taqrib parse errors (8 proven from raw text + 78 summing-signature + 5 century; direction test 82 higher vs 19 lower in the 3–12y band); 38 look like genuine report differences; 30 unsettled without raw text. His conflict_classes.csv + gains_review.csv to be spot-checked before use. Of the 432 Taqrib-only rows: 37 fall outside Ibn Hajar's century bands, 1 confirmed error (row 6246); his 60–70 wrong-projection stays labeled a projection. (3) **Zone contamination CONFIRMED** (Claude found; Pax verified against death_audit.json big_movers + stored candidates): the sanitizer's closing-zone harvest takes every death clause in the zone — including clauses about other men (comparisons, teacher/student notices) — and the span-median can crown a value between two wrong ones. Verified: Jarhad (875) 61 → 115.5 (Jarir's 170 in-zone); Khalaf ibn Khalid al-Abdi (1592) 271 → 226 (zone {271, 181}); Abu Sa'id al-Khudri (8826, and duplicated in kunya row 2022) 74/138 → 106 (the 138 is an age-summation artifact: 'died at 64, aged 74'); Abd Allah ibn Umar (3482) med 224 from a single foreign clause; Ibn Awn (9719) med 61 from 6 candidates, one his own (150). The kinship filter guards entry openings, not the zone. **Claude's part-(b) assignment: a full contamination census** (every affected v49e4s row, classified by mechanism, with snippet evidence). Fix home: Item 2 (subject-attributed zone harvest). (4) **Entry 623 CLOSED**: the edition prints 622 twice; the second 622 is a misprint for 623; no entry is missing. (5) Claude's coverage observation carried to Gemini round 99: al-Wazzan (Taqrib 622) has no Tahdhib backbone row (v49fs row 630 verified = al-Salihi, Taqrib 621; no row names al-Wazzan).

**Claude audit round 4 (2026-11-16, Pax-verified).** death_fix.py confirmed as the source of all 15 teen-band values in the dates table (parse_ar_num on the exact stored strings). Two mechanism corrections to Pax's round-4 diagnosis, both verified locally: (i) row 6508's miss is the و attached to عشره ('اربع وعشره' matches no TEENS key) → falls to summation 100+4; (ii) row 6592's miss is a DOUBLE SPACE in the stored snippet ('تسع  عشرة') breaking the TEENS substring match → 109; single-space gives the correct 119 (verified: parse_ar_num on the exact stored snippet = 109). death_fix severity-2 (verified): its non-teen path sums the first hundreds/tens/units words anywhere in the snippet ('ست ومئة وهو ابن ثمانين' → 186, passes its own 30–400 gate); it overwrites values with no marker or log (failed repairs stay >400 and are silently dropped by the sanitizer ceiling later); it patched one data version (v33f) and left extract13 emitting ×1000 — any post-v33 harvest, including the sanitizer's re-harvest, is unrepaired. Severity-3: 300s misread ('ثلاثمائة'/'ثلاث مئة' → 103, verified); teen chosen by table order; 'اثنتي عشرة' missed. **Two contamination readings RECLASSED on Claude's pushback (he is right; snippets Pax printed prove it)**: Khalaf ibn Khalid's 271 is his own 181 with his age (90) summed in — one report stored twice, not foreign contamination; Abu Sa'id al-Khudri's 138 is his own alternative report (died 64, aged 74) age-summed — 64 is a genuine alternative report for his death. Both belong to the age-summation class. The foreign-clause class stands on Jarhad (Jarir's 170), Ibn Awn (named others' clauses), and Abd Allah ibn Umar (224 clause, subject pending context). **Census data spec agreed** (Claude round 4): per kept candidate — full untruncated clause, source/speaker, zone-vs-old origin, death_fix-rewritten flag, member chunk, offset in chunk + zone start, 300 chars before / 150 after; per chunk — offsets of any foreign numbered header inside it; classes = the original 4 + kin notices + dated events about others + same-clause-twice, with an explicit undecidable list. Pax to build the instrumented table (the deliverable that lets the census separate comparison passages from notices from slicer bleed).

**Step 1B cascade — Musnad v2 (2026-11-16).** musnad_ahmad_scored_v2.json: **21,812 / 27,028 scored** (Phase-2 canonical 21,656), median **0.265** (canonical 0.264), p10 0.072 / p90 0.569, multi-chain units 133, section clamps 171. Unchanged in substance — the recovery added scored units without moving the distribution. With this, the Step 1B cascade is COMPLETE (Spearman + graph + Layer 3 + fusion v59 + Mode A/B + Tirmidhi ρ + Musnad v2).

**Gemini round 99 — POSTED 2026-11-16 (~11:47 EST).** Full Step 1B gate report (all cascade numbers above; Tirmidhi ρ decline 0.115 → 0.100 stated plainly as a cost) + Claude audit disclosures: (a) the century-rule design item (17 rows, ruling requested); (b) the sanitizer Taqrib-override severity-1 (~91/164 parse errors; Pax proposal: Item-2 fix, gate decided knowing the defect; Gemini to judge gate-blocking or not); (c) zone-harvest defects in two mechanisms (foreign clauses: Jarhad/Ibn Awn/Ibn Umar; age-summation: Khalaf/Abu Sa'id — reclassed per Claude round 4) with the census noted as running; (d) provenance closed (death_fix.py); (e) Claude's al-Wazzan coverage observation. Awaiting: gate verdict on the v49f stack, century-rule ruling, scope calls on (b)/(c).

**Claude audit round 5 — SENT 2026-11-16** with the built census table attached (census_candidates.jsonl: 3,387 kept-candidate records — 1,898 zone-aligned / 893 old-set / 596 synthetic Taqrib / 0 unaligned; census_chunks.jsonl: 1,827 chunks, foreign-header screen flags 690, noisy by construction; census_build_stats.json). Deviations from his spec disclosed in the message: snippets are extract13's ≤50-char truncation (context windows supplied instead: exact offsets + 300 before / 150 after for zone-origin; old-set candidates carry no recoverable offsets and none were fabricated); death_fix_rewrote is a heuristic band flag, not fact. Spot-check of his conflict_classes.csv (done locally): exactly 164 rows, row-id set identical to death_audit.json's conflicts; classes sum to his stated counts (91 Taqrib-error incl. 8 raw-text-proven; 38 report disagreements; 30 undetermined/side-unclear; 3 span century errors; 2 span-incoherent). His part-(b) census is now in his hands.

**Gemini round 99, first dispatch — REFUSED (2026-11-16, 11:42–11:46 EST).** Verifications all passed before sending (title/round-98 latest, aalkeilani@gmail.com Pro, picker 4 Argon / High). Gemini returned the generic refusal ("I'm having a hard time fulfilling your request…") twice — the original reply and the one permitted "Try again" (the composer reverted to Flash-Lite during generation, the same anomaly as round 98; which model generated the refusals cannot be proven from the page). The full round-99 text stands in the conversation as the latest user turn. Recovery plan: re-send split — part 1 = the gate report only (shorter), part 2 = the Claude disclosures after the verdict lands.

**Gemini round 99, part 1 — GATE VERDICT (2026-11-16, 11:47–11:49 EST): THE v49f STACK IS ADOPTED AS CANONICAL, "Ratified With Caveats."** Canonical stack is now: **tahdhib_merged_v49fs.jsonl (11,047 rows) + graph_v49f.jsonl + fit_pass1_ent18 posteriors + layer3_edges_ent18.jsonl + six_books_fused_v59.json + musnad_ahmad_scored_v2.json** (Pass-2 Δ/BT stays frozen at rank5 by design). Gemini's reasoning: strict common cohort flat (0.554) while the frozen cohort rose 0.602 → 0.697; new-edge era violations 1.2% vs 9.7% baseline; fused coverage 25,155 with uniform median gains; Mode B steady 58/89. The costs were ACCEPTED explicitly: Tirmidhi ρ dip (0.115 → 0.100 fused / 0.131 → 0.107 single) and Mode A category 0.41 → 0.39 — "the tax of ingesting 1,216 newly discovered thin entities whose posteriors are still wide." **Phase 3 Item 1 is therefore COMPLETE** (Steps 1A + 1B both ratified); remaining Item-1 work is paperwork only (ONBOARDING.md stack section, BENCHMARKS.md, repo commit, Drive sync). Gemini invited part 2 (century rule + the two severity-1 findings) and stated readiness to adjudicate and scope them into Item 2 — dispatched immediately.

**Claude audit part (b1) — contamination census DELIVERED (2026-11-16, round 5) and Pax spot-verified.** Population: all 2,489 v49e4s rows with med_death. **143 rows contain ≥1 clause about another person; in 106 the stored death year comes entirely from someone else** (91 with reliable identity) — the typical case is a narrator whose entry gives no death date inheriting the NEXT entry's. 15 more rows have medians shifted >2y by foreign clauses (11 by >10y). **Mechanisms: slicer bleed 122 (85%), comparison passages 17, events about others 2, kin notice 1, same-clause-twice 3, teacher-student notices 0.** Separately, **122 rows** have medians shifted or wholly produced by parse errors (summed alternatives, ages added, caliph mapping). His checks: 25/25 hand-checked bleed cases correct; only 1/140 bleed candidates matches the subject's own Taqrib date; known rows come out right after foreign removal (Ibn Awn 151, Jarhad 61, al-Nu'man 66). **Pax verification**: Arbada (row 315) med 163 from a single candidate sourced to Ya'qub ibn Sufyan — and Artat ibn al-Mundhir is the entry immediately following his in the book (Taqrib 298/299 adjacency) ✓; al-Nu'man ibn Bashir (row 5895) candidates {64, 66, 151, 153} with med 108.5 — the 151/153 are Abu Hanifa's own candidate pair (row 9580, med 152) ✓ and removing them leaves median(64,66) = 65 ≈ his stated 66 (median convention) ✓; Khalaf ibn Khalid's member chunk 1803 (titled for al-Abdi himself) contains Khalaf ibn Khalifa's entry text at offset 228 ✓ (bleed inside a correctly-titled chunk — boundary-page carry-over, invisible to title guards); row 3019 (Abd Allah ibn Unama, entry 3468) holds SEVEN of Ibn Awn's eight candidates as zone-origin in its own zone (the comparative-deaths passage sits inside Unama's entry) — Claude's "holds Ibn Awn's whole entry" is loose phrasing for a real fact: the passage lives in the neighbor's text, and the line-start header screen missed it ✓-with-correction. **Two mechanism corrections against the round-99 part-2 text already sent to Gemini**: Jarhad's 170 is BLEED (the clause sits in a قال أبو نصر الكلاباذي notice about Jarir — named in the snippet itself, not Jarir ibn Hazim's entry; Claude's parenthetical attribution is unverified and probably wrong, the bleed-vs-comparison call itself is defensible either way since the clause is foreign) and Khalaf's 181/271 are Khalifa's bled clause (181) and its age-summed twin (271) — NOT Khalaf's own report as both Pax (round 4) and Claude (round 4 reclass) successively held. Abu Sa'id stays age-artifact (74 after removal ✓). Ibn Umar's 224 remains undecidable (old-set, no context). **Census limits (his own)**: 523 rows rest only on old-set clauses (unverifiable from the table); 227 rows have non-entry headers; bleed counts are LOWER bounds (line-start header screen). **Part (b2) extension BUILT** (census_rejected.jsonl, 1,772 records): every death_rejected candidate with its sanitizer reason — 867 pre-sanitizer 'outside tabaqa window' (older lineage), 373 era_window_san, 272 taqrib_conflict (the override population), 91 superseded_by_zone, 85 taqrib_unconfirmed, 84 ceiling_san; 970 zone-aligned with context, 246 old, 556 unaligned (mostly the older-lineage records). Purpose: count correct dates discarded by the zone-primary merge and by the Taqrib override. **Item-2 implication**: the dominant fix is chunk-boundary discipline + subject attribution in the harvest (bleed = 85%), not comparison-passage handling; ~106 rows should become undated once foreign clauses are removed.

**Gemini round 99, part 2 — REFUSED/ERRORED twice (2026-11-16, 11:49–11:53 EST).** Verifications passed (part-1 verdict confirmed latest; picker restored to Argon High before sending). Both the initial reply and the one permitted retry returned generic ERROR messages ("I seem to be encountering an error…" / "Sorry, something went wrong. Please try your request again.") — error-type, not the refusal phrasing of the first dispatch. No century-rule ruling or (b)/(c) scope call obtained; the part-1 adoption stands as the last substantive ruling. The full part-2 text stands in the conversation as a user turn, so the disclosures are on Gemini's record regardless. Recovery: split further — the century-rule item (a) goes alone as a short message; (b)/(c) scope confirmation follows separately (Gemini already signaled readiness to scope them into Item 2 in the part-1 reply).

**Gemini round 99, part 2a — CENTURY RULE RULED (2026-11-16, 11:54–11:56 EST): ADOPT IBN HAJAR'S STATED RULE.** Gemini: purge the tabaqa-window nearest-century heuristic; Ibn Hajar's explicit convention in the Taqrib introduction is the parsing authority ("identity-over-metrics"; the window rule "manufactured 17 orphan century assignments"). Item-2 actions per the ruling: (i) hard-code Ibn Hajar's century-expansion rule into the Taqrib date parsing (Gemini named parse_taqrib.py; in this codebase that logic lives in the extract9/taqrib_deaths_fix lineage); (ii) audit the 17 affected canonical rows against their raw Taqrib strings so the corrected years feed Item 2's re-sanitization sweep. (The reply contained a duplicated ruling block — a generation artifact; the ruling is stated twice, consistently.) Part 2b (override + zone-harvest scope, updated with the landed census numbers) dispatched next.

**Gemini round 99, part 2b — SCOPE RULED (2026-11-16, 11:56–11:58 EST): (b) and (c) are formally Item-2 scope, closed by a clean re-sanitization and a full re-gate.** Gemini's Item-2 execution protocol: (1) **Parser & slicer hardening** — fix the century expansion (per 2a: Ibn Hajar's rule), purge the summation artifacts, enforce strict chunk-boundary isolation so extraction never bleeds across adjacent biography spans. (2) **Corroborated override discipline** — a Taqrib date cannot silently override a verified Tahdhib closing-zone date on a >2y conflict without cross-source corroboration. (3) **Re-gate** — full cascade (v49fs → Item-2 fixes → re-sanitized dates → Pass 1 / Pass 2 / Layer 3 / fusion) evaluated against the frozen Spearman anchor (0.602+), expanded cohort (0.503/0.555+), Mode A, Mode B (0.65), and the Tirmidhi blind baseline, before opening the next queue item. Open interpretation point for the Item-2 plan: the protocol names Pass 2 in the cascade, while the round-95 two-step isolation froze Pass 2 at rank5 — to be put to Gemini with the Item-2 execution plan (the date-consuming layers are Layer 3 era gates, graph binding vetoes, and fusion; Pass-2's own inputs are verdict groups and chains). **ROUND 99 IS NOW FULLY ADJUDICATED: gate verdict (adopt v49f) + century rule (Ibn Hajar's) + (b)/(c) scope (Item 2, with re-gate).** Next: Claude's census part (b2) completes the Item-2 worklist; then the Item-2 execution plan goes to Gemini; then Item 2 execution (its original scope — polarity/idiom purge, hon-slope regularization, residue sweep — plus the audit-driven date work above).

**Claude audit part (b2) — rejected-side census DELIVERED (2026-11-16, round 6); THE DEATH-DATE AUDIT IS CLOSED.** Headline results, Pax-verified where sampled: (1) **Taqrib override**: 144 discarded candidates in **79 rows** were the subject's own correct date replaced by a wrong Taqrib value (8 proven from raw text, 4 century, 67 probable) — refined DOWN from round 3's ~91 (12 rows no longer support "Taqrib error", mostly uncertain identity; row 2263 doubtful — 4 of its 6 Tahdhib dates belong to the next entry, its Taqrib 252 may be right); 16 discarded candidates were foreign (override accidentally right). (2) **Zone-primary merge: NO correct date lost** (21/91 duplicates of surviving values, 20 competing reports, 11 foreign) — Claude's round-2 severity mechanism did no damage on real data; the harm is wrong zone values KEPT (b1), not right ones dropped. (3) **Taqrib-unconfirmed**: 38/85 foreign, 33 competing; one correct date lost via misparse (Zubayd ibn al-Harith's 124 — Pax check: row 8750 med is 120 with the 134 rejected as taqrib_unconfirmed; the 124-vs-134 detail rests on his classification file). (4) **NEW severity-1 — THE CEILING LOSS**: **30 rows have no death date at all** because their only dates parsed as ×1000 and the sanitizer's 360 ceiling dropped them (25 with proper entry headers); 19 more rows keep a date conflicting with a discarded ×1000. **Pax-verified**: Ata ibn Abi Rabah (row 9811) med None, rejected = four ×1000 ceiling_san values (1004/1019/1005/1007 — his real ~114 underneath); al-Sha'bi (row 2667) med None, rejected 403 ×3; Wahb ibn Munabbih (row 6190) med None, rejected 1004/1006. Also named by Claude: Habib ibn Abi Thabit, Ali ibn Abd Allah ibn Abbas, Ibn Abi Mulayka. This is the round-4 "patches data, not code" defect, measured: death_fix repaired v33f only; every later ×1000 was silently dropped by the ceiling. (5) **Jarhad — Claude's offset evidence WINS; Pax's round-6 correction #1 is WITHDRAWN**: chunk 982 contains Jarir ibn Hazim's entry header at offset 467 and the 170 clause at 6,476, followed by "روى له الجماعة" and the 914 header — the clause sits ~6,000 chars inside Jarir ibn Hazim's entry span (Pax re-verified both offsets in the chunk text). Jarhad = slicer bleed, as Claude's b1 originally held; Pax's correction rested on a 300-char context window and a newline-split search string. Row disposition unchanged (61). Claude asked that the dispute go to the design chair; it is resolved by measurement instead — to be reported to Gemini as resolved in the Item-2 plan. (6) Row 3019 reworded per Pax's correction #2 (accepted). **Final design-chair table (rows)**: date entirely someone else's 106; shifted by foreign clauses 15; shifted/produced by parse errors 122; correct date replaced by wrong Taqrib value 79; left undated by the ceiling 30; unverifiable from stored data 523; uncertain identity 227. Claude confirmed he has NOT started the verdict side. Remaining audit paperwork: his b1/b2 files (10) downloading; round 7 to Claude = Jarhad concession + audit closure.

**Gemini round 100, part 1 — ITEM-2 EXECUTION PLAN RATIFIED (2026-11-16, 12:04–12:06 EST).** Workstreams A (date layer A1–A6) and B (verdict layer B1–B2) approved as outlined. Gemini's four named architectural locks: (1) the 3-way corroborated override (A5); (2) chunk-boundary + subject-attributed harvest (A4) — his text independently treats Jarhad as bleed ("foreign closing-zone dates such as Jarir's date into Jarhad"), consistent with the offset measurement; (3) the ×1000 ceiling recovery (A3/A5) — fix parse_year at source before the ceiling; (4) Pass-1 honesty regularization (B2), motivated by al-Nasa'i's runaway α_hon = 9.36. Direction: proceed with A and B, Claude drafting residue classification under Pax's verification gate; part 2 (re-gate cascade + Tirmidhi-baseline and Pass-2-freeze questions) to follow.

**Gemini round 100, part 2 — BOTH QUESTIONS RULED (2026-11-16, 12:07–12:09 EST); ITEM 2 FULLY RATIFIED, A1 AUTHORIZED.** Q1: the Item-2 re-gate compares Tirmidhi against **v59** (ρ_fused 0.100 / ρ_single 0.107) — v56/v57 would conflate Item 1's accepted ingestion costs with Item 2's corrections. Q2: **selective Pass-2 refit** — no blind global refit; check whether Workstream B's purge modified any verdict group entering pass2_delta_pair; if yes, re-estimate Δ_pair and BT for the affected entities and their direct pairs and report the updated Sufyan → al-Zuhri Δ_mem with its posterior SD; if no, Pass 2 (rank5) stays frozen with an explicit zero-mutation note in the re-gate report. Authorization: proceed immediately to A1 — patch extract13, extract9, and death_fix, acceptance gated on Claude's repro scripts passing.

**Item 2, Workstream A — A1/A2/A3 EXECUTED (2026-11-16).** **A1 (parser source fix) DONE, acceptance met**: extract13.py + extract9.py share the rewritten parse_year (first-phrase parser: teen marker consumed with its unit before hundred logic — the ×1000 mechanism dead; أو alternatives keep the first, with the skipped alternative's teen tail also skipped so a shared hundred still lands; bare unit × bare hundred multiplies (ثلاث مائة = 300) while و-glued hundreds add (ست ومئة = 106); singles parse; digits are fallback only), plus DEATH_RE/BIRTH_RE word boundaries (kills the مقتل false hit; ولدت now matches), the kinship scan moved between verb and span, caliph matching longest-first with an explicit year in the span beating the caliph interval (سليمان بن عبد الملك and يزيد بن معاوية added), and decade phrases no longer assume the second century (bare decade intervals; era arbitration belongs to the tabaqa-aware sanitizer). death_fix.parse_ar_num now delegates to the repaired parser (سنة-anchored). **Acceptance: repro_part_a.py = 41 ok / 0 reproduced; repro_death_fix.py clean (D4 alternatives returns 116, the first alternative, judged by eye per Claude's note).** Regression sweep over all 2,660 stored candidate snippets: 246 values change, 0 lost, 26 are ×1000→teen repairs, the rest age-sum/alternative-sum removals — all correct-direction. repro_sanitize.py still shows its 4 cases — those are A5's spec (sanitizer behavior), not A1's. One design subtlety found by the repro: entry 2278 (Sa'id ibn Jubayr, d. 95, tabaqa 3) carries an explicit '[دون المائة]' marker — the century resolver now honors explicit sub-100 markers (دون المائة / قبل المائة in the death clause) and treats only bare fragments as elliptical. **A2 (Ibn Hajar century rule) DONE**: the window-nearest resolver is replaced in both taqrib_join5.parse_taqrib and taqrib_deaths_fix (tabaqa 1–2 literal, 3–8 +100, 9–12 +200, marker-aware). The 17-row review list audited against raw text: 16 changed, all in the rule's direction (288: 'سبع وستين' fragment, tabaqa 1–2 → 67; 4821: 'تسع وخمسين', tabaqa 3–8 → 159); the one unchanged row (6812) is explicit 'ثمان ومائتين' = 208, exactly Claude's caveat. **A3 (Taqrib re-parse) MEASURED**: entries 8,724 → **8,825** (the 1–99 block, 1070, and bracketed 7117 recovered via the HDR fixes — 1–4 digits, mid-line marks, optional editorial bracket; 623 correctly stays absent, the edition prints 622 twice); deaths 1,840 → **2,426**; 758 shared entries changed; poster cases fixed at source (1816 Dawud al-Ta'i 125 → 160; 5032 Amr ibn Zurara 298 → 238; 2278 None → 95); canonical probes unchanged (6809: 154/7, 7245: 253/10). Canonical taqrib_fixed.json regenerates at A6 with the re-link + sanitizer v4. Backups: *.bak_a1 for all five patched files; patchers: patch_a1.py / patch_a1b.py.

**Claude round 7 — audit formally closed on both sides (2026-11-16).** Claude struck the Jarhad objection from the b1 report (the row now reads plain bleed; the offset evidence stays as the record; his 458 vs Pax's 467 for the header offset is an anchor-point difference, immaterial). **Zubayd closed by independent measurement**: the stored clause is 'سنة أربع وعشرين ومئة بعد طلحة بعشر سنين' — the stored 134 is 124 with the relative 'بعشر سنين' (ten years after Talha) summed in; the repaired parse_year returns **124** on that clause (Pax-verified locally), and row 8750's kept 120 with the 134 sitting in death_rejected as taqrib_unconfirmed is consistent with Claude's account. For the upcoming residue-sweep spec Claude asks for three things: the five-class contract, a labelled sample with expected classes, and the proposal-row field list — noted for Workstream B1 prep. Final b1 report (revision 3) downloading.

**Item 2 Workstream A — COMPLETE (2026-11-16).** A1: parse_year rewritten at source in extract13/extract9 (+ taqrib_join5, taqrib_deaths_fix, death_fix delegating); repro_part_a 41/41 ok, repro_death_fix clean; snippet regression sweep 246 changed / 0 lost. A2: Ibn Hajar's century rule (tabaqa 1–2 literal, 3–8 +100, 9–12 +200; دون/قبل المائة marker makes a year literal) replaces the window-nearest resolver; the 17-row list audited against raw text, 16 moved in the rule's direction. A3: Taqrib re-parsed — 8,825 entries (1–99 block, 1070, bracketed 7117 recovered; 623 correctly absent, the edition prints 622 twice), deaths 1,840 → 2,426. A4/A5: sanitizer v4.2 (death_sanitize.py) — strict title guard with an exact-core-equality path, chunk zones cut at the next entry header (3,215 cuts), zone-primary survival band ±5y, the corroborated-override discipline (68 conflicts rejected uncorroborated, 65 corroborated and joined, vs ~170 silent overrides under v3), and a provable-misjoin guard that neutralized **249 ism-mismatched Taqrib attachments** (a relink-quality finding: e.g. row 199 carried Ishaq ibn Umar's tabaqa for Ibrahim ibn Salim). Claude's repro_sanitize: 6/6 ok. A6: candidate refresh (death_candidates ∪ death_rejected re-parsed with the repaired parser: 149 ×1000 + 324 value repairs) → **tahdhib_merged_v49gs.jsonl: 3,140 dated rows vs 2,775 in v49fs (+365 net; gained 368, lost 3, medians changed 393)**. All six probes correct (Ibrahim ibn Sa'd 183, Ma'mar 152.5, al-Awza'i 157, Budayl 258, Ibn Tulayd None, al-Farawi 253). Census poster cases fixed: Ata ibn Abi Rabah None → 115, al-Sha'bi None → 105, Wahb None → 114, Dawud al-Ta'i 125 → 162.5, Amr ibn Zurara 298 → 238, Yahya ibn Salama 279 → 175.5, Ibrahim ibn Salim 227 → 153.5. The 3 lost rows (108, 1186, 2067) are documented: two implausible-tabaqa attachments era-erasing tight candidate clusters, one foreign old set correctly rejected with its zone source unrecoverable. Named residuals the sanitizer cannot mechanically repair (foreign clauses inside old sets / mis-sliced chunks): Arbada 163, al-Nu'man ibn Bashir 108.5, Jarhad 115.5, Ibn Awn 91 (member_rows in v34 index space — no zone harvest), Khalaf al-Abdi 181 (stage-1 chunk contains Khalifa's entry under al-Abdi's own title).

**Item 2 Workstream B1 (Pax side) — purge executed (2026-11-16).** A blanket recompute with the v32 reducer was measured and REJECTED (1,715 groups would lose grading — the stored obs descend from a richer later lexicon lineage than build_v32_final's tables). The surgical polarity purge instead: pure-jarh groups carrying hon = 2 (a false top-honesty signal; the canonical V3 lexicon maps these phrases to hon None, and both conventions coexisted in the data — ضعيف alone: 1,261 groups at [None, 1] vs 953 at [2, 1]) — **1,173 groups fixed in tahdhib_merged_v49hs.jsonl**: 1,166 mem-axis jarh (ضعيف، منكر الحديث…) hon 2 → None; 6 hon-axis jarh hon 2 → 0; 1 ليس بثقة (row 1603, al-Nasa'i) [2, 4] → [0, None] per the Q3 convention. P2 (positive phrases at hon 0): zero. The Mizan-guard idioms measured: ليس بحجة occurs 0 times as a stored phrase; أتخذه عند الله حجة occurs once (row 9830) and is correctly [2, 4]. ليس بثقة added to lexicon_axis.json (hon 0, mem None) so the Q3 patch is durable at source. **Q2 check (Gemini's selective Pass-2 rule): TRIGGERED** — 14 delta_pair students have purge-touched groups (2145, 2504, 4008, 4073, 4420, 4892, 4952, 5197, 6070, 6265, 6400, 8936, 9002, 9638); Sufyan ibn Husayn (2156) is NOT among them. Audit: b1_purge_audit.json. Claude's 818-record critic-identification table is in flight (round 8); the TT residue and B2 regularization (inside the ent19 refit) remain.

**Claude account switch (user directive, 2026-11-16).** The enasalani8@gmail.com account is retired — its sign-in kept demanding one-time codes from a mailbox Pax cannot read, and the session was lost mid-reply during the round-8 dispatch. Abdulwahab created a new paid Claude account under aalkeilani@gmail.com (Google SSO, the same saved Google login as Gemini) and directed: forget the old account, re-onboard the new Claude from the beginning. The new onboarding pack (docs lineage: claude_onboarding_v2.md in the prototype dir) restates the lane, Gemini's three guardrails, the operational answers from the first onboarding, and the inherited state (date audit CLOSED and applied — v49gs 3,140 dated; polarity purge done — v49hs) so nothing is redone; first assignment is the same residue sweep (818 records, spec + labelled sample attached). The old account's audit deliverables are all local files, so no work product was lost; only its unfinished round-8 reply is unrecoverable, superseded by the fresh dispatch.

**Courier workflow (2026-11-16, later).** Pax's cloud browser could not sign in to the new Claude account either: claude.ai's Cloudflare check loops on the datacenter/automated fingerprint even with Abdulwahab driving the live window himself (the earlier enasalani8 sign-in succeeded only intermittently). At his direction the relay now runs with Abdulwahab as courier: Pax supplies the prompts and files (via expiring Muse-storage links), he pastes them into his own Claude chat and carries the replies/files back. First package sent: onboarding prompt + claude_round8_spec.md + unresolved_all.jsonl. Awaiting Claude's restatement and the 818-row table through him.

**B2 regularization — machinery built and smoke-tested (2026-11-16).** fit_pass1_ent19.py = ent18 fit + the ratified hon-axis prior ln α_k ~ N(0, 0.5²) on every critic (α_k = exp(labar + δ_k); replaces the δ-only sd-0.25 prior; mem axis untouched). Motivation measured on ent18: hon abar 4.24 with Ibn Hibban α = 452, al-Daraqutni 61.9, al-Nasa'i 11.0 (ln α mean 1.44 ± 0.44) vs a sane mem axis (abar 1.46). Smoke test on v49hs (pre-sweep): FD gradient check 9.7e-09; **hon abar 4.24 → 1.03**; own-validation Spearman all 0.557 / n≥3 0.630 — statistically identical to ent18's 0.558 / 0.630, i.e. the runaway slopes were buying no accuracy. The production ent19 refit runs on the final B dataset once Claude's 818 table is applied; the re-gate (frozen-cohort Spearman via the validated harness, graph/Layer-3 rebuilds, fusion, Mode A/B, Tirmidhi vs v59, selective Pass-2 for the 14 purge-touched students) follows.

## Item 2 Workstream B — Claude round 8 RECEIVED + verified (2026-11-16, via user courier)
- Deliverable integrity: 818/818 rows, entry/phrases/class echoes exact; 580 proposals (520 high / 46 med / 14 low), 238 no_proposal; 281 distinct critics; typed reclassifications exactly the 5 he named (209 noise; 1358/3691/6017/6080 comparative); raw class proposals 178 SV / 19 CR / 4 LA / 9 noise. **Labelled sample 7/7 PASS** (incl. entry 113's two records correctly distinguished).
- Claude flags verified: 917/918 — source text confirms **al-Shadhakuni** ("سمعت سليمان بن داود الشاذكوني يقول: قدمت على جرير"), old note (Ibn Harb) wrong; his low-confidence call was right. 5703 Mushkudana correction accepted. 2570/2571 cluster adjudicated record-by-record (keep raw 643–646 at 2571 + typed 153 at 2570 — al-Zuhri praising al-A'mash, correctly homed; drop typed 157/158/159 as twins).
- **Twin rule (77 pairs, phrase-location audit): the rebound (raw) shard's homing is right; the typed shard's copies are off by one entry.** 68 pairs phrase-occurs ONLY in the raw entry's span; 3 ELSEWHERE incl. raw span; adjudicated exceptions: typed 47 kept (distinct Ibn Abbas verdict, re-homed 865→866), typed 153 kept (false twin). Raw records' homing independently confirmed: rebound row_uid vs entry-field row agree 205/205 where unique.
- **Typed-shard homing defect is NOT confined to the residue**: full typed audit — 269 match / 96 multi-incl-self / 104 phrase-uniquely-in-next-entry / 114 not-found / 25 other. Full audit of EXISTING v49hs groups (homing_audit2.py; homing_audit_result.json; two independent runs agree exactly — an intermediate delivered summary was garbled, the underlying counts never differed): of 27,119 groups, 1,401 are decidable by a unique phrase location — 1,195 match, **204 sit uniquely in the NEXT entry's span (14.6% of decidable; 121 rows, 54 critics; all true mis-homes between different men — Qays b. Rafi'/al-Rabi', Layth b. Sa'd/b. Abi Sulaym, Hisham b. Zayd/b. Sa'd, al-Hasan al-Nawfali/Ibn Umara, Yahya b. Mu'alla/Ibn Ma'in...)**, OFF_−1 = 2 (defect is one-directional). A further 3,441 groups locate uniquely in a non-adjacent span — a mixed instrument-artifact bucket (formulaic phrases whose exact string is rare in the text, e.g. 'ذكره في الثقات' uniquely matching Ibn Hibban's own entry at span 1538, plus genuine cross-entry quotations) — and 22,277 are unjudgeable by this instrument. Mis-homed list saved (homing_mishomed_groups.json). NOT fixed here (beyond Item-2 scope; every downstream number consumed them) — goes to Gemini in the re-gate report as a proposed homing-repair item.
- Application plan v2 (apply_sweep2.py): group 442 / bt 58 / link 7 / doctrinal 3 / drop_duplicate 68 / drop_noproposal 238 / drop_noise 1 / holdout 1 (line 218, joint preface, attribution uncertain — dropped deliberately). Rebound row_uid is the primary homing authority (covers all 818; resolves the 84 ambiguous-entry + 3 zero-row records); span re-homing applied to 45 typed records. Line 76 dropped (phrase already in dataset under Ibn Mahdi — relayed verdict, precision over recall). Critic canonicalization: canon_names() + overrides (al-Daraqutni, Abu Ahmad b. Adi, al-Shafi'i, Abu Hatim, Hisham b. Isma'il al-Attar) + line overrides (131 Ibn Wara — confirmed in text; 629 Abu Ali al-Husayn b. Ali al-Naysaburi — confirmed "وزاد: مأمون"); ordered-token subset rule (the naive set-subset rule wrongly collapsed 41 records onto bare 'عبد الله' — caught and fixed).
- **Reducer reality check**: reduce_patched/reduce_group is exact-match only (LEX_BY_PHRASE ~50 + PTAB-normalized + TOKEN_FALLBACK via tokens). The 818's phrases are clause-level; ~all reduce to [None,None] directly, and token_for (SEMANTIC_DEFAULT substring) tags only 4/384. The sweep's fit value therefore requires clause classification into the established token set (POS_STRONG…FATAL_JARH) — **Claude round 9 dispatched via courier 2026-11-16**: sweep_clauses.jsonl (437 records with phrase text; typed 317 / raw inherit-or-segkey 72 / raw seg-slice 53, minus 5 phrase-less holdouts) + claude_round9_spec.md (closed token set with TOKEN_FALLBACK tiers spelled out, Bukhari coded-jarh rule, NONE for non-verdicts). Pax verifies (polarity sampling + all severe-tier assignments) before groups are built.
- Pending on round-9 return: build groups (pool per tt_merge convention; merge into existing groups with min-obs floor preservation; sources 'sweep_r8'; whitelist additions for verified new critics) → tahdhib_merged_v49is.jsonl + bt_sweep/link_sweep/doctrinal_sweep side files → production ent19 refit → re-gate cascade.
- Sweep prep completed while round 9 is with Claude (2026-11-16): side files written in merge_v32 stream formats (bt_sweep.jsonl 58, link_sweep.jsonl 7, doctrinal_sweep.jsonl 3, each with row bindings); apply_sweep_final.py built and scaffold-tested dry (423 pools → 410 new groups + 8 merges into existing groups + 5 no-phrase holdouts; only 3 groups score before round-9 tokens, as expected — the tokens are the unlock). On round-9 return: one run produces tahdhib_merged_v49is.jsonl + sweep_apply_audit.json + critic_whitelist_v2.json (verified-new critics added). Re-gate harness located: frozen_eval_ent18.py (frozen-cohort + common-cohort Spearman, reproduces the locked 0.602 ent15_plus baseline as its own check); fit_pass1_ent19.py line 20 re-points to v49is for the production run.
- Homing audit ELSEWHERE bucket characterized (2026-11-16): two samples show two artifact mechanisms — far-earlier unique locations (diffs −207…−5612, genuine cross-entry quotations, from the distinctive-phrase sample) and formulaic short phrases whose exact string occurs once in the whole text ('ذكره في الثقات' → span 1538, Ibn Hibban's own entry; dominant in the full-bucket sample). Neither is mis-homing evidence. The reportable defect stays the 204 adjacent OFF_+1 groups.

## Item 2 Workstream B — sweep APPLIED; RE-GATE COMPLETE (2026-11-16)
- Claude round 9 received via courier (round9_clause_tokens.jsonl): integrity exact (437/437 lines, 454 tokens, counts reproduce his table: POS_STRONG 118, POS_MILD 115, POS_WEAK 2, FIDELITY_NEG 23, JARH_MILD 35, JARH 44, JARH_STRONG 27, FATAL_JARH 8, NONE 82, LISTING_POS 0; zero misalignment). His danger flags verified: lines 681 (Ikrima defence cut into 'يكذب' substrings) and 734 (charge belonging to another critic; al-Dhuhli endorsed) both NONE — polarity traps disarmed. 28 bad-phrase records NONE'd (25 basis-flagged + spot checks). Severe tier eyeballed (35 assignments): sound, incl. L350 (subject IS Anbasa — FATAL stands) and L494 (already PAIR-scoped to al-Zuhri).
- Name fixes applied at binding (14, from the round-8 notes' own text): Abu Nu'aym split (L23 al-Fadl ibn Dukayn / L184 al-Asbahani); Muhammad ibn Ishaq split (L258 ibn Yasar / L331+L376 Ibn Khuzayma / L639 al-Saghani); Abu Sa'id truncations (L209 al-Ashajj / L570+L775 al-Haddad); هيب→وهيب بن خالد (L480/694/772); رقاء→ورقاء بن عمر اليشكري (L138); L783 rebound Bishr→Sufyan al-Thawri (the praise was Sufyan's, relayed). Piety-only praise: 11 records NONE (no hon-only token exists — referred to Gemini as F2/Q4).
- APPLICATION (apply_sweep_final.py, two bugs caught in verification: reduce_group's fallback reads semantics BEFORE tokens, so r9 tokens must live in 'semantics'; first write scored only 3 groups, fixed and re-run from v49hs): **tahdhib_merged_v49is.jsonl** — 346 new groups (ALL scored) + 8 merges, 69 all-NONE pools held out; rows 11,047, no row lost groups, entry/death fields untouched. Sweep side files: bt_sweep.jsonl (58), link_sweep.jsonl (7), doctrinal_sweep.jsonl (3). critic_whitelist_v2.json: 177 → 377 (verified full names only). Audit: sweep_apply_audit.json.
- C1 Pass-1 ent19 (production, B2 prior active; input v49is): 6,529 posteriors. **Frozen cohort 0.708** (ent18 0.697; anchor 0.602); **common expanded 0.581** (ent15 0.555, ent18 0.554); fit-internal 0.577 / 0.645 (n≥3); new-rows-only 0.295 (n=379). B2 production alphas: abar_hon 4.235 → 5.368; Ibn Hibban 452.5 → 84.4 (tail compressed); al-Daraqutni 61.9 → 63.5; al-Nasa'i 11.0 → 20.6.
- C2/C3: graph unchanged (bindings are textual; dates act at Layer 3). **Layer-3 ent19b** (rank5b deltas): 127,848 edges, mean P_link 0.7584 (ent18 0.7612); 5,601 edges (4.4%) changed >0.001, mean |Δ| 0.377 — era-gate flips (0.047↔0.922 pattern) from corrected dates; 65,190 edges touch a date-changed row; sama clamps unchanged 151/68.
- Pass-2 selective refit (Q2): estimator re-run on ent19 posteriors (fit_pass2_rank7.py); **pass2_delta_pair_rank5b.jsonl** = rank5 with 51 records re-estimated for 31 affected students (14 purge + sweep-affected), 1 pair unestimated, BT frozen at rank5 (58 new comparatives preserved un-fitted). Sufyan → al-Zuhri Δ_mem canonical UNCHANGED −0.641 ± 0.59 (2156 ∉ affected set); full-refit diagnostic −0.482 ± 0.386.
- Mode A (ilal_score_ent24, ILAL_BOUND=ilal_bound_ent3): **0.33 / 0.65 / 0.38** (1B: 0.34/0.67/0.39). Mode B (ilal_score_b_ent24): **57/89** (58/89). Flat.
- C4 fusion v60 (fusion_v49e9; NOTE: the first completion notice was a garbled delivery — the real run took 34 min; a duplicate re-run was killed): **25,124 scored** (v59 25,155); medians UP uniformly — Bukhari 0.283 (0.255), Muslim 0.496 (0.448), Abu Dawud 0.243 (0.213), Tirmidhi 0.231 (0.194), Nasa'i 0.203 (0.170), Ibn Majah 0.220 (0.187). Musnad v3 (musnad_fusion6): 21,787/27,028, median 0.312 (v2: 21,812 / 0.265).
- **Tirmidhi (Q1 comparator v59): ρ_fused 0.100 → 0.088; ρ_single 0.107 → 0.100 (n=2,204)** — declined again; per-grade medians monotone (0.130/0.194/0.219/0.228/0.240/0.237). Internal gates up, external ρ down — the 1B pattern repeats.
- Round-101 report sent to Gemini (Argon High) with Q1 ratification of the v49is/ent19/rank5b/ent19b/v60 stack, Q2 Tirmidhi calculus, Q3 homing-repair placement (F1: 204 confirmed off-by-one groups), Q4 hon-only token (F2), Q5 TT-residue deferral (F3). Rulings pending at this entry's writing.

## Round 101 — Gemini rulings on the Item-2 re-gate (2026-11-16, Argon High)
- **Q1 RATIFIED**: the Item-2 stack is canonical (v49is + graph_v49f + ent19 + layer3 ent19b + rank5b with BT frozen at rank5 + fused v60 + musnad v3). Gemini's reading: the +0.027 common-cohort jump on identical narrators proves the purge + sweep removed real label noise.
- **Q2 ACCEPTED**: Tirmidhi ρ 0.088/0.100 is the hygiene tax; execution order UNCHANGED (4 → 3 → 5 → 6 → 7), Item 7 NOT pulled forward. His mechanism: sharpening single-unit chain scores lowers unit-level ρ whenever al-Tirmidhi's grade rests on external shawahid/mutaba'at; per-grade medians stay monotone. Added diagnostic: after Item 4, run a fast cluster-level Tirmidhi correlation readout as a preview before Item 3.
- **Q3: Item 2b BEFORE Item 4** (not folded into Item 5): (1) re-home the 204 OFF_+1 groups with dedup; (2) boundary-sibling check on the 121 host rows (short groups whose text sits in the chunk tail); (3) death_manual_overrides.json for the 5 F5 residuals (al-Nu'man ibn Bashir 64/65, Jarhad 61, Ibn Awn 151, Arbada, Khalaf al-Abdi) with textual citations; (4) fast verification — ent20 refit, affected Layer-3 edges, frozen/common Spearman + Mode A/B must hold or improve.
- **Q4: piety-only praise stays NONE** (classical mustalah + the thin-narrator promotion argument) — matches the application as built.
- **Q5: TT residue DEFERRED/CLOSED.** F4 legacy critic tail: leave inert (whitelist gates the fit anyway).

## Item 2b EXECUTED — gate FAILED on group moves; overrides verified free (2026-11-16; round-102 ruling pending)
- Execution (per round-101 scope): 204 manifest groups re-homed (60 moved, 143 merged under pooling convention, 1 removed — entry 252's owner has no backbone row); owner resolution by exact span-header match for duplicate entry numbers. Boundary siblings: 27 more groups re-homed (7 moved, 20 merged). Date overrides applied (death_manual_overrides.json): Jarhad [61], Ibn Awn [151] (relative clause: Abu Awn = his kunya, 131+20), al-Nu'man kept {64,66} (median 108.5 → 65), Arbada + Khalaf al-Abdi cleared to undated. Output tahdhib_merged_v49js.jsonl (11,047 rows, 27,301 groups, dated 3,138).
- Verification (ent20): frozen 0.708 → 0.692; common 0.581 → 0.554; internal n≥3 0.645 → 0.630; Mode A Top-1 31 → 27 (Top-2 62 → 61, Category 36 → 37); Mode B 57/89 identical; Layer-3 mean flat. Criterion was hold-or-improve — FAILED on every Pass-1 point estimate.
- ABLATION (decisive): v49is + overrides only (no moves) refits to EXACTLY ent19's numbers (0.708 / 0.581 / 0.645 / 0.295). The entire cost sits in the group moves; the overrides are free. Reading: phrase location cannot distinguish a verdict ABOUT the host quoted in the next entry's span from a mis-homed verdict — cross-entry quotation is rampant (the 3,441-group ELSEWHERE bucket). The 77 twin pairs are not impeached (both copies existed; rebound homing independently verified).
- Pax recommendation to Gemini (round 102): revert the moves, keep the overrides, proceed to Item 4 on ent19 + override dates. Ruling pending.

## Round 102 — Gemini rulings; Item 2b CLOSED (2026-11-16)
- **Q1 RATIFIED without decomposition**: group moves REVERTED (his mechanisms: cross-entry comparative citations about k−1 inside span k; min-floor pooling downward bias on the 143 merges). The 204 manifest is a measured negative. **Final canonical stack: tahdhib_merged_v49js.jsonl (= v49is groups, 27,465, + the 5 date overrides; dated rows 3,138) + graph_v49f + fit_pass1_ent19 posteriors + layer3_edges_ent19c (rebuilt on override dates, mean P_link 0.758) + pass2_delta_pair_rank5b (BT rank5 frozen) + six_books_fused_v60 + musnad_ahmad_scored_v3.** The moved variant is preserved as tahdhib_merged_v49js_moved_rejected.jsonl.
- **Q2 AUTHORIZED**: Item 4 on this stack with three rules — (1) speech-boundary slicing replaces matn_of's fixed 1,400-char cutoff (slice after the terminal attribution frame; window only as fallback); (2) Muslim ihala inheritance: stubs (<8 content stems) inherit the preceding full-matn parent's stem signature (same book/chapter + Companion anchor; named-shaykh variant for بمثل حديث فلان); unresolvable parents → leave un-clustered (the Case-1194 failure mode); (3) readouts: rebuilt 7-book cluster count, Musnad corroboration delta, muttafaq recovery (14 → ~32?), then the cluster-level Tirmidhi readout BEFORE Item 3.

## Round 102 rulings executed; Item 4 COMPLETE (2026-11-16; round-103 report sent)
- Item 2b closed per round 102 (see the entry above): canonical = v49js (v49is groups + overrides) + ent19 + layer3 ent19c + rank5b + v60/v3.
- Item 4 (cluster_stem2.py + cluster_fuse11.py): speech-boundary slicing (first Prophetic-speech frame ≥60 chars in the first 4,000; 1,400-char rule as fallback only) changed 16,257/57,953 matns. Ihala: 606 stubs, 507 inherited a parent signature, 99 left un-clustered. Clusters 3,131 → **3,400**; Ahmad units clustered 3,896 → **4,269**; Ahmad-delta clusters 1,068, median delta +0.095 → **+0.109**. **Muttafaq B&M clusters 14 → 18, fused median 0.497 → 0.589** (genuine stem overlap, no seeding; spot-checked pairs are clean). New canonical cluster layer: seven_books_clusters_stem2.json + seven_books_clusters_fused_stem2.json.
- Cluster-level Tirmidhi readout (fast diagnostic): only 155/2,204 graded Tirmidhi units are in multi-unit clusters; on that subset unit ρ 0.139 vs cluster-mean 0.134 vs cluster-pooled 0.043 — NO lift (small, self-selected subset; full treatment stays with Item 7).

## Round 103 — Item 4 RATIFIED; Item 3 protocol set (2026-11-16)
- Item 4 canonical: seven_books_clusters_stem2 + fused_stem2. Gemini's Item-7 note: the Tirmidhi drag sits in the 2,049 unclustered units (his Hasan rests on cross-Companion shawahid our same-Companion clustering cannot capture); cluster-POOLED drops because weak Tirmidhi routes join strong clusters.
- Item 3 protocol (round-94b firewall CONFIRMED): tune on Mode A (n=95) / Mode B (n=89) only; single blind evaluation on the 75/92 Daraqutni chain disputes; mursal terminal penalty as a separate additive ablation. NEW guardrail — **Step 3A denominators first**: Mode A chains with a hub H carrying ≥2 peer branches in stem2 clusters; Daraqutni disputes with both chains inside daraqutni_gold vs corpus-lookup. **Step 3B two-tier hop-shift**: Tier 1 — when cluster peers agree on H → T* and S diverges to H → T′, shift the divergence penalty onto (S → H); Tier 2 — for unclustered chains, if (H → T′) is weak/unattested, H is a high-reliability hub (η_H^mem > τ_hub) with strong attested teachers and η_S^mem < η_H^mem, route a fraction λ_shift of the (H → T′) deficit onto (S → H). **Step 3C**: freeze and evaluate blind.

## Item 3 Step 3A — denominators measured (2026-11-16; round-104 calibration pending)
- Mode A (n=95): Tier-1a (stem2 cluster, own Companion route, hub with ≥2 peer branches) = **2/95**; Tier-1b (same-Companion corpus branch table over all 58,865 bound chains) = **11/95** (6 with a real peer-majority divergence); any-Companion cluster = 63/95 (not this route's trunk); full corpus = 94/95 (vacuous). Explicit same-hadith peer trunks are rare — Tier 2 (single-chain hub-outlier λ_shift) must be the primary Mode A mechanism. Branch table saved: hub_branch_table_v60.json (5,272 hubs).
- Daraqutni: 92/92 carry hub+erring+correct_side in the gold; no bound competing chains exist — 3C branches must be assembled (student → hub → corpus upward path). The round-94 "75" is not identifiable from the frozen fields; Pax proposed the operational denominator = assemble-and-score count, reported with the 92. Gemini to confirm, plus the deficit definition (vs median attested alternative; Tier-1 variant vs peer-majority T*).

## Item 3 — COMPLETE, held-out result is a measured null for branch comparison (2026-11-16; round-105 ratification pending)
- Round-104 rulings: Tier-2-primary confirmed; operational Daraqutni denominator confirmed (assembled 92/92); hybrid deficit reference; **Conservation Rule** (subtract λ·deficit from L(H→T′) as it is added to L(S→H); total chain loss invariant).
- 3B grid (ilal_score_ent26.py; λ=0 reproduces 31/62/36 exactly): frozen **τ_hub = 0.0, λ_shift = 1.0** → Mode A Top-1 **34**, Top-2 **67** (flips +10/−7, McNemar n.s.); λ=0.25 hurts (30) — conservation prediction borne out; Tier-1 deficits fired in only 3 cases. μ_mursal = 0.147 (median positive Mode A deficit, by rule). Mode B structurally inapplicable (single-hop branches, no upward path in its data model) — untouched at 57/89.
- 3C blind (daraqutni_eval_item3.py): baseline local split **75/92** (stratum-1 distinct-upward 22/25, stratum-2 53/67); frozen transfer **74/92** (stratum 2 −1: Tier-2 deficit over-applied where the erring branch's upward path AGREES with the rival trunk); + μ_mursal back to **75/92**. Pax recommendation to Gemini: scoped adoption for within-chain blame ranking only; no branch-comparison shipping; any gating refinement needs a fresh held-out benchmark.

## Item 5 Step 1 — graph integrity finding (2026-11-16; round-106 re-scope ruling pending)
- Item 3 ratified (round 105): ent26 transfer scoped to within-chain Mode A ranking only; branch comparison stays λ=0; μ_mursal unwired; **Daraqutni 75/92 logged in BENCHMARKS.md as a permanent external metric** (stratum 1: 22/25, stratum 2: 53/67).
- graph_v49f does NOT enforce bidirectional union: teachers-direction 69,525 edges, students-direction 73,793, intersection only 15,470, union 127,848 (= the Layer-3 edge set exactly — downstream has silently used the union). Era plausibility (dated samples): teachers 83%, students 78%, intersection 92% — uid space correct, bindings independently noisy.
- Gaps: 1,668 rows empty graph students despite students_n>0 (al-Zuhri students EMPTY, dataset says 155); 1,230 empty teachers; 544/951 rows under half the extracted counts. Malik → al-Zuhri, Hisham → Urwa, Ibn Uyayna → al-Zuhri absent from BOTH directions. Present already in graph_rank2d (Phase-2 canonical) — long-standing.
- The ≥5 co-transmission worklist vs the union = 3,717 pairs (Hisham → Urwa ×1,059) — dominated by extraction gaps, not truncations. Pax recommended re-scope (b): rebuild the lists by re-binding the raw روى عن/روى عنه name lists with current machinery → graph_v49g, then pointer-audit the residue, then full re-gate. Gemini ruling pending (round 106).

## Round 106 — Item 5 re-scope APPROVED; Item 5 EXECUTED (5A/5B/5C) (2026-11-16; round-107 report sent)
- Round 106 ruling: re-scope (b) approved — rebuild graph_v49g from the raw روى عن/روى عنه lists (Tier A reciprocal first, Tier B era-gated unilateral, kin-token resolution, provenance tags), then 5B residue pointer audit, then 5C full re-gate (Frozen 0.708 / Mode A 34-67-36 ent26 and 31/62/36 unshifted / Mode B 57/89 / Daraqutni 75/92 must hold or improve).
- **5A rebuild (graph_rebuild_g7.py; seven measured iterations)**: root causes found — rebuild5's zone caps (teachers 6,000 chars) + header-block guard emptying hub lists; pos_of anchors mention-anchored for some rows (Malik); spans_c snippets unmatchable in raw form (all matching must be normalized). Final: normalized assembly (c), global normalized-core span search (9,206/11,047 rows; 1,841 span-less rows on era-filtered legacy carry), marker-bounded zone extraction, Tier A mutual-top-choice, Tier B birth-aware era gate, kin head-filter, Tier-A-only era relax for unknown-birth long-lived students (gap ≤85). **graph_v49g: 88,217 edges; era plausibility 0.987 (target >0.95 MET); empty students 1,668 → 770; empty teachers 1,230 → 966; canaries 5/5 (Malik → al-Zuhri reciprocal, Hisham → Urwa kin, Ibn Uyayna → al-Zuhri reciprocal, Shu'ba → Qatada reciprocal, al-Zuhri students 115).** Side findings: row 10821 is a duplicate Item-1B synthesis of al-Zuhri (d. 125 vs backbone 124); row 8261 header embeds a chain fragment.
- **5B pointer audit (≥10 hops; item5_pointer_audit_ge10.jsonl)**: 1,651 residue pairs (54,922 hops) — A name-in-student's-list-unbound 716 (binder gaps, e.g. Yahya al-Ansari → al-Zuhri 514×), B teacher's-list-only 291, C absent-from-both-lists 437 (Tahdhib list incompleteness), D student span-less 82, E teacher span-less 125. Only 361 were in the legacy union. Nothing injected (pointer-only rule held).
- **5C re-gate (layer3_edges_ent20g: 88,217 edges, mean P_link 0.824 vs ent19c 0.758)**: Frozen Spearman 0.708 holds (Pass-1 untouched). Mode A unshifted **32/63/35** (gate 31/62/36); Mode A frozen transfer **37/68/35** (gate 34/67/36) — Top-1/Top-2 improve, category −1 both. **Mode B 51/89 (gate 57/89) — FAILS; ablation decisive: new L3 + old graph = 57/89, old L3 + new graph = 51/89 — the entire cost is the graph as Mode B's attestation source (churn 14 lost / 8 gained).** Daraqutni: baseline **74/92** (gate 75/92), frozen transfer 75/92, +mursal 76/92.
- Round-107 report (regate_report_r107.md) questions: Q1 adopt v49g+ent20g for Layer-3/Mode A now or hold all pending Mode B? Q2 targeted A+B resolution pass (1,007 list-attested pairs, biographical disambiguation only) then re-gate before Item 6? Q3 synthesis-duplicate audit for row 10821 class — backlog or Item-6 prep?

## Round 107 — Gemini rulings on Item 5 (2026-11-16): HOLD adoption; Step 5D ordered
- **Q1: HOLD** — no split stack. graph_v49g adoption waits for one sub-step (5D), then re-gate Mode A / Mode B / Daraqutni on the completed graph.
- **Q3 FIRST: synthesis-duplicate audit** over the 1,172 Item-1B class-(b) syntheses (uids 9875–11046): normalize بن/ابن, hamza, ة; match vs backbone rows 0–9874 within ±10 death years or ±1 tabaqa; tombstone confirmed duplicates into canonical backbone UIDs (merge/dedupe non-redundant verdict groups, re-point references); strip row 8261's trailing chain fragment (عن: رجل) from its header core. Rationale: duplicates tie with backbone rows in candidate scoring and collapse the Tier-B margin — a direct cause of class A/B abstentions.
- **Q2: targeted biographical resolution pass** on the 1,007 class A (716) + B (291) pairs after dedup: re-score the specific unmatched list strings; shuhra/patronymic aliases allowed (الزهري/ابن شهاب → 9437; يحيى بن سعيد by era gate) with era + regional-hub confirmation; recover one-sided D (82) / E (125) pairs from the spanned side; class C (437) stays strictly un-injected. Rebuild graph_v49g + layer3 ent20g.
- **Critical catch (Gemini)**: sama clamps in ent20g dropped to 50 pos / 27 neg (from 151/68) because the builder only iterates graph edges — union all 379 sama_e4 pairs into the Layer-3 edge domain so every majority-vote clamp stays active.
- 5D report must carry: updated edge count, era plausibility, active sama clamps (151/68), re-gated Mode A / Mode B / Daraqutni.

## Round 108 — Step 5D EXECUTED (2026-11-16; report sent, ruling pending)
- **Dedup**: audit v2 (nasab-prefix ≥8 / Jaccard ≥0.55, hard death-conflict reject) over the 1,172 syntheses: CONFIRMED 4 + strong PROBABLE 26 → **30 tombstoned into tahdhib_merged_v49ks.jsonl** (123 groups moved, 24 exact duplicates deduped; 10821 → 9437 with 6 groups). Held: 69 short-name PROBABLEs (232 groups, precision-over-recall), 16 AMBIG, 123 GATE_FAIL. No Pass-1 refit (1874 precedent). Row 8261's fragment cut in the rebuild core (ايضا split), stored header untouched (posterior keying).
- **Resolution pass**: graph_v49g2 = **88,405 edges**, era **0.987**, canaries 5/5 (al-Zuhri students 141), worklist ≥5 down to 3,239. Resolved **664** residue pairs (A 416, B 163, D 27, E 58; prov list_resolved); 538 remain unresolved (target not among the item's candidates, or era veto). Class C untouched.
- **Sama union**: layer3_edges_ent20h = 88,697 edges (+292 sama-only), mean P_link 0.823; active clamps now the FULL majority counts **245 pos / 127 neg** (151/68 was the graph-coincident subset; 7 contested ties still unclamped).
- **5D re-gate**: Frozen 0.708 holds. Mode A unshifted **32/63/35**; frozen transfer **38/68/35** (best Top-1 yet). Daraqutni **74/75/76** (baseline/transfer/+mursal) — unchanged. **Mode B 50/89 — did NOT recover** (ablations: ent20h + old graph = 51, ent20g + g2 = 50; sama union neutral). **Round-107 premise falsified**: the Mode B gap is not the A/B binder gap; the legacy 57 partly rode on era-implausible attestation noise. Q1 adopt-with-documented-cost vs hold; Q2 scorer-internal attestation fallback vs let Item 7 arbitrate.

## Round 108 — Item 5 CLOSED; 5D stack RATIFIED canonical (2026-11-16)
- **Canonical stack now: tahdhib_merged_v49ks.jsonl + graph_v49g2.jsonl (88,405 edges, era 0.987) + layer3_edges_ent20h.jsonl (88,697 edges, mean P_link 0.823, sama clamps 245 pos / 127 neg all active) + fit_pass1_ent19 (locked, no refit) + pass2_delta_pair_rank5b (BT rank5 frozen).**
- Sub-rulings: 69 short-name PROBABLE syntheses stay un-tombstoned (precision-over-recall); row 8261 stored header unmutated (ايضا cut lives in the core function); ent19 posteriors locked.
- **Mode B: 50/89 accepted as the honest baseline on the clean graph; dual-graph fallback REJECTED (a split stack in disguise). Item 5 CLOSED.** Item-7 diagnostic pointer logged: the 14 lost Mode B cases (5C churn set) + the 538 unresolved short-string list pairs (e.g. Yahya al-Ansari → al-Zuhri, Qatada → al-Hasan) — test whether Mode B's discrete not-in-graph step penalty should defer to continuous ent20h P_link weights.
- **Item 6 OPENED**: first refresh Six-Books fused scores (v61) + Musnad (v4) on v49ks + ent20h. Then ingest Muwatta, Darimi, Ibn Khuzayma, Ibn Hibban on the Rank-4 pattern under the round-98 Claude workflow: per-book structural specs to Claude, draft parsers verified against a 50-unit golden sample per book (100% match on unit boundaries, collector-root normalization, ح/conjunction splitting); collector roots bound (Malik — Gemini said 9230, Pax records say row 9459, VERIFY before use); Muwatta chapter clamps + balaghat isolation; report per-book counts/coverage/medians (Ibn Khuzayma/Ibn Hibban vs Sunan tier) + cross-corpus clustering gains.

## Item 6 prep — fusion refresh on the 5D stack (2026-11-16)
- **six_books_fused_v61.json: 25,477 scored (v60: 25,124)**; medians up in every book — Bukhari 0.283→0.358, Muslim 0.496→0.542, Abu Dawud 0.243→0.273, Tirmidhi 0.231→0.268, Nasa'i 0.203→0.259, Ibn Majah 0.220→0.250 (driven by ent20h mean P_link 0.823 and the restored sama clamps).
- **musnad_ahmad_scored_v4.json: 21,999/27,028 scored (v3: 21,787), median 0.312→0.360.**
- Item-6 texts downloaded (Shamela v4): muwatta_raw.txt, darimi_raw.txt, ibn_khuzayma_raw.txt, ibn_hibban_raw.txt. Structural notes in item6_structure_notes.md; parser specs for Claude in claude_item6_spec.md; reference segmenter ref_parse.py (unit counts: Muwatta 1,893, Darimi 3,565, Ibn Khuzayma 4,559 starts incl. editorial captures, Ibn Hibban 7,304). Golden candidates: 200 units (50/book, dev 25 + acceptance 25); hand review in progress (Muwatta/Darimi/Ibn Khuzayma dev sets corrected; dominant error classes: matn-boundary placement, ح/و parallel chains, editorial false units in Ibn Khuzayma, furniture tokens in name segments).

## Item 6 — Claude parser round (2026-11-17)
- Round 10 delivery verified: dev 97/100 (num/section/balagha 100/100). The 3 diffs were Claude's contested units — ALL ruled in Claude's favour (gold dropped المخزومي / أبو يعقوب / الحنفي wrongly); gold fixed in candidates+dev files. Khuzayma-1 side point also ruled for extension: speech-internal حدثني extends the chain (gold appends عمر بن الخطاب).
- Claude's severity-2 Ibn Hibban finding VERIFIED: 398 undashed numbered starts merge under the reference segmentation (seq 5907 default body = 220,780 chars, 0 chains). Production parse uses split_undashed=True → 7,699 units. Tail of the Shamela file (~413k chars after the second 6143) is appendix/lacuna sludge ending in the book's colophon — only 2 line-initial isnad frames there; negligible loss, documented residual.
- Acceptance set completed (200/200 golden units reviewed) and run: 85/100 exact. Adjudication: 3 name-form variants accepted (gate criteria are boundaries/roots/ح-splits; binding normalises), 3 Hibban section-convention diffs accepted (gold=كتاب header, parser=latest باب; production takes parser convention), 4 gold errors fixed (attribution terminals: Muwatta 1370, 1407, 1740, dev 371 — CONVENTION A adopted: an أنَّ-attributed source or an audition-frame name (سمعت/حدثني/أخبرنا/دخلنا على/حفظته عن) is a chain link), 6 true parser misses in ONE class (continuation frames: حفظته عن/من ×2, أنَّ-attribution ×2, دخلنا على ×1, dialogue-stated route ×1) → round-11 patch note written (claude_item6_round11.md) for relay via Abdulwahab.
- Also spotted: Hibban seq drift +3 from seq 5549 in candidate num extraction (my segmenter misread tatweel numerals); gold nums corrected to printed nums. Seq alignment itself verified sound (dev num match 100/100).
- Binding prep (2026-11-17): collector roots in v49ks — Malik = 9459 ✓; al-Darimi = row 2954 ✓ (عبد الله بن عبد الرحمن بن الفضل الدارمي). Ibn Khuzayma and Ibn Hibban are NOT in the backbone (no Tahdhib entries) → synthesize stub roots at binding via Item-1B triggers (precedent: Ahmad ibn Hanbal 9828), neutral priors; Darimi binding prepends 2954 (collector implicit in his chains).
- Round 11 patch verified (2026-11-17): all 11 named units fixed; acceptance 85→90 exact, dev 95 with diffs = the adjudication queue. Claude caught ANOTHER Pax gold error: Muwatta 371's text is «أن عمر بن الخطاب قال» (gold corrected to عمر). Adjudications: appends UPHELD at Muwatta 223 (عويمر بن أشقر), 630 (عبد الملك بن مروان), Khuzayma 1093 (كعب) — tabi'i link transmitting the subject's own athar; appends REJECTED at Darimi 2273, Hibban 2921, Hibban 4235 — Companion terminal link narrating an event, أنَّ subject is a participant (criterion: isnad attribution, not syntax; two syntactic blocks specified for 2273/2921, 4235 left as documented residual if uncatchable). Darimi 3267 = parser bug (verb أعتق emitted as name after kin-pronoun subject). Spot-check of noted units found one glued-frame drop (Hibban 4845 loses يحيى بن معين to «حدثنايحيى»). Round-12 note written (3 fixes); after it, diffs remaining will be accepted as documented residuals. Speech-link look-ahead fired on 91 units, all noted.
- Round 12 verified — GOLDEN PARSE GATE PASSES (2026-11-17): dev 100/100; acceptance 93/100 with all 7 diffs in pre-accepted classes (3 name-form, 3 Hibban section-convention, 1 documented residual IH4235). Pax ruling on Claude's named-kinsman question: a NAMED kinsman (أن أباه عروة بن الزبير) IS appended (he is the athar's originator and binds); the kin block covers only anonymous kin — implemented via Claude's own KIN_BLOCK_NAMED=False switch in all four parsers. Parsers ACCEPTED and installed as canonical (parse_*.py in prototype). Production parse: Muwatta 1,893 (1,828 chained), Darimi 3,565 (3,516), Ibn Khuzayma 4,559 (2,894), Ibn Hibban split_undashed 7,699 (7,384); sludge >20k chars: 1/0/1/4 units, flagged and unscored. Binding/fusion reuses fusion_v49e10 machinery (item6_fusion.py): Muwatta roots at Malik 9459 (in-chain via the recension); Darimi/Khuzayma/Hibban root at the collector's shaykh per Six-Books convention — no synthetic dataset rows (Khuzayma/Hibban have no backbone entries; flagged for Gemini in the round-109 report). Balagha units ([[مالك]] chains) stay unscored = mursal isolation by construction.
- Item 6 EXECUTED (2026-11-17): item6_fusion.py on the 5D stack → item6_books_fused.json. Scored/medians: Muwatta 1,403/1,893 p50 0.348 (Bukhari tier; 190 balagha unscored by construction); Darimi 3,196/3,565 p50 0.248; Ibn Khuzayma 2,455/4,559 p50 0.205 (1,665 chainless commentary units); Ibn Hibban 6,312/7,699 p50 0.110. NEITHER Sahih lands above the Sunan tier — tracks mean bound chain length (Muwatta 3.00 → Hibban 6.02), bind rates 0.969–0.981. Clusters stem3 (11 books): 3,663 (was 3,400); ihala 642/542/100; 371 clusters with new-book members (213 mixed, 158 new-only); new-books pooled delta over 196 computable clusters: median +0.053, mean +0.091, 52% ≥ +0.05. Muttafaq 15 clusters, fused median 0.703 (count 18→15 under v61 rebinding, median up from 0.589). Ahmad delta median +0.120. RECALL CAVEAT: only 580/17,716 new-book units in multi-unit clusters vs Ahmad 4,309/27,028 — flagged for Item 7 (threshold sweep on a hand-checked pair sample). Round-109 report (regate_report_r109.md) sent to Gemini for ratification incl. the no-stub-root treatment for Khuzayma/Hibban.
- Round 109 RATIFIED Item 6 (2026-11-17, Argon High): the four new corpora + v61 + Musnad v4 + eleven_books_clusters_stem3/fused (3,663) are CANONICAL. Sub-rulings: Convention A + named-kinsman append + split_undashed + sludge exclusion LOCKED; no-stub-root treatment APPROVED; balagha isolation verified. Gemini's structural note on the low Sahih medians: multiplicative hop attenuation + the "Tahdhib al-Kamal horizon" at position 0 (Khuzayma/Hibban's first shaykhs are post-Six-Books men with thin/unobserved posteriors) — to be tested in Item 7. ITEM 6 CLOSED.
- Item 7 scoped by round 109 into three workstreams: 7A new-book cluster-recall diagnosis (100-unit stratified sample; Companion-anchor partition misses; post-matn collector-commentary bleed — test trailing-strip + containment-weighted threshold on hand-checked pairs BEFORE any global threshold change); 7B Tirmidhi diagnosis (shawahid-backed vs single-route grade slices; S^(1/L) chain-length normalization vs raw S; 11-book cluster re-check after 7A); 7C second held-out benchmark (Musnad apparatus grades if present in local Shamela files, else a collector-tier + position-0-trimmed benchmark across the 11 books) + Mode B continuous-P_link ablation on the 14 flipped cases.
- Item 7 EXECUTED (2026-11-17; report regate_report_r110.md sent as round 110): 7A — 100-unit stratified diagnosis: ANCHOR_MISS 39 / UNIQUE 38 / WORDING 11 / SHOULD_HAVE_JOINED 8 / BLEED 4. Gemini's commentary-bleed hypothesis REJECTED by measurement (4%). Anchor misses are binder-level (terminal binds captured by fragment/synthesis rows — stub 11018 "Ata ibn Yasar" cross-reference is a recurring capture; chain truncation; first-chain anchor rule). Global fixes (deepest-Companion anchor, 3-token candidate index, containment union) all tested and REJECTED on guard evidence (muttafaq 15→32/37; clusters 3,663→5,873 with only 7/100 sampled rescued). ADOPTED: editorial-note units carry no matn signature → stem6 (clusters 3,666, muttafaq 15 @ 0.703, new-books delta +0.053 over 199) proposed canonical. ~Half the recall gap is genuine absence of parallels. 7B — v61 Tirmidhi ρ 0.116/0.131 (up from 0.088/0.100); shawahid-backed slice ρ 0.057 (n=476) vs single-route 0.134/0.154 (n=1,764) — the round-103 mechanism quantified; S^(1/L) lift +0.011–0.014 (diagnostic only); stem6 cluster-mean ρ 0.199 vs unit 0.169 (n=148). 7C — Musnad apparatus grades ABSENT from local Shamela text → fallback tier benchmark: Sahihayn+Muwatta vs Tirmidhi weak strata (n=329) AUC 0.727; position-0 trim: Khuzayma AUC 0.503→0.625 (median 0.205→0.289), Hibban 0.308→0.459 (0.110→0.190) — horizon hypothesis supported for Khuzayma, partial for Hibban; diagnostic only. Mode B continuous-P_link ablation NEGATIVE (v1 50/89, v2 51/89, 0/14 flipped cases recovered) — round-108 pointer CLOSED, canonical Mode B stands.
- Round 110 RATIFIED (2026-11-18, Argon High): Item 7 complete; eleven_books_clusters_stem6 + fused counterpart CANONICAL; Mode B continuous-attestation pointer CLOSED (50/89 stands); PHASE 3 OFFICIALLY CLOSED. Dispositions: (1) Binder terminal-repair + stub-capture guard QUEUED FOR PHASE 4 with a scoped spec (audit surviving syntheses for cross-reference stubs and demote them in terminal DP emission; index multi-chain units under the union of Companion anchors across all chains; gate on a 50-pair golden terminal-binding test). (2) Position-0 trim CLOSED as a documented diagnostic — never wired into production scoring (would bake collector reputation into chain scores); principled Phase-4 paths noted (score_tahdhib_core metadata field, or ingest post-Tahdhib tarajim). Final locked stack and the 7-item ledger are recorded in Gemini's round-110 reply and in repo docs/BENCHMARKS.md. Paperwork (BENCHMARKS update, repo commit, Drive sync) executed at close.

## Round 111 — Post-Phase-3 agenda discussion (2026-11-18; Gemini Argon High + Claude independent ranking; Pax synthesis)

Gemini top-5: (1) terminal repair + stub guard + marfu'/mursal/mawquf/maqtu' stratification bundled; (2) two-tier cross-Companion shawahid layer, honesty floor (min TH_e), absolute boost cap, وفي الباب pointers as link evidence; (3) per-hadith report layer + credible intervals + score_tahdhib_core merged; (4) residue sweep (city+2-hop resolution; tombstone on ≥1 shared name); (5) in-horizon tranche Tayalisi+Humaydi+Abu Ya'la. Defer full tarajim (C) with surgical position-0 supplement alternative; post-310 books behind C; Musannafs behind the classifier.

Claude top-5: (1) A parts (i)+(ii) only; (2) A2 stratification as a SEPARATE item with its own gate (+ marfu'-hukman class, Prophet's actions/approvals, own failure modes); (3) G+D (ship score_tahdhib_core FIRST as a column; structural flags separate from credible intervals; MC draws share narrator samples; calibration study; no sahih/da'if labels); (4) E (distinguish identity-doubt from hearing-doubt — the latter resolved from al-Marasil / Jami' al-Tahsil, not heuristics; tombstone needs ≥2 shared names or rarity weighting); (5) B in stages with B0 first (bare Companion-count proxy test; Tirmidhi gharib is defined by single-route so part of any rho gain is label echo; tune/report on split chapters). Disagreements: parallel tracks vs Gemini's serial claim (real bottleneck = Pax's verification time); relative boost cap (≤1 tier, fitted) vs absolute (absolute rules out sahih li-ghayrihi); وفي الباب pointers = leakage on Tirmidhi evaluation; honesty floor must key on the categorical jarh class (matruk/muttaham/kadhdhab), not continuous TH_e, and not from Taqrib; F tranche 1 = Tayalisi+Humaydi only (Abu Ya'la ≈ Hibban-sized). Claude additions: route-independence collapse before noisy-OR + Daraqutni as B's no-regression gate; editor-grade benchmark inside the ingested texts; an_subject side field from the parsers; one combined rescore for A+A2+E.

Pax verification of Claude's benchmark claim (2026-11-18): Darimi editor isnad grades — إسناده صحيح 1,998 / حسن 271 / ضعيف 614 = 2,883 mentions ✓; Khuzayma 792/238/313 = 1,343 ✓, الأعظمي 935 mentions, الألباني 639 ✓, لغيره 47 in Khuzayma (Claude said 49 cases — text-match level, per-unit coverage unmeasured, as he caveated); Hibban carries essentially none (7) ✓. Muwatta 1293: the production chain ALREADY ends at كعب بن مالك (the named-kinsman ruling appends him) — Claude's example is handled; the an_subject field still matters for blocked-subject units feeding A2.

Pax synthesis (proposed, awaiting user approval): Scores track A → A2 (own gate) → E → one rescore → B0 → B1 (with route collapse, categorical honesty class, relative cap, split-chapter tuning, Daraqutni gate). Product track in parallel: D column now, G schema + calibration, filled after rescore. Parsing track: F tranche 1 = Tayalisi + Humaydi. Deferred: full C, post-310 books, Musannafs. Open disagreements go to Gemini as round 112 for adjudication once approved.

## Round 112 — Gemini adjudication (2026-11-18; Argon High; first attempt errored twice, retry succeeded)

ACCEPTED as proposed: (1) three-track sequencing (scores serial A→A2→E→one rescore→B0→B1; product D→G parallel; corpus F parallel as verification permits); (2) A2 separate item + own gate + MARFU_HUKMAN + actions/taqrir coverage + an_subject field; (3) B honesty floor = categorical severe-jarh veto from Stage-1/2 verdict tokens (hon==0 lexicon class: kadhdhab / يضع / متروك / متهم بالكذب; never Taqrib); (4) boost cap = bounded log-odds increment (~one grade tier), sahih li-ghayrihi reachable; (5) وفي الباب pointers EXCLUDED from B features — passive diagnostic only; (6) B0 proxy + 50/50 Tirmidhi chapter split + Darimi/Khuzayma apparatus benchmark adopted; (7) sub-Companion route collapse + Daraqutni 74–75/92 hard gate; (8b) tombstone rule = ≥2 shared neighbours OR ≥1 shared rare neighbour (degree <20); (9) F1 = Tayalisi + Humaydi, Abu Ya'la = F2; (10) D ships first as a column; MC draws global per realization; structural flags separate from intervals; calibration; no sahih/da'if labels.
MODIFIED: (8a) the 538 pairs are identity bindings (all are named in al-Mizzi's lists) — bind the edge on identity certainty (city + 2-hop, golden-gated); hearing-doubt is a Layer-3 P_link question, with al-Marasil / Jami' al-Tahsil entering as NEGATIVE CLAMPS, not as a resolution prerequisite. (Claude's sources adopted in clamp form.)
Phase-4 sequence CONFIRMED as in the round-112 reply. Item A steps 1–2 measured (see prototype itemA_notes.md): 451 flagged synthesis stubs; 4,041/77,002 chain terminals on synthesis rows, 709 on row 11018 alone.

## Round 113 — Claude round-13 report received as TEXT ONLY (2026-11-18 22:12 EST); files did NOT arrive

Claude reports round 13 done (relayed 3×; files "sent earlier today and again at 22:01" — but ~/workspace/user/files/ holds nothing newer than round 12, Nov 17 23:23; Pax told Abdulwahab and asked for a re-send of the 4 parsers + item6_round13_suspect_terminals.jsonl). His claims, UNVERIFIED until files land: an_subject field added, KIN_BLOCK_NAMED=False shipped, chains byte-identical on all 17,318 units (reconciles: default-parse totals 1,893+3,565+4,559+7,301), dev 100/100, 11 acceptance patch units pass, CR/LF-invariant. Field counts: 890 units — athar_source 842, kin_named 17 (appended); kin_anon 18, participant 10, reattributed 3 (blocked). Sum checks (890 ✓).
- 8(a) implementation note ACCEPTED by Pax: a Marasil/Jami' al-Tahsil negative clamp fires ONLY on a pair-specific denial of hearing (لم يسمع من فلان); mere appearance in those books never triggers it.
- Pax confirmed readings 1 (athar_source = rule-(a) appends; AN_SUBJECT_ATHAR switch) and 3 (a block beats a kin classification; IH 5849 = participant). Reading 2 (pure anonymous subjects → null; kin_anon carries a resolvable referent) provisionally confirmed pending output inspection.
- NEW FINDING (Claude, unverified): 78 installed chains end in a non-name terminal (5 bare verbs, 30 anonymous descriptors, 43 non-person words/fragments), listed in item6_round13_suspect_terminals.jsonl. Pax's crude independent scan confirms the class exists (fragments like غير / بعض appear as terminals) but over-counts legitimate anonymous terminals (رجل، جده، أمه) — the exact 78 needs his file. Round-13b fix: GO to propose; chains stay frozen until Pax verifies list + golden sets. A 13b chain fix lands before the Phase-4 combined rescore, so no extra fusion pass is needed.

## Round 113b — Claude round-13/13b VERIFIED, ACCEPTED, INSTALLED (2026-11-23)
New relay system (user directive 2026-11-23): Claude uploads deliverables to a round-named subfolder of Drive "Hadith books" (root 1KSLRcbvZyoMTE2ywLKMEOj_mVfrNHvzF) and the user just tells Pax "done"; Pax's packages to Claude go in Pax-named subfolders the same way. Round-13b folder id 1qEv4Z-zswQFANEIqGMd4EJUfA_Eq7b6N (9 files, downloaded to prototype/claude_inbox/round-13b/).
Pax verification (own runs): guard OFF — chains byte-identical to installed round-12 parsers on all 17,318 units (0 diffs); an_subject 890 units (athar_source 842 ✓, kin_named 17 ✓, kin_anon 18, participant 10, reattributed 3); dev 100/100; acceptance 93/100 (same 7 accepted diffs). Guard ON — exactly 108 changed units, set-identical to item6_round13b_changes.jsonl and row-for-row equal on chains + an_subject (0 mismatches); dev 100/100, acceptance unchanged; an_subject shifts to 800/16/27/10/3 as reported; IH5779 kept (سائبة is a name). Spot checks: phantom «كتبته من أصله» routes removed; IK660/1428/2065, IH1947/2886/4204 truncated chains now parse in full.
Rulings (Pax, all accepted): (1) C4 unnamed narrators = one whole-phrase link; (2) relational subjects block as kin_anon (incl. Darimi 2293); (3) anonymous participants on the second-أنّ path not appended, transmits-anyway exception stands (D1618); (4) «سمع رجلا يسأل X» links X. Reading 2 fully confirmed. 8(a) clamp note stands (pair-specific denial only).
INSTALLED: the four 13b parsers are canonical with TERMINAL_GUARD=True (Pax edit; round-12 parsers backed up as *.bak_r12). OPEN (Pax homework before the combined rescore): re-run the guard diff on the Ibn Hibban SPLIT parse (7,699 units) — 13b was measured on the default parse only. Verdict note uploaded to Drive folder "pax-verdict-round-13b" (id 1P9FnE5NeE5c0C726_u8itKnDRCy6YUa7). No new Claude assignment yet; next packages: A2 classifier spec, F1 spec + goldens.

## Round 114 — Item A: golden terminal set + binder fix v49e11 (2026-11-23)
Golden set built (prototype/golden_terminal_pairs.jsonl): 50 hand-adjudicated terminal pairs from the four Item-6 books, stratified (18x row-11018, flagged stubs, other syntheses, backbone controls). BASELINE: production binder v49e10 scores 10/50 (20%). Two gold corrections by Pax during adjudication: Suhayb mawla al-Utawari HAS row 9040 (spelled العتواري); Amr ibn Umayya HAS backbone row 4153 — 10600 is his synthesis duplicate.
Binder fix shipped as prototype/fusion_v49e11.py (v49e10 untouched): terminal evidence floor, head-alignment term, ibn-X patronymic rule, flagged-stub terminal demotion (namesake-aware), graph-degree-aware stub prior, head-region prose guard, candidate truncation 4->10, tabaqa-anachronism transition, kin-resolver backbone-swap + merged-sigla fix, ابن X coreference rule, acyclicity repair, طاووس fold. Full detail in prototype/itemA_notes.md.
GATE: 46/50 (92%), all 10 controls pass, zero regressions on previously-correct binds. Four documented residuals: #23 kin-through-misbound-antecedent; #37 bare-kunya Abu al-Ahwas ambiguity (no graph edge to either candidate); #38 Ibn Umar — row 3482 DATA DEFECT (death 224, tabaqa 9, graph degree 17) penalizes the correct row, Item E feed; #47 Tarif namesake with no distinguishing signal. Data defects logged for Item E (3482; missing famous graph edges Urwa->Aisha, 3623->Nafi'; synthesis duplicates 10432~3448, 10226~9054, 10905~5914, 10600~4153, 8275~5837).
Impact measurement (e10 vs e11 rebind of all Item-6 chains: synthesis-terminal rate + non-terminal agreement) running at time of writing; Item A closes when it lands clean.

### Round 114b — F1 + A2 golden sets built (2026-11-23)
- F1 DEV goldens (25/book) hand-derived and uploaded to Drive "pax-to-claude-F1-spec": Tayalisi seqs 1–15 + spread (dual-teacher conjunctions at 7/8, athar_source appends at 1/2, participant at 10, anonymous رجل link at 14); Humaydi 25 units + **3 boundary traps** (splitter seqs 10/13/15 are continuations of unit 8's eid narration, not units). F1 ACCEPTANCE goldens (25/book + 2 more Humaydi traps: seq 20 continuation of 14's sarf complex, seq 250 a numbered gloss) built and HELD locally (`golden_f1_*_acceptance.jsonl`). Splitter counts (Tayalisi 2,891 / Humaydi 1,358 numbered starts) exceed the editions' hadith counts — boundary discipline is the F1 gate's core.
- A2 GOLDEN label set built: `golden_a2_labels.jsonl`, 91 units hand-labeled across the 4 Item-6 books (MUSNAD 49, MAWQUF 17, UNRESOLVED 12, MURSAL 7, MAQTU 4, HUKMAN 2), each with a one-line evidence note. Notable: Khuzayma carries 8 editor-note-only artifact units (UNRESOLVED by design); Muwatta balaghat split by content (Prophetic attribution → MURSAL; Companion's word/act → MAWQUF; Luqman balagh → UNRESOLVED); repeated pattern logged — tabi'i scene-transmitter + Companion fatwa = MAWQUF by matn attribution (Muwatta 414/1696, Darimi 2945/3125/3136/3387). HUKMAN is thin (2) — per-class recall for it will be indicative only.
- Item A impact rebind still running at last check: Muwatta synth terminals 104 → 21, Darimi 255 → 53 (~80% cut); Khuzayma + Hibban pending.

### Round 114c — Item D built (2026-11-23)
- `tahdhib_core_columns.jsonl`: 60,842 scored units (all 11 books) with `score_tahdhib_core` + `n_post_horizon_hops`. Core = 5,070 narrators (backbone uid ≤ 9830, ent19 posterior with n_obs ≥ 1, not listing-only — taken from fusion_v49e10's own post dict). Hops = leading non-core run of the first bound chain (None links count as non-core); core score = fuse_unit over all chains each trimmed of its own leading run.
- GATE PASSED: gate_bad = 0 in every book — zero-hop units reproduce production fused exactly. Core medians: Khuzayma 0.216 (prod 0.205), Hibban 0.133 (0.110), Darimi 0.275 (0.248), Muwatta 0.574 (0.348). Sidecar only — production scores untouched, per the round-110 disposition (metadata field, never wired into scoring).
- Item A impact: Khuzayma synth terminals 302 → 77. Only Hibban left.

### Round 114d — Item A impact landed; churn audit opened (2026-11-23)
- Full e10→e11 rebind of 17,726 Item-6 chains: synthesis terminals **1,221 → 276 (−77%)**; row-11018 terminals **285 → 0**. Per book: Muwatta 104→21, Darimi 255→53, Khuzayma 302→77, Hibban 560→125.
- CAVEAT: terminal agreement 66.2%, non-terminal position agreement 72.5% — the v49e11 scoring terms (head alignment, ibn-X patronymic, tabaqa transition, acyclicity) re-bind mid-chain positions too, and those changes are NOT covered by the 46/50 terminal golden. Item A does NOT close until a hand-judged sample of the non-terminal changes (Darimi audit, 24 sampled) shows they are improvements, not regressions.

### Round 114e — Item G v1 complete (2026-11-23)
- `report_layer_intervals.jsonl`: 7,235 units (stratified 500/book × score decile over 11 books + all graded Tirmidhi), 200 global MC draws, narrator drawn once per realization and shared across units; plink held at point values (intervals = narrator-parameter uncertainty only, documented).
- Calibration (`itemG_calibrate.py`): |S_50 − fused| median 0.006 (MC median tracks the point score); median width 0.079, p90 0.144; Tirmidhi AUC fused 0.603 vs S_50 0.602 (discrimination preserved); 141/329 weak units have S_95 below the strong S_05 median. Width shrinks with post-horizon hops (0.082 → 0.034) — a floor effect on low scores, noted; structural flags stay outside the interval per the round-112 design.

### Round 115 — Claude round-F1 + round-A2 delivered; F1 gated, not yet accepted (2026-11-23)
- Claude delivered Drive folders round-F1 (parse_tayalisi.py, parse_humaydi.py, report) and round-A2 (a2_classify.py, proposals on the 60-unit dev sample, note). Downloaded to claude_inbox/round-F1 + round-A2.
- F1 verification (Pax): parsers emit 2,891 Tayalisi + 1,358 Humaydi units. Pax first CORRECTED his own goldens where Claude's contests were right: appended athar_source subjects belong IN the chain (13b convention — subject is the last link AND in an_subject); H1000 Sa'id ibn al-Musayyab is the listener, not a link; H3/H100 athar_source fields; T11 participant; T900 أبيه + kin_anon field; T600 full مولى تجيب form with أبو; H1200/H1300 باب sections verified in text; T2050 undashed doubt → first form only; trap seq-10 continues H7 (repeats ٧), not H8.
- Gate after corrections: **87/105** (dev 48/53, acceptance 39/52). Remaining 18 fails are parser-side: the Abu Bakr speech-append class (ruling: chain EXTENDS to Abu Bakr — parser must not stop at the generic Prophet mention), encounter-frame appends (جلست إلى / عدنا / ذهبت إلى), truncations (يسأل frame H18, يحدث عن H50, appositive T1650), author-voice second route + dropped anonymous link (T1850), aside glued to a name (H22), gloss trap 250 emitting a chain. ONE ruling against the parser: T18 — Umar inside Ibn Umar's witnessed event is participant, NOT athar_source (distinguishing rule written in the verdict note).
- Verdict note uploaded to Drive folder "pax-verdict-round-F1" (1m08_4GfiYF8YpmNDBDHXmeN8XWSTxiyh): round-F1b requested. A2 verification still pending (Pax labels the 60 dev units).

### Round 116 — Item A CLOSED; A2 draft accepted; churn audit passed (2026-11-23)
- Churn audit: 24 sampled Darimi non-terminal changes hand-judged — 14 clear improvements (nasab-substring captures repaired), 1 regression (عبد الله بن يزيد head → ابن إدريس), 9 neutral (both binders wrong / same identity). No e10-correct bind broken besides the regression. Residual binder weaknesses logged in itemA_notes.md (bare أبو نعيم at head → synthesis row instead of الفضل بن دكين; عمرو→طاوس prefers أبو إسحاق over ابن دينار).
- **Item A is closed. fusion_v49e11 is the adopted rescore binder** (golden 46/50, synthesis terminals 1,221→276, stub 11018 capture 285→0).
- A2 verification (Pax labelled all 60 dev units from the texts; truth in a2_dev_truth.json): Claude 46/60 exact, **42/42 on decided labels**, 18 UNRESOLVED = 4 true artifacts + 14 binder/parser-blocked. Golden-set run (91 units, e10 chains): 48/91 with 38 false-UNRESOLVED from e10 defects; 5 real disagreements (2 HUKMAN formula gaps, 1 kin-terminal binding, 1 long-narrative frame miss, 1 likely speech-frame bug at Hibban 2925). Rulings on Claude's 8 questions in the verdict note (notably: يرفعه/يبلغ به = explicit attribution, NOT hukman). Verdict folder "pax-verdict-round-A2" (1yE8zPhMnxHs38CigCA4ith0PXDaOwbGV). A2 goes live at the combined rescore on v49e11 chains.
- Item E is now unblocked and next on the scores track.

### Round 117 — F1b delivered by Claude Code (2026-12-16; accepted by Antigravity)
- First round under the AGENTS.md roles (Claude Code builds, Antigravity reviews). Branch claude/eager-archimedes-ybwww8; files in collaboration/claude_inbox/round-F1b/ (parsers, report, change list) + new gate script engine/f1_gate.py.
- Dev gate 48/53 → **53/53**. Acceptance NOT run by the author (reviewer's job). Unit counts unchanged (2,891 / 1,358); LF/CRLF-invariant and deterministic.
- Classes ruled on in round 115 now handled by rule: relayed source in the terminal's speech (Abu Bakr class), collector asides glued to a name, «أنه/أنهما سمع(ا)» / «يحدث عن» / «ثنى» frames, the «يسأل» frame, encounter frames «جلست إلى / عدنا», a source's own account opening the speech, the Humaydi «أبو طاهر» recension preface.
- Whole corpus: 21 Tayalisi + 86 Humaydi units changed, all hand-read; Humaydi chains of ≤2 links 127 → 90. Residuals and open questions (H389 «قلت لأبي», partial author-voice routes, T1650/T1850/trap 250/T18 not attempted) listed in item6_roundF1b_report.md.
- **Antigravity review** (collaboration/reviews/F1b-antigravity.md): *accept with fixes*. Acceptance on f1_gate F1 37/52 → F1b first cut 38/52 (T22 and H160 fixed, H150 regressed; 39 → 40 crediting the H1250/H1350 section labels). Two blockers (the source's-own-account branch over-fires on «قال عمار لعمر:» and on a question; rule order lets «سمع X ، عن» swallow «أنه سمع X يحدث، عن»), two should-fix (H22 «حفظناه منه» aside; H389 «لِأُبَيٍّ» is Ubayy ibn Kaʿb, not kin), two nits (H18 → golden adjudication; T1694). Rulings: keep «الأنصاري» (T724) and «حليف بني زهرة» (T2720); H389 is Ubayy; partial stubs not acceptable.
- **Fixes applied by Claude Code**: all four. The dialogue route now continues through «عن» and و-frames; the author-voice «قال أبو داود: وحدثنا X» is emitted as a separate route (closes the T1850 second-route class; T551, T1284 also). Whole-corpus diff vs the first cut: 5 Tayalisi + 13 Humaydi units, all hand-read; Humaydi ≤2-link chains 127 → 81. Dev stays 53/53. H972 (plural-asker frame) still partial.
- **Held-out caveat**: the review quotes acceptance units and the fixes target them, so the post-fix acceptance score is not held-out. The honest held-out F1b number is the first cut's 38/52; a fresh acceptance sample is needed before F1 is promoted.
- **Antigravity re-review** (b8f6ab1): **accept**. All four findings resolved, no regressions in the 17 changed units. Acceptance 38 → 39/52 (41 with the section credit; not held out); dev 53/53. Remaining acceptance fails are pre-existing encounter-rule interactions (H50 appends عائشة after «سألت عائشة»; H22 «ذهبت أنا ومسروق إلى»), H18 (golden adjudication) and H972. Next: merge to main; draw a fresh acceptance sample before F1 units are promoted to data/canonical/.

### Round 118 — Item E, round E1 delivered by Claude Code (2026-12-16), accepted by Antigravity (2026-12-17)
- Pax's itemE_build.py (stopped on a KeyError) re-run and audited. Its identity-binding proposals asked the wrong question (which row an item binds to) and were mostly wrong; itemE_bind_v2.py asks the 8(a) question (does the owner's list item identify the pair's other narrator) with full-name containment + head ism + era + city + 2-hop + uniqueness.
- Upstream defects found and fixed by rule: (1) 10 birth years «U عشرة ومئة» stored as 1000+U (parse_year bug; Yazid ibn Harun 1007, Abu Mu'awiya 1003 …) + 9 births ≥ death → itemE_birth_sanitize.py, parse_year fixed at source; (2) era_strict rule 3 had no lower bounds — 331 role-reversed edges in g2 (death bound), and with corrected births 13 teachers who died before the student was ~4 (birth bound, added after review); (3) graph_rebuild_g8 output depended on PYTHONHASHSEED (~90-edge churn; g2 not reproducible). graph_rebuild_g9.py = g8 + the three fixes, deterministic; candidate graph_v49g3: 88,080 edges, +71/−396 vs g2, era-implausible dated edges 420 → 83, canaries unchanged.
- No-regression: Daraqutni 74/92 (75 transfer, 76 + mursal), 'Ilal Mode A 38/68/35 and Mode B 50/89 identical to canonical (Mode B needs ilal_modeb_enriched_b2/_b3 staged; the script skips them silently). Layer-3 / Pass-1 / rescore left to the combined rescore.
- Rulings (Antigravity, collaboration/reviews/E1-antigravity.md): adopt g9/v49ksb for the combined rescore; 3 net-new identity bindings (al-Layth ← 'Uqayl, ← Ibn al-Hadi; Yunus ibn Muhammad ← al-Layth; 115 hops; 3 more were already in g3 via the birth fix); tombstone 5 (10019, 10187, 10347, 10508, 10669; carry the synthesis row's Taqrib # where the target's is wrong), reject 10417→3370 and the 13 nasab conflicts for good, 50 held by 8(b); the 119 era-impossible pairs (5,147 hops) go to the binder as Item A residue. Nothing canonical changed. Report: collaboration/claude_inbox/round-E1/itemE_roundE1_report.md.

### Round 119 — Item E, round E2: Taqrib-join repair, Companion flag, synthesis twins (raised by Claude Code, ruled by Antigravity, 2026-12-17)
- Round 114's row defects (Ibn ʿUmar d. 224 / tabaqa 9; the synthesis duplicates of Tawus, Abu Bakra and ʿAmr ibn Umayya) traced to three rule-level defects. Taqrib joins contradict the row's own nasab: 287 CONFLICT_NAME, 18 homonym SWAP pairs. The Companion flag had precision 0.541 on AGREE joins. Synthesis rows duplicate backbone twins.
- Ruling (collaboration/decisions/119-…md, Gemini 4 Neon Extra High): MODIFY on all options.
  - Swaps with cross-fit guards: 17 pairs.
  - Purge CONFLICT_NAME, with the «عبد»-glue / sigla / lead-in fixes: 260.
  - Home inverse-unique: 73.
  - Deaths re-derived by Step-1A v4 on the new entry.
  - Companion flag v2b, text only (Taqrib tabaqa rejected as an input): P 0.927 / R 0.892.
  - Twins with four guards (Mubhamat, true nisbas + بغير gloss, inverse uniqueness, order): 138.
  - No duplicate Taqrib number on touched rows.
  - Gates, plus Spearman on both label sets.

### Round 120 — Item E, round E2: span alignment (g10), pointer rows, final gates (Claude Code, 2026-12-17; ruling pending)
- **G.** graph_rebuild_g8/g9 aligned 0/11,047 rows in its two-pointer pass. Every span started at the first occurrence of the name core, often inside another entry's list (Ibn ʿUmar read his son Bilal's entry), and ran 60,000 chars. graph_rebuild_g10 pins spans to printed entry heads (8,286 rows, all on heads) and is deterministic.
  - Edges 88,080 → 69,030.
  - Chain-attested 10,101 → 11,363.
  - Hop coverage 0.435 → 0.454.
  - Reciprocal 10,589 → 17,261.
  - Era plausibility 0.997 and canaries unchanged.
- **P.** 104 cross-reference rows («اسمه: X، يأتي») resolved and tombstoned into their entries. Hand-read in three samples: 2 + 3 + 1 FPs, each fixed by rule.
- **D.** E2-d death guard: a restored candidate on a window-less row must fit a dated teacher. It fires on 1 row (4902).
- **E.** The E1 rulings are folded in: 3 more ruled tombstones (2 were already twins) and the 1 missing BIND edge.
- **Final stack v49ksc + graph_v49g4** (vs E1):
  - Daraqutni 75/75/76 (74/75/76).
  - Mode B 51/89 (50).
  - Binder golden 46/50 (=; case 22 fixed, case 30 lost).
  - **ʿIlal Mode A 36/68/36 vs 38/68/35.** All three lost cases (205, 264, 1306) ride on wrong bindings in the frozen ilal_bound_ent3.
  - Pass-1 refit: frozen cohort 0.697 / common 0.568, vs canonical 0.708 / 0.581. *Correction (review E2):* the gap is not round 101's group moves (reverted in round 102). It is a `sigma_beta → 0` Type-II MLE singularity in fit_pass1_ent19.py: the v49ksb "control" refit is a degenerate optimum (0.690, mem abar 8.50). With `lsb` boxed to [−3, 3]: v49ks 0.727 / 0.584, v49ksc 0.730 / 0.588.
- Report: collaboration/claude_inbox/round-E2/itemE2_roundE2_report.md. Nothing canonical changed.
- **Ruling 120 (Antigravity, 2026-12-17): G1, P1, D1, E1, M1, R1.** Review collaboration/reviews/E2-antigravity.md: *accept with fixes*. The independent rebuild matches byte-for-byte under two hash seeds and the gates reproduce. Hand-reads: pointers 20/20, twins 20/20, homes 15/15, swaps 17/17, Companion flips 18/20.
  - Fixes landed: g10 `add_edge`/`unmerge` hygiene; `era_teachers_e2` in RESTORE; «•» chunks flag False (7634, 7835); the «روى له» cut of list-less openings (3259); SHORT cross-reference rescue with two true nisbas, and «عبد X» never a nisba (4618).
  - The fixed table differs from the reviewed one in 4 rows; the graph is byte-identical; the gates are unchanged.
  - Decision 121 is open: a hyperprior for Pass-1's `sigma_beta`.
## Round 121 — Pass-1 `sigma_beta` singularity measured; options for ruling (2026-12-17, Claude Code)
- **Defect.** In fit_pass1_ent19.py, `pen = −½Σβ²/σ_β² − K·lsb` is unbounded at β ≡ 0, the joint-mode funnel.
  - σ_β collapses to ~1e-9 and every β_k to 0 in every fit. Round 93 had already noted σ_β on the 0 boundary.
  - The −K·lsb term (about 8,000 nats) makes L-BFGS stop on relative reduction of f while the likelihood is unconverged.
  - mem ᾱ lands wherever it stops: 3.11 (v49is), 3.50 (v49ksc), 8.50 (v49ks), 8.24 (v49js_moved_rejected).
  - The canonical ent19 (frozen 0.708) is one such stopping point.
- **Measured.** 188 fits of a measurement copy, with the model unchanged.
  - Selector: 5-fold CV on the critics' own held-out verdicts. Taqrib and the gates are checks only.
  - β ≡ 0, properly converged ("zero"), beats free in every fold: mem +0.17 to +0.34 nats per verdict.
  - Zero is stable across tables: ᾱ 1.93–1.95; frozen ρ 0.727 / 0.728 / 0.727 on is / ksc / ks.
  - σ_β ≈ 1 (mem) / 2 (hon) fits held-out verdicts best: a further +0.06 to +0.08.
  - But σ_β ≈ 1 makes β absorb al-Mizzī's quotation selection on both sides: books of duʿafāʾ at the strict end, al-ʿIjlī / Ibn Saʿd at the lenient end. Matrūk/ḍaʿīf narrators rise 0.8–1.1 z and thiqa narrators who rest on al-ʿIjlī / Ibn Saʿd fall 0.7–0.8 z. (The Muʿallā example first given here was a canonical → zero convergence move, corrected in review E2b.)
  - Under σ_β ≈ 1, critic-name aliases split critics into separately offset halves.
  - Gates on the E2 stack, Layer 3 rebuilt, posterior swap:
    - canonical: Daraqutni 75/75/76, Mode A 36/70/36, Mode B 51.
    - zero: 77/77/78, 37/71/33, 50.
    - σ_β 1: 77/77/79, 40/66/37, 52. The Mode A flips all ride on frozen ilal_bound_ent3 misbindings (6/6 hand-read).
- **Round 101 re-read.** The round-101 group moves "failed" (0.708 → 0.692) on this artifact.
  - Under zero, moved vs unmoved: 0.726 / 0.584 vs 0.727 / 0.585, so the moves are neutral.
  - The measured negative behind ruling 102 Q1 is withdrawn. Its textual objections stand.
- **Recommendation:** Z (β ≡ 0 by construction) as `fit_pass1_ent21`, adopted in the combined rescore with a Pass-2 cascade.
  - Critic offsets (C) wait for critic-alias merging and a source-aware term.
  - Decision: collaboration/decisions/121-pass1-sigma-beta-hyperprior.md. Bundle: collaboration/claude_inbox/round-121/. Nothing canonical changed.
- **Ruling 121 (Antigravity, 2026-12-17): Z + T1**, superseding ruling 120 R1. Review collaboration/reviews/E2b-121-antigravity.md; it also accepts the E2 fixes (16df7c0).
  - Z is reproduced exactly on ksc, js and js_moved: 0 floating-point errors, frozen ρ 0.728 / 0.727 / 0.726. Z also improves the held-out honesty AUC (fabricator + matrūk 0.877 → 0.905).
  - B is rejected: the optimum sits on the bound. C and D are rejected for now: 44% of the CV gain comes from narrators with ≤ 1 training verdict; the selection is two-sided (al-ʿIjlī alone is 20% of the gain); β flips sign against within-narrator harshness (Ibn ʿAdī); and the Laplace marginal peaks at the same 1.5 / 2.0.
  - Mandatory before adoption:
    - `fit_pass1_ent21.py` (β, lsb removed; asserts convergence and 0 floating-point errors; output schema kept).
    - A full Pass-2 refit and Layer-3 rebuild.
    - Cascade gates: the Sufyān ibn Ḥusayn → al-Zuhrī Δ canary, Maʿmar, Qatāda, Validation B, Daraqutni ≥ 74, Mode A/B and binder golden, with flips hand-checked.
  - Critic offsets return only after critic-alias canonicalization («أبيه» is Aḥmad via his sons), two-sided source modelling, and a REML / multi-verdict CV selector.
  - Under Z, homonym-polluted thiqa groups now cost −2.5 to −3.1 z, so the Item A homonym cleanup is more urgent.
  - Corrections to round 121 above: the Muʿallā / 5395 moves were canonical → zero; 39 of the 188 runs (all σ_β ≥ 2, plus one free fold) hit maxiter.
- **Round 121 cascade (Claude Code, 2026-12-17): ruling 121 implemented; every gate passes.** Bundle: collaboration/claude_inbox/round-121-cascade/.
  - Built: `fit_pass1_ent21` (β and lsb removed; hon converged at abar 1.150, mem at 1.948; 0 floating-point errors), `fit_pass2_rank8` (a full Pass-2 refit) and `layer3_build_ent21` (ent20h logic on ksc + g4 + ent21 + rank8; 69,305 edges, mean P_link 0.854). All three rebuild byte-identically.
  - Pass-2 teacher resolution, rebuilt for the E2 table:
    - rank7's name matcher misbound on Taqrib-joined and glossary / chunk rows. Examples: «يحيى بن سعيد الأنصاري» bound to his brother Saʿd; «محمد بن مسلم بن شهاب» to al-Zuhrī's nephew.
    - rank8 adds six rules: name-part matching, an ism + father filter, identity-anchored and attested rows first, leading «أبيه» dropped, ties broken by degree.
    - Against rank5b: resolutions onto chunk rows 19 → 3; «X بن Y» ism + father agreement 74/113 → 122/135. All 149 changed resolutions were hand-audited (decision 122, D7).
  - Gates:
    - Sufyān ibn Ḥusayn → al-Zuhrī Δ_mem −0.622 ± 0.525 (canonical −0.641). Maʿmar → al-Zuhrī: none. The Qatāda BT table is frozen and holds.
    - Validation B: 0.900 > 0.704.
    - Daraqutni 77/77/78. Mode A 37/71/33 (pure-wahm Top-1 28/69, was 27). Mode B 50/89. Binder golden 46/50 (independent of the cascade).
    - The cascade moves no Mode A case beyond the zero-posterior swap. Of the canonical → Z Top-1 flips, 4 of 5 ride on `ilal_bound_ent3` misbindings.
    - Check only: frozen ρ 0.728, common 0.587.
  - Residuals:
    - One person on two live rows (backbone without a Taqrib join + Taqrib-only stub: ʿAlī 3954 / 10573, the stub flagged non-Companion). 45 Taqrib numbers sit on more than one live row.
    - The «الحجاج / حجاج» article mismatch.
  - Decision 122 extended: D1 measured (fused medians −0.035 to −0.060 per book; Muslim most), D6 (the E2 stack alone raises the medians by +0.025 to +0.075, to be explained), D7. Nothing canonical changed.
## Round 122 — The combined rescore: plan ruled; steps 1–4 built; decision 123 opened (2026-12-17)
- **Decision 122 (Claude Code), ruled by Antigravity** (review collaboration/reviews/121c-122-antigravity.md):
  - D1 (b): `layer3_build_ent22` without the boolean tadlīs fallback, with the `sama_pos` unmerge fix. Per-hop ṣīgha tiers (c) come after the rescore.
  - D2 is moot under T1. D3 goes into e12, with a check of the unquoted «قال:» Companion loss.
  - D4: rebind the ʿIlal chains now (`ilal_bound_ent4`) and report ent3 beside it.
  - Gates amended: binder golden ≥ 47/50 with case 30 and 0 regressions; scored-unit coverage (decompose drops > 2 %); a rank9 resolution gate; A2 / Item G / cluster sanity; the Ibn Ḥibbān guard diff; the held-out hon AUC.
  - D6 must be decomposed before the run. D7: rank8 is repaired as `fit_pass2_rank9`. E3 (one person on two rows) is deferred; ksc + g4 stay frozen.
- **Step 1 (fbffe38):** Item-6 units re-parsed with the 13b terminal guard; `tirmidhi_validate_v62`.
- **Steps 2–4 (Claude Code; bundle collaboration/claude_inbox/round-122-step2/):**
  - `fit_pass2_rank9`: 208 records (hon 81, mem 127). Gate: 0 chunk, 0 unanchored and 0 non-g4 era targets. Yaḥyā b. Saʿīd binds 6241 (27 records), the synthesis row 10949 none. Sufyān b. Ḥusayn → al-Zuhrī Δ_mem −0.622 ± 0.525; Maʿmar none. Rebuilds byte-identically.
  - `layer3_build_ent22`: 69,305 edges; 82 p_link changes against ent21 (the 5 boolean rows, the (1419, 605) clamp); mean P_link 0.854. Rebuilds byte-identically.
  - `fusion_v49e12` = e11 + D3 + D8 + D9 + D10 + D11 + D12 + D13 (decision 123). D3 restores no golden case; case 30 needs D9, kin resolution through synthesis twins. D10 fixes the Arabic-comma token bug: a bare «الزهري» could not reach al-Zuhrī by name. D11–D13 rewrite chain extraction: 68 % of Six-Book first chains stopped one name before the Companion.
  - Binder golden: E2 stack 47/50 (case 30 back, 0 regressions); canonical stack 46/50.
  - `ilal_bound_ent4`: 269 cases, 177 fully bound. Hand sample: 84 % of changed bound positions right (ent3: 11 %).
  - `graph_rebuild_g11` (E3-t) measured, not adopted: it does not restore case 30 and breaks the g4 freeze.
  - D6 decomposed (decision 123): Six-Book scored units 25,477 (v61) → 26,230 on the rescore stack.
    - e11's coverage loss is undone by D8.
    - D10 doubles al-Zuhrī's bound occurrences.
    - D11 + D12 lower the medians by 0.07–0.26. That is a correction: ≤ 2-node head chains had scored about 0.70 as infallible sources, and chains now reach the Companion, whose hop is charged (Companion-terminal share 0.19 → 0.60). Muslim's v61 lead over Bukhārī was mostly the head-chain artifact.
    - The E2 stack adds +0.02 and the fit −0.007.
    - Held-out Tirmidhī check (never fitted): ρ 0.116 → 0.230, strata AUC 0.603 → 0.672.
  - The D6 work also exposed the chain-source rule: a non-Companion terminal enters `fuse_unit` as infallible (decision 123 Q6).
  - Successors `musnad_fusion8` and `item6_fusion2` import e12. Scratch previews on the rescore stack:
    - Musnad 21,573 scored (v4 21,999), p50 0.282 (0.360).
    - Item-6 has no coverage drop. The Muwaṭṭaʾ median 0.348 → 0.532 is a repair: e10 bound the root «مالك» to Yaḥyā b. Saʿīd or Anas.
  - Coverage drops over 2 %: Abū Dāwūd −6.1 % and Tirmidhī −2.4 %, decomposed (unresolved kin terminals, anonymous terminals, chains under 3 names).
- **Decision 123 (open):** D9, D10, D8, ent4, g11, D11–D13, the chain-source rule (Q6) and the coverage drops (Q7), before the 11-book run. Nothing canonical changed.
