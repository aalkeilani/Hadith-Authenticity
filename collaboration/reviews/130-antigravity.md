# Review 130 — Decision 128 (`graph_v49g6` / `engine/graph_rebuild_g12.py`)

**Reviewed:** `claude/eager-archimedes-ybwww8` @ `35b9b8f`  
**Reviewer:** Antigravity (design judge & second reader)  
**Files:** `engine/graph_rebuild_g12.py` (`28D48C24D5BEEB9A`), `collaboration/decisions/128-g5-graph-v49g6.md`, `collaboration/claude_inbox/round-130/*`, `data/artifacts/graph_g6/*`

## Summary verdict

| Item | Result | Verdict |
|---|---|---|
| (1) Byte-exact repro (`g6` + `none == g4` + `MANIFEST`) | Exact match on all hashes | **PASS** |
| (2) LOO table + `A`/`C` readings + `remclass` audit | LOO & `A`/`C` readings confirmed; `remclass.py` overcounts moves (`792` vs strict `606`) | **PASS** (with Finding 1) |
| (3) Independent precision check: **S** (`n=30`) & **W** (`n=25`) | **S** `22/30` (`73.3%`; Tier B `15/23 = 65.2%`); **W** `18/25` (`72.0%`) | **CHANGES** (Findings 2–3) |
| (4) Rulings Q1–Q5 | **Q1** CHANGES (fix `S` & `W`, accept `T C J E L K A M`); **Q2** ACCEPT; **Q3** ACCEPT WITH CONDITION; **Q4** ACCEPT WITH CONDITION; **Q5** ACCEPT | **4 surgical fixes before refit** |

---

## 1. Byte-exact reproduction (scratch stage)

Staged all 8 g10 inputs from `data/canonical/` + `data/artifacts/` in isolated scratch (`r130_stage`); ran 4 parallel builds (`PYTHONHASHSEED=0`, default `g6`, `G12_RULES=none`, `LnoS`, `LnoW`). Zero tracked files touched; `data/canonical/` untouched.

| Artifact | Claimed / Canonical SHA-256[:16] | Measured SHA-256[:16] | Bytes | Status |
|---|---|---|---|---|
| `engine/graph_rebuild_g12.py` | `28D48C24D5BEEB9A` | `28D48C24D5BEEB9A` | 47,602 | exact |
| `data/artifacts/graph_g6/graph_v49g6.jsonl` | `38FB651BB1F092DE` | `38FB651BB1F092DE` | 1,387,121 | exact |
| `data/artifacts/graph_g6/graph_v49g6_edges.jsonl` | `36D2FB3260ACBE4E` | `36D2FB3260ACBE4E` | 4,525,918 | exact |
| `data/artifacts/graph_g6/graph_v49g6_diagnostics.json` | `95A2FCFD0C536F2E` | `95A2FCFD0C536F2E` | 446 | exact |
| Scratch rebuild `g6` (`graph` / `edges` / `diag`) | `38FB651B` / `36D2FB32` / `95A2FCFD` | `38FB651BB1F092DE` / `36D2FB3260ACBE4E` / `95A2FCFD0C536F2E` | 1,387,121 / 4,525,918 / 446 | **byte-exact** |
| Scratch rebuild `G12_RULES=none` vs `data/canonical/graph_v49g4*` | `2A9AFDB6F7782717` / `A8724B61F814CB1A` | `2A9AFDB6F7782717` / `A8724B61F814CB1A` | 1,309,172 / 4,140,409 | **byte-exact** |
| Scratch rebuild `LnoS` (edges / reciprocal) | 73,591 / 23,356 | 73,591 / 23,356 (`S` adds 5,180, removes 2,940) | 4,401,031 | exact |
| Scratch rebuild `LnoW` (edges / reciprocal) | 75,174 / 26,682 | 75,174 / 26,682 (`W` adds 657, removes 0) | 4,485,918 | exact |

All 12 bundle logs (`run_fin.log`, `run_fin1.log`, `run_none2.log`, `run_b6.log`, `run_Lno*.log`) match `loo_table.txt` and Decision 128 Section C to the integer (`run_fin` seed 0 == `run_fin1` seed 1). All 6 F2 named edges lock as reported (`Nāfiʿ→Ibn ʿUmar`, `al-Layth→Nāfiʿ`, `ʿAṭāʾ→Jābir`, `Abū Muʿāwiya→al-Aʿmash`, `al-Aʿmash→Ṭalḥa`, `Abū Burda→Abū Mūsā`); wrong `Abū Isḥāq→2573` dropped; era plausibility `35,220/35,316 = 0.9973`.

