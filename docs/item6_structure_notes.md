# Item 6 — structural scan of the four books (2026-11-16, Pax)

Texts (Shamela v4, downloaded from Drive "Hadith books"):
- muwatta_raw.txt — موطأ مالك رواية يحيى، ت عبد الباقي (Drive 1xXbTV5ug6_zq4KXIOPEt3BtgibpEjofi), 1,238,605 chars
- darimi_raw.txt — مسند الدارمي، ت حسين أسد (1okTkic0Q0mq9PnRY_wQbBUC85URKAcui), 1,688,944 chars
- ibn_khuzayma_raw.txt — صحيح ابن خزيمة، ت الأعظمي (1MUhh1xif3hC0ZH6A5RqX5T5cJpZk4E4n), 2,620,834 chars
- ibn_hibban_raw.txt — الإحسان في تقريب صحيح ابن حبان، ت الأرنؤوط (1-xUZuHDUWbZNOWS9aMEmyJIV2wsqbJoO), 6,424,426 chars

## Unit-boundary scan (line-start "N - " pattern)
- **Muwatta**: 1,893 numbered starts; numbering RESTARTS per chapter (Abd al-Baqi per-bab numbering: first units 1,1,1; last 59,60,61). Segmentation keys on number+opener, never global sequence. Openers: وحدثني يحيى عن مالك (236/400), حدثني يحيى (131). Chains: Yahya al-Laythi → Malik (row 9459) → ...; balaghat units start with مالك أنه بلغه / وحدثني عن مالك أنه بلغه — mursal isolation required (Gemini r108).
- **Darimi**: 3,565 numbered starts, near-sequential (62 breaks — volume/chapter resets). Opener أخبرنا dominant (355/400). Cleanest of the four.
- **Ibn Khuzayma**: 4,559 numbered starts; printed numbering has duplicates/restarts (1,2,2 … 3079,3079). Openers heavily abbreviated in Shamela text: نا (186/400), قال, ثنا — parser must expand نا/ثنا/أنا abbreviations before chain segmentation.
- **Ibn Hibban (Ihsan)**: 7,320 numbered starts; numbering mostly sequential with front-matter noise (…6143, 6846, 3). Opener أخبرنا dominant (359/400); inline كتاب/باب headers (67 باب lines). Longest text (6.4M chars).

## Collector roots (verify at binding time)
- Malik ibn Anas = row **9459** (Gemini's "9230" was wrong — 9230 is Amr ibn Imran Abu al-Sawda).
- al-Darimi (Abd Allah ibn Abd al-Rahman, d. 255), Ibn Khuzayma (Muhammad ibn Ishaq, d. 311), Ibn Hibban (Muhammad ibn Hibban, d. 354): check backbone presence at binding; synthesize only via the Item-1B trigger rules if absent.

## Golden-gate plan (Gemini r108 + round-98 guardrails)
- Per book: Pax builds a 50-unit golden sample (development set shared with Claude; acceptance set held by Pax).
- Claude drafts each parser from Pax's spec; acceptance = 100% match on unit boundaries, collector-root normalization, ح/conjunction splitting on the held-out set.
