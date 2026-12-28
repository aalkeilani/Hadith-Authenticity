# Review 138 — Binder `e18` revised (Decision 130)

**Reviewed:** `claude/130-that-is-names` @ `9fef806` (base `247c9d8` / `claude/promote-e17`)
**Reviewer:** Antigravity
**Decision:** `collaboration/decisions/130-binder-e18-explained-names.md`
**Brief:** `collaboration/claude_inbox/round-138/BRIEF.md`
**Scratch:** `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev138` (no tracked file changed; no permission blocked any check)

## Verdict

**PROMOTE `e18` (revised) to `data/canonical/`.**

All three blocking defects from review 137 are fixed. Net scored units `+564` (`61,390 → 61,954`, exact `+612 / −48`). Whole-corpus audit of new D2 kunya+nisba extensions yields **`178` exact right gained vs `13` right lost (`13.7 : 1`; `208 : 13` incl. right abstentions/pointer rows; `243 : 14 = 17.4 : 1` across all new D2)**. Independent 80-hop reviewer samples hit **`89.8%` pop.-weighted exact row (`95.7%` right person / abstention, `0/80` right bindings lost)**. All hard gates hold or improve (`Tirmidhī ρ 0.285→0.288`, `AUC 0.706→0.709`, Dāraquṭnī `79/78/79`, ʿIlal `174/269`, blind A2 acceptance `0` regressions).

Non-blocking doc updates for the promotion PR (no rebuild needed):
- Add `tirmidhi #2202` to Decision 130 Costs as a 2nd wrong-loss unit alongside `nasai #2458` (`46/48` lost units are right losses; `2/48` wrong losses).
- Log backlog items: `9188 → 10589` (`3` Musnad hops, Abū Dāwūd al-Ḥafarī backbone `mem +1.066` → synthesis twin `mem −0.820`), index rows `7915` (`الرشك`) and `7615` (`الصغاني`), and `ahmad #16331` (`ابي وجزه:` colon after `وجزه`, `1` pre-existing split unchanged from `e17`).

---

## 1. Review 137 Findings & Rule E Census (BRIEF item 1)

**Staging parity:** `engine/fusion_v49e18.py` (`8F2B62828019A6AF`) == `e18b/fusion_v49e17.py` == `ilalg6E18b/fusion_v49e12.py` == `gateg6E18b/fusion_v49e11.py` byte-exact. Diff against `engine/fusion_v49e17.py` (`0C2C496A14781758`) adds only Rules D1, D2, and E; zero constants or rows edited.

1. **Finding 1 — Rank-5 `وهو` split (Rule E): FIXED.**
   - **Stopped splits:** `322` mentions (`211` unique): `317` `وهو`/`وهي` + `5` kunya-`و` (`ابو ورقبه بن مسقله`, `ابي وائل شقيق بن سلمه`, `ابي وائل بن سلمه`, `ابا وائل شقيق بن سلمه`, `ابو وكيع الجراح بن مليح`). All `322/322` were fake splits.
   - **Shifted split:** `1` (`tirmidhi #3237` `ابو عامر - وهو الخزاز - ويزيد بن ابراهيم` → `ابو عامر - وهو الخزاز - || يزيد بن ابراهيم`), fixed cleanly.
   - **Remaining `وهو`/`وهي` splits (`987` still-split mentions, `649` unique):** **`0` split on `وهو`/`وهي`** (`s2` starts with `هو`/`هي` = `0`). All `6` still-split mentions containing `وهو`/`وهي` split cleanly at the true second narrator (`ابو عامر - وهو الخزاز -`, `النعمان`, `الاوزاعي`, `سفيان`, `الحكم`, `وكيع`).
   - **True pairs stayed joined?** **`0` true pairs that `e17` split right stayed joined in `e18b`.** Only `3` stopped mentions hold two narrators with `وهو` on narrator 1 (`tirmidhi #3245` `ربيع وهو ابن صبيح وحماد بن سلمه`, `tirmidhi #3259` `جامع وهو ابن ابي راشد وعبد الملك بن اعين`, `nasai #4378` `الحسن - وهو ابن محمد بن اعين - وابو جعفر - يعني النفيلي -`); `e17` split all `3` wrong at `وهو`, and the second `و` already fails pre-existing Rank-5 `'بن'` guards.
   - **Joint mentions still split wrong?** On `ابي و...` (`15` unique, `18` total): `14/15` (`17/18`) are true `"my father and X"` pairs (`ابي وحفص بن غياث ووكيع`, `ابي ومحمد بن بشر`, `ابي ووكيع وابن بشر`, etc.). **`1` single-man mention still splits wrong:** `ahmad #16331` `ابي وجزه: رجل من بني سعد` (`:` defeats `(?:\s|$)` after `وجزه`; unchanged from `e17`, `fused 0.171` identical). Pre-existing non-`وهو` editorial splits (`~13` unique: `واسمه`, `وهذا لفظ`, `وحديث`, `وكانت`, `ام ولد`, `وساله`, `وقال`, `ونسبه`, `غير واحد`) unchanged from `e17`.
   - Fake above-best-single corroboration drops: Nasāʾī `283 → 84` (`−199`), Tirmidhī `150 → 132` (`−18`), Musnad `799 → 786` (`−13`).

