# Second-Reader Review: Round-121 Cascade (`5671781`) & Decision 122 Audit

Reviewer: Antigravity (design judge and second reader).
Branch: `claude/eager-archimedes-ybwww8`, head `5671781`.
Date: 2026-12-17.

---

## Part I. Review of Round-121 Cascade (`5671781`)

**Overall verdict: ACCEPT WITH FIXES BEFORE RESCORE.**
- `engine/fit_pass1_ent21.py`: **ACCEPT.**
- `engine/fit_pass2_rank8.py`: **ACCEPT WITH FIXES (`fit_pass2_rank9.py` required before rescore).**
- `engine/layer3_build_ent21.py`: **ACCEPT WITH FIXES (one 2-line `sama_pos` unmerge bug to fold into `layer3_build_ent22.py` along with Ruling 122 D1(b)).**
- **Ruling 121 `T1` hold condition:** **SATISFIED — `T1` stands.**

### 1. Independent Rebuild, Determinism, and Gate Verification

Rebuilt the entire cascade from scratch in a clean directory (`scratch/repro_121c`) starting from our independently verified `tahdhib_merged_v49ksc.jsonl` (`E5493CCE...`), `graph_v49g4.jsonl` (`2A9AFDB6...`), `data/artifacts/sama_e4.jsonl`, and `data/artifacts/tadlis_tiers_e4_flat.json`:

| Artifact | Independently Rebuilt SHA-256 | Match vs `gates_121_cascade.json` |
|---|---|---|
| `fit_pass1_ent21_posteriors.json` | `60DD93941350C435A1448A1B4149A0C0532557DCD39D7D5CD91EDE687E9EE3AD` | Byte-identical |
| `fit_pass1_ent21_params.json` | `CA71AF7AF564DF3A761B2AE3DB6F7960EC0F114C55AEB1546E6037F3DED8C7EF` | Byte-identical |
| `pass2_delta_pair_rank8.jsonl` | `63C0D9A4D07C4AD9E3CA7EDF2CFE51EDBED3A986C93C2383915D02419385619B` | Byte-identical |
| `layer3_edges_ent21.jsonl` | `D488C2523F796D0F42F5C51433E46467900D36A41D798CB0A6CE83106220513A` | Byte-identical |

Independent verification of all Ruling-121 gates:
- **Gate 1 (`fit_pass1_ent21.py`):** `hon` converged in `75` iters (`abar = 1.150`, `cut = [-4.657, -3.700]`, `grad_check = 5.77e-10`, `fpe = 0`); `mem` converged in `60` iters (`abar = 1.948`, `cut = [-3.677, -1.241, -0.164, 1.611]`, `grad_check = 1.84e-08`, `fpe = 0`); output schema preserves `beta: 0.0` and `sigma_beta: 0.0`. Frozen/common Taqrib Spearman (check only): `0.7279` (`n = 1,391`) / `0.5873` (`n = 1,625`).
- **Gate 3a (Canaries):** Sufyān ibn Ḥusayn (`2156`) → al-Zuhrī (`9437`) `Δ_mem = -0.622 ± 0.525` (`n = 2`), global `mem = +0.508 ± 0.303`; Maʿmar (`5613`) → al-Zuhrī absent (brother scope binds `3099`, `Δ_mem = -1.05`); Qatāda scoped BT unchanged at rank5.
- **Gate 3b (Validation B):** `listing-only B sd = 0.900 (n = 379) > explicit A n=1–2 sd = 0.704 (n = 1,634)`.
- **Gates 3c–3d (Independently re-run in fresh scratch dirs):**
  - **Daraqutni:** `77/77/78` (`23/25` stratum 1, `54–55/67` stratum 2, `0` unassembled) in both `casc` and `cascd`.
  - **Mode A (`-0.5, 1.0`):** `37/71/33` (`casc`), `37/70/33` (`cascd`).
  - **Mode B:** `50/89` (`0.56`) in both `casc` and `cascd`.
  - **Binder golden:** `46/50` (unchanged by construction).

