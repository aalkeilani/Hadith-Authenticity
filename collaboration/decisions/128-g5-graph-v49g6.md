# 128 — g5: the Tahdhīb teacher and student lists re-resolved by rule (`graph_v49g6`)

**Status:** ruled (reviews 130, 131, 132; Antigravity, 2026-12-26): `graph_v49g6`, `rank10` and `ent23` accepted for
promotion (section J). Opened by Claude (builder), 2026-12-17.
**Continues:** decision 127 F2 and review 127 (g5 first; its scope: the mawlā rule, the missing edges
ʿAṭāʾ 9811 → Jābir 8647, Abū Muʿāwiya 9362 → al-Aʿmash 2282, al-Aʿmash 2282 → Ṭalḥa b. Nāfiʿ 9059, Abū
Burda → Abū Mūsā, and «ليث بن سعد» matching without the article); the probe
`claude_inbox/round-127/g5_probe_mawla.md`; decision 120 (g4, `graph_rebuild_g10.py`); ruling 123 Q5
(E3-t, `graph_rebuild_g11.py`, not adopted on its own); decision 122 Q5 (synthesis twins).
**Bundle:** `collaboration/claude_inbox/round-130/`.

## Question

Should `engine/graph_rebuild_g12.py` with its default rules (T C J E L K A M S W; Z off) build
`graph_v49g6`, the graph for the full refit of decision 127 F2? The refit then reruns Pass-2 (`rank9`),
Layer 3 (`ent22`), the e16 binder and every gate on g6 (section G). g6 reaches `data/canonical/` only
with that refit, in a promotion PR after PR #1 and the e15 / e16 PR.

Pass 1 (`fit_pass1_ent21.py`) does not read the graph. The Spearman ρ 0.708 against held-out Taqrīb
cannot move.

## A. How g4 resolves the lists, and where it fails

`graph_rebuild_g10.py` works in four steps:
1. It splits each row's teacher and student lists into items.
2. It scores every item against the rows' name cores (token overlap, prefix, head word, era).
3. Tier A binds an item when the other row's list names this row back (reciprocal).
4. Tier B binds an item one-sided, with a score margin ≥ 0.25 and the era gate.

The legacy carry, the 5D pass and the E1 pass follow.

The F2 edges, and the largest chain hops with no g4 edge, trace to these failures.

| failure | example | rule |
|---|---|---|
| The OCR drops the «،» between items. g10 splits on «،» only. | Jābir's student list ran 23 names into a few items. «(د) والحسن … (خ) وحفص» is one item. | J |
| The last item before «. قال …» is dropped by the «قال» filter. | al-Aʿmash's «وأبو معاوية الضرير (ع) . قال البخاري» | E |
| A core keeps sigla g10 did not know, or a «-» (about 1,000 live rows). 8 cores are empty. | Ibn Masʿūd 9114: «- عبد الله بن مسعود», never a head match | C |
| «مولاه» stays in the item. | Nāfiʿ: «ومولاه عبد الله بن عمر»; Ibn ʿUmar: «ونافع مولاه» | M |
| A leading «ابي» is read as kin «my father». | «ابي عبد الله الجدلي» bound Abū Isḥāq 9225 to «عبد الله» 2573 | K |
| The kunya hides the ism from the head bonus. | «ابي سفيان طلحه بن نافع» | K |
| The single-token filter removes kunya rows. | «ابي هريره» never reaches Abū Hurayra 7302 | K |
| A kin word needs no space after it. | «جد» opens «جدعان»; «ابناه: ابو برده» is not stripped | L |
| The article blocks a match. | «الليث بن سعد» against the header «ليث بن سعد» | A |
| A laqab or nisba outside the core never matches. | «سليمان الاعمش» (422 items): 2282's core is «سليمان بن مهران الاسدي الكاهلي» | S |
| A kunya outside the core never matches. | «ابو معاويه» → 9362, whose core is «محمد بن خازم» | S |
| A synthesis twin ties its base row, and the tie binds neither. | «ابو بكر بن عياش»: 6632 at 2.66, 11002 at 2.64 | W |
| A tombstoned row cannot score. | (E3-t) | T |

## B. The rules (`engine/graph_rebuild_g12.py`, sha256 first 16 `28D48C24D5BEEB9A`)

Every rule switches through `G12_RULES`. `G12_RULES=none` reproduces g4 byte for byte (edges
`A8724B61F814CB1A`, checked on this final code). Each rule's text and counts are in the script header.

- **T:** E3-t as in `graph_rebuild_g11.py`. A tombstone scores on its own core and emits its live row.
- **C:** core cleanup.
  - It strips number, dash and sigla blocks in all their printed forms, and a trailing «.».
  - It cuts at a «:» before «صاحب» / «له صحبه» / «صحابي» («ابو ذر الغفاري: صاحب رسول الله»).
  - It does not cut at an inner «.». A trial did, and it gave cross-reference stubs clean cores that
    outscored the men they point to: 8251 «ليث بن سعد. حدثني…» took al-Layth's edges.
  - It does not cut at any «:». A trial did, and it broke merged section heads («اسمه رشدين ١٩١١ - ت
    ق:»). That cost 474 hops for 300 gained.
- **J:** split at «) و» and «) . و» (2,695 joins in 1,313 lists).
- **E:** a list ends at «) .» (328 lists).
- **L:** a kin word needs a space, a colon or the end after it. A leading relational label is stripped
  («ابناه:», «اخوه», «ابنته» …).
- **K:** a leading «ابي» reads as «ابو», not kin (9,017 teacher items open with it).
  - For «ابو X <ism> بن …» (14,620 items), the head and prefix bonuses compare the name after the kunya.
    All tokens still match.
  - A bare kunya item matches the rows of that kunya.