2. **Finding 2 — D1 chain corruption: FIXED.**
   - Full `255/255` census across Six Books + Musnad (`196` join, `57` dash, `2` dash_skip):
     - `abudawud #72`: hawala preserved; both parallel chains recovered `[[9492, 5591, 9823, 9437], [5168, 1375, 9823, 9437]]` (`fused 0.371 → 0.557`; was `0.171` broken in first `e18`).
     - `muslim #80, #106, #108, #9`: `4/4` stray `)` fixed.
     - `bukhari #2509`, `muslim #232`, `muslim #17`: `3/3` two-verb `m[1]` fixed.
     - `ahmad #5664, #14534`: `2/2` double-dash garbles fixed via `dash_skip`.
     - Corpus-wide anomalies: `0/255` parens, `0/255` hawala, `0/255` multi-dash, `0/255` two-verb `m[1]`, `0/255` matn words.

3. **Finding 3 — D1/D2 dash-branch precision: FIXED.**
   - Of the `15` wrong dash-branch units cited in review 137 (`14` Bukhārī/Aḥmad + `muslim #136`), **`13/15` are fixed**: `10` exact right (`bukhari #6420→2893`, `#6486→3338`, `#6512→10343`; `muslim #136→10314` + `3574, 3491`; `ahmad #11575→9394`, `#15536→5193`, `#15570→5198`, `#19731→3533`, `#19739→1896`, `#27115→651`) + `3` clean `∅` right abstentions (`bukhari #1339, #6463`; `ahmad #25245`). Only `2/15` remain wrong (`ahmad #17558→10338`, `#19507→3623` brother).

---

## 2. Whole-Corpus Audit of Extended D2: Kunyas, Nisbas, Nasab-Bearing (BRIEF item 2)

Scanned all `3,292` units with any D2 match (`3,645` mentions across Six Books + Musnad; `0` in Item 6): `2,907` original `old_bn` + `737` non-kin new D2 + `1` `kin_skip`. Audited **all `222` unique changed transitions (`325` direct hops)** on the same extracted chain (`e17 → e18b`) against Tahdhīb headers:

| New D2 slice | Mentions | Changed hops | Exact right gained | Right abstention (`→∅`) | Right person (ptr/frag) | Twin downgrade | Wrong→wrong / `∅→w` | **Right binding lost** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `new_kunya` | 24 | 12 | 11 | 0 | 0 | 0 | 1 | **0** |
| `new_kunya_nasab` | 50 | 20 | 12 | 0 | 1 (`6554`) | 3 (`9188→10589`) | 4 | **0** |
| `new_nisba_al` | 385 | 170 | 120 | 26 | 1 (`6995`) | 0 | 15 | **8** |
| `new_nisba_al_nasab` | 139 | 55 | 35 | 1 | 1 (`8221`) | 0 | 13 | **5** |
| **Kunyas + Nisbas total** | **598** | **257** | **178** | **27** | **3** | **3** | **33** | **13** |
| `new_bn_with_nasab` | 134 | 63 | 60 | 0 | 0 | 0 | 2 | **1** (`nasai #2458`) |
| `ibn_amm` | 5 | 5 | 5 | 0 | 0 | 0 | 0 | **0** |
| **All new D2 direct** | **737** | **325** | **243** | **27** | **3** | **3** | **35** | **14** |

