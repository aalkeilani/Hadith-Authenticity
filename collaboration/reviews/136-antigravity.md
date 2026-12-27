# Review 136 — Promotion of binder `e17` on graph `g6` to `data/canonical/`

**Reviewed:** `claude/promote-e17` @ `b0ab391` (parent `b7f864c` on `claude/129-full-names`)
**Reviewer:** Antigravity
**Brief:** `collaboration/claude_inbox/round-136/BRIEF.md`
**Scratch:** `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev136` (no tracked file changed; no permission blocked any check; stack not rebuilt)

## Verdict

**ACCEPT `claude/promote-e17` (`b0ab391`) FOR MERGE** (after `claude/promote-e16-g6`).
- **Bytes:** PASS — 17/17 `data/canonical/MANIFEST.md` hashes exact, 3/3 provenance hashes exact, 10/10 `canonical_pre135/` files byte-exact vs `b7f864c`, 8/8 deterministic outputs byte-exact vs review-135 rebuild, 3/3 fused JSONs unit-identical (only `.summaries[*].seconds` differs).
- **Completeness:** PASS — zero `e16` artifacts remain in `data/canonical/`; `fusion_v49e17.py` starts cleanly from the `MANIFEST.md` staging table alone and loads `header_names_v2.jsonl`.
- **Claims:** PASS WITH MINOR DOC NITS (Findings 1–4 below; non-blocking for canonical bytes).
- **Golden candidates (`round-136/golden_binder_candidates.jsonl`):** Clean & blind (zero labels/UIDs/overlap), does not block promotion, **needs 4 slice adjustments** before freezing `golden/golden_binder_chains.jsonl` (Section 4).

---

## 1. Bytes (BRIEF item 1) — PASS

### 1a. `data/canonical/` vs `data/canonical/MANIFEST.md` (17/17 exact)
Zero extra unlisted files, zero missing files. `.gitattributes` keeps `data/** -text`.

| File | Bytes | MANIFEST / Disk SHA[:16] | Check vs `b7f864c` / review-135 rebuild |
|---|---:|---|---|
| `tahdhib_merged_v49ksc.jsonl` | 22,050,559 | `E5493CCE6E50253D` OK | Byte-exact vs `b7f864c` |
| `header_names_v2.jsonl` | 36,595 | `00C1F58E6FA6C1A5` OK | **Byte-exact** vs rev135 (`260` rows) |
| `graph_v49g6.jsonl` | 1,341,566 | `32986B2B1F06A942` OK | Byte-exact vs `b7f864c` |
| `graph_v49g6_edges.jsonl` | 4,285,329 | `BD1ACFC1F6EA3DCF` OK | Byte-exact vs `b7f864c` |
| `fit_pass1_ent21_posteriors.json` | 2,623,106 | `60DD93941350C435` OK | Byte-exact vs `b7f864c` |
| `pass2_delta_pair_rank10.jsonl` | 74,728 | `727817B562CD8FFE` OK | Byte-exact vs `b7f864c` |
| `pass2_bt_rank5.json` | 87,892 | `803494F5EFC3782F` OK | Byte-exact vs `b7f864c` |
| `layer3_edges_ent23.jsonl` | 7,556,545 | `A66E45768209825B` OK | Byte-exact vs `b7f864c` |
| `six_books_fused_v67.json` | 5,464,874 | `62B3676DC06D0C00` OK | **0 non-timing diffs** vs rev135 (6 `.summaries[*].seconds` only) |
| `musnad_ahmad_scored_v10.json` | 5,221,494 | `3DA03EE4EFE204D3` OK | **0 non-timing diffs** vs rev135 (1 `.summaries[0].seconds` only) |
| `item6_books_fused_v7.json` | 3,350,763 | `D0D7D266744FE5F6` OK | **0 non-timing diffs** vs rev135 (4 `.summaries[*].seconds` only) |
| `a2_labels_v5.jsonl` | 31,408,478 | `EE176626B94F252E` OK | **Byte-exact** vs rev135 (`72,881` rows) |
| `eleven_books_clusters_stem12.json` | 1,330,187 | `0AF7C854A5DCF037` OK | **Byte-exact** vs rev135 (`5,138` clusters) |
| `item7_cluster_units_v7.jsonl` | 29,834,391 | `3F0B3E86DB67397B` OK | **Byte-exact** vs rev135 (`76,145` units) |
| `eleven_books_clusters_fused_stem12.json` | 1,602,142 | `27C7547208A0365E` OK | **Byte-exact** vs rev135 (`4,343` fused) |
| `tahdhib_core_columns_v7.jsonl` | 11,060,555 | `6D1153947FCDAF53` OK | **Byte-exact** vs rev135 (`61,390` rows) |
| `report_layer_intervals_v7.jsonl` | 1,759,288 | `568DC8EEC781F503` OK | **Byte-exact** vs rev135 (`7,510` rows) |

