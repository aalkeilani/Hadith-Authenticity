# Review 134 — Binder `e17` (Decision 129: Rule C + Rule A)

**Reviewed:** `claude/129-full-names` @ `192d4b0` (stacked on `claude/promote-e16-g6`)
**Reviewer:** Antigravity (design judge and second reader)
**Decision file:** `collaboration/decisions/129-binder-e17-names.md`
**Brief:** `collaboration/claude_inbox/round-134/BRIEF.md`
**Scratch build:** `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev134` (`data/` untouched; no tracked file changed)

## Summary verdict

**HOLD PROMOTION OF `e17` AS BUILT — RE-SPIN `header_names2.py` + SYNTHESIS-ROW RULE C FIRST, THEN PROMOTE.**

The core idea of `e17` is a major win: al-Layth b. Saʿd (`4727`) rises `662 → 2,180` hops (`45/45 = 100%` across two independent samples), al-Ḥumaydī (`2863`) rises `0 → 82` (Bukhārī #1 fixed `2573 → 2863`), scored units rise `+452` (`60,926 → 61,378`), all 6 deterministic downstream artifacts reproduce **byte-exact SHA-256**, and every gate holds or rises — including **blind A2 acceptance (`59/83` exact, `55/56 = 98.2%` decided, `40/40` headline / `42/42` incl. `MARFU_MURSAL`, `+1` win, `0` regressions)**.

However, two independent findings block freezing `header_names_v1.jsonl` into `data/canonical/` as-is:

1. **Blocking code finding (`header_names1.py`, BRIEF item 1):** Auditing **all 262 rows** of `header_names_v1.jsonl` shows **`105/262 (40.1%)` carry at least one word that is not the narrator's own**, and **`71/262 (27.1%)` are 100% non-own** — including 14 live multi-entry laqab/kunya dictionary chunks (`7892–8100`, none in `FRAGMENT`), 42 rows stealing another person's name/kunya/nisba/critic/student/neighbor/Prophet (including `ابو هريره` on woman `8550`, `ابو حاتم` on `5525`, 7 students on `3787`, `الطيالسي`/`النبيل` still on `3094`, critic `الزبيري` on `5040` which broke `ibn_hibban#7500` out of scoring, 4 isnad narrators on `53` hijacking `أبو بكر بن بشير`, and nephew `الزمعي` on woman `8445` hijacking 2 hops), and 49 rows of prose/orthography/ancestor tokens (`المعروف` on 11 rows, `الفاء الذال المعجمه` on `3905`, etc.). In addition, restoring rare `ويقال:` variant kunyas sent 33 hops to `652` (al-Barāʾ b. ʿĀzib as `أبو الطفيل`) and broke `nasai#2222` (`7280 → 1766`).
2. **Independent samples & `smp_oos.py` omission (BRIEF item 3):** Every independent sample outside al-Layth and al-Ḥumaydī misses the 90% bar — including Rule A on the Six Books (**`25/30 = 83.3%`, 2 real losses**, vs Claude's non-independent `29/30 = 96.7%`). Moreover, Claude's `smp_oos.py` silently omitted **100% of Musnad Aḥmad (`852` changed hops across `654` chains)** because `musnad_units.jsonl` has no `chains` key; replaying all 11 books with zero dropped chains gives **`29/35 (82.9%)`** overall outside the Six Books (`1` real loss from Rule A) and **`21/25 (84.0%)`** on Musnad alone (`0` real losses).

Closing `header_names1.py` (`header_names2.py`, ~20 lines) and extending Rule C to live synthesis rows (1 line, fixing `الحجاج بن محمد` `10035`) is small, deterministic, and removes the bad rows before canonical promotion. Do **not** hold `e17` for the separate collector-side abstention redesign (Q5 part 2); that belongs in `e18`.

---

## 1. Code audit (BRIEF item 1)

### 1a. `engine/fusion_v49e17.py` and downstream scripts — CLEAN (no edited rows, no fitted constants)
- `git diff --stat origin/claude/promote-e16-g6..HEAD` confirms `data/canonical/` is untouched and no narrator row is edited.
- `fusion_v49e17.py` (`0F7239BF34B64EA8`) differs from `fusion_v49e16.py` by 30 code lines (docstring + `ISM_ROWS` + 10 lines in `_bind_dp` for Rule C + 8 lines after `ALIAS` for Rule A + output filename `six_books_fused_v67.json`). Zero new numeric weights or tuned thresholds are added.
- All 8 downstream scripts (`musnad_fusion13.py`, `item6_fusion7.py`, `a2_run5.py`, `cluster_stem12.py`, `cluster_fuse20.py`, `itemD_build7.py`, `itemG_mc7.py`, `itemG_calibrate7.py`) are pure filename/import swaps (`e16 → e17`, `v66 → v67`, etc.) with identical logic.
- **Note on Rule C (`fusion_v49e17.py:856-858`):** `ISM_ROWS` loops only `range(min(9831, len(rows)))`, excluding synthesis rows (`9831–11046`). Consequently `الحجاج بن محمد` (`10035`, synthesis row headed `حجاج بن محمد`) is skipped while `1057` (`حجاج بن المنهال`) enters, sending 4 hops of `الحجاج بن محمد` and 9 hops of bare `الحجاج` (including Musnad `حدثنا حجاج عن الليث`) to `1057`.

### 1b. Finding 1 — 🔴 blocking: `engine/header_names1.py` restores non-own words on `105/262 (40.1%)` rows
Complete row-by-row audit of all `262` rows (`873` words) in `header_names_v1.jsonl` (`15B725EBAF2C1267`):

| Audit category | Rows | Share of 262 | Representative rows & restored non-own tokens |
|---|---:|---:|---|
| Purely own nisba / laqab / kunya | 157 | 59.9% | `2863` al-Ḥumaydī, `2689` Abū Idrīs, `2686` Abū al-Ṭufayl, `249` Abū Isḥāq al-Fazārī, `3081` al-Nufaylī, `4754` al-Shāfiʿī, `1447` Ḥanash |
| Multi-entry laqab/kunya bullet chunks (`7892–8100`) | **14** | 5.3% | `8076` (`الثوري` + 3 other entries), `8096` (`ابو زكريا ابو زكير ... ابو الزناد ابو عبد الرحمن`), `8100` (`ابو منين ... ابو نشيط ... ابو همام`), `8031` (4 bullets). **0/14 are in `FRAGMENT`** (`7952` deg 1, `8100` deg 2 — live non-stub candidates!) |
| Another person's name / kunya / nisba / critic / relative / student / Prophet | **42** | 16.0% | `8550` Umm Miskīn → **`ابو هريره`** (`انها سالت ابا هريره`); `3787` → **7 students** (`الضحاك ... الاصمعي البرساني القطان`, cut mid-`رو[ى عنه:]`); `53` → **4 isnad narrators** (`اخبرنا ابو بكر الخطيب ...`); `3094` → **`الطيالسي المسجد النبيل`** (`جار ابي الوليد الطيالسي وامام المسجد ابي عاصم النبيل`); `5040` Ibn Abī Dhiʾb → critic **`الزبيري`** (`قاله مصعب بن عبد الله الزبيري`); `5525` (`deg=30`) → critic **`ابو حاتم`** (`قاله ابو حاتم`); `8445` woman → nephew **`الزمعي`**; `228/8375` → `الصديق`; `1169/3815` → `القسري`; `3344` → `النسائي`; `5757` → mother's tribe `التميمي الدارمي`; `8324/8420/8457/8494` → husbands/sons; 8 rows → **`النبي`** |
| Prose / place / orthography / ancestor epithet / cut-broken kunya | **49** | 18.7% | `المعروف` (11 rows incl. `342, 472, 717, 3766, 5113, 5139`), `3905` (`الفاء الذال المعجمه`), `344` (`المسلمين الدين`), `1241` (`السماع المسند`), `4757` (`الحفاظ الرحالين الجوالين`), `1312/6634` (`القضاء`), `8321` (`اليرموك`), `8441` (`الرضوان`), ancestor `الحارث` (`4168, 5660`), `5717` (`الاسد السماء الغطريف القيس`), broken kunyas `2695` (`وابو الربيع` → `الربيع`), `5680` (`أبو / الحسن` → `الحسن`) |
| **Total carrying ≥ 1 non-own word** | **105** | **40.1%** | **Of which `71/262 (27.1%)` carry ZERO own words (100% non-own)** |

**Measured corpus-wide binding damage from these leaks and from `ويقال:` variant kunyas (all 11 books, `833` Rule-A-induced hop changes):**
- **Direct contaminated-row hijacks (`17` hops):**
  - `uid=5040` (critic `الزبيري`): hijacked **2** hops of `محمد بن الوليد الزبيري` (`10837 → 5040`, `6136 → 5040`), directly causing **`ibn_hibban seq=7500` to lose scoring**.
  - `uid=53` (isnad `اخبرنا ابو بكر الخطيب`): hijacked `أبو بكر بن بشير` (`None → 53`).
  - `uid=8445` (woman, nephew `الزمعي`): hijacked **2** hops of `الزمعي` (`7599 → 8445`, man → woman).
  - `uid=5660` (ancestor `الحارث`): hijacked `الحارث بن وهب` (`3422 → 5660`).
  - `uid=3094` (`الطيالسي المسجد النبيل`): moving Rule A after `ALIAS` hid the 113-hop symptom on `6024`, but `3094` still carries `الطيالسي` and `النبيل` in `fulls[3094]`.
  - `uid=5525` (`deg=30`): carries `ابو حاتم` as a live `+0.8` own-kunya token (`fulls[5525] + ' ، ... ابو حاتم'`).
- **Variant-kunya (`ويقال:` / `وقيل:`) hijacks (`34+` hops):**
  - `uid=652` (al-Barāʾ b. ʿĀzib): `ويقال: ابو الطفيل` hijacked **30** hops of `أبي الطفيل` (actually ʿĀmir b. Wāthila `2686`: 16 Musnad, 10 Six Books, 7 Item 6 incl. 3 `عمارة بن حارثة` via `ابو عماره` = **33** total).
  - `uid=1766` (Rajāʾ b. Ḥaywa): `ويقال: ابو نصر` hijacked `ابي نصر` right before `رجاء بن حيوه` in `nasai#2222` (**real loss `7280 → 1766`**, where `7280`'s Tahdhīb header cites that exact hadith).
- **Father-kunya hijack (`muslim#270` lost scoring):** adding `ابو عمر` to `1312` (Ḥafṣ b. Ghiyāth) pulled **5** hops of `عمر بن حفص ...` to his father `1312` (`9185 → 1312`), breaking `muslim#270` (`أبيه → None`).
- **Required fix (`header_names2.py`):**
  1. Skip multi-entry bullet rows (`'•' in raw or '•' in text`, or `uid >= 7800` lacking a numbered entry).
  2. Cut `text` at the first `.` (sentence boundary) and at `•`, and check that `raw` did not cut mid-marker (`رو` at end of `3787`).
  3. Expand `NAME_END` with the missing relational, critic, and biographical/feminine openers: `و?امه`, `و?امها`, `و?زوجه`, `و?امراه`, `و?بنت`, `ابن بنت`, `و?خالها`, `و?ابنها`, `و?اخبرنا`, `و?حدثنا`, `و?قاله`, `و?نسبه`, `و?نسبها`, `و?ذكره`, `و?راي`, `و?ادرك`, `و?ولد`, `و?ولدت`, `و?تزوجها`, `و?شهدت`, `و?روت`, `و?هاجرت`, `و?سالت`, `و?جار`, `و?امام`, `و?حاجب`, `و?حليف`, `و?ربيب`, `و?هكذا`, `و?احد`, `و?نزيل`, `و?وهي`, `و?لها`.
  4. Expand `NOT_NAME` with `المعروف`, `النبي`, `المؤمنين`, `الصحيح`, `الاصل`, `المسجد`, `القضاء`, `الفتح`, `الجاهليه`, `السبعه`, `الائمه`, `الاعلام`, `الحفاظ`.
  5. Do not extract kunyas introduced by `ويقال:` / `وقيل:` (all major Rule A wins — `2863, 2689, 2686, 249, 3081, 1447, 2871, 4754, 5029, 3300, 4707` — sit in the primary name clause, not after `ويقال:`!).

---

## 2. Independent rebuild, hashes, counts, and gates (BRIEF item 2)

Staged cleanly in `rev134\stage` from `data/canonical/MANIFEST.md` (`PYTHONHASHSEED=0`, ≤ 3 Python jobs at once).

### 2a. Hash reproduction (8/8 deterministic files byte-exact)

| File | BRIEF SHA[:16] | Rebuilt SHA[:16] | Bytes | Verdict |
|---|---|---|---:|---|
| `engine/fusion_v49e17.py` | `0F7239BF34B64EA8` | `0F7239BF34B64EA8` | 93,779 | **byte-exact** |
| `header_names_v1.jsonl` | `15B725EBAF2C1267` | `15B725EBAF2C1267` | 48,283 | **byte-exact** (`262` rows, `873` words) |
| `six_books_fused_v67.json` | `B5E71A0CA2DC6139` | `2716F8632755299B` | 5,464,027 | timing `.seconds` only (proven by 6/6 exact downstream) |
| `musnad_ahmad_scored_v10.json` | `4D5563256977A912` | `BE749D92E8257CF4` | 5,221,314 | timing `.seconds` only (proven by 6/6 exact downstream) |
| `item6_books_fused_v7.json` | `2E1FF01415E3C1DF` | `8BC537E4C0F1E37B` | 3,350,775 | timing `.seconds` only (proven by 6/6 exact downstream) |
| `a2_labels_v5.jsonl` | `57D60B9BBCA9174C` | `57D60B9BBCA9174C` | 31,407,931 | **byte-exact** (`72,881` rows) |
| `eleven_books_clusters_stem12.json` | `BF146C718BEE1B06` | `BF146C718BEE1B06` | 1,329,763 | **byte-exact** (`5,136` clusters) |
| `item7_cluster_units_v7.jsonl` | `A636DC20615E8AD3` | `A636DC20615E8AD3` | 29,834,203 | **byte-exact** (`76,145` units) |
| `eleven_books_clusters_fused_stem12.json` | `655810656A378681` | `655810656A378681` | 1,602,057 | **byte-exact** (`4,343` fused) |
| `tahdhib_core_columns_v7.jsonl` | `A1CDC206010C9354` | `A1CDC206010C9354` | 11,058,407 | **byte-exact** (`61,378` rows) |
| `report_layer_intervals_v7.jsonl` | `2A8843A7066FA7CE` | `2A8843A7066FA7CE` | 1,756,951 | **byte-exact** (`7,500` rows) |

### 2b. Counts and gate verification (all verified independently)
- **Scored units (`e16 → e17`):** Six Books `26,221 → 26,425` (`+207 / −3`: Bukhārī `6,250`, Muslim `4,364`, Abū Dāwūd `3,791`, Tirmidhī `3,517`, Nasāʾī `4,777`, Ibn Mājah `3,726`); Musnad `21,317 → 21,450` (`+135 / −2`); Item 6 `13,388 → 13,503` (`+118 / −3`: Muwaṭṭaʾ `1,392`, Dārimī `3,190`, Ibn Khuzayma `2,504`, Ibn Ḥibbān `6,417`). Total 11 books: **`60,926 → 61,378` (`+452` net)**.
- **Six Books decomposition (`e16 → e17C → e17CA`):** Rule C alone changes `2,218` hops (`1,158 → 4727`, `201` `None→man`, `2` `man→None`); Rule A on top of C changes `409` hops (`78 → 2863`, `149` `None→man`, `2` `man→None`) — exact match with Decision 129.
- **Narrator hop totals (11 books):** al-Layth `4727` `662 → 2,180 (+1,518)`, Shuʿayb `8990` `1,137 → 138 (−999)`, unbound `None` `16,529 → 15,842 (−687)`, `2918` `412 → 98 (−314)`, al-Muʿtamir `5591` `274 → 478 (+204)`, Ḥajjāj b. Arṭāt `9825` `202 → 395 (+193)`, Abū Idrīs `2689` `9 → 108 (+99)`, Abū al-Ṭufayl `2686` `18 → 116 (+98)`, Shuʿba `2432` `6,724 → 6,628 (−96)`, al-Ḥumaydī `2863` `0 → 82 (+82)`, Mubārak b. Faḍāla `9467` `88 → 162 (+74)`, Ibn al-Mubārak `9723` `1,236 → 1,186 (−50)`. (Note also `6241 → 10949` synthesis drift: `6241` `−73`, `10949` `+66`, driven by `g6` missing edge `4727 → 6241` while carrying `4727 → 10949`.)
- **Minor count discrepancy (🟢 nit, Decision 129):** Decision 129 reports A2 labels `"137 change; 126 leave UNRESOLVED and 7 enter it"`. Measured against canonical `a2_labels_v4.jsonl` (`F83DC61DCB3B6B48`) vs byte-exact `a2_labels_v5.jsonl` (`57D60B9BBCA9174C`), **`136` rows change (`125` leave `UNRESOLVED`, `7` enter `UNRESOLVED`)**.
- **Clusters:** `5,127 → 5,136` (`4,343` fused, mean gain `0.1006 → 0.0997`, `2` negative gains unchanged, Muttafaq `245` with fused median `0.487 → 0.484`).
- **Item D v7:** `5,092` core narrators, `gate_bad = 0` across all 11 books.
- **Item G v7:** `7,500` rows, `0` NaN, `0` inverted, **`1` zero-width** (down from `6`), `|S_50 − fused|` median `0.0152` / p95 `0.031`, median width `0.111` (was `0.109`), p90 `0.173`, weak `S_95 <` strong `S_05` median `129/333`.
- **Dāraquṭnī (`daraqutni_eval_item5d.py`):** **`79 / 78 / 79` of `92`** (`S1 24/25, S2 55/67` base; `23/25, 55/67` div; `23/25, 56/67` mursal; floor `74`).
- **ʿIlal (`ilal_bind_ent4.py`, SHA `C3DB8C03B2EF3D4E`):** `168 → 174` fully bound (`+6`), `14` cases changed binding. **Mode A (`ilal_score_ent28.py`):** `106` cases, frozen `(-0.5, 1.0)` = **`38 / 73 / 52`** (was `37 / 71 / 49` of `102`), grid best `(1.0, 0.5)` = `42 / 75 / 52`. All 5 newly eligible Mode A cases (`214, 289, 447, 1376, 1571`) are 100% clean true bindings; 3/4 modified cases (`20, 596, 638`) are true repairs (`260` is wrong `11011 →` wrong `2463`). **Mode B (`ilal_score_b_ent26.py`):** **`51/88 = 0.58`** (unchanged).
- **Tirmidhī blind (`tirmidhi_validate_v62.py`):** **`n = 2,229`**, `ρ_fused = 0.285` (`p = 8.4e-43`), `ρ_single = 0.285`, `triple=4 ρ = 0.285`, **`AUC = 0.706`** (`1,516` strong / `333` weak), strictly monotonic per-grade medians `0..5`: `0.096 / 0.148 / 0.190 / 0.205 / 0.245 / 0.248`. **Common-cohort check (`n = 2,210`, `19` gained, `0` lost):** `ρ` shifts `0.2851 → 0.2822` (`−0.0029`), `AUC` `0.703 → 0.704`.
- **A2 dev (`a2_run5.py --dev`):** **`50/60` exact, `46/47` decided** (unchanged).
- **Pass-2 canaries (`pass2_delta_pair_rank10.jsonl`, unchanged):** Sufyān b. Ḥusayn (`2156`) → al-Zuhrī (`9437`) `Δ_mem = −0.622`; no Maʿmar → al-Zuhrī record.

### 2c. Audit of all 8 units that lost scoring (`3` Six Books, `2` Musnad, `3` Item 6)
- `ibn_hibban#7500`: **Rule A contamination bug** (`5040` stole `محمد بن الوليد الزبيري` via leaked critic `الزبيري`).
- `muslim#270`: **Rule A father-kunya hijack** (`1312` Ḥafṣ b. Ghiyāth stole his son `9185` `عمر بن حفص بن غياث` via restored `ابو عمر`).
- `darimi#1772`: **Rule A hijack** (`3297` stole `عبد الرحمن بن النعمان أبو النعمان الأنصاري` from `3436` via restored `الانصاري`, breaking `أبيه` and `جده`).
- `darimi#382` & `ibnmajah#1921`: Rule C upgraded `الأحوص بن حكيم` from synthesis `9901` to backbone `306`, but `resolve_father(306)` fails because `306`'s header has `وهو عمرو بن الأسود` (giving `ggk='الاسود'` ≠ `1354`'s `pat2='الاحوص'`), leaving `أبيه` unbound.
- `bukhari#2986` (`مالك بن انس سال زيد بن اسلم` merged mention → `9459`, `ابي → None`), `ahmad#15449` (`5525` win on al-Muṭṭalib, downstream `ابي → None`), `ahmad#27645` (`2970` hijacked `ابي بكر بن ابي زهير الثقفي` via restored `ابو بكر`).

---

## 3. Independent reviewer samples & `smp_oos.py` defect (BRIEF item 3)

### Finding 2 — 🟡 minor/methodology: `smp_oos.py` omitted 100% of Musnad Aḥmad (`852` changed hops)
Decision 129 notes that 667 changed chains were excluded from the outside-six-books sample because of length mismatch, leaving `1,100` hops. Replaying all Musnad and Item 6 changed units directly (`replay_mismatch = 0`) reveals that **`musnad_units.jsonl` has no `chains` key (`0/1000`)** — `musnad_fusion13.py` extracts chains from `normalize_unit(body[:3000])`. Thus `smp_oos.py` dropped **all `654` changed Musnad chains (`852` hops, `43.6%` of OOS changes)** and drew exclusively from Item 6 (`1,100` hops; confirmed `0/30` `ahmad` lines in `sample_e17_outside30.txt`).

### Independent sample results (`165` hops audited across 6 fresh seeds; `bar = 90%`)

| Sample (seed) | Corpus & slice | Pool | `n` | Right | Precision | Real losses (right→wrong/None) | Wrong→wrong / degen | Claude's figure |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **S1** (`13491`) | Six Books → al-Layth `4727` | 1,158 | 25 | **25/25** | **100.0%** | 0 | 0 | 25/25 (100%) |
| **S5** (`13495`) | OOS (Musnad + Item 6) → al-Layth `4727` | 371 | 20 | **20/20** | **100.0%** | 0 | 0 | — |
| **S2** (`13492`) | Six Books Rule C outside al-Layth | 1,060 | 30 | **24/30** row (**25/30** person) | **80.0%** row (`83.3%` person) | **1** (`bukhari#3175` `2072→8818`) | 4 w→w (`#08,12,20,21`; `#24` `6258→9656`?) + 1 row deg (`6241→10949`) | 21/30 (70.0%, 1 loss) |
| **S3** (`13493`) | Six Books Rule A outside al-Ḥumaydī | 331 | 30 | **25/30** | **83.3%** | **2** (`nasai#4123` `1375→1364`; `nasai#2222` `7280→1766`) | 3 w→w (`#05` `1493`, `#15` `4428`, `#28` `6779→8008`) | 29/30 (96.7%, non-independent) |
| **S4** (`13494`) | **ALL OOS** (Musnad + Item 6, aligned) outside `4727`/`2863` | 1,575 | 35 | **29/35** | **82.9%** | **1** (`darimi#1772` `5588→None` via Rule A `3297`) | 5 w→w (`#01` `10035→1057`, `#09` `751→736`, `#20` `4504`, `#33` `3401`, `#34` `652`) | 23/30 (76.7%, Item 6 only) |
| **S4b** (`13496`) | **Musnad only** (omitted by `smp_oos.py`) outside `4727`/`2863` | 816 | 25 | **21/25** | **84.0%** | **0** | 4 w→w (`#05` `2756`, `#13` `10035→1057`, `#17` `9099` anon, `#23` `5030`) | not sampled |

**Key diagnostic takeaways from our samples:**
1. **Al-Layth (`4727`) is rock-solid (`45/45 = 100%` across S1 + S5).**
2. **Rule C's real loss (`2072 → 8818`) and synthesis drift (`6241 → 10949`) are pre-existing `g6` graph gaps exposed by fixing `4727`:** verified directly in `graph_v49g6` that `teachers_of[4727]` contains `8818` (True) and `10949` (True), but lacks `2072` (False) and `6241` (False). Rule C itself did not mismatch them; log both for the next graph/E3 pass.
3. **Rule A's independent precision is `25/30 = 83.3%` with 2 real losses (`nasai#2222` `7280 → 1766`, `nasai#4123` `1375 → 1364`),** sharply below Claude's non-independent `29/30`. In `S4`, Rule A also caused the sole real OOS loss (`darimi#1772`) plus wrong hijacks (`652`, `3401`). Cleaning `header_names1.py` (dropping non-own words and `ويقال:` kunyas) directly addresses both `652` and `1766`.
4. **In Ibn Ḥibbān, collector-side (`pos=0`) teachers account for only `33/524 (6.3%)` of changed hops.** They are a genuine pre-existing problem (Ibn Ḥibbān d. 354 AH post-dates Tahdhīb's cutoff), not an artifact created by Rule C or Rule A.

---

## 4. Acceptance goldens (BRIEF item 4, run by reviewer)

- **Blind A2 acceptance (`golden/golden_a2_labels.jsonl`, kept blind — aggregate counts only):**
  - `e16 canonical`: `matched 83/91`, `exact 58/83`, `decided 54/55 (98.2%)`, `headline (MARFU_MUSNAD + MARFU_HUKMAN) 39/39`, `headline (+ MARFU_MURSAL) 41/41`.
  - **`e17 rebuilt`**: `matched 83/91`, **`exact 59/83 (+1)`**, **`decided 55/56 (98.2%, +1)`**, **`headline (MARFU_MUSNAD + MARFU_HUKMAN) 40/40 (+1)`**, **`headline (+ MARFU_MURSAL) 42/42 (+1)`**, **0 regressions**.
- **Binder golden (`golden/golden_terminal_pairs.jsonl`):**
  - On guard-on `item6_units_*_prod.jsonl`: `46/50` pass + `2` unlocated pre-guard (`17, 50`) + `2` fail (`23` `جده`, `47` `طريف`) = **`48/50`**, identical to `e16`.
- **Parser acceptance goldens (`golden_item6_acceptance.jsonl`, `golden_f1_*_acceptance.jsonl`):** unaffected (no parser changed on this branch).

---

## 5. Rulings on Q1–Q5 (`collaboration/decisions/129-binder-e17-names.md`)

- **Q1 (Scope: C, A, B in this order, one binder version):** **ACCEPT** (with B's rejection confirmed). Ordering C → A → B measured each step cleanly; rejecting B (`16/30` with real Companion losses `7302→7303`, `3482→5832`) is correct; shipping C + A together as one binder version avoids pointless canonical churn.
- **Q2 (Merge PR #1 and `claude/promote-e16-g6` as planned despite Finding 1, putting `e17` in the next promotion):** **ACCEPT.** Neither PR #1 (`e14/g4`) nor `claude/promote-e16-g6` (`e16/g6`) introduced Finding 1, and each is strictly better than what it replaces. Keep that clean promotion lineage and land `e17` as the next promotion after the fix pass below.
- **Q3 (Should the binder golden set gain cases for names with the article?):** **ACCEPT — add a new full-chain / internal-hop binder golden set (`golden_binder_chains.jsonl`), keeping the 50-case `golden_terminal_pairs.jsonl` frozen for continuity.** All 50 existing cases are Item-6 terminal-only pairs, so they cannot detect internal-hop failures (`الليث`, `الحميدي`, `المعتمر`, `أبو إسحاق الفزاري`). Include article-headed names, cut-header names, synthesis-row cases (`الحجاج بن محمد`), and negative/non-hijack controls (`رجاء بن حيوة`, `البراء بن عازب`, `حفص بن غياث`, `ابن أبي ذئب`, unindexed Ibn Ḥibbān shaykhs). Never fit to it.
- **Q4 (MAIN RULING — Promote `e17` now, or close gaps first?):** **HOLD PROMOTION — fix two narrow defects first (`e17` revision), then promote without waiting for collector-side abstention.**
  1. **Must fix before promotion — `header_names1.py` → `header_names2.py` (Finding 1):** Do not freeze a canonical file into `data/canonical/` when `105/262 (40.1%)` of its rows carry non-own words (`71/262` pure junk, 14 live multi-entry bullet chunks, `ابو هريره` on a woman, `الزبيري` breaking `ibn_hibban#7500`, `ويقال: ابو الطفيل` hijacking 30 hops to `652`, `ويقال: ابو نصر` breaking `nasai#2222`). Apply the deterministic stops in Finding 1, audit all remaining rows in `header_names_v2.jsonl` (target ~100% own-name purity), and verify Rule A on a fresh independent sample.
  2. **Fix in the same pass — Rule C on live synthesis rows (Q5 part 1):** Extend `ISM_ROWS` in `fusion_v49e17.py` to live, non-`FRAGMENT` synthesis rows (`range(len(rows))`, skipping tombstoned rows and mubhamāt/fragments), fixing `الحجاج بن محمد` (`10035` vs `1057`).
  3. **Do NOT block `e17` on collector-side abstention (Q5 part 2):** Unindexed 4th-century shaykhs in Ibn Ḥibbān are a pre-existing binder gap (`6.3%` of Ibn Ḥibbān's changed hops), and changing `pos=0` abstention thresholds risks recall regressions on Six Books / Musnad collector teachers. Also fix `smp_oos.py` to replay `musnad_fusion13.normalize_unit` + `extract_all_chains` so Musnad is actually sampled, and fix the `137/126 → 136/125` A2 count typo in Decision 129.
- **Q5 (Next step: synthesis rows in Rule C, then unindexed collector-side teachers, in that order):** **AGREE ON THE ORDER — split across versions.** Put synthesis rows in Rule C (plus `header_names2.py`) into the `e17` revision now before promotion; defer unindexed collector-side teacher abstention to a dedicated measured trial (`e18`, alongside the `g6` `4727 → 2072/6241` and `306` `resolve_father` backlog items).

STATUS: DONE
