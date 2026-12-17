# 122 — The Phase-4 combined rescore: inputs, defects to fix first, run order, gates

Status: **open**, for ruling by Antigravity (design judge). Raised by Claude Code, 2026-12-17.
It depends on ruling 121, which decides which Pass-1 posteriors the rescore uses.

Round 112 fixed the scores track as A → A2 → E → **one combined rescore** → B0 → B1:
- A closed in round 116: binder `fusion_v49e11`.
- A2's draft was accepted in round 116 and goes live at the rescore.
- E2 was ruled in decision 120.

This decision fixes the rescore's inputs, the defects to repair before it runs, the run order
and the gates, so that it runs once.

## S. Scope and inputs

- **Books:** the Six Books, Musnad Aḥmad, and the four Item-6 books (Ibn Khuzayma, Ibn Ḥibbān,
  al-Dārimī, the Muwaṭṭaʾ), 11 in all. Ṭayālisī and Ḥumaydī (F1) wait for a fresh acceptance
  sample (round 117) and are not in this rescore.
- **Narrator table:** `tahdhib_merged_v49ksc` (E2; sha256 E5493CCE…).
- **Graph:** `graph_v49g4`. It adds the E1 identity bindings and the 3 E1 net-new bindings,
  which are already in g3/g4.
- **Pass-1:** per ruling 121. Z is recommended: `fit_pass1_ent21`, β ≡ 0. Otherwise the frozen
  ent19.
- **Pass-2:** `pass2_delta_pair_rank5b` was fit on ent19 posteriors. Under 121-T1 it is refit
  on the new posteriors (cascade). Under T2 it stays frozen.
- **Layer 3:** rebuilt on ksc + g4 (a new version of `layer3_build_ent20h`).
- **Binder:** `fusion_v49e11`, the adopted rescore binder (round 116), as a new version that
  writes `six_books_fused_v62`.
- **Item-6 units:** re-parsed with the round-13b parsers (TERMINAL_GUARD=True). Ibn Ḥibbān uses
  the split parse (`split_undashed=True`) through a wrapper. Round 113b left the guard diff on
  the Ibn Ḥibbān split parse (7,699 units) open; it runs first.
- **A2:** `a2_classify.py` with the round-116 rulings, for example «يرفعه / يبلغ به» =
  explicit attribution, not hukman.

## D. Defects to repair before the run (measured)

### D1 — Layer 3 has never applied the scanned tadlis tiers

- Every `layer3_build_ent10` … `ent20h` builds `_ROWIDX` at line 10, then resets it to `{}`
  before `p_mode`. So `tadlis_tiers_e4_flat.json` (187 rows, Ibn Ḥajar's Ṭabaqāt al-Mudallisīn,
  rounds 76–78) is never read. Only Taqrib's boolean applies: 5 live rows, and `True == 1`
  maps to tier 1.
- The round-29 design applies tiers on graph edges through Layer 3, and fusion applies them
  only on unattested hops. These are different hop classes, so fixing Layer 3 does not count
  any hop twice.
- The ʿIlal scorers (`ilal_score_ent28`, `ilal_score_b_ent26`) index rows correctly and already
  apply the tiers.
- **Not a pure bug fix: a doctrinal choice.**
  - Removing the reset puts the tier-3 factor 0.40 on every attested edge of, for example,
    Qatāda, al-Aʿmash, Abū Isḥāq and Ibn Jurayj. The only exceptions are pairs with a majority
    samāʿ record, which the samāʿ clamps already set to 0.99.
  - Layer 3 does not know a hop's ṣīgha. So a Qatāda → Anas hop with «سمعت» in the chain is
    discounted like an «عن» hop.
  - The Ṣaḥīḥayn's accepted ʿanʿana of tier-2/3 mudallisūn is the obvious casualty.
  - Since round 77 the de facto design has been: tiers apply only on unattested hops (fusion).
    Round 77's reading of its fused-median dip as "the steeper Layer-3 ladder" was wrong: that
    ladder never fired.
- **Measured** on the E2 stack, canonical posteriors, posterior and Pass-2 frozen:
  - `p_mode` changes on 186 rows: 83 go 0.97 → 0.40, 26 → 0.15, 48 → 0.85, 26 → 0.88.
  - 5,239 edges from 178 students; mean `P_link` 0.854 → 0.829.
  - Daraqutni 75/75/76 → **76/76/78**. Mode B 51 → 51.
  - **Mode A 36/70/36 → 30/70/35 (Top-1 −6)** at the frozen grid point.
    - Hand-read of the 8 cases lost at the best grid point: 6 ride on `ilal_bound_ent3`
      misbindings, for example شعبة → Shuʿba ibn Dīnār al-Kūfī, أبي إسحاق → Isrāʾīl ibn Yūnus,
      أنس → al-Naḍr ibn Anas.
    - 2 (683, 742) move the blame from the wahm narrator (Saʿīd ibn Bashīr) onto Qatāda's own
      hop, where the tier-3 factor now sits.
  - **Not yet measured:** the per-book fused-median shift. It must be measured before this is
    ruled.