- **Gain-to-loss ratio:**
  - Kunyas + Nisbas: **`178 : 13` (`13.7 : 1`)** exact right gained vs right lost (**`208 : 13 = 16.0 : 1`** incl. right abstentions and pointer/addendum rows).
  - All new D2 direct: **`243 : 14` (`17.4 : 1`)** exact right (**`273 : 14 = 19.5 : 1`** incl. abstentions/pointer).
- **Exact inventory of all `14` direct right losses (+ `3` twin downgrades):**
  1. `4754 → 7610` (`5` hops, `محمد بن ادريس - يعني الشافعي -`): al-Shāfiʿī pulled to index row `7610`.
  2. `2072 → 8818` (`5` hops, `سعيد - يعني/هو المقبري -`): Saʿīd al-Maqburī pulled to brother Saʿd (`mem +0.626 → −1.540`).
  3. `4276 → 4297` (`3` hops, `عمران - يعني القطان -`): ʿImrān al-Qaṭṭān pulled to pointer row `4297`.
  4. `9592 → 1937` (`1` hop, `nasai #2458`): Hārūn b. Zayd pulled to father Zayd.
  5. Twin downgrade (same person): `9188 → 10589` (`3` Musnad hops, `عمر بن سعد - وهو ابو داود الحفري -`, backbone `mem +1.066` → synthesis twin `mem −0.820`).