---

## 2. LOO table, `A`/`C` readings, and `remclass` audit

- **Rule A (`e16` `0.7287 → 0.7263`, `v60` `0.4726 → 0.4715`) — confirmed valid correction:** `82` g4 edges dropped on `8990` Shuʿayb b. al-Layth, `79` moved to `4727` al-Layth b. Saʿd (all `42` e16-attested / `706` hops are among the `79`); `8990→4727` kept as `kin_resolved`. Checked the `3` unmoved `8990` edges (`2402→8990`, `8990→5735`, `6942→8990`): all `0` e16 hops (`6942` is a merged pointer stub).
- **Rule C (`e16` `0.7269 → 0.7263`, `v60` `0.4672 → 0.4715`) — confirmed:** `+2,269` reciprocal edges (`24,413 → 26,682`), cleans polluted header cores (`~1,000` live rows) and fixes real errors such as `5080→3791` (`73` hops) moved to `5080→3790` (actual father `عجلان مولى فاطمة بنت عتبة، والد محمد بن عجلان`).

### Finding 1 — `🟡 risk` `collaboration/claude_inbox/round-130/remclass.py:28-78`: `remclass.py` overcounts "moves" (`792`) and hides real losses inside `moved_name`, `moved_alias`, and same-side `moved_twin`

- **Problem:**
  1. `moved_twin` (`431`): `K3` matches any pair sharing 3 tokens without checking `(a > 9830) != (b > 9830)`. Measured: `249` cross `9830` (synth↔base), **`182` are same-side** (including distinct men sharing `عبد الله بن` / `عبد الملك بن` / `محمد بن يوسف`).
  2. `moved_name` (`162`, `755` hops): `key(i, 2)` matches any two rows sharing the first two tokens (`محمد بن`, `عمرو بن`, `اسماعيل بن`, `عبد الله`). Spot-checked top 20: **at least `18/20` are different men** — hiding real losses like `423→1419` (`27` hops, Ismāʿīl b. ʿUlayya → Ḥumayd al-Ṭawīl, caused by Finding 2b!) as "moved" to `440` Ismāʿīl b. Jaʿfar, and misclassifying `5080→3791` (`73` hops, actually fixed to `3790`) as "moved" to `5040` Ibn Abī Dhiʾb.
  3. `moved_alias` (`157`, `993` hops): `dtok` keeps generic nisbas (`ازدي`, `بصري`, `كوفي`, `همداني`), hiding `8694→8601` (`65` hops, Ibrāhīm al-Nakhaʿī) as "moved" to `8870` Saʿīd b. al-Musayyib. (Note: `6942` `172` hops *did* genuinely move `7/8` edges to `124`; `6773→1867`, `5479→9500`, `6994→1434` are genuine moves.)
- **Re-measurement of all `989` removed e16-attested edges (`5,777` hops) under strict criteria** (cross-`9830` twin, 3-word base core, 2 non-nisba alias tokens, `8990→4727`):
  - `strict_synth_twin`: `107` edges (`968` hops)
  - `strict_base_3w`: `22` edges (`194` hops)
  - `strict_alias_2name` (generic city/tribe nisbas excluded): `435` edges (`2,556` hops)
  - `layth`: `42` edges (`706` hops)
  - **`unmoved_or_diff_man`: `383` edges (`1,353` hops)** — vs `remclass.py`'s `792 moves / 197 other (604 hops)`.
- **Impact:** Does not overturn `A` or `C` (many of the `383` are genuine corrections like `5080→3791` to `3790` `73` hops, `9225→2573` `76` hops, `9456→6123` to `9457` `31` hops), but the `792/197` split should not be cited as exact move/loss counts; digging into the `383` directly exposed Findings 2b and 4 below.

---

## 3. Independent precision spot-checks of **S** and **W**

### Finding 2 — `🔴 bug` `engine/graph_rebuild_g12.py:403, 414, 449, 473-485, 745`: Rule **S** precision is `22/30 (73.3%)` overall (`15/23 = 65.2%` on Tier B) with three distinct defects

