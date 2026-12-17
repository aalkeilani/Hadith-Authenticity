# Review — Round 128 (`e15`/`e16` `أبيها` Fix, Decision 127 Section G, Decision 125 `b0_sigs`/`b0_pairs2` + Blind Re-Read)

- **Reviewer:** Antigravity (design judge and second reader)
- **Branch / Commit:** `claude/eager-archimedes-ybwww8` @ `c44c8cb`

---

## 0. Blind Re-Read of `b0_tau2_blind.txt` (60 Pairs — Recorded Before Opening Any Other Round-128 / Decision-125 File)

Format: `id verdict [PARSE] [TERM] [DUP] note` (strictly per rubric in `collaboration/claude_inbox/round-128/b0_tau2/b0_tau2_blind.txt`; `PARSE = N` applied as ruled).

```text
#158 N PARSE TERM B (ahmad 5757) is Abu Hurayra's Khayf Bani Kinana hadith with Ibn 'Umar's travel-prayer tail spliced in
#195 Y TERM same 'ما أتاك من هذا المال وأنت غير مشرف ولا سائل فخذه' hadith; nasai 2607 is 'Abd Allah b. al-Sa'di narrating from 'Umar (9186)
#51 Y same 'من لقي الله / مات يشرك بالله دخل النار ... لا يشرك دخل الجنة' saying
#66 N different hadiths: wife spending from husband's earnings (A) vs li'an + Qur'an 24:6-9 (B)
#80 N different refuge du'as sharing 2 formulas: Anas's 8-item 'العجز والكسل والجبن والبخل والهرم' (A) vs 4-item tashahhud du'a with Hellfire/Dajjal (B)
#145 Y TERM same 'لا نذر في غضب وكفارته كفارة يمين'; B explicitly cites 'فقال عمران: سمعت رسول الله' (4274), bound to link 1030
#177 Y same Friday Fajr recitation practice (al-Sajda and al-Insan)
#16 Y same tashahhud wording hadith (Ibn 'Umar vs Ibn Mas'ud)
#81 Y verbatim 'خير الناس قرني ثم الذين يلونهم ... تسبق أيمانهم شهاداتهم' hadith
#30 N different hadiths: repeating speech 3 times (A) vs Hudaybiyya sacrifice/shaving with Umm Salama (B)
#85 Y same 'من لقي الله لا يشرك به شيئا دخل الجنة' saying (B adds blood clause)
#23 N PARSE B's primary hadith is shortening prayer at Dhu al-Hulayfa, with a merged camel-zakat schedule tail (also distinct from A's 4-item zakat saying)
#189 Y verbatim 'لا تحل الصدقة لغني ولا لذي مرة سوي' hadith
#54 N different hadiths: teaching Abu Mahdhura the adhan (A) vs dawn raid sparing village upon hearing adhan (B)
#138 Y same angels at mosque doors on Friday recording attendees until imam comes out
#77 N different signs of the Hour: boasting in mosques (A) vs sun rising from west (B)
#50 N different hadiths: 4 best words of dhikr (A) vs salat al-tasbih taught to al-'Abbas (B)
#95 N different rulings sharing 3 grooming nouns: acts of fitra (A) vs 40-night time limit (B)
#29 Y same charity from good earnings reared by Allah like a foal until mountain-sized
#57 Y same 'لا عمرى ولا رقبى' hadith (A's 840 is e16 misbind for Jabir b. 'Abd Allah 8647, still distinct from Ibn 'Umar 3482)
#121 Y same ibrad hadith ('شدة الحر من فيح جهنم فأبردوا بالصلاة')
#33 N different hadiths: wudu after hadath (A) vs forbidding speech in prayer (B) + merged rain-prayer tail; share only homonym 'أحدث'
#61 Y same 'لتتبعن سنن من قبلكم ... جحر ضب ... اليهود والنصارى' hadith
#26 N different hadiths: palm-tree riddle (A) vs three virtues of 'Ali told to Mu'awiya (B); share only 'لأن تكون ... أحب إلي من'
#160 Y same core 'من مات لا يشرك بالله شيئا دخل الجنة' saying (B adds 'وإن زنى وإن سرق')
#127 Y same 'إذا حدثتم عن رسول الله حديثا فظنوا برسول الله أهيأه وأهداه وأتقاه' saying (A misbound 2976 for Ibn Mas'ud 9114, distinct from 'Ali 3954)
#5 N different hadiths: Sa'd entering as man of Paradise (A; still has trailing 'ذكر الآي' heading) vs 'Umar's Saqifa sermon (B)
#170 Y verbatim eating and drinking with right hand because Satan uses left
#182 Y same ibrad hadith ('شدة الحر من فيح جهنم فأبردوا')
#31 N different hadiths: accepting gifts from Kisra/Qaysar/kings (A) vs 'Umar's ila' incident (B)
#172 Y verbatim 'إذا هلك كسرى فلا كسرى بعده وإذا هلك قيصر...' hadith
#197 Y TERM verbatim 'من أفضل أيامكم يوم الجمعة ... وقد أرمت ... حرم على الأرض أجساد الأنبياء'; uniquely Aws b. Aws (586), B (nasai 1101) misbound 6745
#149 Y verbatim 'لو تعلمون ما أعلم لضحكتم قليلا ولبكيتم كثيرا' hadith
#116 N PARSE A is two-sandals lightest-punishment saying; B is Abu Talib in shallow fire + unstripped Muslim heading 'باب أهون أهل النار عذابا' supplying 3 of 6 shared stems
#25 N conflicting reports on raf' al-yadayn in prayer: opening takbir only (A) vs opening + before/after ruku' (B)
#22 Y same Khaybar prohibition of domestic donkey meat (matches B's primary hadith, ignoring B's merged ruqya tail)
#196 Y TERM same 'من يجر ثوبه من الخيلاء لا ينظر الله إليه'; B's primary opening text says 'قال نافع' (Ibn 'Umar 3482), misbound 9106 from trailing merged hadith
#157 Y TERM same tashahhud wording; both nasai 1164 (3482, tashahhud al-salah + al-haja) and ahmad 3562 (2868, Musnad Ibn Mas'ud 'عن عبد الله') are Ibn Mas'ud (9114)
#48 N PARSE A is Hasan/Husayn masters of youth of Paradise; B (ibn_hibban 7672) is riba al-fadl with corrupted merged page tail
#124 Y TERM same 'إذا كان رمضان فتحت أبواب الجنة/الرحمة وغلقت أبواب جهنم وسلسلت الشياطين'; B (ibn_hibban 3469) explicitly notes 'أنس بن أبي أنس والد مالك' (Tabi'i narrating from Abu Hurayra 7302), misbound 574
#99 Y same 'Umrat al-Qada' event (A is 'Ali/Ja'far/Zayd hopping episode; B is al-Bara's full treaty/'Umrat al-Qada' narrative continuing into same episode)
#134 Y same 'الرؤيا ... جزء من ستة وأربعين جزءا من النبوة' hadith
#103 N different hadiths: following the imam (A) vs reciting aloud in eclipse prayer (B); share only standard 'سمع الله لمن حمده ربنا ولك الحمد'
#65 N different signs of the Hour: Hajj ceasing (A) vs Allah's name no longer spoken (B); both also retain trailing '"١". [٣: ٦٩]'
#89 Y same opening prayer recitation with al-Fatiha (A is part of B's prayer description)
#106 Y verbatim catching 1 sajda of Fajr before sunrise or 'Asr before sunset
#162 Y same 'كنت أمرتكم أن تحرقوا فلانا وفلانا ... لا يعذب بالنار إلا الله' (matches B's primary opening hadith before B's merged Hunayn tail)
#167 Y same reciting al-A'la and al-Ghashiya in Friday/Eid prayers
#107 N A is marfu' prophetic saying on not reselling food before taking possession; B is 'Umar's caliphal ruling on Hakim b. Hizam (distinct mawquf event)
#185 Y verbatim catching 1 rak'a of 'Asr before sunset or Fajr before sunrise
#108 Y verbatim 'من قال لأخيه يا كافر فقد باء بها أحدهما' hadith
#21 Y same Eid al-Fitr practice of eating before going out to prayer (B is part of A)
#94 Y same angels guarding Madina from Dajjal and plague
#63 N PARSE A is Prophet loving Surat al-A'la; B is fighting the Turks with mid-sentence OCR splice citing 'سبح اسم ربك الأعلى'
#171 Y TERM verbatim 'إذا أقيمت الصلاة فلا صلاة إلا المكتوبة'; ahmad 10874 sits inside Musnad Abi Hurayra (7302), misbound 9717
#58 Y same Eid prayer before khutba without adhan or iqama (A is part of B)
#105 Y same forbidden prayer times after Fajr and 'Asr (A is part of 'Amr b. 'Abasa's long conversion/prayer-times hadith in B beyond cutoff)
#36 Y same 3-clause 'باعد بيني وبين خطاياي / الثوب الأبيض من الدنس / الماء والثلج والبرد' supplication (A is contained verbatim inside B)
#137 N PARSE both A and B are Shaykh Shu'ayb al-Arna'ut's Musnad Ahmad volume-end statistical notes ('ستأتي إحصائية الأحاديث...'), missed by b0_sigs
#136 Y same woman not traveling 3 days without mahram (A is part of B's 4-prohibition hadith)
```


