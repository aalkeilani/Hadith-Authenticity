"""a2hdr22: header docstring of engine/a2_classify2.py brought up to patches 20, 21 and 21b (text only)."""
import sys
P = r'C:\Hadith-Authenticity\engine\a2_classify2.py'
s = open(P, encoding='utf-8').read()
a = "Unchanged: rulings 1-4 and 6-8 (already in the draft).\nDraft header follows.\n"
b = ("  * Hand sample (seed 97, e12): Six-Book MURSAL 14/20, Musnad MURSAL 6/10, Item-6 MURSAL 9/10,\n"
     "    «كنا» HUKMAN 14/15, other HUKMAN 8/10, Six-Book MAWQUF 8/15, Musnad MAWQUF 3/10, Six-Book MAQTU\n"
     "    7/10, Musnad MAQTU 1/5, raf MUSNAD 5/5. Fixes (patch 20): «أخطأ / أصاب / خالف السنة» and «سنة\n"
     "    الـX أن» are «من السنة»; «الكتاب مرفوع» is a raf note; «أتانا / جاءنا / زارنا / أتاني / جاءني\n"
     "    رسول الله» is contact; «فذكر مثل / وذكر مثل» is iḥāla; a MAWQUF / MAQTU is UNRESOLVED when its\n"
     "    matn opens mid-report («ثم», «ولا», «فيـ…»), is a heading («باب»), a reference tail, a frame\n"
     "    lead or the compiler's own voice (fragment_note).\n"
     "  * Hand sample (seed 109, e13): Six-Book MURSAL 14/20, Musnad MURSAL 3/10, Item-6 MURSAL 9/10,\n"
     "    «كنا» HUKMAN 12/15, other HUKMAN 8/10, Six-Book MAWQUF 5/15, Musnad MAWQUF 6/10, Six-Book\n"
     "    MAQTU 2/10, Musnad MAQTU 1/5, raf MUSNAD 5/5. Fixes (patch 21, 21b): an unnamed Companion\n"
     "    before the Prophet («عن أصحاب النبي», «رجلا صحب النبي») withholds a MURSAL (UNNAMED_COMP);\n"
     "    «على عهد / في زمان النبي» after a non-Companion terminal counts only when a Companion is named,\n"
     "    or a named man is quoted (quoted_speaker), before it; bare «بمعنى» is iḥāla; «حتى» opens\n"
     "    mid-report. Patch 21 changes 6 of seed 109's 140 sampled units: 5 wrong labels become\n"
     "    UNRESOLVED; 1 right ḥukman, lost by 21, is restored by 21b.\n"
     + a)
if s.count(a) != 1:
    sys.exit('match %d' % s.count(a))
s = s.replace(a, b)
open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('a2hdr22: header updated')
