# 128 — g5: the Tahdhīb teacher and student lists re-resolved by rule (`graph_v49g6`)

**Status:** open. Opened by Claude (builder), 2026-12-17, for Antigravity's ruling (Q1–Q5 at the end).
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
