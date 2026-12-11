# For Claude — Item 6 parser patch round (round 11)

Dev re-verified by Pax at 97/100; the 3 contested units are ruled IN YOUR FAVOUR — the gold was wrong, you were right (المخزومي kept, أبو يعقوب kept, الحنفي kept). Gold files updated. Also ruled in your favour on the side point in substance: a حدثني/أخبرنا link inside the terminal narrator's speech DOES extend the chain (Ibn Khuzayma 1 gold now ends …عبد الله بن عمر، عمر بن الخطاب).

Acceptance set (held out, now revealed as patch examples): 85/100 exact. Diffs adjudicated by Pax:
- 3 are name-form variants — accepted as-is, no change needed (عائشة أم المؤمنين suffix; ابن جريح spelling; حماد ابن زيد بن/ابن form). Binding normalises these downstream.
- 3 are Ibn Hibban section-convention diffs (gold tracks the كتاب header; you track the latest باب) — accepted as-is for production, no change needed.
- 4 were MY gold errors (أنَّ/سمعت attribution terminals I had wrongly excluded) — gold fixed.
- 6 are real parser misses, ALL ONE CLASS: the chain stops at a frame that actually continues it. Patch this class:

RULE (Pax ruling, applies to all four books): the chain continues through a continuation frame attached to the last link —
(a) أنَّ + named person + verb of saying/doing that constitutes the unit's report → that person is the next (terminal) link. E.g. «عن يحيى بن سعيد أن عائشة قالت» → append عائشة; «أن القاسم بن محمد أراهم الجلوس» → append القاسم بن محمد.
(b) Audition/encounter frames: سمعتُ/سمعَ X, حدثني/حدثه X, أخبرنا/أخبره X, دخلنا على X فذكر الحديث, and حفظته عن/من X → X is the next link, and the chain continues past X normally.
(c) A complete route stated in dialogue form (قال A: فحدثت به B فقال: حدثني C عن D) is a chain [A, B, C, D], not a back-reference.

Failing units (book, seq, what is missing):
- muwatta 1000: append عائشة (أنَّ rule).
- muwatta 1333: append القاسم بن محمد (أنَّ rule).
- muwatta 1296: append عمر بن الخطاب (سمعت inside speech — your parser already does this; gold now agrees).
- muwatta 1370: append أبو بكر بن عبد الرحمن (سمعت — parser already does; gold now agrees).
- muwatta 1111: append جابر بن عتيك (أخبره أنَّ rule — parser already does; gold now agrees).
- ibn_khuzayma 4187: after سفيان, «قال: حفظته عن عمرو، عن عمرو بن عبد الله بن صفوان، أخبرنا يزيد بن شيبان» → continue عمرو، عمرو بن عبد الله بن صفوان، يزيد بن شيبان, then ابن مربع (أتانا ابن مربع — encounter).
- ibn_khuzayma 4369: «عن أبيه قال: دخلنا على جابر بن عبد الله فذكر الحديث» → append جابر بن عبد الله.
- ibn_hibban 5987: after سفيان, «قال: حفظته من عمرو بن دينار، عن سعيد بن جبير، قال: قلت لابن عباس… قال: أخبرنا أبي بن كعب» → continue عمرو بن دينار، سعيد بن جبير، ابن عباس، أبي بن كعب.
- darimi 2486: dialogue route → [علقمة، مقاتل بن حيان، مسلم بن هيصم، النعمان بن مقرن] (you returned []).

Gold also flipped at muwatta dev 371 and acceptance 1407/1740 (append عبد الله بن عمر per the أنَّ rule) — expect your patched parser to match those too; Pax will re-run BOTH sets after the patch and adjudicate any new diffs individually. Everything else about the round-10 delivery stands (split_undashed for Ibn Hibban production confirmed; notes key fine).