---

## Summary Verdicts (commit `c44c8cb`)

| Item | Scope | Verdict |
|---|---|---|
| **(1) Decision 126 G5 (`«أبيها»` fix)** | `mk_e15.py` group H, regenerated `fusion_v49e15.py` / `fusion_v49e16.py`, `rescore_e15` / `rescore_e16` + `MANIFEST.md` + `abiha_fix_logs` | **ACCEPT** |
| **(2) Decision 127 Section G** | Recorded ruling summary + corrected `2835` reading (`chk2835.py`) | **ACCEPT** |
| **(3) Decision 125 last section (`b0_sigs.py` + `b0_pairs2.py`)** | Q7–Q9 implementation, cuts, `b0_cutctx.txt`, pair counts | **CHANGES** (`b0_pairs2.py` **ACCEPT**; `engine/b0_sigs.py` **CHANGES** for Findings 1–4 before production B0) |

---

## 1. Decision 126 Section G5 — `«أبيها»` Fix (`ACCEPT`)

- **Diff verified (`41d9aa5..c44c8cb`):** `collaboration/claude_inbox/round-126/mk_e15.py:435-442` moves `'ابيها'` from `KIN_FATHER` to `KIN_OTHER`; `KIN_FATHER` returns to e14's 3-token set; zero new constants.
- **Byte-exact binder regeneration (README commands in scratch):**
  - `engine/fusion_v49e15.py`: committed `9271CF975F4CF620` == regenerated `9271CF975F4CF620` == expected `9271CF975F4CF620`.
  - `engine/fusion_v49e16.py`: committed `14019517E7940EFF` == regenerated `14019517E7940EFF` == expected `14019517E7940EFF`.