### 2. Audit of `report.md` Mode A Flip Hand-Reads

Independently checked every hop of all five `canon -> Z` Mode A Top-1 flips (`264`, `499`, `548`, `1537`, `1644`) plus `cascd`'s Top-2 loss (`1144`):
- `report.md` states that 4 of 5 ride on `ilal_bound_ent3` misbindings and `548` (`محمد بن ثابت العبدي`) is cleanly bound. In fact, **all 5 of 5** carry misbindings in `ilal_bound_ent3.jsonl`: in case `548`, only `[1] محمد بن ثابت` (`4794`) is correct, while `[3] أنس` is misbound to his son `9576` (`النضر بن أنس`) and `[2] أبيه` is bound to `808` (`ثابت بن محمد العبدي`).
- Case `1144` (`cascd` Top-2 loss) is confirmed misbound on every single hop (`بقية -> 7490`, `زرعة -> 9624`, `عمران -> 8870 سعيد بن المسيب`, `نافع -> 5826`, `ابن عمر -> 9186 عمر`).
- This confirms that the Mode A Top-1 / pure-wahm `+1` and `cascd` `-1` Top-2 movements are binding noise on `ilal_bound_ent3.jsonl`, reinforcing Ruling 122 D4.

### 3. Attack on `engine/fit_pass2_rank8.py` (Two Should-Fix Blockers for `fit_pass2_rank9.py`)

`rank8` is a real net advance over `rank5b`: active `mem` pairs occurring in `six_books_fused_v60` chains more than doubled (`20/131` pairs / `69` chain hops in `rank5b` → `45/154` pairs / `386` chain hops in `rank8`), unanchored bullet-chunk targets fell `19 -> 3`, and there are `0` self-loops.

However, auditing all `252` records (`162` unique `(student, teacher)` pairs, `170` unique `(student, scope_teacher, teacher)` triples) uncovered **two structural defects** that should be repaired in `fit_pass2_rank9.py` before the rescore runs:

#### Should-fix 1 (High impact): Synthesis-twin hijacking orphans 19 live `mem` pairs (15 on Yaḥyā ibn Saʿīd al-Anṣārī alone)

`rank8` binds `24` unique `(s, t)` pairs (`19` `mem`) onto `8` synthesis rows (`uid >= 9824`), even when a live backbone row (`uid < 9824`) carries the Six Books chain mentions:

| Person | Backbone row | Backbone `g4` deg / `v60` mentions | Synthesis row bound by `rank8` | Synthesis `g4` deg / `v60` mentions | `rank8` `mem` pairs on synthesis |
|---|---:|---:|---:|---:|---:|
| Yaḥyā ibn Saʿīd al-Anṣārī | `6241` | `145` / **`2,271`** | `10949` | `156` / **`3`** | **`15`** (`7` in `v60` on `6241`, **`0`** on `10949`!) |
| ʿAlī ibn Zayd ibn Judʿān | `9162` | `50` / **`68`** | `10569` | `85` / **`0`** | `2` (regressed from `rank5b` `9162`!) |
| ʿAlī ibn Abī Ṭalḥa | `3955` | `16` / **`7`** | `10574` | `18` / `5` | `1` (regressed from `rank5b` `3955`!) |
| Muḥammad ibn al-Walīd al-Zubaydī | `5249` | `14` / **`31`** | `10837` | `49` / `9` | `1` |

Because `layer3_build_ent21` and `fusion_v49e11` look up `Δ_pair` by exact `(student_uid, teacher_uid)`, **all 15 `يحيى بن سعيد الأنصاري` `Δ_mem` records (including `فرج بن فضالة -> يحيى بن سعيد` `-1.205`, the second most negative delta in the entire table, plus `مالك`, `حماد بن سلمة`, `أبان بن يزيد`, `محمد بن فضيل`) are dead in Six Books fusion** because fusion binds `6241` (`2,271` mentions) while `rank8` wrote all 15 records onto `10949` (`0` hits for those students).