### 1b. Provenance in `data/artifacts/` (3/3 hashed + `g6` intact)
- `fit_pass1_ent21_params.json`: `CA71AF7AF564DF3A` OK.
- `pass2_rank10_resolutions.jsonl`: `4503217190EB4078` OK.
- `ilal_bound_ent4_e17.jsonl`: `C3DB8C03B2EF3D4E` OK (**byte-exact** vs rev135 `ilal_bound_ent4.jsonl`; `174/269` fully bound).
- `ilal_bound_ent4_g6.jsonl`: intact (`1A35D80152962844`; `168/269` fully bound).

### 1c. `data/artifacts/canonical_pre135/` vs `git cat-file blob b7f864c:data/canonical/*` (10/10 exact)
All `9` replaced canonical files (`six_books_fused_v66.json`, `musnad_ahmad_scored_v9.json`, `item6_books_fused_v6.json`, `a2_labels_v4.jsonl`, `eleven_books_clusters_stem11.json`, `item7_cluster_units_v6.jsonl`, `eleven_books_clusters_fused_stem11.json`, `tahdhib_core_columns_v6.jsonl`, `report_layer_intervals_v6.jsonl`) plus `MANIFEST.md` (`F0F780E38F00670D`) match `b7f864c` byte-for-byte. Exact partition: `b7f864c` (`17`) = `7` unchanged + `9` archived + `MANIFEST.md`.

---

## 2. Completeness & Staging Table (BRIEF item 2) — PASS

- **Zero `e16` leftovers in `data/canonical/`:**
  - All 9 binder/downstream outputs reproduce directly from `e17` (Table 1a).
  - Code-level file-reference scan of all 10 `e17` stack scripts (`header_names2.py`, `fusion_v49e17.py`, `musnad_fusion13.py`, `item6_fusion7.py`, `a2_run5.py`, `a2_classify3.py`, `cluster_stem12.py`, `cluster_fuse20.py`, `itemD_build7.py`, `itemG_mc7.py`, `itemG_calibrate7.py`): zero reads of `e16`/`v66`/`v9`/`v6`/`stem11`/`a2_labels_v4`/`header_names_v1`. (`fusion_v49e9` in `cluster_stem12.py` is comment-only.)
  - The 7 unchanged upstream files do not depend on `e16`: verified `graph_rebuild_g12.py`, `fit_pass2_rank9.py`, and `layer3_build_ent22.py` read zero `e16` outputs.
- **Live binder startup strictly from `data/canonical/MANIFEST.md` staging table:**
  - Populated `rev136/stage_manifest_test` exclusively from `MANIFEST.md:38-54` + `engine/fusion_v49e17.py` (no extra files).
  - Importing `fusion_v49e17.py` exited `0`, loaded `header_names_v2.jsonl`, built `ISM_ROWS` (`1,638` keys), and bound Bukhārī 1 (`num='١'`) to `[2863, 8883, 10949, 4732, 3895, 9186]` (`2863` al-Ḥumaydī requires `header_names_v2.jsonl`).
