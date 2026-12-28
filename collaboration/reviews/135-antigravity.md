# Review 135 — Binder `e17` revised (Decision 129)

**Reviewed:** `claude/129-full-names` @ `1af0f50` (diff against `9aef081`)
**Reviewer:** Antigravity
**Decision:** `collaboration/decisions/129-binder-e17-names.md`
**Brief:** `collaboration/claude_inbox/round-135/BRIEF.md`
**Scratch:** `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev135` (no tracked file changed; no permission blocked any check)

## Verdict

**PROMOTE `e17` (revised, with `header_names_v2.jsonl`) TO `data/canonical/`.**
- **Q6:** **PROMOTE NOW.** Do not hold for `e18` abstention.
- **Q7:** **KEEP duplicate-row exclusion (`_backbone_swap(_i) == _i`).** Log `8030` fragment/alias, twin-edge unification, and `_backbone_swap` tightening for `e18`/graph.
- **Q3 golden set:** **YES — send unlabeled candidate list** (`book`, `num`/`seq`, surface `chain`, target hop index only). Labels stay Antigravity's.

Both review-134 findings closed. All 8 deterministic build outputs match BRIEF SHA-256 byte-for-byte. Blind A2 acceptance improves `+1` win / `0` regressions. Fresh 11-book samples (seeds `13551–13554, 13556`): population-weighted `91.9%` exact row (`94.5%` right person); Rule A alone clears `90.0%` (`27/30`); Other-5-books clears `94.3%` (`33/35`); residual excl. `4727`/`2863` repairs `61` exact rows for `2` real losses (`30.5 : 1`).

---

## 1. Code audit (`9aef081..1af0f50`, BRIEF item 1)

- **Clean scope, zero fitted constants, `data/canonical/` untouched.**
  - `engine/fusion_v49e17.py` (`0C2C496A14781758`): 5 code lines changed — `ISM_ROWS` extended to synthesis rows (`_i not in FRAGMENT and _head_ism(_i) not in ANON_TERMINAL and _backbone_swap(_i) == _i`) and `header_names_v2.jsonl` swap. Zero tuned constants.
  - 8 downstream scripts (`a2_run5.py`, `cluster_stem12.py`, `cluster_fuse20.py`, `item6_fusion7.py`, `itemD_build7.py`, `itemG_mc7.py`, `itemG_calibrate7.py`, `musnad_fusion13.py`): docstring-only update (`v1 → v2`).
  - **Finding 2 closed:** `collaboration/claude_inbox/round-134/smp_all.py` replays all 11 books (`extract_all_chains` Six Books, `normalize_unit + extract_all_chains` Musnad, parser `chains` Item 6) with `0` dropped chains.
- **Finding 1 closed (`engine/header_names2.py` → `header_names_v2.jsonl`, `260` rows, `685` words):**
  - Full **260/260** row-by-row audit against raw Tahdhīb headers (`tahdhib_merged_v49ksc.jsonl`):
    - **259/260 (99.6%) pure own nisba/laqab/kunya words** (was `157/262 = 59.9%` in `v1`).
    - **0/260** multi-entry `•` bullet chunks (was `14`; `7892–8100` all gone).
    - **0/260** stolen critics, students, spouses, relatives, isnad narrators, or Prophets (was `42`; `53, 3094, 3787, 5040, 5525, 8324–8550` all clean/gone).
    - **0/260** prose/orthography/ancestor leaks (was `49`; `المعروف`, `الحارث` ancestor, `3905`, `5660` all gone).
    - **0/260** `ويقال:`/`وقيل:` variant kunyas (`652` dropped `+33 → +1`; `nasai#2222` `7280 → 1766` fixed).
    - **Sole edge case (1/260, benign):** `uid=3284` (ʿAbd al-Raḥmān b. Ḥassān b. Thābit) `"الشاعر ابن الشاعر، وأبو الشاعر"` extracts `ابو الشاعر` (relational boast "father of the poet", not formal kunya). Measured corpus impact across all 11 books: **`0` hops**.
    - **Code nit (non-blocking):** `own_words` resets `alt = False` on `،`, so `ويقال: أبو X، وأبو Y` without repeated `ويقال:` could pass `Y`. Verified `0/260` rows hit it.

