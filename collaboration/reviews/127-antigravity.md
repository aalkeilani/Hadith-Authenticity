# Review — Round 127 (Decision 126 Addendum `e15`, Decision 127 `e16`, Decision 125 `τ`-Grid)

- **Reviewer:** Antigravity (design judge and second reader)
- **Branch / Commit:** `claude/eager-archimedes-ybwww8` @ `000c850`

---

## 0. Blind Re-Read of `b0_tau_blind.txt` (60 Pairs — Recorded Before Opening Any Other Round-127 / Decision-125 File)

Format: `id verdict [TERM|DUP] note` (strictly per rubric in `collaboration/claude_inbox/round-127/b0_tau/b0_tau_blind.txt`).

```text
#132 Y same nuzul hadith (lowest heaven, asking/forgiveness)
#162 Y verbatim umirtu an uqatil hadith
#46 ? A has no matn (Tirmidhi editorial formula only); matched on boilerplate
#107 Y TERM same tanaji (3 people whispering) hadith; ahmad 4106 'عن عبد الله' is Ibn Mas'ud (9114), misbound 3482
#122 Y same Eid prayer without adhan or iqama
#92 N A is Zuhr/Asr ihala (Dhu al-Yadayn); B is 'رغم أنفه' + Zuhrī->Anas chain spillover
#93 Y same Barira charity/gift meat event (A is part of B)
#37 N A is 'أنصت فقد لغا'; B is Ibn 'Abbas on al-Muhassab + trailing next-chapter heading on pebbles
#131 Y TERM same 'أغير من الله / أحب إليه المدح' hadith; bukhari 7398 ('عن عبد الله') is Ibn Mas'ud (9114), misbound 3482
#183 Y TERM same Jabir Farewell Pilgrimage Safa-Marwa hadith; B splices Jabir's Hajj text onto 'تسموا باسمي' unit (7302)
#45 N different yawning hadiths: hand-over-mouth/Satan-enters (A) vs sneezing-vs-yawning/suppress/Satan-laughs (B)
#5 N A is Ibn Hibban chapter title on ummah virtue; B is Isra chest-splitting + Taqasim TOC
#144 N A is horses forelock hadith; B is 'أذنا وأقيما' + trailing Bukhari next-chapter heading on horses
#81 Y TERM same 'لا يتمنين أحدكم الموت' hadith; B concatenates Anas's hadith ('عن أنس بن مالك') after Thabit's unit (8634)
#158 Y same 'الولد للفراش وللعاهر الحجر' maxim (A is part of B's Farewell khutba)
#171 Y TERM verbatim 'ليس منا من ضرب الخدود' hadith; ahmad 4215 is Musnad Ibn Mas'ud (9114), misbound 9717
#111 Y same 'صلاة في مسجدي هذا أفضل من ألف صلاة' hadith
#59 Y same solar eclipse event (A is eclipse sermon, B is eclipse prayer leading into same sermon)
#130 Y same mash 'ala al-khuffayn time limits (3 days traveler / 1 day resident)
#185 Y TERM same Fadala b. 'Ubayd Farewell khutba ('ألا أخبركم بالمؤمن/المسلم'); B explicitly cites 'حدثني فضالة بن عبيد' (9287), bound 5914
#17 N different hadiths: istinja 3 wipes (A) vs isti'dhan 3 knocks (B); share only 'إذا ... ثلاث مرات'
#49 Y same dog-returning-to-vomit gift hadith
#103 Y same 'من أريد ماله فقتل فهو شهيد' hadith
#113 Y same 5 fawasiq animals permissible to kill in ihram
#42 Y same 'من أراد أهل المدينة بسوء أذابه الله كما يذوب الملح' hadith
#126 Y same angels guard Madina against plague and Dajjal hadith
#186 Y TERM same 'حرم الله على النار أن تأكل أثر السجود' hadith; B splices Abu Hurayra's shafa'a text after Ibn 'Umar's 'إبل مئة'
#191 N different hadiths: Hadrami land oath dispute (A) vs riba al-fadl in dates/wheat/dirhams (B)
#67 N different hadiths: standing for funeral (A) vs garlic/leeks food (B); matched only on Ibn Hibban boilerplate title
#124 Y TERM same 'لا يؤمن أحدكم حتى أكون أحب إليه من ولده ووالده والناس أجمعين'; B merges Anas's text after 'عمل أهل الجنة' unit (8417)
#119 Y TERM same Prophet's age at death (63); A literally says 'عن عائشة' (8417), misbound 834
#10 N different hadiths: licking fingers after meal (A) vs washing hands on waking (B); share only 'إذا ... أحدكم فلا ... يده ... لا يدري'
#20 Y same 'صوموا لرؤيته وأفطروا لرؤيته فإن غم عليكم فاقدروا ثلاثين' hadith
#177 Y same catching 1 rak'a/sajda of Fajr or 'Asr before sunrise/sunset
#169 Y TERM same Dajjal from Khurasan hadith; ahmad 33 is Musnad Abi Bakr (9829) via 'Amr b. Hurayth, stopped early at 9210
#11 Y same 'اغسل خطاياي بماء الثلج والبرد ونق... الثوب الأبيض من الدنس' supplication (A is part of B)
#54 N different sayings sharing template: obscenity/modesty (A) vs gentleness (B)
#21 N different hadiths: Qur'anic du'a 'ربنا آتنا' (A) vs roving angels at dhikr circles (B)
#18 N different hadiths sharing refuge formulas: 'إنكم تفتنون في قبوركم' report (A) vs 4-item tashahhud command (B)
#166 Y same 'المؤمن يأكل في معى واحد والكافر في سبعة أمعاء' hadith
#140 Y same 'صلاة في مسجدي أفضل من ألف صلاة' hadith (A is part of B)
#70 N different hadiths: loyal slave double reward (A) vs Battle of Hunayn & spoils (B)
#133 Y same gift-to-son ('أكل ولدك نحلته... فاردده') event; A misbound 8623 instead of Bashir b. Sa'd (father of Nu'man 5895, distinct Companions)
#31 N A is ihala with Makkah location ('العليا التي بالبطحاء'); B is urinating in stagnant water + volume intro
#101 Y same khisal al-fitra hadith (A's 3 items are part of B's 10)
#79 N different hadiths: boasting in mosques (A) vs Quraysh perishing fastest (B); share only 'حتى تقوم الساعة'
#165 Y verbatim 'لا إيمان لمن لا أمانة له ولا دين لمن لا عهد له' hadith
#97 Y same 'البيعان بالخيار ما لم يتفرقا' hadith
#136 N A is theft nisab (quarter dinar); B is killing black dogs + spliced Tirmidhi theft commentary
#57 N A is 'من أشد أمتي لي حبا' fragment + chapter title; B is tree-prostration dream (sujud al-tilawa)
#47 Y same Dhu al-Yadayn event (B splices Dhu al-Yadayn after Anas's curtain hadith; A is Ibn 'Umar, B's spliced text is not Ibn 'Umar)
#151 Y TERM same wild-ass gift at al-Abwa/Waddan ('ما في وجهي'); muwatta 1529 is Ibn 'Abbas from al-Sa'b b. Jaththama (2533), stopped at 9106
#182 Y verbatim 'بدأ الإسلام غريبا وسيعود غريبا فطوبى للغرباء' hadith
#112 Y TERM same Jabir Farewell Pilgrimage hadith (A is Safa-Marwa excerpt; B splices Jabir's Hajj text across 'الجزء 4' onto 'لا تناجشوا')
#61 ? A is pure ihala ('بهذا الإسناد مثله ... وكأنهما') with no matn; B is 'عمل أهل الجنة' / Adam-Moses
#29 N A is 'صلاة الليل مثنى مثنى'; B is 'Ali's daytime prayer + Ibn Khuzayma commentary quoting Ibn 'Umar's hadith
#194 Y same 'لو تعلمون ما أعلم لضحكتم قليلا ولبكيتم كثيرا' (A's saying is part of 'A'isha's eclipse sermon in B beyond excerpt cutoff)
#83 Y same 4-item refuge supplication ('أعوذ بك من عذاب النار وعذاب القبر وفتنة المسيح الدجال'; A is part of B)
#26 Y same witr timing practice (beginning/middle/end of night; A is part of B's report from 'A'isha)
#2 N A is perfume in Prophet's hair in ihram; B is marrying Maymuna in ihram + trailing Bukhari chapter heading on perfume
```