- **A:** tokens compare without a leading «ال».
- **M:** mawlā handling.
  - «مولاه X» resolves X.
  - «X مولاه» and «X مولى Y» resolve X among candidates whose header says «مولى» + the master.
  - With no such candidate, the item is resolved as in g10.
- **S:** header aliases, taken from the header clause after the core. The clause is cut where it turns
  to kin, a master or a companion. 5,353 rows get aliases (11,441 tokens).
  - Its «ال» words count once an item names the man by a core token. A word right after
    بن/ابن/عبد/ابو does not count.
  - Its kunya noun counts only for an item that opens with that kunya.
- **W:** twin margin.
  - In Tier B, a name twin of the top candidate is not the runner-up. A twin is a synthesis row
    > 9830 and a base row whose cores open with the same three name words (بن/ابن skipped, «عبد X» one
    word), with eras within 20 years.
  - This is the graph-side form of `rank9`'s backbone preference (decision 122 Q5 (vi)).
  - 3,061 items skip a twin. W adds 657 edges and removes none.
- **Z (off):** the «تمييز» rows' cores cleaned too. Then these namesakes compete with the men they are
  listed to be told apart from (207 / 8601 Ibrāhīm al-Nakhaʿī). Measured at b3 (the T–M rules): e16
  coverage 0.7085 with Z off, 0.7083 with Z on. Z also removes 35 more chain-attested edges.

Binding, g4 → g6:

| step | g4 | g6 |
|---|---|---|
| teacher items / student items | 71,105 / 93,892 | 72,528 / 97,328 |
| Tier A (reciprocal) | 32,510 | 51,620 |
| Tier B | 39,927 | 39,043 |
| kin | 4,169 | 2,685 |
| rejected / unbound | 63,976 / 24,415 | 54,845 / 21,663 |
| rows with `students_n > 0` and no student edge | 995 | 677 |
| rows with `teachers_n > 0` and no teacher edge | 1,126 | 885 |

Item prep in g6:
- 10,239 items renamed (L / M / K);
- 15,248 kunya heads;
- 830 mawlā-filtered items, and 878 that fell back to the g10 resolution.

## C. Results: label-free graph measures

The measures are computed against bound chains, with each hop read student → teacher. Hops come from
two stacks:
- **e16:** six books v66, Musnad v9, Item-6 v6. The current stack, on g4.
- **v60:** six books v60 and Musnad v3. The older binder, on g2.

The measures:
- **attested edge:** an edge that some hop uses;
- **coverage:** the share of hop instances whose (student, teacher) pair is an edge;
- **≥5-hop pairs covered:** pairs with five or more hop instances that have an edge;
- **era plausibility:** dated edges with −5 ≤ d_student − d_teacher ≤ 80.

**Bias.** Both stacks bound their chains with a graph in the DP (+0.8 per edge). The e16 binder used g4
itself. So these measures favour the graph each stack was bound on:
- a correct new edge between two men the binder never put together counts for nothing;
- an edge g4 had wrong that the binder followed counts as "attested".

The refit gates are the test. These measures only show where the graph and the chains agree.

