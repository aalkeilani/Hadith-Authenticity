"""a2patch20: engine/a2_classify2.py, generic formula rules from the seed-97 hand sample.
Every replacement must match exactly once."""
import sys
P = r'C:\Hadith-Authenticity\engine\a2_classify2.py'
s = open(P, encoding='utf-8').read()
R = []
# 1. «أخطأ / أصاب / خالف السنة», «سنة الصلاة أن …»: a Companion's appeal to the Sunna (hukman)
R.append(("    ('من السنة', r'(?:^| )(?:من السنه|السنه ان|سنه ان|السنه في|(?:ف|و)?قالوا السنه|(?:ف|و)?قال السنه|(?:ف|و)?قالت السنه)(?: |$)'),\n",
          "    ('من السنة', r'(?:^| )(?:من السنه|السنه ان|سنه ان|السنه في|(?:ف|و)?قالوا السنه|(?:ف|و)?قال السنه|(?:ف|و)?قالت السنه"
          "|(?:اخطا|اخطات|اخطاتم|اصاب|اصبت|خالف|خالفت|خالفتم) السنه|سنه ال\\S+ ان)(?: |$)'),  # v2 patch20\n"))
# 2. «… قال: في الكتاب مرفوع»: a raf note
R.append(("RAF_NOTE = re.compile(r'(?:^| )(?:(?:وهو|هو) مرفوع|",
          "RAF_NOTE = re.compile(r'(?:^| )(?:(?:وهو|هو|الكتاب) مرفوع|"))
# 3. contact: «أتانا / جاءنا / زارنا رسول الله»
R.append(("                     r'|انه سال|انها سالت|انه اتي|انها اتت|انه سمع|انها سمعت)'\n",
          "                     r'|انه سال|انها سالت|انه اتي|انها اتت|انه سمع|انها سمعت'\n"
          "                     r'|اتانا|جاءنا|زارنا|اتاني|جاءني)'  # v2 patch20: first-person visit\n"))
# 4. «فذكر مثل / وذكر مثل»
R.append(("                   r'|ساق الحديث|بمعني حديث|مثل حديث|نحو حديث|بمثل حديث|ذكر مثل|نحوا من حديث|فذكر معناه|معناه'\n",
          "                   r'|ساق الحديث|بمعني حديث|مثل حديث|نحو حديث|بمثل حديث|ذكر مثل|فذكر مثل|وذكر مثل|نحوا من حديث|فذكر معناه|معناه'\n"))
# 5. de-labelling gates for MAWQUF / MAQTU: a short unit that ends on «مثل ذلك / نحو هذا الحديث», a fragment
#    opening («ثم …», «ولا …», «فيـ…»), a book / chapter heading read as matn, the compiler's own voice
R.append(("def ihala(zone):\n",
          "REF_TAIL = re.compile(r'(?:^| )(?:مثل|نحو|بمثل|بنحو) (?:ذلك|هذا)(?: الحديث)?\\s*$')   # v2 patch20\n"
          "FRAME_LEAD = re.compile(r'^(?:(?:انه|انها|ان) )?(?:(?:قال|قالت|يقول|تقول|فقال|فقالت)[:]? )?')\n"
          "FRAGMENT_OPEN = re.compile(r'^(?:ثم|وثم|ولا|ف[يتن]\\S{3,})(?: |$)')\n"
          "HEADING_OPEN = re.compile(r'^(?:كتاب \\S+ )?باب(?: |$)')\n"
          "COMPILER_VOICE = re.compile(r'(?:^| )(?:و?سالت محمد بن اسماعيل|و?سالت محمدا|قال ابو عيسي|قال ابو داود'\n"
          "                            r'|قال ابو عبد الرحمن)(?: |$)')\n"
          "\n"
          "\n"
          "def fragment_note(zone, matn):\n"
          "    \"\"\"v2 patch20: the text read as this unit's matn is not a whole report of the terminal's own.\"\"\"\n"
          "    z = FRAME_LEAD.sub('', zone, count=1)\n"
          "    if REF_TAIL.search(matn) and len(matn.split()) <= 25:\n"
          "        return 'a short unit that ends on a reference («%s»): the text is defined elsewhere' % REF_TAIL.search(matn).group().strip()\n"
          "    if FRAGMENT_OPEN.match(z):\n"
          "        return 'the matn opens mid-report («%s»): a fragment of a longer narrative' % z.split()[0]\n"
          "    if HEADING_OPEN.match(z):\n"
          "        return 'a book / chapter heading follows the terminal: no matn of his'\n"
          "    if COMPILER_VOICE.search(' '.join(zone.split()[:OPENING + 4])):\n"
          "        return 'the compiler\\'s own voice («%s»): a note, not a report' % COMPILER_VOICE.search(' '.join(zone.split()[:OPENING + 4])).group().strip()\n"
          "    return None\n"
          "\n"
          "\n"
          "def ihala(zone):\n"))
R.append(("            elif lab == 'MAWQUF' and unvocalized_command(zone):\n",
          "            elif fragment_note(zone, matn):\n"
          "                lab, reasons = 'UNRESOLVED', reasons + [fragment_note(zone, matn)]   # v2 patch20\n"
          "            elif lab == 'MAWQUF' and unvocalized_command(zone):\n"))
for a, b in R:
    n = s.count(a)
    if n != 1:
        sys.exit('match %d: %r' % (n, a[:90]))
    s = s.replace(a, b)
open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('a2patch20: %d replacements' % len(R))