---

## 1. Executive Verdicts

- **Decision 126 Section G (`e15 H`: `A A2 C K R H`):** **ACCEPT WITH 1 ONE-LINE FIX (`Finding 1`).** Review 126 Findings 1–3 (`K`, `R`) verified clean; Group `H` (`فصل ` headings + `KIN_OTHER`) verified clean (`22/22` real headings, `30/30` identity sample, `0` narrator-name collisions). **However, putting `'أبيها'` in `KIN_FATHER` hits a live bug in `_patronymic` (skips `'بنت'`), resolving `0` true fathers and binding `3` live corpus chains (`8434 فاطمة بنت الحسين -> 3954 علي بن أبي طالب`) to the woman's GRANDFATHER.** Move `'أبيها'` to `KIN_OTHER` (1-line fix, zero constants) until `_patronymic` handles `'بنت'`.
- **Decision 127 (`e16 H`: tie rescue):** **ACCEPT Option (a) — adopt `fusion_v49e16` (with Finding 1 fixed) and promote `e15` + `e16` together in one PR after PR #1 merges.** Zero new constants, `8/8` successors strictly filenames/headers-only, `12/12` `MANIFEST` hashes verified, `40/40` agreement on `sample_e15r_e16tie_verdicts.txt` (`22/28 = 78.6%` precision), `+1` Top-1 across every ʿIlal Mode A setting and `+1` Mode B, `0` float-tie drift, Step 7 byte-exact (`PYTHONHASHSEED=0,1`). **Rule on F2:** `g5` graph rebuild comes **before any further binder rules**, right after PR #2 promotion and B0's clean-signature `τ`-grid. **Rule on F3:** confirmed (`K5` stays rejected).
- **Decision 125 `τ`-grid addendum:** **Blind re-read confirms Claude's core conclusion.** Cross-Companion (`Y without TERM`) agreement is **`54/60 (90.0%, κ = 0.797)`** (`12/12` in bin `0.9`, `11/12` in bins `0.7` and `0.8`), and non-`PARSE` matcher agreement is **`45/49 (91.8%, κ = 0.814)`**; both readers measure **`0.500` (`6/12`)** cross-Companion precision at `τ = 0.9` on the blind subset (nowhere near `0.90`). **Q7:** Accept with 3 measured hygiene additions. **Q8:** Accept (a) + (c), reject (b). **Q9:** Split bar — `≥ 0.90` on matn-matcher precision (`PARSE` = `N`) to set `τ`, PLUS mandatory cross-Companion (`Y without TERM`) floor `≥ 0.80` at that `τ`.

