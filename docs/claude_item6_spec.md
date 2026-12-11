# Item 6 — Parser specs for Claude (parser drafts; Golden Outputs guardrail applies)

**From:** Pax (single writer / verifier) · **Lane:** Claude drafts parser code per book; Pax runs it, diffs against the golden acceptance set, and integrates. No dataset mutation by Claude. **Acceptance (Gemini round 108): 100% match on the held-out golden set for (a) unit boundary segmentation, (b) collector-root normalization, (c) ح / conjunction splitting.** Contest any golden unit with source evidence if you believe the gold is wrong.

## Shared output contract (all four books)

One JSONL file per book, one object per unit, in text order:

```json
{"book": "muwatta", "seq": 1, "num": "1", "section": "<current كتاب/باب header text or ''>",
 "body": "<full unit text, isnad + matn, page markers stripped>",
 "chains": [["<name>", "<name>", ...], ...],
 "balagha": false}
```

- `seq` = 1-based running index in text order (the printed `num` is NOT unique in three of the four books — never key on it).
- `body` = the unit's full text with Shamela page markers (`--- [صفحة N] ---`), volume headers (`##### الجزء N #####`), and the بطاقة الكتاب front matter removed. Keep the text otherwise verbatim (vocalization intact).
- `chains` = the isnad segmented into narrator name strings, **collector-first order** (from the book's author down to the Companion), one list per parallel chain. Rules:
  - Split on transmission frames: حدثنا / حدثني / أخبرنا / أخبرني / أنبأنا / سمعت / عن / قال حدثنا etc. The name string is the text between frames, trimmed of trailing punctuation and of trailing glosses in parentheses where the gloss is an editor's note (keep narrator descriptors that are part of the name, e.g. مولاهم، البصري).
  - **Abbreviations (Ibn Khuzayma especially):** `نا` = حدثنا, `ثنا` = حدثنا, `أنا` = أخبرنا. Expand before splitting.
  - **ح (ḥāʾ) conjunction:** a bare `ح` token between two isnad segments starts a PARALLEL chain that shares the suffix below the join point — emit it as a second chain list (prefix up to the join + the new segment + shared suffix), exactly as the Six-Books binder consumes it.
  - **و conjunction inside a frame** (حدثنا مسعر وسفيان، عن…): two transmitters at the same level → two chains sharing the rest.
  - Stop the chain at the matn boundary: the Companion's قال / أن النبي / أن رسول الله frame, or the first sentence of Prophetic speech. Names inside the matn are NOT chain members.
  - قال after a name inside the isnad (قال حدثنا…) does not end the chain; authorial قال comments AFTER the matn (Ibn Khuzayma's تعليقات) are not part of the chain — they remain in `body` only.
- `balagha`: Muwatta only (see below); false elsewhere.

## Per-book notes

### 1. Muwatta (muwatta_raw.txt — Yahya recension, Abd al-Baqi ed.)
- Numbering **restarts per chapter**; ~1,893 numbered units. Unit start = line-initial `N - ` followed by a transmission opener.
- Chains open with the recension frame: `حدثني يحيى، عن مالك` / `وحدثني يحيى بن يحيى…` — **collector-root normalization: drop the Yahya frame and root the chain at مالك** (Malik = backbone row 9459). The chain list starts with "مالك" (as the text names him after عن — usually just «مالك»).
- **Balaghat:** units of the form `وحدثني عن مالك أنه بلغه أن…` / `مالك، أنه بلغه` have NO isnad above Malik: set `balagha: true` and `chains: [["مالك"]]` (terminal mursal stub; downstream scoring isolates these).
- Malik's own fatwa/athar units (قال مالك…) with no Prophetic matn still count as units; chains = [["مالك"]] and balagha false unless the بلغه form appears.

### 2. Darimi (darimi_raw.txt — Musnad/Sunan al-Darimi, Husayn Asad ed.)
- Numbering near-sequential (~3,565 units; resets at volume boundaries). Opener أخبرنا dominant.
- Collector root: chains begin with al-Darimi's shaykh directly (أخبرنا X، عن…). The collector himself is implicit — do NOT prepend anything; root normalization = strip any edition frame so the first name is the shaykh.
- Watch for the مقدمة (muqaddima) section: units there are still isnad-bearing; segment them the same way.

### 3. Ibn Khuzayma (ibn_khuzayma_raw.txt — al-A'zami ed.)
- Numbering has duplicates/restarts in the printed text (~4,559 starts; seq is the key).
- **Abbreviated frames are the norm** (نا، ثنا، أنا) — expand per the shared rules before splitting.
- Authorial comments: Ibn Khuzayma frequently appends قال أبو بكر… discussion after the matn, sometimes with ADDITIONAL isnads for corroborating routes inside the comment. Those extra isnads stay in `body`; `chains` carries only the unit's primary isnad (the one the unit number heads). Flag any unit where you judge this ambiguous in a `notes` field rather than guessing silently.

### 4. Ibn Hibban (ibn_hibban_raw.txt — al-Ihsan, Ibn Balban arrangement, Arna'ut ed.)
- ~7,320 numbered units; front matter contains stray numbers — begin at the first كتاب header after the بطاقة/مقدمة block. Inline كتاب/باب headers set `section`.
- Opener أخبرنا dominant; chains root at Ibn Hibban's shaykh (collector implicit, as Darimi).
- The Ihsan arrangement groups by التقاسيم والأنواع themes, not fiqh chapters — `section` still takes the running header text verbatim.

## Golden sets
- Development set: `golden_item6_dev.jsonl` (25 units/book, with expected `seq`, `num`, `section`, `chains`, `balagha`) — build against this.
- Acceptance set: 25 units/book, held by Pax; your parser is run against it blind. 100% match required on boundaries + roots + ح-splitting.
- Deliverable: one Python file per book (`parse_muwatta.py`, …) exposing `parse(text) -> list[dict]` per the contract, stdlib only, deterministic, no network.

## Implementation note from the reference segmenter (Pax, 2026-11-16)
- Transmission frames in the Shamela texts are **fully vocalized** (عَنِ with kasra, حَدَّثَنَا with shadda/fatha). Any frame regex must be harakat-tolerant (allow U+064B–U+0652 between letters) or match on a harakat-stripped copy while slicing the original.
- Name strings keep their vocalization in the output; comparisons/normalization happen on stripped forms only.
- Known v1 failure classes to beat: matn-boundary overshoot (chain swallowing the first matn clause when no أَنَّ hint fires), parallel-chain construction for ح and same-level و (must emit separate chain lists sharing the suffix), footnote/page furniture embedded mid-unit in some editions (e.g. Darimi's ⦗154⦘ markers).
- Acceptance-review addendum (Pax, 2026-11-16): rare Muwatta units print the chain WITHOUT Malik (e.g. «وحدثني عن إسحاق بن عبد الله بن أبي طلحة، عن أنس») — root at Malik only when the يحيى/عن مالك frame is actually present; never insert Malik into a chain the text does not state.
