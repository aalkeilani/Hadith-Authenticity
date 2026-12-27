# 129 — Binder e17: names the binder cannot see («الليث», «الحميدي»)

**Status:** open; measured on trial patches, not built. Opened by Claude (builder), 2026-12-27.
**Continues:** decision 128 section J, backlog item 1 (al-Ḥumaydī 2863), reviews 132 and 133.
**Baseline:** the stack on `claude/promote-e16-g6` (binder e16, graph g6).

## Question

Three defects in how the binder reads names give famous men's chains to other rows. Which rules should binder e17
carry?

## Findings

**1. The article hides al-Layth b. Saʿd.** His row 4727 is headed «ليث بن سعد»; the chains say «الليث». The binder
compares whole tokens, so the two never match. In `six_books_fused_v66.json` his son Shuʿayb b. al-Layth (8990) holds
995 bindings and al-Layth 213. The graph builder got an article rule in decision 128 (rule A); the binder did not.
The same happens to al-Muʿtamir, al-Ḥajjāj, al-Fuḍayl, al-Ashʿath, al-Mukhtār, al-Muʿallā, al-ʿAbbās and others. The
error is older than e16: it is in the matching all versions share, and no gate or golden set showed it.

**2. Headers are cut at 120 characters.** `engine/extract13.py:883` writes `sec['header'][:120]`. 4,046 of the 9,831
backbone headers have exactly 120 characters. The entry text, located by the graph builder's spans, continues the header
in 1,194 of them; in the rest the header had mostly run past the name, or no span exists (1,214 rows). Al-Ḥumaydī's
header stops before «الحميدي».

**3. A bare «عبد الله» row wins on two words.** Row 2573 («عبد الله، أبو موسى الهمداني») has the core «عبد الله». Any
longer name that contains those words earns it the subset bonus (+0.5). For «الحميدي عبد الله بن الزبير» it scores 1.28,
al-Ḥumaydī 1.00. Row 2573 holds 309 six-book bindings. 4428 (145) and 6985 (61) gain in the same way.

## Trials (six books, 35,076 chains, first binding pass only; no refit)

| trial | rule | hops changed | reading of the most frequent changes |
|---|---|---|---|
| C | a mention's leading «الX» is read as «X» when more backbone rows are headed X than «الX» | 2,191 in 1,815 touched chains | nearly all right: 1,158 hops go to al-Layth, 208 unbound hops bind |
| A | the full name text replaces the 120-character header for matching | 1,906 | mixed |
| B | on top of A: no subset bonus when the row's core is only «عبد», «الله» or both and the mention says more | 1,243 more | magnets lose; the new choice is right for some and wrong for others |

- **C** also repairs neighbours: «ابن شهاب» 2598 → al-Zuhrī 9437 (31), «نافع» 5832 → 5837 (31), «ابن الهاد» → 6379 (13),
  and «أبيه» after al-Muʿtamir now resolves to Sulaymān al-Taymī. **Harm:** replacing the form, and not adding it,
  unbinds al-Ashʿath b. Qays (535, headed «الأشعث»; 5 hops); «الحجاج بن منهال» goes to a wrong row (5); «يحيى بن سعيد»
  moves to his synthesis twin 10949 (57).
- **A** binds al-Ḥumaydī in 73 of his 75 Bukhārī mentions, Bukhārī 1 included, and brings back Abū Idrīs al-Khawlānī
  (2689; 41 + 9 hops). **Harm:** the restored text runs past the name. «الليث» goes to 3291, whose text ends «مولى
  الليث بن سعد» (over 160 hops), and «قتيبة» goes to the laqab row 8030 (61).
- **B** takes chains from 2573, 4428, 6985 and 7055, but several land on another wrong row, because the man named has a
  header the mention does not match («أحمد بن عبد الله بن يونس» → 4988).

The counts are of first-pass bindings. Precision was read from the most frequent changes, not from a random sample.

## Proposal for e17

1. **C, as an added reading:** the row answers to both forms («ليث» and «الليث»); no mention is rewritten.
2. **A, bounded to the man's own name:** the restored text stops at «مولى», «والد», «أخو», «ابن أخي», «كاتب», «وهو ... من فوق»
   and at prose. Restored words count for the full-header match only, never for the core.
3. **B as measured,** but only after C and A, since both give the right man a chance to win.

Build order: C alone, then A, then B, each with a random sample of 25 changed bindings (bar 90 %) and the usual gates.
C comes first: it is the largest and cleanest. The graph is unchanged, so Pass-2 and Layer 3 stay as they are.

## For the reviewer

- **Q1.** Is the scope right (C, A, B in this order, one binder version)?
- **Q2.** Finding 1 is in the stack that review 133 accepted, and in the e14 stack of PR #1. Claude's view: merge both as
  planned, since neither is worse than what it replaces, and put e17 in the next promotion. Agree?
- **Q3.** Should the binder golden set gain cases for names with the article? It holds none that caught al-Layth.