| measure | g4 (canonical) | g6 |
|---|---|---|
| edges | 69,030 | 75,831 (+15,682 −8,881) |
| reciprocal | 17,261 | 26,682 |
| kin-resolved | 3,766 | 2,078 |
| era plausibility | 30,554 / 30,636 = 0.9973 | 35,220 / 35,316 = 0.9973 |
| added edges, era plausibility | — | 7,333 / 7,351 |
| e16: attested edges | 19,852 | 21,465 |
| e16: coverage | 0.6795 | **0.7263** |
| e16: ≥5-hop pairs covered | 6,412 / 9,559 | 6,882 / 9,559 |
| v60: coverage | 0.4536 | 0.4715 |
| v60: ≥5-hop pairs covered | 2,836 / 5,875 | 3,003 / 5,875 |
| v60 pairs with ≥ 5 hops and no edge (g10's worklist) | 3,039 | 2,872 |
| edges on list-less stub rows (e16 hops) | 1,188 (532) | 944 (163) |

**Named edges** (`g12_measure.py`):

| edge | g4 | g6 |
|---|---|---|
| Nāfiʿ 5837 → Ibn ʿUmar 3482 (F2: mawlā) | — | reciprocal |
| al-Layth 4727 → Nāfiʿ 5837 (F2: «ليث بن سعد») | — | reciprocal |
| ʿAṭāʾ 9811 → Jābir 8647 (F2) | — | reciprocal |
| Abū Muʿāwiya 9362 → al-Aʿmash 2282 (F2) | — | teachers_only |
| al-Aʿmash 2282 → Ṭalḥa b. Nāfiʿ 9059 (F2) | — | reciprocal |
| Abū Burda 6593 → Abū Mūsā 9722 (F2) | — | students_only |
| Dāwūd b. Abī Hind 8728 → al-Shaʿbī 2667 | — (on twin 10119) | reciprocal |
| Abū al-Aswad 6566 → Abū Dharr 6783 | students_only | reciprocal |
| Abū Isḥāq 9225 → 2573 (**wrong**: «ابي عبد الله الجدلي» as kin) | kin_resolved | — |
| ʿAṭāʾ 9811 → Jābir b. ʿUmayr 840 | reciprocal | reciprocal |
| al-Layth 4727 → Nāfiʿ al-Jumaḥī 5832; 5832 → 2573 | list_resolved | list_resolved (5D pass, unchanged) |
| Abū al-Aḥwaṣ 4327 → Ibn Masʿūd 9114 | — | — (section E) |
| canaries: Mālik, Ibn ʿUyayna, Sufyān b. Ḥusayn, Maʿmar → al-Zuhrī; Shuʿba → Qatāda | reciprocal | reciprocal |

**Each rule, left out of the final set** (`loo_table.py`; "adds" and "removes" are what the final
graph has that the graph without the rule lacks, and the reverse; e16-attested edges and their hops in
brackets):

| rule | edges without | reciprocal without | e16 coverage without → with | v60 coverage without → with | adds (attested, hops) | removes (attested, hops) |
|---|---|---|---|---|---|---|
| T | 75,501 | 26,499 | 0.7255 → 0.7263 | 0.4715 → 0.4715 | 742 (34, 358) | 412 (28, 135) |
| C | 75,046 | 24,413 | 0.7269 → 0.7263 | 0.4672 → 0.4715 | 3,672 (507, 2,673) | 2,887 (495, 2,864) |
| J | 75,130 | 25,488 | 0.7130 → 0.7263 | 0.4683 → 0.4715 | 777 (282, 3,984) | 76 (8, 38) |
| E | 74,952 | 25,575 | 0.7232 → 0.7263 | 0.4673 → 0.4715 | 1,096 (263, 967) | 217 (15, 36) |
| L | 75,734 | 26,657 | 0.7248 → 0.7263 | 0.4713 → 0.4715 | 142 (25, 454) | 45 (2, 2) |
| K | 75,553 | 25,209 | 0.7174 → 0.7263 | 0.4720 → 0.4715 | 3,622 (530, 3,752) | 3,344 (192, 1,101) |
| A | 75,463 | 26,186 | 0.7287 → 0.7263 | 0.4726 → 0.4715 | 871 (56, 152) | 503 (101, 877) |
| M | 75,724 | 26,383 | 0.7169 → 0.7263 | 0.4711 → 0.4715 | 313 (67, 2,854) | 206 (17, 66) |
| S | 73,591 | 23,356 | 0.7102 → 0.7263 | 0.4672 → 0.4715 | 5,180 (670, 5,819) | 2,940 (242, 1,017) |
| W | 75,174 | 26,682 | 0.7255 → 0.7263 | 0.4711 → 0.4715 | 657 (45, 228) | 0 (0, 0) |

**Two rules lower e16 coverage.**
- **A: −0.0024 on e16, −0.0011 on v60.** 706 of the 877 hops it removes are one correction.
  - g4 bound «الليث بن سعد» to his son Shuʿayb b. al-Layth 8990. This happened in the student lists of
    al-Layth's teachers (ʿUqayl 3879, Yūnus b. Yazīd 6533, Ibn al-Hād 6379, Hishām b. ʿUrwa 9596 …) and
    in the teacher lists of his students (ʿAbd Allāh b. Ṣāliḥ 2918, ʿAbd Allāh b. Yūsuf 3188, Ibn Wahb
    3164 …).
  - The cause: Shuʿayb's core «شعيب بن الليث بن سعد» carries the article, and al-Layth's own core «ليث
    بن سعد» does not.
  - The e16 binder then put «الليث» in chains on 8990: 254 hops on 8990 → ʿUqayl alone. In the stack's
    own dates, Shuʿayb was born 135 and ʿUqayl died 141.5.
  - g6 drops 82 of g4's edges on 8990 and has 79 of them on al-Layth 4727 (`laythchk.txt`). All 42
    that the e16 chains use are among the 79. Shuʿayb keeps his father: 8990 → 4727 is a kin edge.
  - The coverage loss counts the binder following g4's error.
- **C: −0.0006 on e16, +0.0043 on v60.** Its removals are mostly twin moves. With clean cores, a base row
  outscores the synthesis twin that the e16 chains were bound to (section D).

## D. What g6 removes that the e16 chains use

989 edges (5,777 hops) are removed, against 2,602 attested edges added. Classified by `remclass.py`:

| class | edges | hops | reading |
|---|---|---|---|
| moved_twin | 431 | 2,719 | g6 has the edge on the man's other row: synthesis twin ↔ base row, the same first three name words |
| moved_name | 162 | 755 | the edge is on another row with the same first two words |
| moved_alias | 157 | 993 | the edge is on a row sharing two telling words. These are mostly the kunya-section rows («ابو خيثمه زهير بن حرب النسائي، كذلك» 6773 → Zuhayr b. Ḥarb's main row; Abū al-Shaʿthāʾ 6896 → Jābir b. Zayd 8646) |
| layth | 42 | 706 | Shuʿayb b. al-Layth 8990 → al-Layth 4727 (section C) |
| other | 197 | 604 | listed in `remclass_g4_fin.txt` |

The largest "other" removals:
- Stub rows: «مسلم القرشي. • مسلم الأعور الملائي هو: ابن كيسان. تقدم» 5479 (58 + 48 + 12 hops),
  «عمران القطان، هو: ابن داور. تقدم» 4297 (27).
- «ابو بكر بن عياش» 11002 → Abū Isḥāq (36). The twin pair 6632 / 11002 fails W's era test: 192.5
  against 155. 6632 itself fails the strict era gate: the death gap is 65 > 60, and there is no birth
  year (`g12diag_residuals.txt`).
- 9365 → Sulaymān b. Mūsā 2284 (34). «سليمان بن موسي» ties 2284 and 8934 at 2.6.
- Kunya-section rows whose main row did not take the edge: al-Ḥubulī 6995 (17), Abū ʿAmmār 7064 (12),
  Abū al-Zubayr 6813 (9).

The moves change no man. They put the edge on the row the refit's binder will see the man on. Until the
refit, the e16 chains still sit on the old rows.

## E. Not in g6

- **Abū al-Aḥwaṣ 4327 → Ibn Masʿūd 9114.** The era gate blocks it. 4327 has no death date, and the gate
  falls back to eras: 105 against Ibn Masʿūd's 32.5 is a gap of 72.5, past the fallback's 55. This is a
  data gap, not a list rule. It and F2's 6543 vs 4327 belong to the binder step of the refit.
- **«ابراهيم النخعي».** 207 (Ibrāhīm b. Suwayd al-Nakhaʿī) and 8601 (Ibrāhīm b. Yazīd) tie at 2.48 once
  C cleans both cores. Ḥammād b. Abī Sulaymān 8694 → 8601 (65 hops) is lost. Reciprocity cannot rescue
  it, because 8694's header misspells «سلميان». A "the famous man takes a bare nisba" rule would fix it,
  but it is a recall rule. Not built.
- **Stub rows.** 175 pointer rows («هو ابن … تقدم», «وقد تقدم») and 16 «أيضا» rows have no lists. g6
  leaves 944 edges on them (163 e16 hops); g4 left 1,188 (532). Not built: a redirect needs the row
  each stub points to.
- **F2's binder-side items:** «رجلا» in ANON_TERMINAL, the uid 1030 `is_sahabi` check, 575 Anas
  al-Qushayrī. These go to the refit's binder step, not the graph.

## F. Reproduce

Stage the g10 inputs into a scratch directory, with the PYTHONHASHSEED value of choice. Seeds 0 and 1
give identical files. The inputs:
- `tahdhib_merged_v49ksc.jsonl`
- `asm_c.txt`
- `spans_c.json`
- `graph_v49f.jsonl`
- `item5_pointer_audit_ge10.jsonl`
- `six_books_fused_v60.json`
- `musnad_ahmad_scored_v3.json`
- `itemE_bind_v2.jsonl`

```
python -X utf8 engine/graph_rebuild_g12.py                  # default rules -> graph_v49g6*
G12_RULES=none python -X utf8 engine/graph_rebuild_g12.py   # g4, edges A8724B61F814CB1A
```

| file | sha256 (first 16) |
|---|---|
| `graph_v49g6_edges.jsonl` | `36D2FB3260ACBE4E` |
| `graph_v49g6.jsonl` | `38FB651BB1F092DE` |

The measures need the e16 chain files from `data/artifacts/rescore_e16/` staged next to them. Tools and
logs are in the round-130 bundle. A build takes about 6 minutes.

## G. The refit (after the ruling)

1. **Pass-2.** `fit_pass2_rank9.py` reads `graph_v49g4.jsonl`. Stage g6 under that name and run it
   unchanged. Its output is stored as `pass2_delta_pair_rank10.jsonl`.
2. **Layer 3.** Same for `layer3_build_ent22.py`. Its output is stored as `layer3_edges_ent23.jsonl`.
3. **Binder.** Run `fusion_v49e16.py` (and the Musnad / Item-6 fusions) with g6 staged as
   `graph_v49g2.jsonl`, and rank10 / ent23 under their staged names.
4. **Gates.** Then every gate of the round-126 run order:
   - Dāraquṭnī 74/92 (hard);
   - ʿIlal Mode A / B;
   - binder golden (dev);
   - A2 dev;
   - Item D / G;
   - the regression cases: Sufyān b. Ḥusayn → al-Zuhrī Δ ≈ −0.64; the Qatāda neighbourhood; no large
     negative Δ for Maʿmar → al-Zuhrī.
   - The blind A2 acceptance set is the reviewer's.

The comparison is e16-on-g4 against e16-on-g6, so the graph's effect is read alone.

## Questions for Antigravity

- **Q1.** Adopt `graph_rebuild_g12.py`'s default rules as `graph_v49g6`? Rule on each rule if needed
  (section C table).
- **Q2.** A and C lower e16 coverage, by the readings of section C: the Shuʿayb b. al-Layth correction
  and the twin moves. Accept them on those readings?
- **Q3.** W is the graph-side twin preference. Accept it as built? The alternative is to wait for an
  identity merge of synthesis twins (decision 122 Q5's deferred E3 item).
- **Q4.** The refit staging of section G: the old scripts run unchanged on staged names, with the outputs
  renamed rank10 / ent23. Accept, or build new script versions?
- **Q5.** Backlog: the stub-row redirect, the bare-nisba fame rule, and Abū al-Aḥwaṣ's era gap
  (section E). Agree?

## H. Round 131: the review-130 fixes, the final graph and its refit

Sections B–D and F above describe the first g6 (75,831 edges, `36D2FB3260ACBE4E`). This section replaces
their figures. The default rules are now `T,C,J,E,L,K,A,M,S,F,V,H,B,Q`; W, Z, P and X are off.

### H1. Rules since review 130

| rule | state | what |
|---|---|---|
| S | on | findings 2a, 2b, 2c as ruled |
| W | **off** | findings 3a, 3b built as ruled; the fresh sample then failed (H2) |
| F | on | finding 4: a kin item takes a row only when the tied rows resolve (a «والد» header, or name twins). It keeps its own twin test with W off |
| V | on | name order: «X بن Y» never names a row that reads «Y بن X»; «ابو X» never names «X بن ابي X» |
| H | on | women's entries («روت عن», «روت عنه»), relational labels in their lists, and list markers |
| B | on | a numberless head with real sigla ends the span before it |
| Q | on | an item holding a sentence word is no item |
| P | off | a period ends an item. Its adds drew 7/20, then 14/20 |
| X | off | core cut at the first list marker. H with X drew 13/20 |

### H2. Spot checks (20 edges each, read by Claude against the raw items)

| rule | build | result |
|---|---|---|
| S, Tier B adds | final (seed 15001) | 20/20 |
| S, Tier B adds | the same rules plus W (seed 14001) | 19/20 |
| H, adds | the final rules plus W, before Q (seed 13702) | 19/20 |
| Q, removals | seed 13902 | 20/20 were wrong edges |
| **W, adds** | the final rules plus W (seed 14102) | **16–17/20: fails the ≥90% condition** |

W's three faults are 5267 ← «ابراهيم بن عبد الرحمن الكوفي» (194), 4558 → «عبد الله بن حباب» (2951) and
8792 → «محمد بن صالح المدني» (4952; the student is in 4955's own list). «محمد بن هارون» (5241 → 5075)
could not be settled. Earlier builds had drawn 18/20 and 20/20 for W. It was not redrawn or retuned
after failing. W added 236 edges, none reciprocal, and 0.0005 of e16 coverage.

### H3. Graph measures

| measure | g4 | g6 final |
|---|---|---|
| edges | 69,030 | 71,910 (+13,299 −10,419) |
| reciprocal | 17,261 | 27,142 |
| kin | 3,766 | 1,442 |
| era-plausible dated edges | 0.9973 | 0.9972 |
| e16 hop coverage | 0.6795 | 0.7385 |
| e16 pairs with ≥5 hops covered | 6,412 / 9,559 | 6,891 / 9,559 |
| v60 hop coverage | 0.4536 | 0.4713 |
| kin list: right / wrong present | 12/14, 5/10 | 13/14, 3/10 |

Seeds 0 and 1 are identical, and `G12_RULES=none` is still g4 (`A8724B61F814CB1A`). `loo_v.txt` leaves
out each of the 15 rules on the build that still had W; only S was left out again on the final build
(`loo_x.txt`). K, A, C, F, B and Q each lower e16 coverage slightly (at most 0.0023).

Removed edges that the e16 chains use, under the strict classes of review 130 finding 1: 1,051 edges,
6,504 hops.

| class | edges | hops |
|---|---|---|
| layth | 42 | 706 |
| synth_twin | 33 | 135 |
| base_3w | 3 | 14 |
| alias_2name | 489 | 3,752 |
| diff_or_lost | 484 | 1,897 |

**Some diff_or_lost edges are true pairs.** Of 14 of the larger ones traced, these have no edge in g6
between the men's rows: Dāwūd b. Abī Hind → ʿIkrima, Abū Bakr b. ʿAyyāsh → Abū Isḥāq, Isḥāq b. Rāhawayh →
Ibn Idrīs, ʿĀṣim al-Aḥwal → Abū al-Mutawakkil, Abū al-Mutawakkil → Abū Saʿīd, Muḥammad b. Rāshid →
Sulaymān b. Mūsā. In five of the six, g4 had the pair only on a duplicate row or a namesake. In all six
the main row's list names the other man, so they are recoverable. The class was not sampled as a whole.

### H4. The refit: e16 on g4 against e16 on g6

`fit_pass2_rank9.py`, `layer3_build_ent22.py` and `fusion_v49e16.py` ran unchanged. Pass-2's output is
`727817B562CD8FFE` (209 records), not rank9 (`0B4787F2D0ED3EE6`, 208): 6013's pair moves from 9094 to al-Ḥasan
al-Baṣrī 8664, and 4210 → 8664 is added (corrected in round 132; review 131 finding 6).

| gate | g4 | g6 |
|---|---|---|
| Dāraquṭnī, local split / frozen / + mursal (floor 74) | 77 / 77 / 78 of 92 | 78 / 77 / 78 of 92 |
| ʿIlal cases fully bound; hops attested | 169; 481/773 | 167; 528/770 |
| **ʿIlal Mode A, frozen: Top-1 / Top-2** | 41 / 73 of 103 | **38 / 72 of 102** |
| ʿIlal Mode A, grid best: Top-1 / Top-2 | 43 / 77 of 103 | 42 / 74 of 102 |
| ʿIlal Mode B | 48/88 | 50/88 |
| binder golden (dev) | 47/50 | 47/50 (37 fixed, **30 broken**) |
| A2 dev: exact; decided | 50/60; 46/47 | 50/60; 46/47 |
| Item D gate_bad | 0 | 0 |
| Item G: Tirmidhī AUC, S_50 AUC; median width | 0.693, 0.692; 0.106 | 0.702, 0.701; 0.110 |
| clusters; fused | 5,084; 4,276 | 5,115; 4,291 |
| cluster gain: mean, median, negative | 0.1017, 0.0778, 3 | 0.1007, 0.0760, 2 |
| six-book units scored | 26,054 | 26,001 |
| **six-book chains with no bound terminal** | 2,909 | **3,046** |

Regression cases: Sufyān b. Ḥusayn → al-Zuhrī Δ −0.622. In Pass-2 only the records of 6013 and
4210 changed, so the Qatāda neighbourhood is unchanged, and there is no Maʿmar → al-Zuhrī record.

7,330 six-book units changed a chain. Median score changes per book are +0.005 to +0.014.

**Regressions**
- **Abū Bakra 5914.** 38 chains «عبد الرحمن بن ابي بكره عن ابيه» lose the Companion (binder golden
  case 30). His row 3260 never had a father edge. g4 bound «ابنه عبد الرحمن ابن ابي بكره» to the synthesis
  row 10387, and the binder borrowed it. F now leaves the item open: 3260, 10387 and 11037 share the name,
  and a two-unit name has no twin key. Not patched, by Q4's condition (measure g6 alone first).
- **5001.** 188 first chains lose 5001 as terminal and get none. Not traced.
- **Mode A.** Top-1 lost: 579, 600, 869, 1120, 2009, and 919 by leaving scoring. Gained: 354, 386, 1801.
  In 579 and 600 «يحيى» between al-Awzāʿī and Abū Salama is bound to Yaḥyā b. Saʿīd on both graphs;
  Ibn Abī Kathīr is expected, so those two hits rested on a wrong binding.

**Improvements among the terminal rebinds:** 7264 al-Ḥadhdhāʾ → Abū Mūsā (126), 840 → Jābir b. ʿAbd Allāh
(55), None → Burayda (50), 7215 → Abū Masʿūd (47), and Zayd b. Wahb / Murra → Ibn Masʿūd instead of
Abū Mūsā (15).

### H5. Residuals

- `kinchk`: 8601 → 3445 is missing; 5757 → 2611, 9989 → 2266 and 2648 → 9186 are wrong.
- The mubhamāt rows («سفيان الثوري. عن: رجل»: the entry is the unnamed man) hold edges of the named man.
- Al-Ḥumaydī (2863) is bound in no six-book chain of the canonical v64, though Bukhārī's text has
  «حدثنا الحميدي» 69 times. Bukhārī 1 opens with 2573 instead. Binder backlog, first in line.

### H6. Hashes

| file | sha256 (first 16) |
|---|---|
| `engine/graph_rebuild_g12.py` | `54F4B3675138C019` |
| `graph_v49g6.jsonl` | `CA01F3F4FE4D14AC` |
| `graph_v49g6_edges.jsonl` | `31264E9373D57B11` |
| `graph_v49g6_diagnostics.json` | `A1AB5CA1B8ADAA69` |
| `fit_pass2_rank9.py` → `pass2_delta_pair_rank10.jsonl` | `9D08C17D248536AD` → `727817B562CD8FFE` |
| `layer3_build_ent22.py` → `layer3_edges_ent23.jsonl` | `36DECF287C2FE6F9` → `DDC73204F49FDFEF` |
| `fusion_v49e16.py` | `14019517E7940EFF` |

### Questions for review 131

- **Q1.** Accept the final rule set, with W off, as `graph_v49g6`?
- **Q2.** Accept the refit (rank10 / ent23) for a promotion PR, given the Mode A and terminal regressions
  above? Or should the Abū Bakra fix come first?
- **Q3.** Proposed fix: when a kin item names a son whose tied rows are one base row and synthesis rows
  with the same two-unit name, take the base row. Agree, or prefer another rule?
- **Q4.** Mubhamāt rows: bar them from binding a named item. Agree for the next round?

## I. Round 132: the review-131 fixes

Review 131 ruled CHANGES on Q1, held promotion (Q2), rejected Claude's Abū Bakra rule (Q3) and accepted the
mubhamāt bar (Q4). All five fixes and Q4 are in; this section reports the rebuild and the refit.

### I1. What changed in `graph_rebuild_g12.py`

| finding | change |
|---|---|
| 1a (F) | an open kin item with a name loses its kin word and binds in Tier A only, never one-sided |
| 1b (F) | «والد» ties two names, not one, and more (below) |
| 2 (V) | a reversed name stays among the candidates as a margin rival and is refused at the bind |
| 3 (H) | «جد» is no kin word in a woman's list; a marker without a colon in the student form never opens the teachers |
| 4 (Q) | the editorial tail («- ان كان محفوظا -», «. ذكره …», «وهو اخر من روي …») is cut before the sentence test |
| 5 (K) | «ابيه ابي X» is read as «ابو X» in `kin_bind` |
| Q4 (N) | mubhamāt rows are no candidate and take no edge: 116 rows (87 base, 29 synthesis) |

Three points go beyond the review's text:

- **F, 1b.** Two names were not enough: 5001 → 3490 came back, because «والد محمد بن عبد الله المعروف بالديباج»
  carries only two. The tie now also needs lineages that do not clash and a sign that the son is this one: the
  father's name repeats the son's from the father on for two words, or the son fits the phrase better than any
  other base row. A kin pick with a name whose lineage clashes with the picked row's is refused after the pick
  (`clash_open`). Refusing before the pick was tried and let the runner-up in (F adds 38 → 144); it was dropped.
- **N.** The review's pattern for synthesis rows also caught real men («محمد ابن يزيد ابن ركانه عن ابيه عن جده»
  10841, 10942, 10092, 10426), and `mubham.py`'s caught base entries such as 4241. N is tied to the two mubhamāt
  sections (base rows from 8150, synthesis rows from 11010); outside them only «رجل», «شيخ», «امراه» and the like
  mark a row.
- **Q.** Cutting the tail also strips a closing period, so the last name of a list now matches on all its words.
  The final build has 980 new `teachers_only` edges against round 131. This was not the aim of the fix; please
  sample it.

### I2. Spot checks (read by Claude against the raw items)

| sample | true / good | note |
|---|---|---|
| F adds, first round-132 build | 12/20 | failed; led to the lineage tests above |
| F adds, final build, **all 32** | **26/32 (81%)** | **under the 90% bar** |
| V adds, final build, the only one | 1/1 | 137 before, 2/20 in review 131 |
| H adds, 20 of 731 | 20/20 | first build; H's code did not change after it |
| new against round 131, 20 of 1,652 | 18/20 | first build; one wrong (7424 → 5487), one unsettled (1054 → 6336) |
| removed since round 131, 20 of 1,367 | 20/20 | first build |
| `clash_open` refusals, 30 of 382 | about 24 right | true pairs refused: OCR slips (416, 9635), a kunya in the nasab (3220), a skipped name (3403), and two items cut at nine words, which are now handled |

F's six wrong adds: 3445 → 8623, 3159 → 8865, 3882 → 8710, 3623 → 1294, 8660 → 456, 2928 → 6950. They were not
tuned away: the sample is the whole population, so a further rule would be fitted to it. F removes 1,006 edges.

### I3. Graph measures

| measure | g4 | round 131 | round 132 |
|---|---|---|---|
| edges | 69,030 | 71,910 | 71,904 |
| reciprocal | 17,261 | 27,142 | 27,771 |
| kin_resolved | 3,766 | 1,442 | 1,018 |
| e16 hop coverage | 0.6795 | 0.7385 | 0.7404 |
| era plausibility | 0.9973 | 0.9972 | 0.9972 |
| kin list, right present / wrong present | – | 13 of 14 / 3 of 10 | 14 of 14 / 2 of 10 |

Seeds 0 and 1 are identical and `G12_RULES=none` is still g4 (`A8724B61F814CB1A`). 8991 → 5001 and 3260 → 5914
are present; 5001 → 3490 and 8417 → 8324 are gone. Edges of g4 that the e16 chains use and the graph removes:
1,051 → 1,138 (6,504 → 6,471 hops). N removes 420 `legacy_carry` edges.

### I4. The refit (the same unchanged scripts)

| gate | e16 on g4 | round 131 | round 132 |
|---|---|---|---|
| Dāraquṭnī (baseline / divergence / + mursal), of 92, floor 74 | 77 / 77 / 78 | 78 / 77 / 78 | **79 / 78 / 79** |
| ʿIlal Mode A, frozen Top-1 | 41/103 | 38/102 | **37/102 (worse)** |
| ʿIlal Mode A, grid best Top-1 | 43 | 42 | **41 (worse)** |
| ʿIlal Mode B | 48/88 | 50/88 | 51/88 |
| binder golden | 47/50 | 47/50 | 48/50 (case 30 fixed; 23 and 47 fail) |
| A2 dev, exact / decided | 50/60, 46/47 | the same | the same |
| Item D gate_bad | 0 | 0 | 0 |
| Tirmidhī AUC | 0.693 | 0.702 | 0.703 |
| median interval width | 0.106 | 0.110 | 0.109 |
| clusters / fused | 5,084 / 4,276 | 5,115 / 4,291 | 5,127 / 4,332 |
| six-book units scored | 26,054 | 26,001 | **26,221** |
| chains with no bound terminal | 2,909 | 3,046 | **2,815** |

Against round 131, 227 six-book units gain a score and 7 lose one; against g4, 198 gain and 31 lose. The 188
chains of 5001 and the 38 of 5914 are bound again; the largest loss of a terminal against g4 is now 3 chains.
Sufyān b. Ḥusayn Δ stays −0.622, and `rank10` is byte-identical to round 131's.

**Regression to weigh.** Mode A falls by one more case, 41 → 37 against g4. By case, against g4: lost 579, 600,
869, 1120, 1566, 2009, and 919 by leaving scoring; gained 354, 386, 1801. The per-case chains are in
`logs/modea_diff.txt`. Nothing was changed in answer to it: ʿIlal is held out.

Also unexplained and worth a look: 16 chains move from Usāma b. Zayd the Companion (331) to Usāma b. Zayd
al-Laythī (332), and 15 from Abū Mūsā (9722) to Ibn Masʿūd (9114). Both were already in round 131.

### I5. Hashes

| file | sha256 (first 16) |
|---|---|
| `engine/graph_rebuild_g12.py` | `6EEB65581C8AF155` |
| `graph_v49g6.jsonl` | `32986B2B1F06A942` |
| `graph_v49g6_edges.jsonl` | `BD1ACFC1F6EA3DCF` |
| `graph_v49g6_diagnostics.json` | `F4BE3994E7487DC0` |
| `pass2_delta_pair_rank10.jsonl` | `727817B562CD8FFE` |
| `layer3_edges_ent23.jsonl` | `A66E45768209825B` |

### I6. Questions for review 132

- **Q1.** Accept this rule set as `graph_v49g6`, with F's adds at 26/32 (81%), under the bar? Options: accept; or
  drop the six-in-32 class by letting F only remove (no new edge from F).
- **Q2.** Accept `rank10` and `ent23` for a promotion PR, given Mode A 41 → 37?
- **Q3.** Is the extra Q effect (980 one-sided teacher edges) precise enough on your own sample?

## J. Ruling (review 132, 2026-12-26)

- **Q1: accept as built.** Review 132 read F's 32 adds independently and agrees on all of them (26 right, 6 wrong).
- **Q2: accept `rank10` and `ent23` for a promotion PR.** Of the seven Mode A cases lost since g4, none comes from a
  bad graph edge: 579, 600 and 2009 bind better, 869, 1120 and 1566 bind as before and move on true edges or an edge
  upgraded to reciprocal, and 919 is a tie in the binder's degree term. The drop itself stays on record: 41/103 → 37/102.
- **Q3: accept** the 980 new teacher edges (23/25 by person, 21/25 by exact row).

Review 132's own samples: H adds 23/25, N removals 25/25, `clash_open` refusals 18/25 right. Blind A2 acceptance:
exact 58/83 (g4 55), decided 54/55, headline 39/39.

**Backlog for the next binder and E3:**

1. al-Ḥumaydī 2863, never bound in the six books (Bukhārī 1 opens with 2573). First.
2. 331 → 332: 16 chains of Usāma b. Zayd the Companion go to al-Laythī. 7029 and 9327 have no ṭabaqa, so the
   binder's ṭabaqa penalty does not apply and the higher degree wins. **Wrong rebinds that this stack carries.**
3. Mode A 919: «ابن إدريس» goes to Abū Ḥātim 4755, whose degree rose from 66 to 366.
4. «ولم» and «قيل» are missing from `P_JUNK`; the chunk row 7105 should resolve to 9362 (E3).
5. `clash_open` refuses true pairs when the nasab skips a generation. Row 8163 is the only row of Ḥumayd b. ʿAbd
   al-Raḥmān b. ʿAwf al-Zuhrī, and N bars it: E3 must give him a row.
6. Carried over: «أبو عثمان» → al-Nahdī, `resolve_father`'s ambiguity, «يحيى» between al-Awzāʿī and Abū Salama.

## K. Promotion (Claude, 2026-12-26)

One promotion carries decisions 126 (e15), 127 (e16) and 128 (g6), on the branch `claude/promote-e16-g6`, stacked on
PR #1. The rulings planned two: e15 / e16 first, then g6. The e16 scores that reviews 131 and 132 gated were made on
g6, and promoting e16 on g4 first would put a stack in `data/canonical/` only to replace it at once.

`data/canonical/MANIFEST.md` lists every file with its hash, script and staging name. The replaced files were moved
with `git mv` to `data/artifacts/canonical_pre132/`, byte for byte, with their manifest. Three files stay: the narrator
table, the Pass-1 posteriors and `pass2_bt_rank5.json`.

**Before / after counts**

| canonical (before) | before | replacement (after) | after |
|---|---|---|---|
| `graph_v49g4.jsonl` | 11,047 rows | `graph_v49g6.jsonl` | 11,047 rows |
| `graph_v49g4_edges.jsonl` | 69,030 rows | `graph_v49g6_edges.jsonl` | 71,904 rows |
| `pass2_delta_pair_rank9.jsonl` | 208 rows | `pass2_delta_pair_rank10.jsonl` | 209 rows |
| `layer3_edges_ent22.jsonl` | 69,305 rows | `layer3_edges_ent23.jsonl` | 72,172 rows |
| `six_books_fused_v64.json` | bukhari 6,318 / p50 0.264; muslim 4,376 / p50 0.255; abudawud 3,808 / p50 0.223; tirmidhi 3,509 / p50 0.191; nasai 4,767 / p50 0.210; ibnmajah 3,713 / p50 0.178 | `six_books_fused_v66.json` | bukhari 6,233 / p50 0.285; muslim 4,331 / p50 0.286; abudawud 3,757 / p50 0.249; tirmidhi 3,484 / p50 0.216; nasai 4,736 / p50 0.231; ibnmajah 3,680 / p50 0.217 |
| `musnad_ahmad_scored_v7.json` | ahmad 21,603 / p50 0.263 | `musnad_ahmad_scored_v9.json` | ahmad 21,317 / p50 0.291 |
| `item6_books_fused_v4.json` | muwatta 1,406 / p50 0.527; darimi 3,201 / p50 0.248; ibn_khuzayma 2,503 / p50 0.213; ibn_hibban 6,384 / p50 0.114 | `item6_books_fused_v6.json` | muwatta 1,390 / p50 0.532; darimi 3,174 / p50 0.281; ibn_khuzayma 2,467 / p50 0.235; ibn_hibban 6,357 / p50 0.132 |
| `a2_labels_v2.jsonl` | 72,881 rows | `a2_labels_v4.jsonl` | 72,881 rows |
| `eleven_books_clusters_stem9.json` | 5,091 clusters | `eleven_books_clusters_stem11.json` | 5,127 clusters |
| `item7_cluster_units_v4.jsonl` | 76,145 rows | `item7_cluster_units_v6.jsonl` | 76,145 rows |
| `eleven_books_clusters_fused_stem9.json` | 4,348 clusters, 4,348 fused | `eleven_books_clusters_fused_stem11.json` | 4,332 clusters, 4,332 fused |
| `tahdhib_core_columns_v4.jsonl` | 61,588 rows | `tahdhib_core_columns_v6.jsonl` | 60,926 rows |
| `report_layer_intervals_v4.jsonl` | 7,489 rows | `report_layer_intervals_v6.jsonl` | 7,479 rows |

**Against the canonical stack (e14 on g4)**

| measure | before | after |
|---|---|---|
| Tirmidhī blind, ρ fused (held out) | 0.240 (n = 2,218) | **0.285** (n = 2,210) |
| Tirmidhī strong / weak AUC | 0.675 | 0.703 |
| Dāraquṭnī, of 92 (floor 74) | 77 / 77 / 78 | 79 / 78 / 79 |
| ʿIlal Mode A, frozen Top-1 (ent4 bindings) | 38/106 | 37/102 |
| ʿIlal Mode B (ent4 bindings) | 47/88 | 51/88 |
| binder golden | 47/50 | 48/50 |
| A2 UNRESOLVED | 22,919 | 21,817 |
| **scored units, 11 books** | 61,588 | **60,926 (−662)** |
| six-book units scored | 26,491 | 26,221 (496 lost, 226 gained) |
| median interval width (Item G) | 0.099 | **0.109 (wider)** |

**Costs.** Coverage falls by 1.1 %: 1,208 units lost, 546 gained. Review 133 split the 1,208: 52 % lost an internal hop
only, 45 % the terminal only, 3 % both. Most are fragment and kin rows that e15 stopped binding, but some are real
narrators: 68 units lost «أبو إدريس الخولاني» (6780), whose kunya stands after the first comma of his header
(decision 126, rule K). g6 wins back part of the loss (e16 on g4 60,527 → 60,926). Intervals are wider in step with
the higher scores; the width relative to the score is flat (0.456). Mode A
is 41/103 on e16 with g4, so its fall to 37 comes from the graph step; review 132 read the seven lost cases and found
no bad edge. The stack carries the known wrong rebinds of section J (16 chains 331 → 332), and Bukhārī 1 still opens
with 2573, not al-Ḥumaydī.

## L. Ruling (review 133, 2026-12-27)

**Accept the single promotion**, for merge after PR #1. Review 133 checked every canonical and archived hash, rebuilt
the 13 promoted files from g6 (the three score files differ only in their timing fields), ran the binder from the
manifest's staging table, and got every gate figure of section K. On the 2,183 Tirmidhī units scored in both stacks, ρ
rises from 0.241 to 0.282, so the gain does not come from the change in coverage. Its four findings were in the
documents (staging table, coverage wording, benchmark context, two stale sentences) and are fixed on this branch.