Drew uniform random sample of `30` of `5,180` S-added edges (`g6 - LnoS`, `random.Random(13031)`), read raw Tahdhīb teacher/student items + full headers for both endpoints:
- **Reciprocal (Tier A):** **`7/7` (`100%`) TRUE** (`S#01, 04, 09, 13, 17, 25, 29`).
- **One-sided (Tier B):** **`15/23` (`65.2%`) TRUE, `8/23` (`34.8%`) FALSE**:
  - `S#07` (`5642→4589`, `1.71`): `قدامة بن عتاب الكوفي` → `4589` Qudāma b. ʿAbd Allāh (ism + `كوفي`, father `عتاب` unmatched).
  - `S#11` (`2274→7099`, `1.52`): bare-nisba split fragment `«الرعيني الحمصي»` (split off `طليق بن سمير`) → `2274` (zero personal name matched).
  - `S#14` (`61→9396`, `1.64`): out-of-Tahdhīb `أبو يعلى أحمد بن علي بن المثنى الموصلي` → `61` Aḥmad b. Ḥarb al-Mawṣilī (`احمد+علي+موصلي`).
  - `S#15` (`9378→461`, `2.04`): out-of-Tahdhīb `أبو بكر محمد بن محمد بن سليمان الباغندي` (d. 312) → `9378` al-Anbārī (d. 234, matched via `ct <= toks`).
  - `S#18` (`4766→3225`, `0.82`): `أبو الفضل العباس بن يوسف بن إسماعيل الشكلي` → `4766` Muḥammad b. Ismāʿīl al-Tirmidhī (ism unmatched; Tier B has no `tops` floor when `gate is True`!).
  - `S#19` (`89→9205`, `1.44`): `أبو بكر أحمد بن محمد بن سهل البلخي` → `89` Aḥmad b. ʿĀṣim al-Balkhī (`احمد+بلخي`).
  - `S#20` (`5253→5070`, `2.54`): `محمد بن إبراهيم المروزي` → `5253` Muḥammad b. Yaḥyā b. Ayyūb b. Ibrāhīm al-Marwazī (matched great-grandfather + city nisba).
  - `S#23` (`2954→9339`, `1.48`): `عبد القدوس بن عبد الجبار السمرقندي` → `2954` Imām al-Dārimī (`عبد+سمرقندي` only).

**Three root causes measured across the full corpus:**
1. **Defect 2a — Partial-token Tier B binds assisted by `S` (`L473-485, L745`):** When `gate is True`, L745 imposes zero structural completeness or score floor. Across all `5,180` S-added edges (`670` e16-attested, `5,819` hops):
   - By score: `reciprocal` = `982` edges (`325` att, `2,648` hops); `tierB >= 2.0` = `2,653` (`250` att, `2,695` hops); `tierB [1.8, 2.0)` = `339` (`24` att, `99` hops); **`tierB < 1.8` = `1,206` edges (`23.3%` of S_add) carrying only `71` att / `377` hops (`6.5%` of S hops)** — where `6/8` of our S errors live.
   - By pure structural completeness on Tier B (`4,131` edges, `341` att, `3,123` hops): `toks <= cfull or ct <= toks` keeps `2,910` edges (`277` att, `2,793` hops = `89.4%` of Tier B S hops) while cutting `1,221` partial edges (`64` att, `330` hops = `5.7%` of all S hops) and `5/8` errors (`6/8` if using strict `toks <= cfull`, which also drops `S#15`). Requiring a non-nisba / head match on S-assisted Tier B also catches `S#11` (`«الرعيني الحمصي»`).