- **Local `MANIFEST.md` checks:**
  - `data/artifacts/rescore_e15/MANIFEST.md`: **`12/12`** exact byte-size + SHA-256 matches.
  - `data/artifacts/rescore_e16/MANIFEST.md`: **`12/12`** exact byte-size + SHA-256 matches.
- **Exact corpus delta verified (`3` chains in `2` units, `3954 -> None`):**
  - `ibnmajah ١٦٠٠`: `[[3537, 6123, 6016, None, 8434, None]]` (both `e15` & `e16`).
  - `ibn_khuzayma seq 3683 (num 2468)`: `[[4978, 6123, 8880, 5509, 6481, 8434, None], [4978, 3426, 8880, 5509, 6481, 8434, None]]` (both `e15` & `e16`).
  - `ahmad`: `0` chain changes.
- **Gate & downstream reproduction vs round-127 H logs:**
  - Byte-identical logs (both `e15` & `e16`): `gate15f`/`gate16f` (`47/50`, same fails `23 37 47`), `ilal15f_bind`/`ilal16f_bind` (`169` fully bound; `ilal_bound_ent4.jsonl` SHAs unchanged `892FCBF6F4EA4151` / `683D5E036AD50F59`), `dq15f`/`dq16f` Dāraquṭnī (`77/77/78`), `dq15f_modes`/`dq16f_modes`, `a2dev`.
  - `tv_v65f`/`tv_v66f` (Tirmidhī blind): identical except filename header (`v65h->v65f`, `v66h->v66f`); `e15` `ρ=0.264, AUC=0.686`, `e16` `ρ=0.272, AUC=0.693`.
  - Downstream counts match Decision 126 G5 table to the digit: A2 `MARFU_MUSNAD -2 / UNRESOLVED +2` (`e15 46,721->46,719`, `e16 46,597->46,595`), clusters `+1` (`e15 5,096->5,097`, `e16 5,083->5,084`), `itemD ibn_khuzayma -1` (`2,441->2,440`), `Item G` seeded redraw on `ibn_khuzayma` only (`NaN 0`, `inverted 0`).