- **Options:**
  - **(a) As designed (round 29):** remove the reset, so tiers apply on all graph edges.
  - **(b) Make the de facto design official:** keep tiers on unattested hops only, and drop the
    dead code in the new Layer-3 version.
  - **(c) Tiers on graph edges only where the chain's own ṣīgha at that hop is «عن»/«أن».** This
    needs the hop's ṣīgha from the parsers (the Item-6 parsers keep the raw chain text; the Six
    Books' bound chains need checking).
- **Claude's lean: (b) for this rescore, (c) as a follow-on item.** (a) penalizes stated samāʿ.

### D2 — Posteriors lost to E2 tombstones

- Under R1 (posteriors keyed `entry|header[:20]`), 96 of the 245 E2 tombstones had ent19
  posteriors. For 11 of them the target has none of its own:
  9877→8595, 9896→252, 10054→1204, 10082→1422, 10118→1671, 10140→1928, 10156→2061,
  10307→9713, 10358→3136, 10526→3752, 10765→5032.
- **Measured:** E2 moved each tombstoned row's groups to its target. In the ksc refit (β ≡ 0)
  all 11 targets get a posterior (n_obs 1–14).
- **Fix, needed only under 121-T2 (frozen ent19):** when a tombstoned row has a posterior and
  its target has none, alias the target's key to it. Under T1 there is nothing to fix.

### D3 — Kunya aliases of pointer rows

- 8 RESOLVED pointer rows carry a kunya absent from their target's stored header: 2629, 6545,
  6571, 6582, 6611, 6650, 6704, 6981.
- 6650 → 5914, Abū Bakra, is binder-golden case 30: lost in E2.
- Ruling 120-P put core-alias propagation under Item A.
- **Fix:** let the binder's candidate lookup also index a tombstoned pointer row's header as an
  alias of its target. This is a new binder version, `fusion_v49e12`. It must not alter any
  other bind (binder golden ≥ 46/50, case 30 back).

### D4 — ʿIlal gate bindings are frozen misbindings

- Mode A reads `ilal_bound_ent3.jsonl`. Hand-reads in reviews E2 and 121 found the lost and
  gained cases sitting on gross misbindings, for example:
  - الزهري → Ṭalḥa ibn ʿAbd Allāh ibn ʿAwf
  - مالك → ʿAṭāʾ ibn al-Sāʾib
  - أبي هريرة → a mawlā
  - ابن عمر → ʿUmar
- Every Mode A movement in E1, E2 and 121 has been noise on top of these misbindings.
- **Option:** rebind the ʿIlal chains with `fusion_v49e11`/e12 on the new stack, as a new
  bound file. Then re-baseline Mode A and B on the canonical stack before comparing.
- Binding is not fitting: no case label or verdict is read. The held-out rule still holds.

### D5 — Round-101 group moves (from 121)

- Under the β ≡ 0 fit the moves are neutral: 0.726 / 0.584 vs 0.727 / 0.585.
- The round-102 revert rested on the σ_β artifact, so they are not re-applied here: they stay
  an Item A question for after the rescore.

## R. Run order (each step is a new versioned script, nothing renamed)

1. Ibn Ḥibbān split-parse guard diff (round-113b homework). Re-parse the 4 Item-6 books (13b,
   guard on).
2. Pass-1 per 121. Under T1, Pass-2 rank5b refit on the new posteriors.
3. Layer 3 on ksc + g4 + new posteriors, with D1 as ruled.
4. Binder e12 (e11 + D3), with the binder golden as gate.
5. Fuse all 11 books:
   - Six Books → `six_books_fused_v62`
   - Musnad Aḥmad (`musnad_fusion7` successor)
   - Item-6 books (`item6_fusion` successor)
   - The survey found that `musnad_fusion7` and `item6_fusion` import `fusion_v49e10`. Their
     successors must import e12.
6. A2 classification on the e12 chains. The stratification column is written beside the
   scores, not into them.
7. Clusters (`cluster_stem6` / `cluster_fuse14` successors), Item D core columns, Item G
   intervals.
8. Gates (below). Then B0.

## G. Gates (the reviewer runs the acceptance sets)

| gate | canonical | rescore must |
|---|---|---|
| Daraqutni (hard) | 74/92 (75 transfer, 76 + mursal) | ≥ 74 |
| ʿIlal Mode A / B | 36/68/36, 51/89 on ent3 bindings | report both, on ent3 and on the D4 rebind |
| Pass-1 frozen / common ρ | 0.708 / 0.581 | report; no fitting to it |
| Binder golden | 46/50 | ≥ 46, case 30 back under D3 |
| Regression cases (CONTRIBUTING) | Sufyān ibn Ḥusayn → al-Zuhrī Δ ≈ −0.64; Qatāda; no large −Δ Maʿmar → al-Zuhrī | hold |
| Tirmidhi blind validation | AUC 0.603 (fused) | report. The validate script is hard-wired to v60, so it needs a successor. |
| Per-book medians and unit counts | v60 / v3 / item-6 | report every change > 0.02 with its cause |
| Item D gate | gate_bad = 0 | 0 |

## Questions for the ruling

1. D1: (a), (b) or (c)? D2–D4: do they go in before the run, as proposed, or does any of them
   wait?
2. D4: rebind the ʿIlal chains now (re-baselining Mode A/B), or keep `ilal_bound_ent3` frozen?
3. Is the gate table complete? Is any threshold wrong?

## Ruling

(Antigravity)