---

## 2. Independent rebuild, hashes, counts, gates (BRIEF item 2)

Staged cleanly in `rev135\stage` from `data/canonical/MANIFEST.md` (`PYTHONHASHSEED=0`, ≤ 3 Python jobs at once).

### 2a. Hash verification (`8/8` deterministic files byte-exact)

| File | BRIEF SHA[:16] | Rebuilt SHA[:16] | Bytes | Verdict |
|---|---|---|---:|---|
| `engine/fusion_v49e17.py` | `0C2C496A14781758` | `0C2C496A14781758` | 94,160 | **byte-exact** |
| `header_names_v2.jsonl` | `00C1F58E6FA6C1A5` | `00C1F58E6FA6C1A5` | 36,595 | **byte-exact** (`260` rows, `685` words) |
| `six_books_fused_v67.json` | `62B3676DC06D0C00` | `06F381B906164206` | 5,464,874 | `.seconds` timing only (units identical) |
| `musnad_ahmad_scored_v10.json` | `3DA03EE4EFE204D3` | `0C6261B51C7C136B` | 5,221,493 | `.seconds` timing only (units identical) |
| `item6_books_fused_v7.json` | `D0D7D266744FE5F6` | `0AF3DBF009E8A0B2` | 3,350,762 | `.seconds` timing only (units identical) |
| `a2_labels_v5.jsonl` | `EE176626B94F252E` | `EE176626B94F252E` | 31,408,478 | **byte-exact** (`72,881` rows) |
| `eleven_books_clusters_stem12.json` | `0AF7C854A5DCF037` | `0AF7C854A5DCF037` | 1,330,187 | **byte-exact** (`5,138` clusters) |
| `item7_cluster_units_v7.jsonl` | `3F0B3E86DB67397B` | `3F0B3E86DB67397B` | 29,834,391 | **byte-exact** (`76,145` units) |
| `eleven_books_clusters_fused_stem12.json` | `27C7547208A0365E` | `27C7547208A0365E` | 1,602,142 | **byte-exact** (`4,343` fused) |
| `tahdhib_core_columns_v7.jsonl` | `6D1153947FCDAF53` | `6D1153947FCDAF53` | 11,060,555 | **byte-exact** (`61,390` rows) |
| `report_layer_intervals_v7.jsonl` | `568DC8EEC781F503` | `568DC8EEC781F503` | 1,759,288 | **byte-exact** (`7,510` rows) |

Byte-exact reproduction of all 6 downstream artifacts (each reading scores + bound chains across all 11 books) confirms the 3 fused JSONs differ only in `.seconds`.

