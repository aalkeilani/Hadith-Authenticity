"""a2patch21b: the «على عهد» guard of patch21 keeps the formula when a named man is quoted before it
(«سألت رافع بن خديج … فقال: … على عهد رسول الله»), not only a listed Companion: Companion flags
have gaps (finding 7b), and a Successor quoting a named man reports that man's words."""
import sys
P = r'C:\Hadith-Authenticity\engine\a2_classify2.py'
s = open(P, encoding='utf-8').read()
R = []
R.append(("UNNAMED_COMP = re.compile(",
          "SPEECH_VERBS = {'فقال', 'قال', 'يقول', 'فقالت', 'قالت', 'تقول', 'فيقول'}\n"
          "\n"
          "\n"
          "def quoted_speaker(tk):\n"
          "    \"\"\"v2 patch21b: a named man who speaks before the first Prophet mention («سألت رافع بن خديج …\n"
          "    فقال …»). Returns the name or None.\"\"\"\n"
          "    end = first_prophet(tk)\n"
          "    for j in range(1, end if end is not None else len(tk)):\n"
          "        if tk[j] in SPEECH_VERBS:\n"
          "            who = named_person(tk[:j])\n"
          "            if who:\n"
          "                return who\n"
          "    return None\n"
          "\n"
          "\n"
          "UNNAMED_COMP = re.compile("))
R.append(("        if huk == 'على عهد النبي' and status != 'companion' and not companion_before_prophet(zone):\n",
          "        if huk == 'على عهد النبي' and status != 'companion' and not companion_before_prophet(zone) \\\n"
          "                and not quoted_speaker(zone.split()):   # v2 patch21b\n"))
for a, b in R:
    n = s.count(a)
    if n != 1:
        sys.exit('match %d: %r' % (n, a[:90]))
    s = s.replace(a, b)
open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('a2patch21b: %d replacements' % len(R))
