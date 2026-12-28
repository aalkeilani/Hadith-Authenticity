# Review 146: Decision 133 fixes & promotion

Reviewed: `claude/133-muslim-records` @ `7edea45` (parent `bac5142`, review 145 build `b133`)
Build checked: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\b133b` (read-only)
Prior build: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\b133` (read-only)
Scratch: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev146` (zero tracked files changed; no permission blocked any check)

## Verdict

**MERGE** `claude/133-muslim-records` (`7edea45`).

All 5 checks pass. All 3 fixes from review 145 landed clean, kin-word departure is right, only those exact 8 Muslim units changed chains against `b133`, `data/canonical/` and `canonical_pre146/` match `MANIFEST.md`, `b133b`, and parent commit `bac5142` byte-for-byte, and every acceptance golden and frozen benchmark holds exact on the final files.

---

## 1. Three Fixes & Kin-Word Departure — PASS

- **0 false Companion sources (`engine/fusion_v49e19.py`):**
  - `whole` now blocks `loose` (1-name-marker tails from `_join_hawala`) and blocks `refers=True` unless `bound[-1] in own_ends`. `route=None` preserves `e18` behavior on all non-Muslim books and Muslim own records.
  - All `8` fake Companion chains (`u1266, u1408, u3091, u3721, u4448, u5658` + `u3981×2`) gone. Sole `refers=True` `whole` chain kept: `u5194` (`ابي هريره -> 7302`, in `own_ends`).
  - Whole-corpus scan of all `152` entered `whole` chains whose Companion is absent from `own`: `0` cut non-Companion namesakes remain.
- **No loop on `u1005` + kin-word departure (`engine/muslim_attach.py`):** **RIGHT.**
  - `_KIN` matches `_THAT_KIN` (`18` terms). When `chain[-1].strip() in _KIN`, `complete()` requires `p >= 1` and `same_name(t[p - 1], chain[-2])`.
  - Audited all `48` kin-ending raw chains in attached Muslim records (`3` matched old rule, `2` match new):
    - `u1005` (`N 82`): **refused** (`t[1]='المعتمر'` != `c[-2]='ابن المغيره'`); 10-link loop gone (`chains 2 -> 1`, `fused 0.2250` unchanged).
    - `u4752` (`N 35`, `p1987`, `ser=(2565,)`): **kept** (`... < سهيل < ابيه` -> `own` `... < سهيل < ابيه < ابي هريره`, Abu Salih al-Samman). Right splice (`fused=None` as `ابيه` stays unbound).
    - `u5549` (`N 54`, `p1121`, `ser=(1481,)`): **kept** (`... < عبد الرحمن بن القاسم < ابيه` -> `own` `... < عبد الرحمن بن القاسم < ابيه < عائشه`, al-Qasim b. Muhammad `4558`). Right splice, all `6` links bind (`fused 0.2829`).
- **Six doc corrections in `collaboration/decisions/133-muslim-records.md`:** all 6 applied (`2a` count updated, fake-Companion / `أبيه` fix paragraph added, `5` lower-than-A split `1` Companion `2251` + `4` non-Companions, `u3481` `Abd al-Rahman b. Shamasa, a Successor`, `10` lost B&M pairs `4` word-freq + `6` lost route/heading words, Item G `28/500` Abu Dawud + `3/2,557` Tirmidhi and `5` non-Muslim A2 reason-only rows).
- **Replay `E19_STATS` on final code:** `1,566` entered (`732` `whole`, `751` `ihala joined`, `83` `joined`), `743` no anchor (`456` plain + `287` ihala), `37` end bound elsewhere, `2` one man twice, `1` `بلغنا`, `22` already in unit, `30` record without chain — matches `six_books_fused_v69.json` and Decision 133 exact.

---

## 2. Diff vs Review 145 Build (`b133` -> `b133b`) — PASS

- Non-Muslim 5 Six Books: **0 diffs** (exact equal).
- Muslim `six_books_fused_v69.json`: **only those exact 8 units** change chains or any field (`9` chains removed, `0` added):
  - `u1005` (`N 82`): `2 -> 1`, `0.2250 -> 0.2250` (`-1 joined` loop)
  - `u1266` (`N 79`): `2 -> 1`, `0.6585 -> 0.3307` (`-1 whole`)
  - `u1408` (`N 232`): `4 -> 3`, `0.4693 -> 0.4346` (`-1 whole`)
  - `u3091` (`N 14`): `3 -> 2`, `0.5174 -> 0.4207` (`-1 whole`)
  - `u3721` (`N 25`): `2 -> 1`, `0.4187 -> 0.3023` (`-1 whole`)
  - `u3981` (`N 53`): `6 -> 4`, `0.8977 -> 0.7164` (`-2 whole`)
  - `u4448` (`N 131`): `2 -> 1`, `0.2763 -> 0.0749` (`-1 whole`)
  - `u5658` (`N 22`): `2 -> 1`, `None -> None` (`-1 whole`)
- Expected downstream ripples from those 8 units (`0` non-Muslim diffs anywhere):
  - `a2_labels_v8.jsonl`: `4` Muslim rows (`u1005, u3091, u3721, u3981`), `1` label flip (`u3721` `MARFU_MUSNAD -> UNRESOLVED`, fake `9506` removed).
  - `eleven_books_clusters_stem15.json`: exact equal (`0` diffs).
  - `item7_cluster_units_v10.jsonl`: `6` Muslim scored rows (`1266, 1408, 3091, 3721, 3981, 4448`).
  - `eleven_books_clusters_fused_stem15.json`: `2` clusters (`39153` `0.5802 -> 0.5528`, `41158` `0.6645 -> 0.5973`).
  - `tahdhib_core_columns_v10.jsonl`: `6` Muslim rows (`1266, 1408, 3091, 3721, 3981, 4448`), `0` hop changes.
  - `report_layer_intervals_v10.jsonl`: Muslim stratified draw shifts (`396/500` keys swapped, `0` value diffs on shared keys, `0` non-Muslim diffs).

---

## 3. Canonical Hashes, `b133b` Parity & `canonical_pre146/` Archive — PASS

- **`MANIFEST.md` vs disk:** `17/17` canonical table hashes + `5/5` inline hashes (`ordered_131/musnad_units`, `ordered_132/ibn_hibban`, `fit_pass1_ent21_params`, `pass2_rank10_resolutions`, `ilal_bound_ent4_e17`) match exact (`0` mismatches).
- **Seven new files `data/canonical/` vs `b133b/`:** `7/7` full SHA-256 byte-exact (`six_books_fused_v69.json` `F79FB64FF19EB056`, `a2_labels_v8.jsonl` `130BAD88828605A6`, `eleven_books_clusters_stem15.json` `716384526EA86B59`, `item7_cluster_units_v10.jsonl` `BA38188884B8AE0D`, `eleven_books_clusters_fused_stem15.json` `0B900E936B7F5895`, `tahdhib_core_columns_v10.jsonl` `233B259B89F677B3`, `report_layer_intervals_v10.jsonl` `B69B53D5533431F5`).
- **`b133b` hygiene:** `38/38` staged repo inputs/scripts match SHA-256 exact (`0` mismatches); `9/9` `.done`, `9/9` `.err` are `0` B.
- **`data/artifacts/canonical_pre146/` vs parent commit `bac5142:data/canonical/*`:** `8/8` full SHA-256 byte-exact (`7` replaced files + `MANIFEST.md` `4528108554048ED4`); zero extra or missing files.
- **Nothing else in `data/canonical/` changed:** `git diff --name-status bac5142 7edea45 -- data/canonical/` shows only the `7` replaced/new files + `MANIFEST.md`.

---

## 4. Acceptance Goldens & Frozen Benchmarks on Final Files — PASS

All match review 145 exact:
- **Blind A2 acceptance (`golden_a2_labels.jsonl`, aggregate only):** IH `seq`-remapped `matched 83/91 | exact 59/83 | decided 57/58 | headline 42/42 (+mursal 44/44)` (raw unmapped `58/83 | 55/56`); **`0` diffs** `v7` vs `v8`.
- **Binder golden (`golden_terminal_pairs.jsonl`, `50` cases):** `48/50` (`46` pass + `2` unloc, fail `23, 47`); **`0/50` diffs** `e18` vs `e19` on pre-132 and post-132 units.
- **Tirmidhi blind (`tirmidhi_validate_v62.py` on `v69`):** `n=2,263 | ρ_fused=0.288 | ρ_single=0.286 | triple4=0.290 | AUC=0.710`.
- **ʿIlal binding (`ilal_bind_ent4.py` with `e19`):** `174/269`, SHA `C3DB8C03B2EF3D4E` (byte-exact to `ilal_bound_ent4_e17.jsonl`).
- **ʿIlal Mode A (`ilal_score_ent28.py`, `peer_tab=v69`):** frozen (`tau=0.0, lam=1.0`) `39/73/52`, best (`tau=1.0, lam=0.5`) `42/75/52`.
- **ʿIlal Mode B (`ilal_score_b_ent26.py`, `weak_eta.json` staged):** `51/88 = 0.58`.
- **Daraqutni (`daraqutni_eval_item5d.py`, `peer_tab=v69`, gate `>=74/92`):** `79/92 (S1 24/25, S2 55/67) / 78/92 / 79/92`.
- **Pass-1 Taqrib (`0.728 / 0.587`) & Sufyan -> al-Zuhri Δ (`−0.622`):** upstream files untouched.

---

## 5. Doc Numbers Verification — PASS (2 tiny non-blocking nits)

Verified directly on `data/canonical/` vs `canonical_pre146/` (`v68/v7/stem14/v9` -> `v69/v8/stem15/v10`):
- **`MANIFEST.md`, `README.md`, `AGENTS.md`:** every filename, version (`e19`, `v69`, `v8`, `stem15`, `v10`, `canonical_pre146`), hash, and count (`62,723` vs `62,671`, `6,094` clusters, `366` B&M vs `256`, `73,135` A2 rows) is exact.
- **`docs/BENCHMARKS.md`:** every number exact — Muslim `4,733` (`+71/-19`), median `0.302` (`0.3019`), `737` rise / `138` fall; all corpora `62,723`; A2 `73,135` (`MARFU_MUSNAD 49,500`, `MARFU_HUKMAN 680`, `MARFU_MURSAL 411`, `MAWQUF 1,545`, `MAQTU 1,042`, `UNRESOLVED 19,957`); clusters `6,094` (`5,151` fused, mean gain `+0.101` (`0.1008`), `5` neg, Muttafaq `342` fused median `0.510` (`0.5100`), B&M pairs `+163/-10`); Item D `gate_bad 0`; Item G `7,557`, `0` inverted, `2` zero-width (`muslim 3962` + `darimi 968`), median width `0.109` (`0.1094`), p90 `0.172` (`0.1719`).
  - Non-blocking nit: line 317 notes goldens were run before the three fixes; now confirmed unchanged on final files in review 146.
- **`collaboration/decisions/133-muslim-records.md`:** every table/count verified exact (`5,539` chained, `4,733` scored, `p50/p90 0.302/0.530`, `1,493` multi, `10` `fused<single`, `601 > 0.1`, `0` lost vs A, `1,566 = 732+751+83`, `743` no anchor, `N 12 0.994->0.148`, `5` lower than A, `47/23` Muslim A2 flips, `28/500` Abu Dawud + `3/2,557` Tirmidhi Item G draws with `0` shared diffs, `5` non-Muslim A2 reason-only rows).
  - Non-blocking nit: `2a` ablation on `7edea45` measures **`+183` net** (`+185` gained, `-2` replaced `joined`, `0` `whole`; `182` direct `loose`) vs `184` stated (copied from review 145's `173+11` before subtracting replaced `joined`).

STATUS: DONE