---

## 2. Independent Verification & Gate Table (`e15 H` and `e16 H`)

All runs staged in scratch from `data/canonical/` (zero writes to `data/canonical/`).

### Generators, Successors & Manifests
- `mk_e15.py ... A A2 C K R H` reproduces committed `engine/fusion_v49e15.py` **byte-identical** (`B2D8776D9043FDD1`). Zero new constants.
- `mk_e16.py ... tie` (from `e15 H`) reproduces committed `engine/fusion_v49e16.py` **byte-identical** (`9846A0A2B7CA8FE1`). Zero new constants.
- All **8/8** `e16` successors (`musnad_fusion12`, `item6_fusion6`, `cluster_stem11`, `cluster_fuse19`, `itemD_build6`, `itemG_mc6`, `itemG_calibrate6`, `a2_run4`) diffed below docstrings against `e15` successors: **strictly filenames and headers only** (`4–14` lines each).
- `data/artifacts/rescore_e15/MANIFEST.md`: **12/12** sizes & SHA-256 exact.
- `data/artifacts/rescore_e16/MANIFEST.md`: **12/12** sizes & SHA-256 exact.
- `e16` float-tie sensitivity (`_nsc[x] >= _top` vs `- 1e-9`): **`0` diffs** across `269` ʿIlal + `1,500` Dārimī chains.