- **Owned blind A2 acceptance (`golden/golden_a2_labels.jsonl`, `91` units):**
  - `canonical (e14)`: exact `64/91`, decided `52/53`, scored & decided `48/49`.
  - `rescore_e15` (`a2_labels_v3.jsonl`): exact **`64/91`**, decided **`52/53`**, scored & decided **`48/49`** (unchanged from review 127).
  - `rescore_e16` (`a2_labels_v4.jsonl`): exact **`63/91`**, decided **`51/52`**, scored & decided **`47/48`** (unchanged from review 127).
  - Both `rescore_e15` and `rescore_e16` clear all conditions of review 127 for PR #2 promotion after PR #1 merges.

---

## 2. Decision 127 Section G — Ruling & `2835` Correction (`ACCEPT`)

- **Ruling record:** `collaboration/decisions/127-binder-e16-prune-rescue.md:169-183` faithfully records review 127 `F1 (a)`, `F2` (sequence + exact `g5` scope), `F3`, `Finding 1`, `Finding 2`, and the owned A2 acceptance counts.
- **Independent reproduction of `chk2835.py` across all 11 books (`rescore_e15` vs `rescore_e16`):**
  - `rescore_e15`: `(2835, 5837) = 0`, `(2573, 9225) = 0`, `(2573, 5832) = 0` (`all 2835 = 9`, `all 2573 = 39`).
  - `rescore_e16`: **`(2835, 5837) = 42`**, **`(2573, 9225) = 65`**, **`(2573, 5832) = 31`** (`all 2835 = 51`, `all 2573 = 142`; remaining `2835` callers: `218` x8, `1546` x1; remaining top `2573` callers: `8993` x32, `8601` x5, `8880` x3).
  - `tahdhib_merged_v49ksc.jsonl` headers verified: `5837` = Nāfiʿ mawlā Ibn ʿUmar (right), `5832` = Nāfiʿ b. ʿUmar al-Jumaḥī (wrong), `9225` = Abū Isḥāq al-Sabīʿī, `2835` = ʿAbd Allāh b. Ḥunayn, `2573` = ʿAbd Allāh Abū Mūsā al-Hamadānī.
  - Section E correction stands; reinforces `g5`'s `مولاه` rule (`round-127/g5_probe_mawla.md`).

---

## 3. Decision 125 Last Section — `b0_sigs.py` & `b0_pairs2.py` (`CHANGES`)

