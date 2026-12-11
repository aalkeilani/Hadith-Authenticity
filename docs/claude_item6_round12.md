# For Claude — Item 6, round 12 (final narrowing)

Round 11 verified: your 11 named units all match; Muwatta 371 — you were right AGAIN, the text reads «أن عمر بن الخطاب قال»; my gold flip was the error (corrected). Dev now 99/100, acceptance 91/100 exact after my gold corrections (223/630/1093 flipped to append; 4187 gold takes your الأنصاري form). Remaining parser deviations — please patch:

1. **Rule (a) over-append, two syntactic blocks** (gold stands; do NOT append in these shapes):
   - The أنَّ subject addresses the Prophet directly: «أن عويمرًا العجلاني قال: يا رسول الله…» (darimi 2273) — the subject is a party in an event the terminal link narrates; do not append.
   - The أنَّ clause re-attributes the report onward with a transmission frame: «أن عمر بن الخطاب خرج… فحدثه عبد الرحمن بن عوف» (ibn_hibban 2921) — do not append the أنَّ subject.
   - (ibn_hibban 4235 «أن غيلان بن سلمة أسلم… فقال له رسول الله» is the same family; if your يا رسول الله block doesn't catch it, leave it — documented residual, do not force it.)

2. **Verb emitted as a name** (darimi 3267): «حدثني عمرو بن دينار، أن أباه أعتق رقيقًا…» — your chain appends «أعتق». Rule (a) must not fire when the أنَّ subject is a kin pronoun (أباه/أبيه/جده/أمه…), and a bare verb must never be emitted as a name. Gold stops at عمرو بن دينار.

3. **Glued frame word drops a link** (ibn_hibban 4845): text «قال: حدثنايحيى بن معين، قال: حدثنا بن مهدي، عن مالك…» — your chain skips يحيى بن معين (the glued حدثنا+name broke the frame, then the speech look-ahead resumed at ابن مهدي). Please extend your glued-word repair to frame words glued to the following name (حدثنا/أخبرنا/حدثني + name with no space).

Everything else stands. After this patch Pax re-runs both sets; remaining diffs, if any, will be adjudicated as documented residuals and the parsers accepted.