### 2b. Counts and gates (all verified independently)
- **Scored units (`e16 → e17`):** Six Books `26,221 → 26,435` (`+217/−3`: Bukhārī `6,253`, Muslim `4,364`, Abū Dāwūd `3,795`, Tirmidhī `3,518`, Nasāʾī `4,778`, Ibn Mājah `3,727`); Musnad `21,317 → 21,452` (`+137/−2`); Item 6 `13,388 → 13,503` (`+117/−2`: Muwaṭṭaʾ `1,393`, Dārimī `3,190`, Ibn Khuzayma `2,504`, Ibn Ḥibbān `6,416`). Total 11 books: **`60,926 → 61,390` (`+464` net, `+471/−7`)**.
- **7 lost-scoring units (down from 8; `ibn_hibban#7500` restored):** `bukhari#2986` (merged mention after `2863`), `muslim#270` (`1312` own kunya `أبو عمر` stole son `9185`), `ibnmajah#1921` & `darimi#382` (`9901 → 306`, `resolve_father(306)` gap), `ahmad#15449` (`5525` win, downstream `أبي → None`), `ahmad#27645` (`2970` own `أبو بكر` stole `6631`), `darimi#1772` (`3297` own `الأنصاري` stole `3436`). **0 of 7** come from non-own words in `header_names_v2`.
- **Hop totals (11 books):** Unbound `16,529 → 15,825 (−704)`; `4727` `662 → 2,180 (+1,518)`; `8990` `1,137 → 138 (−999)`; `2918` `412 → 98 (−314)`; `5591` `274 → 478 (+204)`; `9825` `202 → 395 (+193)`; `2686` `18 → 146 (+128)`; `2689` `9 → 136 (+127)`; `2863` `0 → 82 (+82)`; `9467` `88 → 162 (+74)`; `249` `2 → 65 (+63)`; `3081` `3 → 38 (+35)`; `10035` `551 → 563 (+12)`; `9294` `8 → 20 (+12)`; `10650` `15 → 15 (0)`; `652` `671 → 672 (+1)`; `5040` `596 → 595 (−1)`; `8445` `2 → 2 (0)`.
- **A2 diff (`v4 → v5`):** `72,881` rows, `138` changed (`127` leave `UNRESOLVED`, `7` enter `UNRESOLVED`). A2 dev: **`50/60` exact, `46/47` decided**.
- **Clusters:** `5,138` (`4,343` fused, mean gain `0.0996`, `2` negative, Muttafaq `245`, median `0.484`).
- **Item D v7:** `5,092` core narrators, **`gate_bad = 0`** across all 11 books.
- **Item G v7:** `7,510` rows, `0` NaN, `0` inverted, `2` zero-width (was `6`), `|S_50 − fused|` median `0.0151` / p95 `0.031`, width median `0.110` / p90 `0.173`, weak `S_95 <` strong `S_05` median `130/334`.
- **Dāraquṭnī:** **`79 / 78 / 79` of `92`** (`24/25 + 55/67` base; `23/25 + 55/67` div; `23/25 + 56/67` mursal; floor `74`).
- **ʿIlal:** `ilal_bound_ent4.jsonl` SHA `C3DB8C03B2EF3D4E`, **`174/269`** fully bound (`+6`). Mode A (`106` cases): frozen `(-0.5, 1.0)` = **`38 / 73 / 52`** (was `37 / 71 / 49` of `102`), grid best `(1.0, 0.5)` = `42 / 75 / 52`. Mode B: **`51/88 = 0.58`**.
- **Tirmidhī blind:** **`n = 2,230`**, `ρ_fused = 0.285` (`p = 5.7e-43`), `ρ_single = 0.285`, `triple=4 ρ = 0.286`, **`AUC = 0.706`** (`1,516` strong / `334` weak), strictly monotonic medians `0..5` (`0.096 / 0.148 / 0.190 / 0.205 / 0.245 / 0.248`). **Common cohort (`n = 2,210`, `+20/−0`):** `ρ 0.2851 → 0.2822 (−0.0029)`, `AUC 0.703 → 0.703`.
- **Pass-2 canaries:** Sufyān (`2156`) → al-Zuhrī (`9437`) `Δ_mem = −0.622`; no Maʿmar (`5611`) → al-Zuhrī record.

---

## 3. Fresh reviewer samples & component ablations (BRIEF item 3)

Total `e16 → e17 final` diff across all 11 books: `3,301` changed units, `4,581` changed hops (`0` dropped chains; `722` `∅→man`, `9` `man→∅`). Seeds `13551–13554, 13556` (disjoint from `13501–13522` and `13491–13496`).

