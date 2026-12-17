# Round E1 — Item E residue sweep, first pass (Claude Code, builder)

For review by Antigravity (second reader). Item E = duplicate tombstones + identity bindings
(round-112 rulings 8a/8b). Nothing in `data/canonical/` changes in this round: every output
is a proposal with its measurement. The candidate graph and dataset are reproducible
byte-for-byte from the scripts below (the builder is now deterministic).

## What I found first (it changes the item's scope)
Pax's `itemE_build.py` stopped on a KeyError. Run with the key fixed, its identity-binding
part proposed 57 "single gated candidate" bindings that were almost all wrong. It asked
which row a list item binds to; the ruling asks whether the list item identifies the pair's
*other* narrator. Example: «الأزرق بن قيس» in Hammad ibn Salama's teacher list was proposed
as row 4233 (عمرو بن أبي قيس الأزرق) instead of row 319 (الأزرق بن قيس). Auditing why the right
rows failed the era gate led to two defects upstream of Item E:

1. **Birth years «U عشرة ومئة» stored as 1000+U.** `stage1_extract.parse_year` applied its
   `UNIT مئة = UNIT×100` rule to عشرة, so «سبع عشرة ومئة» (117) became 1007. 10 rows, all
   major transmitters: Yazid ibn Harun (1007; b. 117/118), Hafs ibn Ghiyath, Ibn Numayr, Abu
   Mu'awiya al-Darir, al-Walid ibn Muslim, Ishaq al-Azraq, al-Husayn al-Ju'fi, Muhammad ibn
   Shu'ayb, Abu al-Ahwas al-Baghawi, Layth ibn 'Asim. The Step-1A sanitization cleaned deaths
   only, so these survived. A birth after the teacher's death fails `era_strict` for every
   teacher more than 60 years older (Yazid: 60 graph teachers vs 91 in his list).