### Reproduction & Compliance Check
- **Byte-exact scratch reproduction** of `engine/b0_sigs.py` + `engine/b0_pairs2.py` on `rescore_e16`:
  - `b0_units_v1.jsonl`: `52,002,814` bytes, SHA `0E0F6F69F4063C29` == README (`0E0F6F69F4063C29`).
  - `b0_sigs_stats.json`: `C7CE086FCC6351B0` == repo.
  - `b0_pairs2_counts.json`: `5E7B004C367CF56B` == repo (`40,554` eligible units, `106,078` pairs at `c >= 0.5`, `12,835` prefix-capped).
  - `b0_tau2_sample.jsonl`: `D99A8FF591B647A5` == repo (`200` pairs, seed `1271`).
  - `b0_tau2_blind.txt`: `CC5E5851C1C7AD8F` == repo (`60` pairs, seed `12710`).
- **Q7–Q9 implementation:** all 4 Q7 cuts + all 3 review-127 additions + Muslim `' - وحدثنا'` sub-isnad cut + fixed heading-word list in `khuzayma_bab` implemented. All `64/64` sampled cut points in `b0_cutctx.txt` verified clean (zero matn clipped).
- **`engine/b0_pairs2.py`: ACCEPT.** Matcher unchanged from `b0_pairs.py`, deterministic, fresh seeds (`1271`, `12710`), rubric verbatim encodes Q7 `PARSE = N` and Q9 two-part bar.

### Findings on `engine/b0_sigs.py` (Full-Corpus Scan of `76,145` Units + 60-Pair Blind Read)

1. **`🔴 bug` `engine/b0_sigs.py:55` — `REF` regex misses spaces around colon in Ibn Ḥibbān.**
   - Code: `REF = re.compile(r'\[[٠-٩\d]+:[٠-٩\d]+\]')`.
   - Measured on rebuilt `b0_units_v1.jsonl`: `REF` caught `1,272` units, **missed `2,827` references across `2,685` Ibn Ḥibbān units (`68%` of all `[n: n]` refs in Ibn Ḥibbān)** because Ibn Ḥibbān formats `[٣: ٦٩]` with a space after `:`. Appears on `14` sides in `b0_tau2_sample.jsonl` (`#5, #10, #17, #45, #65` x2, `#81, #100, #109, #114`, etc.).
   - Fix: `REF = re.compile(r'\[[٠-٩\d]+\s*:\s*[٠-٩\d]+\]')`.