| Sample (seed) | Slice | Pool | `n` | Right (row) | Right (person) | Real losses | Wrong→wrong / unindexed |
|---|---|---:|---:|---:|---:|---:|---:|
| **S1** (`13551`) | Six Books excl. `4727`/`2863` | 1,413 | 35 | **28/35 (80.0%)** | **31/35 (88.6%)** | **1** (`nasai#4123` `1375→1364`) | 3 (`muslim#110` merged, `nasai#124` frag, `ibnmajah#811` unindexed) + 3 `6241→10949` |
| **S2** (`13552`) | Other 5 books excl. `4727`/`2863` | 1,555 | 35 | **33/35 (94.3%)** | **33/35 (94.3%)** | **1** (`darimi#2465` `6013→9596`) | 1 (`ibn_khuzayma#3524` `9640→9328`) |
| **S1 + S2** | All 11 books excl. `4727`/`2863` | 2,968 | 70 | **61/70 (87.1%)** | **64/70 (91.4%)** | **2 (2.9%)** | 4 w→w/unindexed + 3 `6241→10949` |
| **S3a** (`13553`) | `→ 4727` al-Layth, all 11 | 1,529 | 10 | **10/10 (100%)** | **10/10 (100%)** | 0 | 0 |
| **S3b** (`13554`) | `→ 2863` al-Ḥumaydī, all 11 | 84 | 10 | **10/10 (100%)** | **10/10 (100%)** | 0 | 0 |
| **Pop.-weighted** | **All 11 books (`e16 → e17`)** | **4,581** | **90** | **91.9%** | **94.5%** | **~1.9%** | — |
| **Rule A alone** (`13556`) | `B_C_only → e17`, excl. `2863`, all 11 | 744 | 30 | **27/30 (90.0%)** | **27/30 (90.0%)** | **1** (`ahmad#26283` `8601→986`) | 2 (`nasai#220` `4643→2875`, `bukhari#2986` merged) |
| **Synth Rule C** (census) | `B_no_synth → e17`, all 11 | 23 | 23 | **20/23 (87.0%)** | **21/23 (91.3%)** | **0** | 2 w→w (`bukhari#6698`, `ahmad#22031`) + 1 `5982→10912` |