### Gate Reproduction Table

| Gate | Claimed `e15 H` | Antigravity `e15 H` | Claimed `e16 H` | Antigravity `e16 H` | Match? |
|---|---|---|---|---|---|
| Binder golden (`itemA_gate.py`) | `47/50` (`23, 37, 47`) | `45/48` located on guard-on `data/units/` (`23, 37, 47`; unlocated `17, 50` are `ANON_TERMINAL` → `None`) = `47/50` | `47/50` (`23, 37, 47`) | `45/48` + `2/2` `ANON_TERMINAL` = `47/50` | EXACT |
| `ilal_bind_ent4.py` | `169` bound, `477/773` hops, `892FCBF6` | `169` bound (`1077/1195` pos, `477/773` hops), SHA `892FCBF6F4EA4151` | `169` bound, `481/773` hops, `683D5E03` | `169` bound (`1077/1195` pos, `481/773` hops), SHA `683D5E036AD50F59` | BYTE-EXACT |
| ʿIlal Mode A frozen (`-0.5, 1.0`, `n=103`) | `40/73/50` | `40/73/50` | `41/73/50` | `41/73/50` | EXACT |
| ʿIlal Mode A `λ = 0` (`n=103`) | `38/72/50` | `38/72/50` | `39/72/50` | `39/72/50` | EXACT |
| ʿIlal Mode A grid best (`1.0, 1.0`) | `42/77/50` | `42/77/50` | `43/77/50` | `43/77/50` | EXACT |
| ʿIlal Mode B | `47/88` | `47/88` (`0.53`) | `48/88` | `48/88` (`0.55`) | EXACT |
| Dāraquṭnī (`daraqutni_eval_item5d.py`) | `77/77/78` (`0` unass.) | `77/77/78` (`23/25` s1, `54/55/67` s2, `0` unass.) | `77/77/78` (`0` unass.) | `77/77/78` (`0` unass.) | EXACT |
| Tirmidhī blind (`n=2,186`) | `ρ 0.264`, `AUC 0.686` | `ρ 0.264` (`p=4.4e-36`), single `0.265`, `AUC 0.686` | `ρ 0.272`, `AUC 0.693` | `ρ 0.272` (`p=1.6e-38`), single `0.274`, `AUC 0.693` | EXACT |
| Step 7 `cluster_stem11` (`PYTHONHASHSEED=0,1`) | — | — | `5,083` cl., `7AC24F25` / `FE9C49AF` | Byte-identical `7AC24F25F359CD95` / `FE9C49AF9C7AE7B7` (`5,083` cl., `257` B&M, `6,542` Aḥmad) | BYTE-EXACT |
| Step 7 `cluster_fuse19` | — | — | `4,276` fused, `6A348332` | Byte-identical `6A348332B38DACFC` (`243` B&M med `0.476`) | BYTE-EXACT |
| Step 7 `itemD_build6` | — | — | `gate_bad=0`, `66D6A593` / `17329444` | Byte-identical `66D6A593DB307F5F` / `17329444200F35AC`, `gate_bad=0` | BYTE-EXACT |
| Step 7 `itemG_calibrate6` (`v6`, `7,439` rows) | — | — | `0` NaN/inv, `4` ZW, `\|S50-fused\| 0.0142`, AUC `0.693/0.692` | `7,439` rows, `0` NaN/inv/OOB, `4` ZW, med `0.0142` (p95 `0.0302`), width `0.106` (p90 `0.170`), AUC `0.693/0.692` | EXACT |

### Owned A2 Acceptance Set (`golden/golden_a2_labels.jsonl`, `n=91`)