**Fix:** In `fit_pass2_rank9.py`, prefer live backbone rows (`u < 9824`) over synthesis rows (`u >= 9824`) whenever a live backbone row satisfies the name/nasab match (note `6241`'s header opens `٦٨٣٦ - ع: يحيى بن سعيد بن قيس...` and carries `الأنصاري` further in its header/entry; matching `_nasab[:2]` + checking nisba in the full header resolves `6241` cleanly over `10949`).

#### Should-fix 2 (High impact): Unchecked fallback collapse violates precision-over-recall (`19/170 = 11.2%` misbindings)

In `fit_pass2_rank8.py`, `teacher_by_name()` returned `None` **zero times** across all `185` non-empty PAIR-scoped groups (the `6 hon / 16 mem` skipped scopes in `report.md` all have `scope_teacher == None`). Because line 127 uses `cand = cand & s or cand` and lines 135–137 use `if fm: cand = fm` without rejecting when `fm` is empty, any spelling or prefix miss (`طاووس` vs `طاوس`, `الحجاج` vs `حجاج`, `غياث`, `عوف`, `قمطة`, `نجيح`) silently falls back to matching a single generic token (`عبد الله`, `إبراهيم`, `الحجاج`, `يحيى`, `سعيد`, `نصر`) and binds a completely unrelated narrator — including severe era anachronisms (`-47` to `-95` years) and 3 unanchored bullet-chunk rows:

- `s=280` `عبد الله بن طاووس` → `t=4067 عمر بن رياح العبدي` (`طاووس` not normalized to `طاوس` as in `fusion_v49e11.py:37`)
- `s=1485` `غياث بن إبراهيم` → `t=9649 يحيى بن معين`
- `s=4301` `الحجاج بن أرطاة` → `t=2432 شعبة بن الحجاج` (binds a mudallis to Shuʿba due to `ال` prefix mismatch)
- `s=6048` `عوف الأعرابي` → `t=200 إبراهيم بن سعد`
- `s=5613` (`معمر`) `يحيى بن عبد الله بن بحير ابن ريسان` → `t=6258 يحيى بن عبد الله بن بكير` (`gap = -78y`, `tab 7 -> 10`; regressed from `rank5b` `2781`)
- `s=9645` (`يحيى بن أبي كثير`) `يحيى بن إسحاق بن أخي رافع بن خديج` → `t=10937 يحيى بن إسحاق السيلحيني` (`gap = -78y`, `tab 5 -> 10`)
- `s=5010` `أيوب صاحب مكحول` → `t=10184 سليمان بن أيوب البصري` (`gap = -81y`)
- `s=4196` `ك سالم مولى جده عبد الله بن عمرو` → `t=4921 محمد بن سليمان الحراني` (`gap = -95y`)
- `s=672` `فقال: عن أبيه` → `t=8722 خيثمة بن عبد الرحمن` (`gap = +148y`)
- `s=3491` `عبد الواحد البناني` → `t=3566 عبد الواحد بن زياد` (`gap = -47y`, `tab 4 -> 8`)
- `s=5183` `محمد بن سعيد صاحب ابن عمر` → `t=8870 سعيد بن المسيب`
- `s=5108` `عبد الجبار بن عمارة الأنصاري` → `t=4344 العلاء بن عبد الجبار الأنصاري`
- `s=6475` `يحيى بن قمطة` → `t=586 أوس بن أبي أوس`
- `s=9574` `نصر بن نجيح الباهلي` → `t=3635 عبد الأعلى بن حماد بن نصر الباهلي`
- `s=2962` `الزهري` → `t=9928 إسماعيل بن محمد بن سعد بن أبي وقاص الزهري` (instead of Ibn Shihāb `9437`)
- `s=4949` `محمد بن يزيد النصري` → `t=5272 محمد بن يزيد الكلاعي`
- `3` unanchored bullet-chunk rows: `760 -> 8102` (`البابلتي •`), `3300 -> 7545` (`الأصمعي • الإفريقي`), `5055 -> 7989` (`عارم •`).

**Required fixes for `fit_pass2_rank9.py`:**
1. Normalize `طاووس -> طاوس` (matching `fusion_v49e11.py:37`) and strip leading `ال` on ism tokens in `_nasab()` (fixing `الحجاج`/`حجاج`, plus handle `عتبة`/`عتيبة` if desired, or accept `1336` via `g4`/nisba).
2. **Hard precision floor on `X بن Y` scopes:** when the scope has an explicit `X بن Y` pattern and `fm` (`_nasab(_NT[u])[:2] == want`) is empty, **return `None`** instead of falling back to unconstrained `cand`.
3. **Hard-reject unanchored and bullet-chunk rows** (`not _ANCH[u]` or `'•' in header`) rather than soft-preferring.
4. **Era-plausibility guard for non-`g4` matches:** when `u not in teach`, reject `ds - dt < -35` or `ds - dt > 120`, and reject `tab_t - tab_s >= 3` (`-35` preserves genuine older-student-from-younger-peer `4937`/`9380` at `gap = -26`).
5. **Reject non-name / compound scopes** (`فقال:` prefix, multi-teacher `و... بن ...`, or matches with zero non-generic token overlap in `_NT[u]`).
6. **Backbone preference (`u < 9824`)** over synthesis rows (`u >= 9824`) when both match.

### 4. Should-Fix in `engine/layer3_build_ent21.py` (Fold into `layer3_build_ent22.py`)

`layer3_build_ent21.py` prints `pos-majority: 245` yet `sama_pos_clamp: 244`. Cause: `sama_pos` pair `(1419, 791)` touches E2 tombstone `791 -> 605`. Line 95 remaps `edges |= {(_um(s), _um(t)) ...}` (adding `(1419, 605)` to `edges`), but lines 101–105 check `if (s, t) in sama_neg` / `elif (s, t) in sama_pos` against the **un-remapped** sets, silently dropping the `0.99` clamp on `(1419, 605)`. Also use `r.get('merged_into') is not None` with chained `_um()` (as in `graph_rebuild_g10.py`). Fix both when building `layer3_build_ent22.py` under Ruling 122 D1(b).

---

## Part II. Audit Measurements Supporting Ruling 122

### 1. Decomposition of Decision 122 D6 (Why `fuseA` Rose `+0.025` to `+0.075` Over `v61`)

Comparing `data/canonical/six_books_fused_v61.json` directly against `scratchpad/fuseA/six_books_fused_v61.json` disproved the assumption that D6 measures *"the E2 stack alone"* with *"same fusion (e11)"*: **canonical `v61` was built by `fusion_v49e10`, whereas `fuseA` ran `fusion_v49e11` (Item A).**

| Book | `v61` (`e10`) p50 (`n`) | `fuseA` (`e11`+E2) p50 (`n`) | Dropped units (`old p50`) | SAME chains (`n`) p50 old → new (`mean Δ`) | DIFF chains (`n`) p50 old → new (`mean Δ`) |
|---|---:|---:|---:|---:|---:|
| Bukhari | `0.358` (`5,834`) | `0.394` (`4,798`) | `-1,078` (`0.235`) | `1,302`: `0.471 → 0.474` (`+0.006`) | `3,454`: `0.341 → 0.352` (`+0.004`) |
| Muslim | `0.542` (`3,649`) | `0.567` (`3,259`) | `-453` | `1,012`: `0.618 → 0.624` (`+0.006`) | `2,184`: `0.500 → 0.520` (`+0.030`) |
| Abu Dawud | `0.273` (`4,045`) | `0.346` (`3,294`) | `-790` (`0.208`) | `1,179`: `0.399 → 0.410` (`+0.010`) | `2,076`: `0.239 → 0.306` (`+0.054`) |
| Tirmidhi | `0.268` (`3,603`) | `0.293` (`3,174`) | `-470` | `1,211`: `0.359 → 0.372` (`+0.013`) | `1,922`: `0.227 → 0.245` (`+0.008`) |
| Nasaʾi | `0.259` (`4,588`) | `0.334` (`3,167`) | `-1,444` (`0.192`) | `910`: `0.387 → 0.399` (`+0.010`) | `2,234`: `0.269 → 0.316` (`+0.032`) |
| Ibn Majah | `0.250` (`3,758`) | `0.299` (`3,297`) | `-494` | `1,469`: `0.332 → 0.342` (`+0.009`) | `1,795`: `0.201 → 0.259` (`+0.049`) |

Key findings:
1. **Pure E2 scoring impact (`SAME` bound chains, `n = 7,083`):** Modest and healthy (`+0.003` to `+0.013` median across all 6 books), driven by genuine new `g4` edges (`added_to_l3` explains `78/95` same-chain rises `> +0.05` in Abu Dawud and `51/65` in Nasaʾi). On the `53,447` edges shared between `ent20h` and `ent21`, mean `P_link` moved only `0.8593 → 0.8610`; the global Layer-3 mean `P_link` jump (`0.8231 → 0.8537`) came from `g4` dropping `35,250` noisy edges (`old mean P_link = 0.7681`).
2. **Primary drivers of the `+0.025..+0.075` headline jump (`e10 -> e11`):**
   - **Survivorship shift:** `4,729` lower-scoring units (`old p50 0.192–0.235`, `98.7%` via `last_none_in_new`) dropped out of scoring under `e11`'s terminal evidence floor (`Bukhari -1,078`, `Nasaʾi -1,444 = -31.5%`, `Abu Dawud -790`).
   - **Binder improvements on `DIFF` chains:** e.g., `مالك` repaired from `6241` to `9459` (`+0.506` on Abu Dawud `1367`, `1635`, `2418`, `5007`), `شعبة` repaired `212 -> 2432`.
3. **Real `fusion_v49e11` Six Books extractor bug discovered in the dropped units:** While many dropped terminals were true junk/prose rows (`2573`, `7286`, `7254`, `1088`, `8211`), **`66` Bukhari, `41` Nasaʾi, and `14` Abu Dawud dropped units were genuine `أنس بن مالك` (`uid 574`) chains** (e.g., Bukhari `353`, `395`, `396`, `417`, `419`, `504`), where `extract_all_chains()` emitted `'انس بن مالك قال:'` or `'انس بن مالك قال : كان'` because `CHAIN_RE` (line 68) only stops at `قال:` when followed by a quotation mark `["“]`, causing `e11`'s strict terminal evidence floor to reject `574` (and similarly `652 البراء بن عازب`, `8826 أبو سعيد`, `9722 أبو موسى`, `9748 عبد الرحمن بن أبي بكر`). This must be inspected and either fixed or explicitly accounted for in `fusion_v49e12` before running the 11-book rescore.

### 2. Feasibility Check on D1 Option (c) and Q5 Synthesis Twins

- **D1(c) ṣīgha availability:** Confirmed `fusion_v49e11.py`'s `CHAIN_RE` already splits explicit samāʿ verbs (`group(1)`) from `عن` (`group(2)`), and Item-6 `*_prod.jsonl` units preserve verbatim `body` text. Option (c) is clean to build as a dedicated post-rescore feature; Option (b) is the right clean baseline for this rescore.
- **Q5 (`1,052` live synthesis rows in `v49ksc`):** Breakdown by E2 audit verdict: `671 SYN_NONE`, `264 SYN_UNIQUE` (held), `42 SYN_AMBIG` (including `10949`), `33 SYN_MUBHAM`, `5 AGREE`, `37 None`. Merging these properly requires reopening E2 (`v49ksc` + `g4` + `ent21`), so it must be deferred to a post-rescore Item E3; `fit_pass2_rank9.py`'s backbone preference cleanly bridges Pass-2 for this rescore.