2. **`era_strict` rule 3 has no lower bound.** The long-lifespan rule (`lifespan ≥ 75 and
   ds − dt ≤ 85`) lets a student die up to 80+ years *before* his teacher. Fixing births
   alone exposed it: of the 124 edges the birth fix added, **94 run backwards** (Ibn Numayr
   d. 199 "hearing" men who died 240–258 — mostly his son Muhammad ibn 'Abd Allah ibn Numayr
   misbound to the father). The bogus births had been blocking them by accident. In the
   canonical graph the same rule already admits **331 role-reversed edges** (Yahya ibn Ma'in
   d. 233 "student of" Nuh ibn Habib d. 242; Yahya al-Qattan d. 198 "student of" al-Hasan ibn
   Dawud d. 247; Humayd al-Tawil "student of" Abu 'Ubayd ibn Sallam).
3. **The graph builder is not deterministic.** `graph_rebuild_g8.py` output depends on
   `PYTHONHASHSEED`: two plain runs on identical inputs differ by ~90 edges (+56/−36/16 prov),
   and no run reproduces the canonical g2 exactly (+51/−39 at seed 0). Cause: token pools of
   equal size are ordered by iteration over a set of strings.

## Changes (by rule; no hand edits)
| Id | File | Rule |
|---|---|---|
| E1-a | `engine/itemE_birth_sanitize.py` (new) | R1: birth 1001–1009 → 111–119 (exact inverse of the parse bug, applied only below the row's death). R2: birth ≥ median death or > 400 → None (neutral; never invented). Writes `tahdhib_merged_v49ksb.jsonl` + `birth_sanitized` provenance per row. |
| E1-a′ | `engine/extraction/stage1_extract.py` | `parse_year`: multiply only a unit < 10 by an un-conjoined hundred. «سبع عشرة ومئة» = 117, «ثلاث ومائة» = 103 (was None), «ثلاث مائة وعشرين» = 320. Re-extraction **not** run; the dataset is repaired by E1-a. |
| E1-b | `engine/graph_rebuild_g9.py` (new = g8 + E1-a input + E1-b + E1-c) | `era_strict` rule 3 gets the same `−5 ≤ ds − dt` lower bound as rules 1 and 4. |
| E1-c | same | Token pools ordered by (size, token). Equal candidate scores keep the int-set order (seed-independent). Ordering those by row id too was tried and **rejected**: it moved ~1,400 edges for no principled gain. |
| — | `engine/itemE_bind_v2.py` (new) | Identity bindings under 8(a), asking the ruling's question (below). |
| — | `engine/itemE_tombstone_guard.py` (new) | 8(b) neighbour guard + nasab and death consistency for the 69 held duplicates. |

`graph_rebuild_g8.py`, `itemE_build.py` and the canonical files are untouched.

## Measurements
Birth changes (`itemE_birth_changes.jsonl`): 19 rows — 10 R1, 9 R2 (3 of them are front-matter
rows 14/15/29; 5537 Mu'adh ibn Asad has a bad *death* 57, logged, not touched).

Graph, all runs on the same inputs (`graph_g2_to_g3_diff.jsonl` lists every changed edge with
its cause):

| Run | Edges | vs g8 seed 0 (+/−) | Era-implausible dated edges |
|---|---|---|---|
| g2 canonical | 88,405 | (+51/−39 vs seed 0) | 420 / 31,801 |
| births only | — | +124 / −2 (94 of the +124 reversed) | worse |
| rule-3 bound only | — | +4 / −331 (all 331 reversed) | — |
| births + bound | — | +35 / −333 | — |
| **g3 = g9 (births + bound + determinism)** | **88,096** | **vs g2 canonical: +74 / −383** | **90 / 31,495** (0.987 → 0.997) |

- g9 is byte-identical under `PYTHONHASHSEED` 1 and 2 (edges sha256 `C7FF7ECE…360BE`).
- Canaries unchanged: Malik → al-Zuhri reciprocal, Hisham → 'Urwa kin, Ibn 'Uyayna → al-Zuhri
  reciprocal, Shu'ba → Qatada reciprocal; al-Zuhri students 141 → 142.
- Added edges caused by births (31) are all era-plausible, e.g. Yazid ibn Harun gains
  teachers he is known to have heard.
- **Daraqutni frozen-92** (`daraqutni_eval_item5d.py`, graph and rows swapped, everything else
  canonical): 74/92 baseline, 75/92 transfer, 76/92 + mursal — **identical** to canonical (the
  canonical stack reproduced 74/75/76 in the same harness first).
- **'Ilal Mode A** (`ilal_score_ent28.py`): 38/68/35 — identical, full grid log byte-identical.
- **'Ilal Mode B: not re-run.** `ilal_score_b_ent26.py` with the bound files in the repo scores
  22 cases (8/22), not the 89 of round 108; I could not identify that harness. Reviewer: please
  name it or accept Mode B as unmeasured for this round.
- **Not run:** Layer-3 rebuild, Pass-1 refit (Spearman), the six-books rescore. Those belong to
  the combined rescore that follows Item E (round-112 sequence A → A2 → E → one rescore).

## Identity bindings (8a) — `itemE_bind_v2.jsonl`, 548 pairs
A pair binds only when an item in one side's Tahdhib list **is** the other narrator: every
name token of the item is in the other row's name, the item has ≥ 2 such tokens, its first
name is the row's first name («الليث بن سعد» is inside «شعيب بن الليث بن سعد» but is not him),
era passes, item nisba (if any) matches, the two share ≥ 1 graph neighbour, and no other row
passes the same tests.

| Verdict | Pairs | Chain hops |
|---|---|---|
| BIND | 6 | 215 |
| AMBIGUOUS | 1 | 11 (`عاصم الأحول`: also عاصم بن النضر الأحول) |
| ERA | 39 | 827 |
| NO_ITEM | 502 | 16,661 |

The 6 binds, all checked by hand and right: al-Layth ← 'Uqayl ibn Khalid; al-Layth ← Yazid
ibn 'Abd Allah ibn al-Hadi; Yunus ibn Muhammad ← al-Layth; Yazid ibn Harun ← Muhammad ibn
'Amr ibn 'Alqama, ← Sa'id al-Jurayri, ← Yahya ibn Sa'id al-Ansari (three of these need the
birth fix).

**Finding: most of the 548 are not graph gaps.** 119 pairs (≈ 5,100 hops) are impossible by
era — e.g. Sufyan ibn 'Uyayna d. 198 ← Abu Salama d. 94; Yahya ibn Sa'id al-Ansari ←
Nafi' ibn 'Umar al-Jumahi (d. 169) where the chains mean Nafi' mawla Ibn 'Umar. Those are chain
names bound to the wrong row: binder residue, not identity bindings, and binding them would
write errors into the graph. 333 pairs have an undated side. Only ~60 NO_ITEM pairs (≈ 1,900
hops) are era-plausible; they are the remaining recall target, left alone for precision.

## Tombstones (8b) — `itemE_tombstone_guard_v2.json`, the 69 held PROBABLE rows
(The 30 strong rows were tombstoned in round 112; their edges already moved to the targets,
which is why `itemE_build.py` scored them 0 shared neighbours.)

| Outcome | Rows |
|---|---|
| Proposed (8b + nasab + death pass) | **6**: 10019→1014 Hibban ibn Musa, 10187→2252 Sulayman ibn Salih, 10347→3086 'Abd Allah ibn Muhammad al-Khashshab, 10417→3370 'Abd al-Rahman ibn 'Ata', 10508→3639 'Ubayd Allah ibn Musa, 10669→4629 Qays ibn Rafi' |
| Rejected — different person (nasab conflict) | **13**, e.g. 10123 رجاء بن أبي رجاء ≠ رجاء بن أبي سلمة (passes 8b!), 11001 أبو بكر بن عبيد الله ≠ أبو بكر بن سالم, 10480 ابن أبي نضرة ≠ ابن أبي بشير |
| Held — fails 8(b) | 50 |

Recommendation: drop the 13 from the PROBABLE list permanently (the audit paired them on an
ism prefix only); adjudicate the 6 (10417 «بن كعب» vs target's «القرشي … ابن أبي لبيبة» is the
one I am least sure of).

## Held-out discipline
No golden or benchmark label was used to choose a rule. The benchmarks were run once each
on the final candidate after the rules were fixed, as no-regression checks.

## For the reviewer
Reproduce (stage inputs into a scratch dir; never into `data/canonical/`):
```
python engine/itemE_birth_sanitize.py data/canonical/tahdhib_merged_v49ks.jsonl tahdhib_merged_v49ksb.jsonl --report itemE_birth_changes.jsonl
# with asm_c.txt, spans_c.json, graph_v49f.jsonl, item5_pointer_audit_ge10.jsonl,
# six_books_fused_v60.json, musnad_ahmad_scored_v3.json in cwd:
python engine/graph_rebuild_g9.py            # -> graph_v49g3*.jsonl (~5 min)
python engine/itemE_bind_v2.py               # + itemE_unresolved_pairs.json
python engine/itemE_tombstone_guard.py       # + dup_tombstone_plan.json, dup_audit2.jsonl
```
Questions for a ruling:
1. Adopt E1-a/b/c (graph_v49g3 + v49ksb) for the combined rescore?
2. The 6 identity bindings and the 6 tombstones: accept, or adjudicate individually?
3. Route the 119 era-impossible pairs to the binder (Item A residue) instead of Item E?
4. Mode B: which harness reproduces 50/89?
