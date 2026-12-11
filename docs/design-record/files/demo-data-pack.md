# Demo data pack — verified numbers only (pulled from engine outputs, 2026-11-15)

## Corpus & pipeline
- Library: 2,747 books in Drive "Hadith books" (searchable Arabic text).
- Backbone: Tahdhib al-Kamal, 19,002 pages → 11,579 raw entries → **9,704 narrator entities**.
- **18,529 pooled critic-verdict groups** from **171 critics**; **60,009 directed transmission edges** (entity graph).
- **5,335 narrators** carry fitted posteriors; 597 have ≥5 observations; **1,518 rest on a single observation**.
- Companion prior: integrity Beta(99,1), memory Beta(19,1).

## Narrator exhibits
- **Sufyan ibn Husayn** (entity 2156): hon +0.11±0.90, mem −0.14±0.40, n_obs 8. Pair penalty on al-Zuhri: **Δ_mem = −0.64 (sd 0.53, 2 obs)**. Held-out Taqrib grade: «ثقة في غير الزهري باتفاقهم» (trustworthy except on al-Zuhri, by consensus) — rediscovered independently by the pair channel.
- **Qatada ibn Di'ama** (entity 2398): biography span corrupted (death stored 1007 vs true 117); after repair: **98 teachers, 64 students**. Scoped peer table (his students): Hisham al-Dastawa'i **+1.04**, Sa'id ibn Abi 'Aruba **+0.89**, Hammam ibn Yahya **+0.88**, Shu'ba **+0.69**, tail at −0.07 shrinkage floor. Global: mem −0.66±0.59 (n_obs 2 — thin global channel; Taqrib: ثقة ثبت).
- **Al-Zuhri** (entity 9437): global channel nearly silent (1 pooled group) — critics mostly spoke about him comparatively/pairwise. 120 entities list him as teacher; Layer-3: 120 edges out, 198 in. **Weakness:** his scoped student table bound only 2 entries in entity space (hub-resolution gap); largest tables include misbound magnets (Ata ibn Dinar 147, Ali ibn Salih al-Madani 95).
- **Listing-only narrator** (e.g. Ahmad ibn Musarrif, entry 107): known only via Ibn Hibban's Kitab al-Thiqat listing → fixed weak prior hon +0.50±0.85, mem +0.15±0.90. Wide = honest ignorance.
- **Jarir ibn Hazim → Qatada**: Δ_mem = **−0.951**, surfaced unprompted by the repaired graph (classical literature discusses the pair).

## Worked cases (Ibn Abi Hatim, al-'Ilal)
- **Case 40 (engine hit):** chain علي بن عاصم ← عطاء بن السائب ← سعيد بن جبير ← ابن عباس. Hop losses (link/mem/hon/total): hop0 (Ata'→Ali) 0.148/0.730/0.049/**0.927**; hop1 0.081/0.179/0.047/0.307; hop2 0.148/0.176/0.049/0.372. Engine rank #1 = hop 0, predicted category MEMORY — matches Abu Hatim. Ali ibn 'Asim fitted η_mem = **−1.47**.
- **Case 19 (the honest miss):** blamed narrator η_mem = **+0.88** (a solid narrator's one-off slip); hop losses nearly flat (0.29/0.28/0.30); engine misses. Class = "pure wahm al-thiqat", **28% of Mode A**, engine Top-1 **0.13** (chance).
- **Case 463 (Mode B):** hub al-Zuhri; challenger Sufyan ibn Husayn vs rivals Yunus ibn Yazid + collective جماعة. S_challenger 1.40 vs peer mass W 9.21 → engine sides with the collective, as Abu Hatim ruled. π_global fired.

## Benchmarks
- Held-out Taqrib (never fitted): Spearman **0.48 overall** (n=3,078), **0.58 at n≥3** (n=1,106). Subset B (مقبول/مستور) uncertainty separation holds (sd 0.83 vs 0.71; matched 0.90 vs 0.78). Round-25 targets (0.68/0.80) NOT met — stated plainly.
- 'Ilal benchmark: **337 usable cases** (228 Mode A, 108 Mode B... scored subsets: 93 A / 89 B in final binding).
- Mode B progression: **0.41 → 0.54 → 0.58 → 0.63 → 0.69** (gains from data integrity, not tuning).
- Mode A final: Top-1 0.35 headline = mixture: **identifiable defects 0.46 (n=63)**, pure wahm 0.13 (n=30); Top-2 **0.75**; category recall 0.51.
- Pass-2 Δ table: **222 pair records** after the relational-qualifier guard (Ma'mar→Zuhri false Δ purged: verdict was about Zuhri's brother, entity 3099).

## Weaknesses (verified)
- Scoped peer tables uneven: 78 hubs; celebrity hubs whose comparatives sit in students' entries bind poorly (Zuhri table = 2).
- Sama' stream: 358/1,167 bound (31%); 809 await re-extraction (197 of them negative clamps).
- Δ coverage on benchmark Mode B: 0/89 cases (Δ pairs exist but don't intersect the casebook's pairs).
- Tadlis tiers: 107 narrators vs ~152 in Tabaqat al-Mudallisin.
- Single backbone book so far; Mizan / al-Kamil / al-Jarh wa-al-Ta'dil not yet linked.
- Death-date quality is the measured Mode A Top-1 bottleneck (era gates on thin data).

## Roadmap (Pax ordering, pre-Gemini)
1. Hub-resolution fix for the comparative binder.
2. Sama' re-extraction against current segmentation.
3. Cross-book verdict linking (thicken 1,518 single-observation narrators).
4. Score full isnads from the Six Books → (μ, σ², bottleneck) at scale.
5. Matn layer last (contradiction/anachronism), never contaminating the isnad backbone.