- **Non-D2 cascades on chains with new-D2 mentions (`98` hops):** strongly net positive (e.g., `ابي الزناد 5949→2847` ×11, `الاعرج 6383→9128` ×10, `ابيه`/`جده ∅→father` ×10, `المقدمي 161→9348` ×2, `حميد 7377→1419` ×2) against `5` cascade right losses (`nasai #2458 ابي 1937→∅`, `ahmad #19994 سفيان 8883→8880` after Shāfiʿī→`7610`, `ahmad #10848 عبد الرحمن بن عمرو 9760→9763`, `ahmad #12516 سليمان بن داود 8913→8916`, `ahmad #5114 ابن ثوبان 3264→793`).
- **Full-corpus UID-delta scan (`e17 → e18b`):** confirms no other major hidden right-binding loss beyond those above, the `7` `6632 → 11002` Musnad hops (from rev137, logged), and `muslim #3` `8670 → 3361` (logged). Major positive cascades include `6210 → 6211` (`+6` Muslim, fixing Egyptian al-Ghāfiqī to Muslim's shaykh Yaḥyā b. Ayyūb al-Maqābirī).

---

## 3. Own Reviewer Samples (BRIEF item 3)

Ran `smp_that.py fusion_e17_final.py fusion_v49e17.py` read-only (`python -B`) with independent seeds `13891` (`six`, pool `1,678` new bindings across `1,378` units) and `13892` (`rest`, pool `878` new bindings across `634` units, all Musnad). Verified every hop against full Tahdhīb rows and raw unit text.

| Sample (seed) | Pool | `n` | Exact row right | Right person / abstention | Wrong person / index row | Unsure | Right bindings lost |
|---|---:|---:|---:|---:|---:|---:|---:|
| Six Books (`13891`) | 1,678 | 40 | **38/40 (95.0%)** | **40/40 (100%)** (`+1` `440` split tail, `+1` `nasai #5648→∅`) | **0/40 (0.0%)** | 0 | **0** |
| Musnad (`13892`) | 878 | 40 | **32/40 (80.0%)** | **35/40 (87.5%)** (`+3` clean `∅` abstentions) | **5/40 (12.5%)** | 0 | **0** |
| **Combined** | **2,556** | **80** | **70/80 (87.5%)** | **75/80 (93.8%)** | **5/80 (6.3%)** | **0** | **0** |
| **Pop.-weighted** | **2,556** | **80** | **89.8%** | **95.7%** | **4.3%** | **0.0%** | **0.0%** |

**Sample notes:**
- **Six Books (`13891`):** `38/40` exact row (incl. `S15 muslim #100` `محمد بن عباد 5118→10735` synthesis twin of `9388`; `37/40` excl. twin), `+1` `S12 abudawud #3205` `440` split tail of `439`, `+1` `S22 nasai #5648` `اسحاق - يعني الازرق - 259→∅` right abstention. `S29 nasai #3892` `محمد 5163→9456` verified right via `5100`'s graph teachers (`9456` al-Firyābī attested; `5163` not).
- **Musnad (`13892`):** `3` right abstentions (`R27 ahmad #19724` `يزيد الاعرج - → ∅`, `R33 ahmad #5416` `حبيب - يعني المعلم - 516→∅`, `R40 ahmad #5112` `مرثد - يعني ابن عامر الهنائي - 1659→∅`). All `5` wrong hops are `∅/wrong → wrong` (`0` right lost): `R06 ahmad #12353` (`1496→4860`), `R16 ahmad #123` (`∅→7915` `الرشك` index row), `R17 ahmad #859` (`2808→6676` father of ʿAbd al-Ḥamīd al-Farrāʾ), `R23 ahmad #25518` (`9437→5168` instead of al-Ṭanāfisī), `R34 ahmad #7533` (`3635→3199` instead of ʿAbd al-Aʿlā al-Sāmī).

---

## 4. Figures, Parity & Acceptance Goldens (BRIEF item 4)

Verified `e16g6Y` matches `data/canonical/` byte-exact (`5/5` outputs checked) and all `7` staged canonical inputs in `e18b` match `data/canonical/MANIFEST.md` byte-exact. Verified unit-index alignment on Bukhārī (`+2` newly extracted units: `#1642, #4001`) and Muslim (`+2`: `#8, #9`); `count_units.py` introduces `0` misalignment errors.

| Metric | Decision 130 | Independently verified | Status |
|---|---|---|---|
| Scored units (11 books) | `61,390 → 61,954 (+612 / −48)` | Exact on every book (Buk `+10/−3`, Mus `+318/−1`, AD `+179/−3`, Tir `+3/−1`, Nas `+40/−12`, IM `+5/−0`, Musnad `+57/−28`, Item 6 `+0/−0`) | **Exact** |
| Changed units / Bukhārī 308 | `2,000` / `8834, 4804, 8788, 9269, 8826` | Exact (`71+600+308+40+343+10+628 = 2,000`; Bukhārī 308 `fused 0.199 → 0.254`) | **Exact** |
| Unbound hops & above best single | All 7 books in table | Exact on all 7 books (`Nasāʾī 283→84`, `Tirmidhī 150→132`, etc.) | **Exact** |
| Dāraquṭnī (`dqg6E18b`) | `79 / 78 / 79` of `92` | Exact (`24/25+55/67`, `23/25+55/67`, `23/25+56/67`); also **re-ran with `e18b`'s refreshed `six_books_fused_v67` + `musnad_ahmad_scored_v10` as `peer_tab`: identical `79 / 78 / 79`** | **Exact** |
| ʿIlal bound / Mode A / Mode B | `174/269`; `38 / 73 / 52`; `51/88` | Exact (`ilal_bound_ent4.jsonl` SHA `C3DB8C03B2EF3D4E` byte-exact vs `e17`; Mode A with refreshed `peer_tab` rises `38 → 39 / 73 / 52`) | **Exact** |
| Binder golden (`gateg6E18b`) | `48/50` (`fail 23, 47`) | Exact (note `gateg6E18b` keeps frozen `e10` staging so `e10` locates all `50` chains; `0/50` golden mentions contain `هو`/`يعني`) | **Exact** |
| Tirmidhī blind | `0.288 / 0.709 (n 2,233)` | Exact (`ρ_fused 0.2882`, `ρ_single 0.2863`, `AUC 0.709`, strictly monotonic `0..5`) | **Exact** |
| A2 dev & labels | `50/60, 46/47`; `72,881→72,893` | Exact (`a2dev.log` fresh Dec 27; `MARFU_MUSNAD 47398→47428`, `UNRESOLVED 21697→21675`, `MAQTU +3`, `MAWQUF +1`) | **Exact** |
| Clusters / fused / neg | `5,146 / 4,342 / 3` | Exact (`mean_gain 0.0996 → 0.1001`, Muttafaq `240` median `0.49`; 3rd neg cluster `#46032` `best 0.413 → fused 0.279` is a benign cluster-fuser bottleneck `7408` after Rule E removed fake multi-chain inflation on `nasai #4327, #4329`) | **Exact** |
| Item D / Item G | — | Item D `61,954` rows, `gate_bad 0`; Item G `7,497` rows, `|S50−fused|` med `0.0151`, width med `0.110`, Tirmidhī AUC `0.709` | **Clean** |

**Blind A2 acceptance (`golden/golden_a2_labels.jsonl`, reviewer-run, aggregate counts only):**
- `e17` canonical: `matched 83/91 | exact 59/83 | decided 55/56 | headline (MARFU_MUSNAD+MARFU_HUKMAN, decided) 40/40 | +mursal 42/43`.
- `e18b` (`SCRATCH/e18b/a2_labels_v5.jsonl`): `matched 83/91 | exact 59/83 | decided 55/56 | headline 40/40 | +mursal 42/43`.
- Diff `e17 → e18b`: **`0` shifts, `0` wins, `0` regressions**.

---

## 5. Audit of All 48 Lost Units (BRIEF item 5)

Audited all `48/48` lost scored units individually (`21` retained from review 137 after `ibn_amm` recovered `bukhari #3399, #4609` + `27` new in `e18b`): **`46/48` right losses, `2/48` wrong losses.**

- **21 retained from review 137 (`bukhari #5143`, `muslim #10`, `nasai #3863, #4392`, and `17` Musnad units):** all `21/21` already verified right losses in review 137.
- **25 of 27 new lost units are RIGHT LOSSES:**
  - `bukhari #1339, #6463` (`2`): `e17` silently dropped `هلال، هو: الوزان` and `اسحاق، هو: الازرق`; `e18b` restores the missing slots as `∅`.
  - `abudawud #1789, #1980, #2810` (`3`), `ahmad #5416, #5983, #6963, #8300, #14279, #17130, #18974, #20162, #21465` (`9`): `e17` bound bogus `516 أسي` on `حبيب/حسين - يعني المعلم -` and `يعقوب - يعني الاسكندراني -` → `∅`.
  - `nasai #1240, #2450, #4705, #5017` (`4`): `e17` bound bogus `1786` (+ fake Rule-E splits) on `مفضل - وهو ابن مهلهل -`, `حسين - وهو ابن واقد -`, `حسين - وهو المعلم -` → `∅`.
  - `nasai #1876, #3637, #5648` (`3`): `e17` bound bogus `259` or `441` on `اسحاق - وهو/يعني الازرق -` → `∅`.
  - `nasai #2783` (`1`): `e17` scored only via fake Rule-E split `3164` (`ابن وهب`, wrong for `قاسم - وهو ابن يزيد -`) → `∅`.
  - `nasai #5136` (`1`): `e17` bound `ابا عشانه - هو المعافري -` to wrong `2687` (`عامر بن يحيى المعافري`, not `8705` `حي بن يؤمن أبو عشانة المعافري`) → `∅`.
  - `ahmad #9916` (`1`): `e17` bound `عباس - يعني الجريري -` to wrong `2737` (`عباس بن رزمة`) → `∅`.
  - `ahmad #13058` (`1`): `e17` bound `المعلي بن جابر - يعني اللقيطي -` to wrong `2611` (`طلحة بن عبيد الله بن كريز`) → `∅` (while fixing `عبد الواحد الحداد` `5764→3125`).
- **2 of 48 lost units are WRONG LOSSES (real right binding + score lost):**
  1. **`nasai #2458`** (`هارون بن زيد بن يزيد - يعني ابن ابي الزرقاء -`): `9592 → 1937` (his father), dropping `ابي → ∅` (reported in Decision 130 Costs).
  2. **`tirmidhi #2202`** (`عيسي وهو ابن عبد الرحمن بن ابي ليلي`): `e17` accidentally bound right `9276` via the fake Rank-5 `وهو` split `هو ابن عبد الرحمن بن ابي ليلي`; Rule E stopped the fake split, and D2 does not match bare `وهو` without dashes/parens, leaving `∅` (missed in Decision 130 Costs; log on promotion).

STATUS: DONE