| Build | All `91` Exact | Chained `83` Exact | Decided | Headline (`MARFU_MUSNAD + MAWQUF`) | Wrong decided | False `UNRESOLVED` |
|---|---|---|---|---|---|---|
| `e14` (`a2_labels_v2`) | `64/91 (70.3%)` | `56/83 (67.5%)` | `52/53 (98.1%)` | `44/44 (100.0%)` | `1` (`muwatta\|1444`, provisional `MAQTU`) | `26` |
| **`e15 H` (`a2_labels_v3`)** | **`64/91 (70.3%)`** | **`56/83 (67.5%)`** | **`52/53 (98.1%)`** | **`44/44 (100.0%)`** | `1` (`muwatta\|1444`) | `26` |
| **`e16 H` (`a2_labels_v4`)** | **`63/91 (69.2%)`** | **`55/83 (66.3%)`** | **`51/52 (98.1%)`** | **`43/43 (100.0%)`** | `1` (`muwatta\|1444`) | `27` |

- `e14 → e15 H`: 2 label shifts cancel cleanly: `darimi|1751` (`'أبو أمية الضمري'`, GOLD `MARFU_MUSNAD`) drops wrong bind `7257` (`MARFU_MUSNAD → UNRESOLVED`), while `ibn_hibban|4801` (`'أبو كبشة'`, GOLD `MARFU_MUSNAD`) gains true bind `6404 → 7164*` (`UNRESOLVED → MARFU_MUSNAD`) — net `0` recall loss, higher identity accuracy.
- `e15 H → e16 H`: 1 label shift: `darimi|3364` (`['أبو عامر قبيصة', 'سفيان', 'عطاء بن السائب', 'أبو الأحوص', 'عبد الله']`, GOLD `MAWQUF`) moves from lucky wrong-Companion `3482*` (Ibn ʿUmar) to non-Companion `2573` (`MAWQUF → UNRESOLVED`). Precision held (`51/52`, `43/43` headline, `0` new wrong labels).

---

## 3. Sample Verdict Audit & Numbered Findings

### Audit of All 5 Sample Verdict Files Against `grp_*.txt`
Programmatic cross-check across all 5 files (`190` items total): **0 missing items, 0 extra items, 0 arithmetic errors, 0 `-> None` mismatches:**
- `sample_K5_e15r_verdicts.txt` vs `grp_K5_e15r.txt`: `40/40`, `15 N / 11 O / 14 W`.
- `sample_e15r_e16edge_verdicts.txt` vs `grp_e15r_e16edge.txt`: `40/40`, `19 N / 11 O / 10 W` (`19/30 = 0.63`).
- `sample_e15r_e16tie_verdicts.txt` vs `grp_e15r_e16tie.txt`: `40/40`, `22 N / 6 O / 11 W / 1 ?` (`22/28 = 0.79`). Independently verified all **40/40** item judgments (`#01–#40`) against `grp_e15r_e16tie.txt` — agree `40/40`.
- `sample_e16tie_k5tie_verdicts.txt` vs `grp_e16tie_k5tie.txt`: `40/40`, `6 N / 19 O / 13 W / 2 ?` (`6/25 = 0.24`).
- `h_sample_e15r_e15h_verdicts.txt` vs `h_grp_e15r_e15h.txt`: `30/30`, `30 N / 0 O / 0 W`. Independently verified all **30/30** item judgments — agree `30/30`.

### Numbered Findings