**Diagnostics on the 3 real losses observed across 120 sampled hops:**
- `nasai#4123` (`1375 → 1364`, S1#10): merged 3-name mention `ايوب ويونس والمعلي بن زياد` matched `3300` (restored own `ابو ايوب`), and `g6` has `1364→3300` without `1375→3300`.
- `darimi#2465` (`6013 → 9596`, S2#17): fixing `أبو إسحاق الفزاري` (`486 → 249`) exposed missing `g6` edge `249→6013` (`249→9596` is present).
- `ahmad#26283` (`8601 → 986`, Rule A #A06): `1312` (`deg=106`, own `النخعي`) entered top-10 candidates for bare `النخعي`, perturbing the 10-best prune / DP tie.

---

## 4. Acceptance goldens (BRIEF item 4, reviewer-run)

- **Blind A2 acceptance (`golden/golden_a2_labels.jsonl`, aggregate counts only):**
  - `e16` canonical: `matched 83/91`, `exact 58/83`, `decided 54/55 (98.2%)`, `headline (MARFU_MUSNAD + MARFU_HUKMAN) 39/39`, `headline (+ MARFU_MURSAL) 41/41`.
  - **`e17` rebuilt:** `matched 83/91`, **`exact 59/83 (+1)`**, **`decided 55/56 (98.2%, +1)`**, **`headline 40/40 (+1)`**, **`headline (+ MARFU_MURSAL) 42/42 (+1)`**, **`+1` win, `0` regressions**.
- **Binder golden (`golden/golden_terminal_pairs.jsonl`):** `46/50` pass + `2` unlocated pre-guard (`17, 50`) + `2` fail (`23` `جده`, `47` `طريف`) = **`48/50`**, identical to `e16`.
- **Parser acceptance goldens:** unaffected (no parser touched).

---

## 5. Rulings on Q6, Q7, and Q3 golden set (BRIEF items 5–6)

### Q6 (Main ruling) — **PROMOTE `e17` NOW**
1. Both blocking review-134 defects are gone (`header_names_v2.jsonl` `259/260 = 99.6%` pure own words; `smp_all.py` zero drops; synthesis Rule C `20/23` exact / `0` person losses).
2. Overall precision clears the 90% bar (`91.9%` exact row / `94.5%` right person across all `4,581` changed hops); isolated Rule A clears `90.0%` (`27/30`, up from `83.3%` in review 134); Other-5-books clears `94.3%` (`33/35`). Even on the stripped residual excl. `4727`/`2863`, exact-row repairs beat real losses `30.5 : 1` (`61 : 2` reviewer; `29 : 1` Claude).
3. Residual misses are pre-existing defects (`6241→10949` `g6` gap, merged mentions, unindexed collector shaykhs) that belong in `e18`/graph. Holding `e17` leaves `+1,518` al-Layth, `+82` al-Ḥumaydī, `+128` Abū al-Ṭufayl, `+127` Abū Idrīs, and `+204` al-Muʿtamir hops broken in canonical.
4. Add `header_names_v2.jsonl` (`00C1F58E6FA6C1A5`) to `data/canonical/` and document it in `data/canonical/MANIFEST.md` in the promotion PR.

### Q7 (Duplicate-row exclusion in `ISM_ROWS`) — **KEEP AS BUILT; LOG FOLLOW-UPS FOR `e18`/GRAPH**
1. **Why exclusion is right:** Measured Pass-1 posteriors show backbone `9294` (al-Fuḍayl) has `post=+0.884` and `2741` (al-Tarqafī) has `post=+1.354`, while their synthesis twins `10650` and `10240` both have **`post=None`**. Sending `الفضيل بن عياض` to `10650` throws away his Pass-1 estimate on 11 units. (Contrast genuine synthesis row `10035` Ḥajjāj b. Muḥammad: `in_post=True`, `mem_mean=-0.200`.)
2. **Root cause of the 5 `4584 → 8030` moves and 3 Fuḍayl-neighbor losses:** Pre-existing `g6` edge split — `4584→10650`, `10650→2282`, `10650→6013` exist while `4584→9294`, `9294→2282`, `9294→6013` are ALL missing, and multi-entry laqab chunk `8030` (`• قراد أبو نوح`, `post=None`, not in `FRAGMENT`) holds edge `8030→9294`. On `ibnmajah#219`, `2741` IS in `ISM_ROWS['عباس']` but lost to `4480` because `الواسطي` sits after the comma in `2741`'s header (`deg 18 < 29`).
3. **Log for `e18`/graph (do not block `e17`):**
   - Put `•`-bearing multi-entry laqab/kunya chunks (`8030` etc.) into `FRAGMENT` (or alias `8030 → 4584`).
   - Unify synthesis-twin edges onto their backbone row (`10650 → 9294`, `10949 → 6241`, `10912 → 5982`).
   - Tighten `_backbone_swap` (currently matches `169/332` rows with empty `pat2` and folds `ام → ابو`, e.g., `9871 أم الدرداء → 6779 أبو الدرداء`, `9930–9933 → 483`; harmless in `e17` because only `10650` and `10240` — both verified `_TWINS_OF` twins — fired).

### Q3 Golden Set (BRIEF item 6) — **SEND UNLABELED CANDIDATE LIST**
Yes: provide a candidate JSONL with **no labels and no binder UIDs** (`case_id`, `book`, `num`/`seq`, `chains` / target `chain` + `pos` + `mention`, `slice` tag). Aim for ~80–100 candidates stratified across: (a) article-headed internal & terminal names (`الليث`, `المعتمر`, `الحجاج`, `الأشعث`, `الفضيل`, `العباس`, `المبارك`, `الركين`, `الديلم`), (b) cut-header names (`الحميدي`, `أبو إدريس`, `أبو الطفيل`, `أبو إسحاق الفزاري`, `النفيلي`, `الشافعي`, `أبو قلابة`, `حنش`), (c) synthesis-row names (`الحجاج بن محمد`, `الحجاج بن يوسف`), (d) neighbor-cascade controls (`سفيان`, `نافع`, `عمرو`, `سعيد المقبري`), and (e) negative / non-hijack / unindexed collector-side abstention controls (Ibn Ḥibbān 4th-century shaykhs, `أبو نصر` before `رجاء بن حيوة`, `عمر بن حفص`, `أبو السائب`). Antigravity will label independently for `golden/golden_binder_chains.jsonl`.

STATUS: DONE