- **Minor stale doc ref (non-blocking):** `README.md:30-31` under Item A2 still cites `a2_labels_v4.jsonl` and `decided 54/55, headline 39/39 (review 132)` instead of `a2_labels_v5.jsonl` (`decided 55/56, headline 40/40`, review 135).

---

## 3. Claims Audit (`docs/BENCHMARKS.md` & Decision 129 "Promotion" / "Backlog", BRIEF item 3)

**Every reported metric verified exact directly on `data/canonical/` vs `canonical_pre135/`:**
- **Scored corpora:** `60,926 → 61,390 (+471/−7)` — Six Books `26,435` (`bukhari 6,253 / 0.286`, `muslim 4,364 / 0.285`, `abudawud 3,795 / 0.250`, `tirmidhi 3,518 / 0.216`, `nasai 4,778 / 0.230`, `ibnmajah 3,727 / 0.216`); Musnad `21,452 / 0.291`; Item 6 `13,503` (`muwatta 1,393 / 0.531`, `darimi 3,190 / 0.282`, `ibn_khuzayma 2,504 / 0.237`, `ibn_hibban 6,416 / 0.133`). All 11 counts and 3-decimal medians exact.
- **Tirmidhī blind:** `n = 2,230` (`+20/−0`), `ρ_fused = 0.2851 (0.285)`, `AUC = 0.7059 (0.706)`; common cohort `n = 2,210`: `ρ 0.2851 → 0.2822`, `AUC 0.7029 → 0.7033 (0.703)`. Exact.
- **A2 labels (`72,881`):** `MARFU_MUSNAD 47,398 (+110)`, `MARFU_HUKMAN 654 (+1)`, `MARFU_MURSAL 414 (−1)`, `MAWQUF 1,599 (0)`, `MAQTU 1,119 (+10)`, `UNRESOLVED 21,697 (−120)` (`138` changed; `127` leave `UNRESOLVED`, `7` enter). Exact.
- **Clusters `stem12`:** `5,138` clusters, `4,343` fused, mean gain `+0.0996 (+0.100)`, `2` negative gains. Exact.
- **ʿIlal bound:** `174/269` fully bound (was `168/269`). Exact.
- **Bukhārī 308:** raw text reads `أَخْبَرَنِي زَيْدٌ، هُوَ (¬٨): ابْنُ أَسْلَمَ`; `v67` bound chain is `[9842, 4757, 9269, 8826]` (Zayd b. Aslam dropped as stated; devocalized Six-Books regex finds `73` with `ابن` / `110` with `، و?هو:`).

### Costs missing or played down (Findings 1–4, all minor/nit — non-blocking)

1. **Finding 1 (🟡 minor) — Posterior-less twin/laqab drift (`6241 → 10949` and `4584 → 8030`) missing from "Promotion" costs and Bukhārī 1 note:**
   - **Where:** `collaboration/decisions/129-binder-e17-names.md:229-230`, `docs/BENCHMARKS.md:284`.
   - **Measured:** `e17` increases hops on posterior-less synthesis twin `10949` (`post=None`) from `265 → 331 (+66)` while backbone `6241` (`mem=+1.236, hon=+0.196`) falls `1,644 → 1,571 (−73)`, and raises posterior-less laqab chunk `8030` (`post=None`) from `36 → 43 (+7)`.
   - On **Bukhārī 1**, `v67` binds `[2863, 8883, 10949, 4732, 3895, 9186]` (`0.116 → 0.210`). Saying `"Bukhari 1 now opens with al-Humaydi (2863) and binds all six men"` is literally true, but hop 2 (`10949`) is still Yaḥyā b. Saʿīd's posterior-less synthesis twin (carried from `e16`, not `6241`).
   - Both `10949 → 6241` and `8030 → FRAGMENT` are properly logged in "Backlog", so the gap is only in the "Promotion" cost summary and the Bukhārī 1 line.
