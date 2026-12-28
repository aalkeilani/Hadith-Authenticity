"""a2patch21: engine/a2_classify2.py, two usul rules and two marker additions from the seed-109 sample.
Every replacement must match exactly once."""
import sys
P = r'C:\Hadith-Authenticity\engine\a2_classify2.py'
s = open(P, encoding='utf-8').read()
R = []
# 1. An unnamed Companion before the Prophet («عن أصحاب النبي», «رجلا صحب النبي», «رجل من أصحاب
#    رسول الله»): the chain is connected (an unnamed Companion does not cut it), not the terminal's mursal.
R.append(("def mursal_guard(zone, t, matn=''):\n",
          "UNNAMED_COMP = re.compile(r'(?:^| )(?:(?:اصحاب|صاحب|صحب|اصحابه) (?:النبي|رسول الله|نبي الله)'\n"
          "                          r'|(?:رجل|رجلا|رجال|بعض) من اصحاب)(?: |$)')   # v2 patch21\n"
          "\n"
          "\n"
          "def mursal_guard(zone, t, matn=''):\n"))
R.append(("        return 'a named man («%s») reports before the Prophet: not the terminal\\'s own mursal' % who\n",
          "        return 'a named man («%s») reports before the Prophet: not the terminal\\'s own mursal' % who\n"
          "    m = UNNAMED_COMP.search(' '.join(tk[:fp + 2]))\n"
          "    if m:   # v2 patch21\n"
          "        return 'an unnamed Companion («%s») stands before the Prophet: the chain is connected' % m.group().strip()\n"))
# 2. «على عهد / في زمان رسول الله» is hukman only on a Companion's word: after a later terminal it
#    stays only when a Companion is named before the formula (his report, carried by the terminal).
R.append(("        if huk in ('كنا نفعل', 'سبب النزول', 'عمل الصحابة') and status != 'companion':\n",
          "        if huk == 'على عهد النبي' and status != 'companion' and not companion_before_prophet(zone):\n"
          "            huk = None                   # v2 patch21: a Successor's «في زمان رسول الله» is his own account\n"
          "        if huk in ('كنا نفعل', 'سبب النزول', 'عمل الصحابة') and status != 'companion':\n"))
# 3. bare «بمعنى …» (e.g. «بمعنى إسناد عبيد الله») is an ihala
R.append(("                   r'|ساق الحديث|بمعني حديث|مثل حديث|",
          "                   r'|ساق الحديث|بمعني حديث|بمعني|مثل حديث|"))
# 4. «حتى …» opens mid-report
R.append(("FRAGMENT_OPEN = re.compile(r'^(?:ثم|وثم|ولا|ف[يتن]\\S{3,})(?: |$)')\n",
          "FRAGMENT_OPEN = re.compile(r'^(?:ثم|وثم|ولا|حتي|ف[يتن]\\S{3,})(?: |$)')   # patch21: «حتى»\n"))
for a, b in R:
    n = s.count(a)
    if n != 1:
        sys.exit('match %d: %r' % (n, a[:90]))
    s = s.replace(a, b)
open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('a2patch21: %d replacements' % len(R))