2. **Defect 2b — Negation leak in `_S_STOP` (`L403`):** `_S_STOP` lacks `وليس|ليس|انه غير`. Measured: **`18` rows** absorb an alias from after a negation. Worst casualty: **`1425` `«حميد بن طرخان، وليس بحميد الطويل»`** receives `ALIAS_L = {'طويل'}`, tying `1419` Ḥumayd al-Ṭawīl and **destroying `14` e16-attested edges (`55` hops)** on `1419` (including `423→1419` `27` hops, `1419→9104` `9` hops, `4990→1419` `7` hops). Also leaks on `2158` (`«غير سفيان العصفري»` → `'عصفري'`), `8666` (`«وليس باخي الحسين»` → `'حسين'`), `936` (`«وليس بعم الاحنف»` → `'احنف'`).
3. **Defect 2c — Bare `'عبد'` in `ALIAS_K` (`L414`) + `ام` leak (`L449, L476`):** `abū + 1 word` extracts bare `'عبد'` from `أبو عبد الله / أبو عبد الرحمن` on **`380` rows** (#1 token in `ALIAS_K`), producing `66` S-added edges and false ties (e.g. `2604` Ṭalḥa b. Khirāsh tying `2822` Abū ʿAbd al-Raḥmān al-Sulamī). Also L414 only extracts `ابو X`, yet L449 & L461/476 match `ALIAS_K` on `_w[0] == 'ام'` too.

**Fix (structural, zero magic constants):**
- **(2a)** For S-assisted Tier B binds (where `_al` contributed to the match/score; leave Tier A reciprocal unrestricted), require strict `toks <= cfull` (every non-stop item token covered by candidate core + alias — NOT `ct <= toks`, which lets out-of-Tahdhīb long names swallow short cores like `S#15`) AND require that at least one matched token is a non-nisba/personal core token (or head matches, catching `S#11` `«الرعيني الحمصي»`).
- **(2b)** Add `وليس|ليس|انه غير` to `_S_STOP` at `L403` (avoid bare `غير`, which appears in `وقيل: غير ذلك`).
- **(2c)** At `L414`, exclude bare `'عبد'` from single-word `ALIAS_K` (or match compound `عبد\s+\S+`), and restrict `ALIAS_K` lookup at `L447-449, L461/476` to `_w[0] == 'ابو'`.

---

### Finding 3 — `🔴 bug` `engine/graph_rebuild_g12.py:659-680, 736-745`: Rule **W** precision is `18/25 (72.0%)` due to partial-match twin-skips and `_twin_key` false pairs

Drew uniform random sample of `25` of `657` W-added edges (`g6 - LnoW`, `random.Random(13032)`):
- **`18/25` (`72.0%`) TRUE** (`W#01, 03, 07–18, 21–22, 24–25` — all `tops >= 1.96`, `17/18` `>= 2.20`).
- **`7/25` (`28.0%`) FALSE:**
  - **`5/25` (`20%` of sample) are a single row `5241` (`محمد بن هارون بن إبراهيم الربعي، أبو نشيط`, `52/657 = 7.9%` of ALL W edges!)** stealing out-of-Tahdhīb narrators (`W#02` `محمد بن هارون الفلاس`, `W#05` `محمد بن هارون الختلي`, `W#06, W#19, W#20` `محمد بن هارون الروياني`), **all at `tops = 1.77`**!
  - `W#04` (`4953→82`, `1.54`): `محمد بن إبراهيم الأنماطي مربع` → `4953` Muḥammad b. Ṣāliḥ Kīlaja (`17` W edges on `4953`).
  - `W#23` (`6569→2949`, `2.20`): Companion Abū Usayd's `عبد الله بن ثابت` → grandson `2949` (`era=None`).

**Full-corpus measurements on all `657` W-added edges (`45` e16-attested, `228` hops):**
1. **Defect 3a — Twin-skip fires on partial mismatches (`L736-745`):**
   - By score: `tops >= 2.0`: `503` edges (`41` att, `216 / 228 = 94.7%` of W hops); `[1.8, 2.0)`: `32` (`4` att, `12` hops); **`tops < 1.8`: `122` edges (`18.6%` of W_add), `0` e16-attested (`0` hops!)** — containing **`50/52` of `5241`'s bogus edges**.
   - By pure structural completeness `(toks <= cfull or ct <= toks)`: `subset` = **`507` edges (`42` att, `217 / 228 = 95.2%` of W hops)** vs `partial` = **`150` edges (`3` att, `11` hops)** — cutting **`50/52` of `5241`** and `4953→82`, killing **`6/7` (`85.7%`) of sampled W errors** and lifting sample W precision from `18/25 (72.0%)` to **`18/19 (94.7%)`**.
2. **Defect 3b — `_twin_key` falsely pairs distinct men (`L659-671`):** Checked `20` random pairs of `244` live `(base, synth)` twin pairs under `is_twin`: **`3/20` (`15%`) are different men** because `عبيد الله` and `ابو/ابي X` are NOT joined as one name unit like `عبد X` (and `na('الله') -> 'له'` consumes a full word slot!):
   - `6626` `أبو بكر بن عبيد الله بن أنس بن مالك` ↔ `11001` `أبو بكر بن عبيد الله بن عبد الله بن عمر` (`key=('ابو','بكر','عبيد')`)
   - `6520` `يوسف بن يعقوب بن أبي سلمة الماجشون` ↔ `10992` `يوسف بن يعقوب بن أبي القاسم السدوسي` (`key=('يوسف','يعقوب','ابي')`)
   - `3171` `عبيد الله بن عبد الله بن عمر` ↔ `10493` `عبيد الله بن عبد الله بن ثعلبة الأنصاري` (`key=('عبيد','له','عبد له')`)
   - Affects `36 / 657` W-added edges.

**Fix (structural, zero magic constants):**
- **(3a)** Gate `W` twin-skip at `L736-745` on strict `toks <= cfull` (item tokens covered by top's core+alias).
- **(3b)** In `_twin_key` (`L659-671`), join `عبيد الله` (note `w[k] == 'عبيد' and w[k+1] in ('الله', 'له')`) and `ابو/ابي X` (`w[k] in ('ابو', 'ابي')`) as single units just like `عبد X`, so the third token compares the actual grandfather/nasab word.

---

### Finding 4 — `🟡 risk` `engine/graph_rebuild_g12.py:625-633, 712-716`: `kin_bind` greedily returns first tied candidate without margin or Tier A reciprocity

- **Problem:** When `kin_bind` has `rest` (e.g. `«أخيه الفضل بن العباس»` in `9106` Ibn ʿAbbās's list), L628 returns the first `ci` passing `head` + `era_strict` and L716 `continue`s before Tier A runs.
- **Measured casualty:** `9106 Ibn ʿAbbās → 9288 al-Faḍl b. al-ʿAbbās` (`21` e16 hops, lost from g4 to g6!): `4488` and `9288` tie at `1.09`; `kin_bind` picks lower-uid `4488` and blocks Tier A even though `9288`'s student list explicitly contains `«أخوه عبد الله بن عباس»`.
- **Fix (non-blocking, cheap to fold into same patch):** When `rest` is non-empty and top head-valid candidates tie (margin `< 0.25`, ignoring `is_twin` if `W` is on), return `None` from `kin_bind` so the item falls through to Tier A reciprocity.

---

## 4. Rulings on Q1–Q5 (`collaboration/decisions/128-g5-graph-v49g6.md`)

- **Q1 (Adopt `graph_rebuild_g12.py` default rules as `graph_v49g6`?):** **CHANGES — ACCEPT `T, C, J, E, L, K, A, M` as built; FIX `S` and `W` before running the Section G refit.**
  - Do not spend the full Pass-2 / Layer-3 / binder refit on `72–73%` Tier-B precision (`docs/ONBOARDING.md`: precision over recall in all linking) when 4 small rule fixes (Findings 2a–c, 3a–b; plus optional Finding 4) raise both `S` and `W` past `~90%+` while keeping `>92%` of their e16 hops.
  - Before starting Section G: land Findings 2 & 3 in `engine/graph_rebuild_g12.py`, verify `G12_RULES=none` still matches `g4` byte-exact (`A8724B61F814CB1A`), re-run `g12_measure` + `loo_table`, and run fresh 20-edge spot checks on `S_add` (Tier B) and `W_add` (confirming `>= 90%` precision) for quick addendum sign-off.
- **Q2 (Accept `A` and `C` despite lower e16 coverage?):** **ACCEPT.** Both readings confirmed (`A`: `79/82` `8990` edges moved to `4727`, all `42` attested / `706` hops accounted for, `3` unmoved have `0` hops; `C`: `+2,269` reciprocal edges, twin moves + true corrections like `5080→3790`). Record Finding 1 as a caveat on `remclass.py` (`383` unmoved/diff-man vs `197` reported).
- **Q3 (Accept `W` as graph-side twin preference vs wait for E3 identity merge?):** **ACCEPT WITH CONDITION (Finding 3a + 3b fixes).** Do not block `g5` on the deferred E3 identity merge of synthesis twins; fixed `W` resolves twin ties at `~95%` precision without touching `tahdhib_merged_v49ksc.jsonl`.
- **Q4 (Section G refit staging: run `fit_pass2_rank9.py` & `layer3_build_ent22.py` unchanged on staged names, storing outputs as `rank10` / `ent23`?):** **ACCEPT WITH CONDITION.** Verified `fit_pass2_rank9.py` and `layer3_build_ent22.py` need zero logic edits; running them unchanged avoids duplicate script drift. Condition: record exact producing script + SHA-256 + staged input graph (`graph_v49g6` SHA) in the refit `MANIFEST.md` (and `data/canonical/MANIFEST.md` on promotion), and measure `e16`-on-`g4` vs `e16`-on-`g6` cleanly before adding any new binder rules.
- **Q5 (Backlog: stub-row redirect, bare-nisba fame rule, Abū al-Aḥwaṣ era gap?):** **ACCEPT.** All three stay out of `g6`: (1) stub-row redirect waits for pointer-target mapping; (2) bare-nisba fame rule (`8694→8601`) stays rejected unless precision-proved; (3) Abū al-Aḥwaṣ `4327` era gap and F2 binder items (`«رجلا»` in `ANON_TERMINAL`, `uid 1030` `is_sahabi`, `575` Anas al-Qushayrī) belong to the post-isolation binder step after `e16`-on-`g6` is measured alone.

STATUS: DONE