2. **`🔴 bug` `engine/b0_sigs.py:97-98` — `clean()` runs after `matn_of_v2(body)`, letting `FRAME_RE` jump past mid-unit boundary markers into spliced hadiths.**
   - Code: `m0 = cs.matn_of_v2(body); m, cuts = clean(book, m0)`. When a unit's own matn lacks a `FRAME_RE` phrase (e.g. `كان النبي ﷺ إذا أهوى` in `nasai ١١٠١`), `matn_of_v2` scans right over a volume/chapter/merged-unit boundary into the spliced next hadith, discarding the boundary marker so `clean()` never sees it.
   - Measured across all `76,145` units (units where `matn_of_v2` starts *after* the marker):
     - Six Books `#####` volume markers: **`542` jumped units** (`bukhari 158`, `abudawud 128`, `nasai 95`, `tirmidhi 93`, `ibnmajah 49`, `muslim 19`). Directly caused **`#197` (`nasai ١١٠١`, `c = 1.000`)**, where Shamela spliced `########## الجزء 3 ##########` (Aws b. Aws's Friday hadith) inside Abū Ḥumayd al-Sāʿidī's prayer hadith (`6745`).
     - Six Books `N - باب` chapter headers: **`179` jumped units** (`bukhari 151`, `abudawud 12`, `nasai 8`, `muslim 3`, `tirmidhi 3`, `ibnmajah 2`).
     - Musnad `° \d+ -` merged numbered hadiths: **`47 / 64` jumped units**. Directly caused **`#171` (`ahmad 10874`, `c = 1.000`)**, splicing `° 14322` onto `ahmad 10874`.
   - Fix: cut unambiguous boundaries (`#####`, `° \d+ -` in `ahmad`, and `N - باب` when preceded by non-header body text) from raw `body` **before** calling `cs.matn_of_v2(body)`. Verify zero real-matn loss with `b0_cutctx.py`. (Do *not* blindly cut `\n{4,}` in `ahmad`: `9,341` Musnad units contain `\n{4,}`, including genuine mid-isnad page breaks like `ahmad 1`, though `\n{4,}` page splices remain a separate parser/dump artifact visible in `70` sides of `b0_tau2_sample.jsonl` — e.g. `#196` `ahmad 3430`, `#158` `ahmad 5757`, `#23` `ahmad 207`.)

3. **`🟡 risk` `engine/b0_sigs.py:47-50` — Muslim unnumbered trailing `باب` headings not cut.**
   - `khuzayma_bab` is limited to `('ibn_khuzayma',)` and `chapter` requires leading digits.
   - Measured on `b0_units_v1.jsonl`: **`493` hits across `490` Muslim units** matching `(?<=[.:»"\n])\s*باب\s` (top next words: `بيان 45`, `استحباب 41`, `في 33`, `فضل 28`, `جواز 26`, `ما 24`, `تحريم 15`, `وجوب 13`). Appears on `5` sides in `b0_tau2_sample.jsonl` (`#8, #11, #106, #116, #120`), directly causing `N PARSE` on `#116` (`[0.7, 0.8)`) and `#11` (`[0.5, 0.6)`).
   - Door false-positive check: inspected all `18/18` hits containing door-related words (`الجنة/النار/المسجد/الصلاة/...`) after `[.:»"]` in Muslim — **`0/18` real doors**, `18/18` genuine chapter titles.
   - Fix: add Muslim unnumbered `باب` cut after sentence punctuation (`(?<=[.:»"\n])\s*باب\s`, checked via `b0_cutctx.py`).

4. **`🟡 risk` `engine/b0_sigs.py:39, 43-44` — Smaller apparatus misses.**
   - **Musnad Aḥmad Shuʿayb al-Arnaʾūṭ volume-end statistical notes (`ستأتي إحصائية الأحاديث…`):** `3` units (`ahmad 5583, 9231, 14581`), directly producing **`#137` (`[0.8, 0.9)`, `c = 0.833`, `N PARSE`)**! Fix: cut `ستاتي احصائيه|احصائيه الاحاديث` (to end; empties the 3 non-hadith notes).
   - **Ibn Ḥibbān `heading_dhikr` (`L44`):** lists definite `الاباحه|الاستحباب|الامر` but misses their indefinite forms (`اباحه 107`, `استحباب 60`, `امر 13`) plus `ايجاب 55`, `تفضل 41`, `جواز 27`, `تحريم 12`, `الاي` (`#5`) — `300+` surviving headings. Fix: allow optional `ال` on those stems + add `ايجاب|تفضل|جواز|تحريم|الاي`.
   - **`🔵 nit`:** Bukhārī riwāya apparatus (`اليونيني|كشميهني|المستملي|الحموي|ابو ذر`: `52` units, `#3`); `علق الالباني|علق الاعظمي` (`2` surviving units in `ibn_khuzayma`).

---

## 4. Pre-Registered 60-Pair Blind Readout (Antigravity) & Q9 Signal

Scored locked Section 0 verdicts (`n = 60`, `12/bin`, rubric `PARSE = N`, `? = N`) against `b0_tau2_sample.jsonl` and `b0_pairs2_counts.json` (Claude's 200-pair verdicts not yet finalized/committed; paired comparison runs once `b0_tau2_verdicts.txt` lands):

| bin | `n` | `Y` | `N` | `?` | `PARSE` | `Y+TERM` | `Y_CC` | matcher prec | CC prec | bin pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `[0.5, 0.6)` | 12 | 5 | 7 | 0 | 1 | 0 | 5 | 0.417 | 0.417 | 55,614 |
| `[0.6, 0.7)` | 12 | 4 | 8 | 0 | 2 | 0 | 4 | 0.333 | 0.333 | 24,105 |
| `[0.7, 0.8)` | 12 | 8 | 4 | 0 | 1 | 0 | 8 | 0.667 | 0.667 | 11,318 |
| `[0.8, 0.9)` | 12 | 10 | 2 | 0 | 2 | 3 | 7 | 0.833 | 0.583 | 9,415 |
| `[0.9, 1.0]` | 12 | 12 | 0 | 0 | 0 | 4 | 8 | **1.000** | **0.667** | 5,626 |

**Pair-count-weighted cumulative precision (Antigravity 60-pair blind):**
- `τ >= 0.5` (`106,078` pairs): matcher `0.492` | CC `0.452` | `PARSE 0.105` | `Y+TERM 0.040`
- `τ >= 0.6` (`50,464` pairs): matcher `0.576` | CC `0.492` | `PARSE 0.129` | `Y+TERM 0.084`
- `τ >= 0.7` (`26,359` pairs): matcher `0.797` | CC `0.637` | `PARSE 0.095` | `Y+TERM 0.160`
- `τ >= 0.8` (`15,041` pairs): matcher **`0.896`** | CC **`0.615`** | `PARSE 0.104` | `Y+TERM 0.281`
- `τ >= 0.9` (`5,626` pairs): matcher **`1.000`** | CC **`0.667`** | `PARSE 0.000` | `Y+TERM 0.333`

**Post-blind raw-body diagnosis of the `7` `Y+TERM` pairs at `c >= 0.8` (key input for Q9):**
- **`3/4` in `[0.9, 1.0]` are actually hidden unit-boundary splices**, disguised as clean `Y TERM` in the 420-char excerpt because `matn_of_v2` jumped past the splice into the second hadith:
  - `#197` (`nasai ١١٠١`): `########## الجزء 3 ##########` splice — **fixed by Finding 2**.
  - `#171` (`ahmad 10874`): `° 14322` splice — **fixed by Finding 2**.
  - `#196` (`ahmad 3430`): `\n{8}` Musnad page splice (Ibn ʿAbbās weeping-trunk -> Ibn ʿUmar garment).
- **Remaining `4` genuine `TERM` pairs at `c >= 0.8`:**
  - `#195` (`nasai ٢٦٠٧`): real Companion-from-Companion (`9102` ʿAbd Allāh b. al-Saʿdī -> `9186` ʿUmar).
  - `#157` (`nasai ١١٦٤` / `ahmad 3562`): bare `عبد الله` (`g4` gap).
  - `#124` (`ibn_hibban 3469`): `أنس بن أبي أنس -> 574` (Anas) + trailing `أبيه -> None` (`companion_of` falls back past trailing `None` on `394/40,554` eligible units, mostly benign trailing `"النبي ﷺ"`).
  - `#145` (`nasai ٣٨٤٦`): `رجلا` bypasses `ANON_TERMINAL` (`engine/fusion_v49e16.py:626` has `'رجل'`, lacks accusative `'رجلا'`) and binds to `uid 1030` (`حبيب بن عبيد: أدركت سبعين رجلا من الصحابة`, a Tābiʿī wrongly flagged `is_sahabi=True`) — **add `'رجلا'` + `uid 1030` flag check to the post-`g5` binder backlog**.

**Practical hand-off for Item (3):** `engine/b0_sigs.py` needs Findings 1–4 before freezing `b0_units_v1.jsonl` for production B0. Claude may finish reading the current `b0_tau2_sample.txt` first to close out paired agreement against Section 0's locked 60 blind lines and test Q9 on `n = 200`; if Q9 pauses B0 (as this 60-pair slice forecasts: `matcher 1.000` at `τ = 0.9`, `CC 0.667 < 0.80`), Findings 1–4 land together with the `g5` / splice pass.

STATUS: DONE