#### Finding 1 — `🔴 bug` (Must fix in `e15 H` / `e16 H` before promotion): `'أبيها'` in `KIN_FATHER` resolves women's fathers to their GRANDFATHER because `_patronymic` ignores `'بنت'`
- **Location:** `engine/fusion_v49e15.py:607,628-636` (and `engine/fusion_v49e16.py:607,628-636`); `collaboration/claude_inbox/round-126/mk_e15.py:434`.
- **Cause:** `_patronymic(uid, level=1)` splits only on `('بن', 'ابن')`, skipping `'بنت'`. For every woman `<name> بنت <father> بن <grandfather>` (`197` live rows in `ksc`), `_patronymic(u, 1)` skips her father and returns her **grandfather** (or husband's father: `أسماء بنت أبي بكر ... زوج الزبير بن العوام` gives `pat1 = 'العوام'`).
- **Measurement:**
  - `resolve_father(u)` resolves **`0` true fathers** across all `197` female `'بنت'` rows.
  - It **wrongly resolves `5` female rows to their grandfather**: `8421` (`عبيدة بنت عبيد بن رفاعة` → `1790` رفاعة), **`8434` (`فاطمة بنت الحسين بن علي` → `3954` علي بن أبي طالب)**, `8439` (`فاطمة بنت المنذر بن الزبير` → `8755` الزبير), `8484` (`أم أبيها بنت عبد الله بن جعفر` → `899` جعفر), `8532` (`أم عون بنت محمد بن جعفر` → `899` جعفر).
  - **Live corpus hits:** `3` chains across the 11 books in `e15 H`, including **`ibn_khuzayma|3683`** (2 chains: `['...', 'فاطمة بنت حسين', 'أبيها']` bound `[..., 8434, 3954]` — Fāṭima bint al-Ḥusayn's father bound to ʿAlī instead of al-Ḥusayn!).
  - Even if `_patronymic` added `'بنت'`, only `2/197` female rows currently have a father edge in `g4`.
- **Fix (1-line, zero constants):** Move `'أبيها'` from `KIN_FATHER` into `KIN_OTHER` in `mk_e15.py` group `H` (keeps blocking wrong binds to `8484` `أم أبيها`, guarantees `0` wrong grandfather binds, and defers female `'بنت'` father resolution to `g5` + the kin-resolver backlog).

#### Finding 2 — `🟡 risk` (Noted; non-blocking for `e16`): Additional smaller `g4`-gap loss groups in `e16 H`
- **Location:** `collaboration/claude_inbox/round-127/h_grp_e15h_e16h.txt:62,79,89,94`; `h_musnad_e15h_e16h.txt:4,6-8,13`.
- **Measurement:** Beyond the two headline loss groups documented in Decision 127 D (`55` `8647* → 840*`; `53` `3482* → 2573/2835`), `h_grp_e15h_e16h.txt` also shows `10` Six-Book (`5` Musnad) `9723` (Ibn al-Mubārak) → `2573` (`سويد بن نصر | عبد الله | ليث بن سعد`, wrong), `15` `3482* → 9722*` (`زيد بن وهب / مرة | عبد الله`, wrong → wrong), `10` `3482* → 2867` (`عبد الرحمن بن يزيد | عبد الله`, wrong → wrong), and `11` `2918 → 8990` (`الليث`, wrong → wrong). All stem from the same `g4` gaps (`0.62–0.67` edge recall) and are already factored into the `79%` uniform identity sample (`22/28`). Reinforces Ruling F2 (`g5` next before more binder rules).

#### Finding 3 — `🔵 nit` (Verified clean, zero action needed): Group `H` headings (`22` `'فصل '` rows) and `KIN_OTHER` (`26` words)
- **Location:** `engine/fusion_v49e15.py:530-531,608-615`.
- **Measurement:** All `22/22` rows matching `_raw_name(h).startswith('فصل ')` inspected: `100%` genuine headings (`24–37`, `7362*`, `7544`, `7808`, `8090`, `8113`, `8143`, `8586`, `8587`; the 2 non-space `'فصلبا'` rows `8558–8559` are properly excluded). All `14` live rows whose `_ism_of(i)` is in `KIN_OTHER` (`558/9944` `أمي بن ربيعة`, `8323*/8324*` `أمة الواحد/أمة بنت خالد`, `7398–7523`/`8574–8578` `ابنه/ابنة ...`) are multi-word names never cited bare; zero narrator collisions.

---

## 4. Decision 125 `τ`-Grid Blind Comparison (60 Pairs, 12 per Bin)

Comparison of Section 0's locked blind verdicts (`AG`) against `collaboration/claude_inbox/round-127/b0_tau/b0_tau_verdicts.txt` (`CL`):

| Bin | `n` | AG `Y` | CL `Y` | Matcher agree (`Y` vs `N/?`) | AG `Y` no `TERM` | CL `Y` no `TERM` | Cross-Companion agree | AG `TERM` | CL `TERM` |
|---|---|---|---|---|---|---|---|---|---|
| `[0.5, 0.6)` | 12 | 3 | 3 | `10/12 (83.3%)` | 3 | 3 | `10/12 (83.3%)` | 0 | 0 |
| `[0.6, 0.7)` | 12 | 4 | 4 | `10/12 (83.3%)` | 4 | 4 | `10/12 (83.3%)` | 0 | 0 |
| `[0.7, 0.8)` | 12 | 11 | 8 | `9/12 (75.0%)` | 7 | 6 | `11/12 (91.7%)` | 4 | 2 |
| `[0.8, 0.9)` | 12 | 10 | 9 | `11/12 (91.7%)` | 7 | 6 | `11/12 (91.7%)` | 3 | 3 |
| `[0.9, 1.0]` | 12 | 11 | 9 | `10/12 (83.3%)` | 6 | 6 | **`12/12 (100.0%)`** | 5 | 3 |
| **Total** | **60** | **39** | **33** | **`50/60 (83.3%, κ=0.656)`** | **27** | **25** | **`54/60 (90.0%, κ=0.797)`** | **12** | **8** |

- **Non-`PARSE` subset (`n=49`, excluding the `11` pairs Claude flagged `PARSE`):** Matcher agreement **`45/49 (91.8%, κ = 0.814)`**.
- **Exact decomposition of all `11` differing rows (`10` matcher + `1` `TERM`-only):**
  1. **`6` merged-tail `PARSE` convention splits (`#47, #81, #112, #124, #185, #186`):** `b0_tau_blind.txt` did not state Claude's `PARSE` convention (scoring unit-boundary merged tails as `N`). On all `6/6`, both readers independently spotted the exact same merged-tail splice; `5/6` (`#81, #112, #124, #185, #186`) agreed on cross-Companion = false (`AG: Y TERM` vs `CL: N PARSE`). Adopt Claude's `N PARSE` rule explicitly in the next rubric.
  2. **`4` genuine borderline matcher calls (`#11, #18, #45, #83`):** balanced `2` each way (`#11, #83` AG `Y` / CL `N`; `#18, #45` AG `N` / CL `Y`) — zero directional bias.
  3. **`1` `TERM`-only split (`#133`):** both `Y`; Claude marked `TERM` (al-Nuʿmān both times), AG marked non-`TERM` because Nasāʾī 3677 literally narrates `عن بشير، أنه نحل ابنه` (father Bashīr b. Saʿd ≠ son al-Nuʿmān `5895`, though `8623` is the wrong Bashīr).
- **Weighted precision at `τ` on the 60-pair blind subset (AG vs CL):**
  - `τ = 0.5`: AG matcher `0.397`, CC `0.333` | CL(60) matcher `0.362`, CC `0.319`
  - `τ = 0.6`: AG matcher `0.597`, CC `0.445` | CL(60) matcher `0.513`, CC `0.413`
  - `τ = 0.7`: AG matcher `0.888`, CC `0.568` | CL(60) matcher `0.711`, CC `0.500`
  - `τ = 0.8`: AG matcher `0.862`, CC `0.554` | CL(60) matcher `0.750`, CC `0.500`
  - `τ = 0.9`: AG matcher `0.917` (inflated by the 2 merged-tail `Y TERM` pairs `#185, #186`; **`0.750`** under `PARSE=N`), **CC `0.500`** | CL(60) matcher `0.750`, **CC `0.500`**.
  - **Bottom line:** Both independent readers agree that **no grid `τ` reaches `0.90`** under the `PARSE=N` rubric, and cross-Companion precision sits at `0.50–0.65`.

---

## 5. Rulings

### Decision 126 Section G (`e15 H` rebuild & Group `H`)
- **Ruling:** **ACCEPT `A A2 C K R H` WITH ONE CONDITION:** apply Finding 1 (move `'أبيها'` from `KIN_FATHER` to `KIN_OTHER` in `mk_e15.py` group `H`, zero new constants).

### Decision 127 Asks (F1–F3)
- **F1 (Adopt `e16` tie rescue now vs hold for `g5`):** **ACCEPT Option (a) — adopt `fusion_v49e16` (on fixed `e15 H`) now**, and promote `e15` + `e16` together in one promotion PR (PR #2) after PR #1 merges.
  - Rebuild `rescore_e15` / `rescore_e16` after the 1-line `'أبيها'` fix (minimal delta — `3` corpus chains), confirm `MANIFEST.md` and gates, and document Section E's `g4`-gap losses as known bias.
- **F2 (`g5` graph before more binder rules, or backlog?):** **RULE: `g5` BEFORE MORE BINDER RULES (after PR #2 and B0's clean-signature `τ`-grid).**
  - Do not add further graph-trust binder rules on top of `g4` (`0.62–0.67` edge recall is now the ceiling).
  - Sequence: (1) PR #2 promotion (`e16 H` fixed), (2) Decision 125 clean-signature `τ`-grid on `e16 H` (fast, zero refit, unblocks B0), (3) Decision 128 **`g5` graph rebuild** (Claude's `مولاه / مولاته` rule from `g5_probe_mawla.md` PLUS diagnosing the missing canonical edges `ʿAṭāʾ 9811 → Jābir 8647*`, `Abū Muʿāwiya 9362 → al-Aʿmash 2282`, `al-Aʿmash 2282 → Ṭalḥa b. Nāfiʿ 9059`, `Abū Burda → Abū Mūsā`, and `ليث بن سعد` article matching) with full Pass-1/2/Layer-3 refit and regression gates.
- **F3 (Confirm `K5` stays rejected; post-comma kunyas on backlog):** **CONFIRMED.** Plain `K` stays (`6 N / 19 O` on `K5 + R + tie` vs `tie` proves rescue does not save `K5`). Revisit safe post-comma kunya recovery after `g5`.

### Decision 125 `τ`-Grid Asks (Q7–Q9)
- **Q7 (Signature hygiene by rule, B0-only, fresh sample):** **ACCEPT WITH ADDITIONS.** Apply all 4 proposed cuts on `e16 H` cluster matns (`B0` only, cluster stack untouched), PLUS 3 noise patterns caught in the blind sample:
  1. Ibn Khuzayma commentary & unnumbered chapter titles (`#29`, `#37`): cut from `قال أبو بكر:` / leading `أبو بكر:` and unnumbered `باب ` headings (`باب الزجر…`);
  2. Tirmidhī closing commentary without `هذا حديث` (`#46`, `#136`): cut from `والعمل على هذا` / `قال أبو عيسى:`;
  3. Ibn Ḥibbān taxonomy TOC (`#5`: `النوع …:`) and follow-on ihala chains (`#61`, `#92`: `حدثنا/أخبرنا … بهذا الإسناد/مثله/نحوه`).
  - Also write **`PARSE` (merged tail of another hadith) = `N`** explicitly into the new reading sheet's rubric before drawing a fresh sample with a new seed.
- **Q8 (`TERM` inflation of `C`):** **ACCEPT (a) + (c); REJECT (b).** Run B0 on `e16 H` (removes bare `'عبد الله'` `TERM` errors), reject (b) (too many genuine *mutūn* omit the Companion name inside `matn_of_v2`, severely biasing `C`), and report the measured `TERM` rate on the clean `e16 H` sample alongside `C` as quantified bias. Keep remaining `TERM` causes (`575` Anas al-Qushayrī, Companion-from-Companion) on the binder/`g5` backlog.
- **Q9 (Where does the `≥ 0.90` bar apply?):** **RULE: TWO-PART BAR — `≥ 0.90` ON MATN-MATCHER PRECISION (`PARSE` = `N`, `?` = `N`) TO SET `τ`, PLUS A MANDATORY CROSS-COMPANION (`Y without TERM`) FLOOR OF `≥ 0.80` AT THAT `τ`.**
  - Reason: `τ` is a text-similarity threshold and cannot reduce `TERM` (in fact `TERM` increases with `τ`, pulling cross-Companion precision *down* from `0.649` at `0.8` to `0.600` at `0.9`), while ignoring `TERM` would let `30%+` false cross-Companion pairs corrupt `C`. If clean-signature `e16 H` hits matcher `≥ 0.90` but cross-Companion `< 0.80`, pause B0 and fix the dominant remaining `TERM` source (e.g., `575` Anas al-Qushayrī / `g5`) before computing `C`.

STATUS: DONE
