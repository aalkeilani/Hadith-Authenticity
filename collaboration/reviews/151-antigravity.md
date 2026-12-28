# Ruling 151: Wave 3 (The Four Item-6 Parsers)

Reviewed: `collaboration/claude_inbox/round-151/BRIEF.md` + `audit_chains.py` on `claude/136-item6-skipped` @ `ff0b4a9`
Work dir checked (read-only): `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\w3`
Scratch: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev151` (zero tracked files changed; no permission blocked any check)

## Ruling Summary

1. **Q1 (Causes):** Of `508` raw `end` flags, **`~112` are auditor false alarms or intentional blocks** and **`~396` are real parser drops**. Five compact causes account for **`~365` (~92%) of all real lost ends** and **`~190` (~95%) of all real skips**: (1) Ibn Hibban `[N]` duplicate previews + glued `ذكر` (`158` end, `181` skip), (2) post-name continuation dead-ends + missing `حدثهما/أخبرهما` (`110` end), (3) `.` missing from `SKIP_PUNCT` (`49` end, all IH), (4) `أنه` missing `أنها/أنهما/أنهم` and `skip_p` (`23` end), and (5) `clean_head` footnote/bracket/glued-digit handling + `read_name` entry `skip_p` & kin-conjunction bug (`~20` end, `9` real skips). Prototyping these 6 surgical fixes drops `end` **`508 -> 168` (`-67%`)** and `skipped` **`549 -> 383` (`-30%`)** with `0` shortened chains and `0` golden regressions; refactoring lines `1131–1404` into one `while` loop clears ~25 more multi-hop residuals.
2. **Q2 (Way):** **Repair the four parsers. Do NOT replace them with `fusion_v49e20`.** Measured head-to-head on all `17,716` units: `e20` loses **`-1,780` scored units** raw (`-713` even after building a steelmanned Item-6 wrapper), collapses multi-chain units by **`-84%`** raw (**`-69%`** adapted), drops DEV/ACC goldens from **`99/95`** to **`48/50`** raw (**`70/70`** steelmanned), and loses the 50-unit blind differing sample **`26–6`** (`42/50` vs `34/50` full-bind, with silent wrong-person misbinds). Repaired parsers (`F1–F6 + Q3`) gain **`+44` net scored units** (`13,537 -> 13,581`).
3. **Q3 (Heroes / `an_subject`):** Replace the unrestricted verb rule with a **two-tier form-word guard (`P2`)**: Tier 1 universal speech/reporting verbs (`قال/كان يقول/سئل/أخبر/حدث/ذكر/سمع+<Prophet|named>`, excluding `قال لرسول الله/للنبي`) across all 4 books; Tier 2 strict athar/mawqūf precedent verbs (`كان <active>` + authoritative legal verbs) **only** on non-Prophetic units (after stripping honorifics like `زوج النبي ﷺ` and secondary `قال مالك` blocks). Drops **`425 / 856`** units (`muw -161, dar -44, ik -43, ih -177`), lifts `golden_item6_acceptance` **`95 -> 96/100`** (`0` Muwatta athar golden lost, `+1` IH hero fixed), and recovers **`+19` additional net scored units** in Ibn Hibban.
4. **Q4 (Glued headings in Ibn Hibban):** **Yes — fix both in `parse_ibn_hibban.py`.** (a) Same-number `[N]` duplicate bypass on all `651` units (`100%` repeat line 0's isnad; `0/651` lose commentary/matn; `0` real glued `ذكر` exist outside `[N]` units); (b) trailing-only `strip_headings` walking upward from the end of `body` (`7,001` units; `7,055/7,699` cleaned, `1,039,227` chars removed; preserves mid-body `قال أبو حاتم` prose and `باب الحجرة`).
5. **Q5 (Gates):** Upgrade `audit_chains.py` (suppress 4 measured FP classes + add matn-append & multi-route checks), pass concrete auditor, golden (`DEV >= 95/100`, reviewer `ACC >= 93/100` with `0` real regressions), blind-sample (`>= 47/50` fixes, `>= 45/50` Q3 drops, `30/30` IH strips), and full canonical rebuild gates (`scored >= 13,557`, `0` Six Books/Musnad diffs, frozen Taqrib `0.708` and Daraqutni `74/92` unchanged).

---

## Baseline & Auditor Verification

- `w3/audit151.py` == `collaboration/claude_inbox/round-151/audit_chains.py` (`SHA256[:16] = 129fb8a74c51a767`).
- `w3/item6_units_*_prod.jsonl` match `data/artifacts/headings_134/` (Muwatta, Darimi, Ibn Khuzayma) and `data/artifacts/ordered_132/` (Ibn Hibban `4A3FC693984EB19D`).
- Exact reproduction of all BRIEF audit counts:
  - Muwatta: `1,828` units, `29` end, `32` skipped, `12` first, `4` unlocated (`0` two_paths)
  - Darimi: `3,516` units, `60` end, `53` skipped, `0` first, `36` unlocated (`5` two_paths)
  - Ibn Khuzayma: `2,894` units, `58` end, `160` skipped, `10` first, `29` unlocated (`386` two_paths)
  - Ibn Hibban: `7,384` units, `361` end, `304` skipped, `1` first, `91` unlocated (`0` two_paths)
- Planted-error check reproduced: seed `14807` (`166/187/179/199/200`); fresh seed `15101` (`172/187/179/199/196`; exact kind `172/187/179/197/194`).
- Shared parser architecture: `engine/parse_{muwatta,darimi,ibn_khuzayma,ibn_hibban}.py` share 100% identical code from line ~25 to ~1586 (offsets vs `parse_ibn_hibban.py`: `+1` in `parse_darimi.py`, `+2` in `parse_muwatta.py` and `parse_ibn_khuzayma.py`). Line numbers below cite `parse_ibn_hibban.py` (`IH`).

---

## 1. Exact Causes of Lost Ends (`508`), Skips (`549`), First (`23`), Unlocated (`160`)

### A. Mutually-exclusive partition of all `508` `end` flags

| Category | Total | Muw | Dar | IK | IH | Parser line (`IH`; `Dar +1`, `Muw/IK +2`) & mechanism |
|---|---:|---:|---:|---:|---:|---|
| **1a. IH `[N]` dup + glued `ذكر`** | **157** | 0 | 0 | 0 | 157 | `common_hard_stop` `L134` (`t.startswith('[')`) stops at `[N]` line after glued `ذكر` cuts line 0's isnad |
| **1b. IH `[N]` dup (unglued)** | **1** | 0 | 0 | 0 | 1 | Same `L134` (`[N]` preview ends mid-isnad without letter-glued `ذكر`) |
| **2. Post-name continuation dead-ends** | **110** | 5 | 16 | 27 | 62 | `L1227, L1316` (`!= 'عن'` blocks `سمع X يحدث عن`); `L1404` (`أن Y حدثه` drops `أنه سمع Z` / chained `أخبره`); `L409` (`NONFRAME_TELL` omits `حدثهما/أخبرهما`); no bare `NONFRAME_TELL` after `عن X` |
| **3. Full stop `.` not in `SKIP_PUNCT`** | **49** | 0 | 0 | 0 | 49 | `SKIP_PUNCT` `L407` & `skip_p` `L528` omit `.` (`ثابت . عن أنس`, IH 1, 5, 6, 50, 5112…) |
| **4. `أنه` omits gender/plural & `skip_p`** | **23** | 8 | 6 | 3 | 6 | `L1131, L1137, L1304` test `k == 'انه'` and `j+1` directly (`أنها سمعت`, `أنه، سمع`, `أنهما حدثاه`) |
| **5. Footnote digits / `[...,]` / `*` / F6** | **28** | 1 | 0 | 1 | 26 | `clean_head` `L182` (`[...]` rejects comma), `L208` (standalone digits/`*`), plus minor F2–F5 overlap fixed in ablation |
| **6. Double `قال:` / `قال: سمع عمرو` / `جميع بن`** | **5** | 0 | 2 | 0 | 3 | `L1250` (`قال: قال: حدثنا`), `L1244` (`قال: سمع عمرو جابرا` IH 7220/4952), `L495` (`جميع` in `STOPWORDS` blocks `جميع بن عمير` Dar 1188) |
| **7. Small real residuals (not yet in F1–F6)** | **23** | 2 | 3 | 5 | 13 | Comma after frame (`عَنْ ,أَيُّوبَ` IH 5274/5291: `read_name` `L469` lacks entry `skip_p`); `, و عن` (IH 1557/2360); `, وأخبرني` without `قال:` (IH 4549/6405, IK 1224); `قال: وأخبرني يعني` (IK 890/2571); `أن عائشة سئلت` (IH 2441); `IH 7414` truncated raw export (`16/430` missing); `IH 4624` typo `أو هانئ` |
| **FP: `سألت X عن <topic>`** | **63** | 6 | 28 | 6 | 23 | Auditor false alarm: reads preposition `عن` ("about") as narrator intro |
| **FP: 2nd route without `ح` (`وحدثنا`)** | **19** | 0 | 2 | 13 | 4 | Auditor false alarm: 2nd chain follows finished 1st chain |
| **FP: intentional `an_subject` block** | **18** | 6 | 1 | 2 | 9 | Parser rightly blocks vocative `يا رسول الله`, bare kin `أن أباه`, mubham `فتى/رهطا/نصرانيا` |
| **FP: Prophet kunya / non-person `سمع`** | **12** | 1 | 2 | 1 | 8 | `سمعت أبا القاسم ﷺ`, `عن الرسول ﷺ`, `سمع الإقامة/المؤذن/صوت زمارة/ابنا له/بخسف` |
| **TOTAL** | **508** | **29** | **60** | **58** | **361** | **Real drops ≈ `395` (`~78%`); auditor FPs / intentional blocks ≈ `113` (`~22%`)** |

*(Note: hand-reading the blind sample also caught three low-count real drop patterns not flagged by `audit_chains` or in residuals: parenthetical dash gloss `- أصله مدني سكن الكوفة، - عن` [IK 1473], biographical `وكان <clause> عن` [Dar 785, IK 1581, IK 1498] / tribal `, من آل بني الأزرق، عن` [Muw 528], and comma before `بن` in `جبلة, بن سحيم` [IH 5443].)*

### B. Mutually-exclusive partition of all `549` `skipped` units

| Category | Total | Muw | Dar | IK | IH | Mechanism |
|---|---:|---:|---:|---:|---:|---|
| **1. IH `[N]` dup + glued `ذكر`** | **181** | 0 | 0 | 0 | 181 | Same `L134` bug (`عن نافعذكر ... [N] أخبرنا ...`) — fixed by F1 (`-164` skips immediately) |
| **FP: kin+name apposition stripped** | **201** | 25 | 36 | 54 | 86 | `finish_name` `L336` rightly drops `أبيه/عمه` before proper name (`عن عمه أبي سهيل`); auditor flags `عن عمه` |
| **FP: 2nd route without `ح`** | **77** | 0 | 2 | 70 | 5 | Auditor flags `وحدثنا`/`وأخبرنا` between chains (`BRIEF.md` IK finding confirmed) |
| **FP: co-narrator / wording variant gloss** | **29** | 0 | 2 | 23 | 4 | Multi-shaykh `و` splits (`20`) and `واللفظ لـ`/`وقال فلان` (`9`) |
| **Real: `read_name` kin+conjunction bug** | **2** *(9 corpus-wide)* | 0 | 1 | 1 | 0 | `read_name` `L510` (`not in CONNECTORS | KIN_WORDS`) glues `أبي وبندار` / `أبي وشعيب` / `أبي وعمي` into one token; `finish_name` drops `أبي`, emitting `وبندار`/`وشعيب`/`وعمي` (`9` real units: IK 499, 776, 1052, 2041; IH 1787, 1801, 1914, 2148, 2799) |
| **Real: `speech_continuation` story jump** | **4** | 1 | 1 | 0 | 2 | `L943` jumps across intermediate speaker (`Muw 188`, `Dar 123`, `IH 173, 4183`) |
| **Other (mostly kin-apposition variants + `سألت X عن ... فقال: حدثني` FPs; ~10 real)** | **55** | 6 | 11 | 12 | 26 | Includes `~17` `عن أخته/أن أباه/وسمعت أمي` kin FPs, `~10` `سألت X عن <topic> فقال: أخبرني` FPs, `3` dash glosses, and `~10` real skips (`Muw 427` `أباه كثيرا` -> `كثير`, `IH 136` `سمعناه من الزهري عودا وبدءا`, `IH 3103, 3488`) |
| **TOTAL** | **549** | **32** | **53** | **160** | **304** | **Real skips ≈ `~200` (`181` IH `[N]` + `~19` others); auditor FPs ≈ `~349` (`63.6%`)** |

### C. `first` (`23`) and `unlocated` (`160`)

- **`first` (`23`: Muw 12, IK 10, IH 1, Dar 0):** `22/23` are auditor false alarms (`12/12` Muwatta are `حدثني زياد عن مالك`, stripped by design at `parse_muwatta.py:1633`; `8/10` IK are `backref_splice` order; `1` IK 812 `بمثل`; `1` IH 2345 `في عقبه`). Only **`1/23`** is a real drop (`IK 2868`).
- **`unlocated` (`160`: IH 91, Dar 36, IK 29, Muw 4):** `~156/160` are auditor FPs (`77` `قلت لـX` where parser strips `لـ`, `43` IH glued digits/`عن` split by `clean_head`, `~36` `backref_splice` / dual nasab / kin). Only **`~4`** are real raw-word glues: notably `IH 207` `ابْنِ١جَابِرٍ` -> `ابنجابر` because `clean_head` `L208` deletes glued digits instead of replacing inter-letter digits with a space.

### D. Measured ablation of the 6 surgical fixes (exact `audit_chains.py` + 100/100 num-matched goldens)

| Step (cumulative in-memory patch) | `end` (M / D / IK / IH) | `skipped` (M / D / IK / IH) | `1st` | `unl` | DEV (100) | ACC (100, agg.) |
|---|---:|---:|---:|---:|---:|---:|
| `0_baseline` (current parsers) | **508** (`29/60/58/361`) | **549** (`32/53/160/304`) | 23 | 160 | 99 | 95 |
| `1_+F1_ih_dup` (IH `[N]` bypass, cleaned body) | **365** (`29/60/58/218`) | **385** (`32/53/160/140`) | 23 | 163 | 98 | 94 |
| `2_+F2_dot` (`.` in `SKIP_PUNCT`) | **313** (`29/60/58/166`) | **385** (`32/53/160/140`) | 23 | 163 | 98 | 94 |
| `3_+F3_annahu` (`أنها/أنهما/أنهم` + `skip_p` + `حدثهما`) | **289** (`21/54/55/159`) | **385** (`32/53/160/140`) | 23 | 163 | 98 | 94 |
| `4_+F4_cont` (post-name continuations) | **191** (`17/44/37/93`) | **385** (`32/53/160/140`) | 23 | 163 | 98 | 93 |
| `5_+F5_clean` (digits / `[...,]` / `*` / space-digit) | **174** (`16/44/37/77`) | **385** (`32/53/160/140`) | 23 | 163 | 98 | 93 |
| `6_+F6_all` (+ kin-conj / `قال: قال:` / `جميع بن`) | **168** (`16/42/36/74`) | **383** (`32/52/160/139`) | 23 | 163 | 98 | 93 |

- **Units changed (`0 -> F6`):** **`573` total** (`muw 20, dar 24, ik 37, ih 492`) = **`567` longer, `0` shorter, `6` same-length**.
- **Zero golden regressions:** All 3 golden deltas (`1` DEV: `IH 1180` restoring `عروة` after `[1180]`; `2` ACC aggregate: `1` Muwatta + `1` IH) are **`longer_extends_gold`** — old goldens were labelled on truncated chains.
- **Architectural note for the builder:** In the real patch, replace the 3 duplicated post-name `if` blocks (`L1131–L1404`) with **one `while` loop** over post-name transitions (including bare `NONFRAME_TELL` after `عن X`), and add `j = skip_p(tokens, j)` at `read_name` entry (`L469`). Reading all `168` residual `end` flags shows that `~25` more multi-hop chains (`Dar 1759, 1927, 1983, 2451, 2632`; `IK 93, 158, 232, 489, 1485, 2566, 2641`; `IH 414, 630, 1509, 1609, 2643, 4065, 4140, 4673, 6013, 6049, 6160, 7315`) clear immediately under that loop, leaving **`~10–15`** true one-off residuals across `15,622` units (`<0.1%`).

---

## 2. Way: Repair the Four Parsers vs Replace with `fusion_v49e20`

**Ruling: Repair the four Item-6 parsers. Keep `fusion_v49e20` for Six Books + Musnad and as the shared binder/fuser only.**

Measured two `e20` configurations on the exact same `17,716` units:
- **`e20_raw`**: `fusion_v49e20.extract_all_chains` directly on the unit body (stripping only leading number, footnote parens, and `⦗p⦘`).
- **`e20_steel`** (steelmanned Item-6 adapter): adds `ثنا/نا/أنا/ناه` expansion for Ibn Khuzayma, editorial-note skip, `[N]` duplicate jump + `قال أبو حاتم`/`ذكر` stop for Ibn Hibban, and Muwatta `balagha`/`قال مالك`/`يحيى` stripping + `وحدثني عن مالك -> حدثني مالك` fix (zero unfair `"عن مالك"` penalty).

### A. Full 4-book comparison (`audit_chains`, multi-chain, goldens, bind/fuse scoring vs canonical `v9`)

| System | Units w/ chain | `end` | `skip` | `1st` | `unl` | Multi-chain units | DEV fair / exact | ACC fair / exact | Scored units (Δ vs `v9`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`parser_cur` (`v9`)** | `15,622` | 508 | 549 | 23 | 160 | **`1,671`** | **99 / 99** | **95 / 95** | `13,537` (baseline) |
| **`e20_raw`** | `14,333` (`-1,289`) | 214 | 244 | 159 | 69 | `275` (`-84%`) | `48 / 8` | `50 / 15` | **`11,757` (`-1,780`: `+316/-2,096`)** |
| **`e20_steel`** | `15,485` (`-137`) | 208 | 435 | 79 | 70 | `511` (`-69%`) | `70 / 16` | `70 / 21` | **`12,824` (`-713`: `+307/-1,020`)** |
| **`parser_F6`** | `15,622` | **168** | **383** | 23 | 163 | **`1,671+`** | `98 / 98` *(0 reg)* | `93 / 93` *(0 reg)* | **`13,563` (`+26`: `+62/-36`)** |
| **`parser_F6 + Q3(P2)`** | `15,622` | **168** | **383** | 23 | 163 | **`1,671+`** | `95 / 95` | `94 / 94` *(+1 IH)* | **`13,581` (`+44`: `+110/-66`)** |

*Per-book scoring vs `v9` (`muw 1,393 / dar 3,190 / ik 2,504 / ih 6,450`):*
- `e20_raw`: `muw 1,084 (-309), dar 2,987 (-203), ik 1,916 (-588), ih 5,770 (-680)` — **every book collapses**.
- `e20_steel`: `muw 1,355 (-38), dar 2,985 (-205), ik 2,366 (-138), ih 6,118 (-332)` — **every book still loses heavily** (even Darimi, which needs zero book-specific adapter, loses `-205`).
- `parser_F6`: `muw 1,392 (-1, p50 0.531), dar 3,190 (0, p50 0.282), ik 2,502 (-2, p50 0.236), ih 6,479 (+29, p50 0.124)`.
- `parser_F6 + Q3(P2)`: `muw 1,394 (+1, p50 0.554), dar 3,190 (0, p50 0.283), ik 2,499 (-5, p50 0.237), ih 6,498 (+48, p50 0.125)`.

*Per-book fair golden (`muw / dar / ik / ih`, 25 each; 100/100 num-matched):*
- DEV: `parser_cur 25/25/25/24`, `e20_raw 6/20/5/17`, `e20_steel 20/20/12/18` (`13` first-chain IK).
- ACC: `parser_cur 24/25/24/22`, `e20_raw 2/22/12/14`, `e20_steel 19/22/15/14`.

### B. Blind 50-unit differing sample (`parser_cur` vs `e20_steel`, seed `15151`)

First-chain normalized diff pool: **`5,704 / 17,716`** units (`muw 476, dar 893, ik 1,632, ih 2,703`). Sampled `50` stratified (`12/12/13/13`), hand-read all `50/50`, and verified exact `F.bind_chain()` on all `50/50`:

| Verdict (`n=50`, `rev151/sample50_steelmanned.jsonl`) | Total | Muw | Dar | IK | IH | Dominant failure modes |
|---|---:|---:|---:|---:|---:|---|
| **Parser right, `e20_steel` wrong** | **26** | 8 | 9 | 6 | 3 | `e20` drops `قلت لـX`/`سألت X` (`Dar 2990, 2851, 1828`, `IK 2096`, `IH 7432`), drops Muwatta athars (`5×`) & balaghat (`2×`), glues co-narrators (`Dar 1881`, `IK 1572, 2491`, `IH 6846`), splices parallel routes in series (`IK 1135`: 8-link impossible chain), leaks matn (`Muw 31` `قوم الاقامه`; `Dar 102` 2 matn links silently bound to `1399/6770`), drops narrator 0 (`Dar 2296`, `IK 467`), and fails/misbinds on glosses (`Dar 668 -> None`, `Dar 1711 -> None`, `IK 1178 -> None`, `IH 3711 بالموصل` silently misbinds top 3 links `[1189,8768,5758]` vs `[61,1867,1189]`) |
| **Equivalent bind, parser cleaner** | **13** | 0 | 2 | 4 | 7 | Identical `bind_chain` UIDs; parser strips `يعني ابن` (`IK 999, 287, 475, 2762`, `IH 862`), IH city tags (`5×`), and oblique case (`3×`) |
| **`e20_steel` right, `parser_cur` wrong** | **6** | 3 | 0 | 1 | 2 | **4/6 already fixed by `F1–F6 + Q3`**: `IH 459, 6998` (`F1`), `Muw 179` (`F3`), `Muw 47` (`Q3` hero `نفيع`); remaining 2 are `Muw 12` (tribal gloss `من آل بني الأزرق`) & `IK 1498` (`وكان ثقة`) |
| **Both wrong** | **5** | 1 | 1 | 2 | 1 | `Muw 22` header-glued; `Dar 1130` `زعم لنا`; `IK 2908` `وقد روى`; `IK 2077` (parser misses Aisha [fixed by `F4`]; `e20` recovers Aisha but trailing commas/`وهو ابن` break bind -> `None` + wrong UIDs); `IH 5443` (parser stops at `جبلة, بن سحيم`; `e20` produces 4 `None`s) |

- **Bind rate on the 50 differing units:** **`Parser 42/50` vs `e20_steel 34/50`** (`P_only 9`, `E_only 1`).
- **Why `e20`'s lower raw `end` count (`208` vs `508`) is deceptive:** `e20` never splits co-narrators, drops `قلت لـX`/`سألت X` and Muwatta athars, leaks matn/place/editorial strings into narrator slots (causing `-713` lost scores and silent misbinds), and requires rebuilding Item-6's entire book-specific machinery inside `e20` — risking regressions on the Six Books + Musnad.
- **Maintainability note (optional, non-blocking):** Keep the four filenames (`engine/parse_*.py`) unchanged (`AGENTS.md`), and either factor the shared `~1,560`-line core into a single imported stdlib module (e.g. `engine/item6_core.py`) or patch all four in lockstep with a parity assertion so fixes never drift across books.

---

## 3. Heroes: Exact Guard for `an_subject`

### A. Exact corpus distribution (`856` `an_subject.appended=True` units) & hand-reading (`~180` units, `rev151/q3_hand_samples.txt`)

Stripping honorifics (`زوج/أزواج/امرأة/مولى/صاحب/أصحاب النبي ﷺ`) and secondary `قال مالك / وسئل مالك / قال يحيى` blocks before testing whether a unit is Prophetic (`P`) vs athar (`A`), and skipping honorifics/co-subjects before reading the predicate verb:

- **Tier 1 — Universal speech/reporting verbs (`294` units across all 4 books):**
  - `speech_qala` (`قال/قالت/قالا/قالوا/يقول/تقول`, **excluding** `قال لرسول الله/للنبي`): **`190` units** (`muw 58, dar 44, ik 18, ih 74` minus `10` `qala_to_prophet`). Hand sample (`n=25` with `P=1`): **`24/25` (96%) true narrators** (includes `قال لي/له/لرجل`, `قال: قلت: يا رسول الله`).
  - `kana_speech` (`كان يقول/يحدث/يخبر`) + `kana_idha_qala` (`كان إذا ... قال/يقول`) + `passive_suila` (`سئل/سئلت/استفتي`) + `tell_verb` (`أخبر/حدث/ذكر/أنبأ`): **`104` units** (`muw 62, dar 19, ik 10, ih 21`). Hand sample (`n=30`): **`29/30` (97%) true narrators**.
  - `samia` (`سمع/سمعت`): only `3` units corpus-wide (`Dar 1239 سمع المؤذن`, `IH 6764 سمع ابنا له`, `Muw 1×`) — keep **only** if followed by Prophet or named narrator + speech verb (0 of those 3 pass; blocks non-person audition).
- **Tier 2 — Strict athar precedent verbs (`kana_habit` + `legal_ruling`, non-Prophetic `A` only: `137` units):**
  - `kana_habit (A)` (`كان/كانت + active verb`, excluding stative `تحت/مكاتبا/عبدا/مريضا/أعمى/ميتا/يهوديا/نصرانيا/مملوكا`): **`100` units** (`muw 80, dar 16, ik 1, ih 3`). Hand sample (`15` Muwatta + all `16` Darimi): **`30/31` (97%) true mawqūf precedents** (only `1/31`: `Muw 1431 بنت سعيد كانت تحت` — caught by the `تحت` stative block!).
  - `legal_ruling (A)` (`قضى، كتب، أمر، نهى، أفتى، خطب، أراهم/أراها، أوصى/وصى، أجاز، رخص، أحل، حرم، كره، حكم، فرض، سن، ورّث، جعل، جلد، رجم، قطع، قسم، رأى/رأيا، اختلفا/اختلفوا`): **`37` units** (`muw 22, dar 9, ik 1, ih 5`). Hand read all `17` Muwatta + `3` Darimi + `2` IK: **`22/22` (100%) true mawqūf rulings**.
- **Blocked classes (`425` units dropped under `P2`):**
  - Non-speech predicates in **Prophetic (`P=1`)** hadiths (`248` units: `muw 49, dar 35, ik 40, ih 124` + `10` `qala_to_prophet`): **`~85–95%` story heroes** (`IH 4899 عمر استشار النبي`, `IH 6078 أبو هند حجم`, `IH 5885 ذئب`, `IH 5414 شاة لسودة ماتت`, `Muw 1051 عبد سرق`, `Muw 1023/Dar 1324 مليكة دعت`, `Muw 1540 سبيعة نفست`, `Dar 1748 حمزة سأل`, `Dar 2305 هند أتت`, `Dar 2337 بريرة`).
  - Non-person / passive / death / visit-petition verbs even in `A` (`action_other(A)` + `passive_bio_story(A)` + `non_person` + `kana_state_story`: `167` units): e.g. `العاصي بن هشام هلك`, `المعزلة بنت الحارث توفيت`, `سليم الغساني مات`, `شاة`, `بنت سعيد كانت تحت`, plus `Muwatta ask_visit(A)` which is ~60% petitioners (`خولة دخلت على عمر`, `محمود سأل زيد بن ثابت`, `هبار جاء وعمر ينحر`).

### B. Guard policy comparison (all 4 books + goldens)

| Policy | Kept | Dropped (M / D / IK / IH) | DEV (100) | ACC (100, agg.) | Notes |
|---|---:|---:|---:|---:|---|
| `P0` current (unrestricted) | 856 | `0` (`0/0/0/0`) | 99 (`25/25/25/24`) | 95 (`24/25/24/22`) | Leaks story heroes (`IH 4253, 4899, 5414, 5885, 6078`) |
| `P1` Tier-1 speech only | 294 | `562` (`263/69/45/185`) | 95 (`23/24/24/24`) | 94 (`22/25/24/23`) | **Breaks Muwatta athars** (`DEV -2, ACC -2`) |
| **`P2` Tier-1 + Tier-2 strict (`A` only) [ADOPTED]** | **431** | **`425` (`161/44/43/177`)** | **96 (`24/24/24/24`)** | **96 (`24/25/24/23`)** | **Zero Muwatta golden lost; ACC `+1` IH hero fixed; `~97%` precision** |
| `P4` Tier-1 + all non-passive (`A` only) | 571 | `285` (`56/36/41/152`) | 96 (`24/24/24/24`) | 96 (`24/25/24/23`) | Keeps Muwatta single-act athars (`اكتوى/دبر`), but leaks `~12` petitioners in `Muw ask_visit(A)` and `23` `IH action_other(A)` |
| `P6` Tier-1 + Tier-2 (verb-only, no `P` check) | 482 | `374` (`152/38/36/148`) | 97 (`24/25/24/24`) | 96 (`24/25/24/23`) | Leaks `~35` `P=1` story heroes (`Dar 1333 معاذ كان يصلي`, `Dar 810 أم حبيبة كانت استحيضت`, `IH 17` `kana_habit(P)`, `IH 12` `legal(P)`) |

**Ruling:** Adopt **`P2`** (same rule in all 4 parsers — no book-name hacks, pure Arabic form words + honorific-stripped Prophet check). The 3 DEV diffs vs `P0` are `Muw 223` (`عويمر بن أشقر ذبح`, genuine story hero), `Dar 1421` (`ابن عباس رأى`, `P=1` borderline), and `IK 745` (`كعب حلف له`, 1-off oath). Combining `F1–F6 + P2` raises total scored units to **`13,581` (`+44` net; IH `+48`, Muw `+1`, Dar `0`, IK `-5`)**.

*Implementation hygiene for `_an_subject` (`IH L866, L1015`):* (1) skip inline honorifics (`زوج النبي ﷺ`, `أم المؤمنين`, `رضي الله عنه/ها/هما/هم`, `﵁/﵂/﵄/﵇`) and co-subjects (`و<name>`) before testing the verb; (2) test `PROPHET_REAL_RE` only after removing honorifics (`زوج/أزواج/امرأة/مولى/صاحب/أصحاب النبي ﷺ`) and splitting at `\n\n` / `قال مالك` / `وسئل مالك` / `قال يحيى`; (3) add non-person heads (`شاة، ذئب، عبد، جارية، غلام، الطاعون، دابة، كلب، فرس، بعير، ناقة`) to the head blocklist; (4) block `قال لرسول الله / للنبي` (keep `قال لي/له/لرجل` and `قال: قلت: يا رسول الله`).

---

## 4. Glued Headings & Duplicates in Ibn Hibban

**Ruling: Yes — fix BOTH in `parse_ibn_hibban.py` (do not use regex splitting of letter-glued `ذكر` alone; handle the `[N]` duplicate structure + add trailing-only `strip_headings`).**

Exhaustive audit of all `7,699` post-132 Ibn Hibban units:
1. **`652` units contain a `[N]` line after line 0:**
   - **`651` have `N == unit['num']`:** **100% (`651/651`)** repeat line 0's exact opening isnad cleanly after `[N]`, while lines `0..idx-1` are a truncated preview (`307` broken mid-isnad by glued `ذكر` causing `157` `end` + `181` `skipped` flags; `210` broken mid-matn by glued `ذكر`; `134` unglued `[N]` repeats). **`0/651`** have unique `قال أبو حاتم` commentary or `>80` extra chars before `[N]`.
   - **`1` has `N != unit['num']`:** `seq=164 num=4` (`٤- باب فرض الإيمان`) followed by `[١٥٤] أخبرنا...` — a separate unsplit hadith trapped under a chapter title. **Do NOT bypass when `N != num`.**
2. **`0` real letter-glued `ذكر` headings exist in the other `7,047` units without `[N]`** (all 7 regex hits are normal verbs: `فتذكر/أتذكر/فليذكر/فاذكر`).
3. **Standalone trailing headings in `body` (`7,006` units):** `6,687` sit strictly on the last line, `287` are wrapped heading tails / `***` / `[v:p]`, and **`32` have prose after a line starting with `ذكر`/`باب`**: `14` unsplit next-hadiths (`٥٢٤٣_`, `٥٢٩٥ –`, `٥٧٩٢]`, unnumbered `2479`), `13` `…`-continued matn/heading pairs, `3` heading wraps, **`1` mid-commentary Abu Hatim sentence (`seq=54 num=50` `ذكر شد البراق...`)**, and **`1` mid-matn noun (`seq=4138 num=4054` `باب الحجرة`, "the door of the room")**.

**Exact rule for `parse_ibn_hibban.py`:**
1. **Same-number `[N]` bypass (in `parse()` / unit builder before `head_text` and `body` emission):** if any line `j >= 1` matches `^\[([٠-٩0-9]+)\]\s*` with `N == unit['num']`, drop lines `0..j-1` and strip the leading `[N] ` prefix from line `j`.
2. **Trailing-only `strip_headings` (matching Decision 134, but walking strictly from the tail upward):** strip trailing blank-line-separated heading blocks (or final single line) opening with `ذكر(?:\s|ال)`, `كتاب\s`, `فصل\s`, `النوع\s`, `القسم\s`, `***`, `…`, or non-prose `باب\s` (rejecting any line containing `،/؟/!/قال/فقال/فقلت`), **and never strip any block containing `أخبرنا/حدثنا/حدثني/أخبرني`**. Verified on all `7,699` units: strips **`651`** duplicate previews + **`7,001`** trailing headings (**`7,055/7,699` = 91.6%**, removing **`1,039,227` chars**), while preserving `seq=54`, `seq=4138` (`باب الحجرة`), and all `14` unsplit next-hadiths. (Log the `14` `_`/`–`/`N]` unsplit hadiths + `seq=164` `[١٥٤]` as a separate segmentation backlog item; do not shift unit counts in Wave 3.)

---

## 5. Adoption Gates for Wave 3

### A. Auditor upgrades before gating (`round-151/audit_chains.py` -> Wave-3 auditor)
Keep the raw `round-151` auditor for apples-to-apples before/after table comparison, AND add a clean Wave-3 auditor pass that fixes:
1. Four measured FP classes: `سألت/سألنا X عن <topic>` + `وسئل مالك: عن` in `end` (`63` FPs); kin-apposition before proper name in `skipped` (`~218` FPs); `قلت لـX` `لـ`-prefix in `unlocated` (`77` FPs); Muwatta `زياد` alongside `يحيى` in `first` (`12` FPs).
2. The two missing checks flagged in `BRIEF.md`: (a) matn/hero words appended at chain end (planted matn-append recall `>= 85%` on `n=200`), and (b) multi-route (`ح` / `وحدثنا`) chains (audit every emitted route, not only `chains[0]` on non-`ح` units).

### B. Parser, golden, and blind-sample gates
1. **Determinism & structural integrity:** `parse(lf) == parse(crlf)` exact on all 4 books; `0` units `> 20,000` chars; `0` chains shortened by `F1–F6` (`shorter == 0` outside Q3 hero drops); `0` previously non-empty units emptied outside Q3.
2. **Apples-to-apples `round-151/audit_chains.py` counts:**
   - `end <= 165` total (`muw <= 18, dar <= 42, ik <= 36, ih <= 70`), with `<= 15` real unfixed ends left across `15,622` units.
   - `skipped`: `ih <= 145` (down from `304`); `0` remaining `أبي و<name>` kin-conjunction bugs across all 4 books (`9 -> 0`).
   - `unlocated`: `0` inter-letter glued-digit collapses (`IH 207 ابنجابر` fixed).
3. **Golden gates (reviewer runs acceptance sets; report aggregate only):**
   - `golden_item6_dev.jsonl`: `>= 95/100` exact (`0` unjustified regressions; every diff audited as either a real extension of a truncated golden or a verified Q3 hero removal).
   - `golden_item6_acceptance.jsonl` (reviewer-only): `>= 93/100` exact (`0` real regressions; `muw >= 23/25` with `0` athar regression; `ih >= 22/25`).
   - `golden_terminal_pairs.jsonl` & `golden_a2_labels.jsonl`: `0` real regressions.
4. **Fresh blind hand samples (reviewer seeds, full changed pools):**
   - `F1–F6` changed chains (`n=50`, stratified across all 4 books): **`>= 47/50 (94%)` right, `0` matn leaks, `0` false route joins**.
   - Q3 dropped `an_subject` (`n=50`: `15` Muw, `10` Dar, `10` IK, `15` IH): **`>= 45/50 (90%)` true hero/non-narrator drops**, `<= 2/15` Muwatta athar false drops.
   - Q3 kept `an_subject` (`n=30`, stratified): **`>= 28/30 (93%)` true narrators**, **`0` story heroes in IH/IK**.
   - Ibn Hibban `[N]` + trailing-heading strip (`n=30` random + all `32` prose-after-heading units): **`100%` zero matn or Abu Hatim commentary loss**.
   - **Exhaustive audit of all lost scores** (`100%` honest: unbound real terminal/kin or removed hero) and **all score rises `> 0.15`** (`100%` honest).

### C. Canonical rebuild & benchmark gates (one single rebuild of Item-6 + downstream)
Wave 3 changes both `chains` (all 4 books) and `body` (Ibn Hibban `[N]` + trailing headings), so adoption requires rebuilding `item6_units_*_prod.jsonl`, `item6_books_fused`, `a2_labels`, `clusters`, `itemD`, and `itemG` together:
1. **Six Books + Musnad untouched:** `six_books_fused` and `musnad_ahmad_scored` byte-identical (`0` diffs).
2. **Item-6 scoring:** net gain **`>= +20` scored units** (`>= 13,557` vs `13,537`; no single book drops `> 10` scored units).
3. **Frozen benchmarks (`docs/BENCHMARKS.md`):** Taqrib held-out Spearman **`ρ = 0.708`** unchanged; Daraqutni **`74/92`** unchanged (no suspicious pure-wahm Top-1 jump); Tirmidhi Item G fused AUC **`>= 0.710`**; Item D **`gate_bad = 0`**; **`0`** new faulty negative-gain clusters (verify Ibn Hibban heading stripping produces zero false merges or splits).

STATUS: DONE