2. **Finding 2 (🟡 minor) — Non-right residual rate omitted from Decision 129 "Promotion" costs; stale `Status: open`:**
   - **Where:** `collaboration/decisions/129-binder-e17-names.md:3, 229-230`.
   - `"about 2 to 3 in 100 changed hops lose a right binding"` accurately reports real losses (`~1.9%` population-weighted across `4,581` changed hops; `2/70 = 2.9%` in both readers' residual samples), but leaves out that outside `4727`/`2863`, `13%–17%` of changed hops still land on a wrong row (`61/70 = 87.1%` exact row Antigravity, `58/70 = 82.9%` Claude — wrong→wrong, unindexed collector shaykhs, twin splits), which is why residual precision sat below 90%. (`BENCHMARKS.md:283` does report both `61/70` and `58/70`.)
   - Line 3 still reads `**Status:** open; rule C built as engine/fusion_v49e17.py, gated on the six books; A and B are trials.` — update to promoted/closed.
3. **Finding 3 (🟢 nit) — Parallel stats dropped in `docs/BENCHMARKS.md` `e17` section:**
   - **Where:** `docs/BENCHMARKS.md:282-284`.
   - Compared to the `e16` block directly above it (L270–272), `e17` omits:
     - **Muttafaq clusters:** `245`, fused median **`0.484`** (was `0.487`, `−0.003`).
     - **Item D v7:** `5,092` core narrators, `61,390` rows, `gate_bad 0`.
     - **Item G v7:** `7,510` rows (was `7,479`), `0` NaN, `0` inverted, `2` zero-width (was `6`), median width `0.110` (was `0.109`), p90 `0.173`.
     - **Carried wrong binds:** Usāma b. Zayd (`331 → 332`, `16` chains; total `331: 169`, `332: 234`, unchanged) is still carried.
4. **Finding 4 (🟢 nit) — Backlog coverage (`decision 129:232-238`):**
   - Covers every major review-135 Q7 item (`8030`, twin edges `10650/10949/10912`, `_backbone_swap`, `resolve_father(306)`, missing `g6` edges `4727→2072`, `4727→6241`, `249→6013`, collector abstention, `X، هو: ابن Y`, Bukhārī page order).
   - Nice-to-have additions for completeness: `4727` vs `9328` (al-Layth from Nāfiʿ), `2741` post-comma header (`الواسطي`), merged multi-name mentions (`muslim#110`, `bukhari#2986`, `nasai#4123`), and Usāma b. Zayd (`331 → 332`).

---

## 4. Golden Candidates Audit (`round-136/golden_binder_candidates.jsonl`, BRIEF item 4)

**Blindness & structure: PASS.**
- `90` candidates (`5 × 18`), clean schema (`case_id, slice, book, unit_index, num, chain, pos, mention`), `chain[pos] == mention` on `90/90`, `len(chain) >= 3` on `90/90`, zero duplicate `(book, unit_index)`, zero overlap with `golden_terminal_pairs.jsonl`, `golden_a2_labels.jsonl`, or `golden_item6_*` (`seq=2045` vs `unit_index=2045` are distinct Ibn Ḥibbān units `#2058` vs `#2050`).
- `golden_candidates.py` never calls `bind_chain`; zero labels, UIDs, or binder answers leaked. Antigravity did **not** run any binder on the candidates, preserving full blindness.
- Book spread across all 11 books: `ibn_hibban 17, nasai 13, ahmad 11, abudawud 9, darimi 9, ibn_khuzayma 9, bukhari 7, tirmidhi 7, muslim 6, ibnmajah 1, muwatta 1`.

**Are the slices right? Mostly usable, but 4 concrete defects should be fixed before freezing `golden/golden_binder_chains.jsonl` (does not block this promotion):**

1. **`cut_header` (18 cases) — nominative/genitive queue split + wrong `حنش` form:**
   - `golden_candidates.py:42` builds one queue per `sorted({N(f) for f in forms})` without folding `أبي → أبو`. So 4 kunyas take **2 queues each** (`أبو/أبي إدريس` ×4, `أبو/أبي إسحاق الفزاري` ×4, `أبو/أبي الطفيل` ×3, `أبو/أبي قلابة` ×3 = **14/18**), starving `الحميدي` (`1`), `الشافعي` (`1`), `النفيلي` (`1`), and `حنش` (`1`).
   - **Case 30 (`ahmad#843`, bare `"حنش"`) is not a cut-header test:** `1447` (`حنش بن عبد الله`) restored `السبائي الصنعاني` in `header_names_v2.jsonl`, not `حنش`, and `شريك ← أبي الحسناء ← الحكم ← حنش` is Kufan `حنش بن المعتمر` (`1449`, uncut). Match `حنش الصنعاني`/`حنش السبائي` or replace with `الحميدي`/`الشافعي`/`النفيلي`.
2. **`abstention_control` (18 cases) — too few collector-side unindexed shaykhs (only 3 distinct men):**
   - `73, 74, 78, 83, 87` (`أبو/أبي السائب`, 6 cases incl. `79`) are genuine unindexed mid/terminal abstention cases (`أبو السائب مولى هشام بن زهرة`, Tahdhīb `٧٣٨٠`, is absent between `6834` and `6835`), though `أبو/أبي` again split into 2 queues.
   - `76, 81, 85, 89` (`عمر بن حفص`, all Bukhārī, indexed `9185`) and `84` (`nasai#2222`, `أبي نصر` before `رجاء بن حيوة`, indexed `7280`) are **non-hijack controls**, not unindexed abstention; `75, 80, 88` are a different `جابر ← أبي نصر ← أنس` chain.
   - Only **4/18** (`77, 82, 86, 90`) test Ibn Ḥibbān `pos=0` unindexed collector teachers, and `77` & `90` duplicate `الحسن بن سفيان` → just **3 distinct unindexed `e18` collector-side narrators**. Need ≥8–10 distinct unindexed `pos=0` shaykhs (Ibn Ḥibbān + Ibn Khuzayma) alongside 4–6 `أبو السائب` / non-hijack controls.
3. **`synthesis_row` (18 cases) — `حجاج`/`الحجاج` split gives 10/18 to one row (`10035`) and 6/18 to a backbone twin (`9294`/`10650`):**
   - `حجاج بن محمد` (`6`) and `الحجاج بن محمد` (`4`) weren't folded into one queue → **10/18** on `10035`.
   - `الفضيل بن عياض` (`6/18`) tests duplicate-twin exclusion (`9294` vs `10650`), not a synthesis-only row; `العباس بن عبد الله الترقفي` (`2741`/`10240`) and other synthesis-only rows (`10031–10038`, `10239–10244`, `10679`) have 0 cases. (`الحجاج بن يوسف` cases `38, 42` = governor `10039`, valid.)
4. **`neighbour_control` (18 cases) — `0/18` neighbor an `e17` target + broken extraction on `case 66`:**
   - All 18 chains are general ambiguous-name controls (`المقبري` `4` + `سعيد المقبري` `4` = `8/18` due to unmerged queues; `سفيان 4`, `عمرو 3`, `نافع 3`); **0/18** sit adjacent to `الحميدي`, `الليث`, `المعتمر`, etc., so none directly tests neighbor cascades off `e17` fixes.
   - **Case 66 (`tirmidhi#٢٦٥٥`)** contains a truncated mention `"محمد بن م"`; drop/replace.
- **Minor spread nits:** `ibnmajah` (`1`) and `muwatta` (`1`) are under-represented; `article` has `3/18` terminals (`cases 3, 5, 13`) and `0` Bukhārī/Muslim `الليث` chains.
- **Next step for golden set (does not block merge):** Claude can regenerate `golden_binder_candidates.jsonl` fixing items 1–4 (or Antigravity will rebalance those slots directly when producing `golden/golden_binder_chains.jsonl`).

STATUS: DONE
