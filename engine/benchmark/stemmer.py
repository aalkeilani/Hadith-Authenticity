"""Rank 5 stage 2: light Arabic stemmer for matn clustering.
Strips leading proclitics and trailing pronoun suffixes under Gemini's
round-90 guardrail: every strip step must leave a stem of >= 3 chars
(protects root-initial radicals وجد/فرض/بلغ/لبس/كذب). ب/ل/ك are
stripped only when an article follows (بالكتاب، كالبيت) — bare كتاب
keeps its radical ك; للـ is the ل+ال gemination; الله forms are never
article-stripped. Negation particles and number words pass through."""
PROTECTED = set('لا لم لن ليس ليست لكن لعل ليت لولا لو ان ما من'.split())
NUMBERS = set('واحد اثنان اثنين ثلاثة اربعة اربع خمسة خمس ستة ست سبعة سبع ثمانية ثمان تسعة تسع عشرة عشر مائة ماة الف الفان مائتان مائتين'.split())
_PRON = ('هما', 'هم', 'هن', 'ها', 'كم', 'نا', 'ني', 'ه', 'ك', 'ي')

def stem(tok):
    if tok in PROTECTED or tok in NUMBERS or len(tok) <= 3:
        return tok
    t = tok
    for _ in range(2):
        if len(t) > 3 and t[0] in 'وف':
            t = t[1:]
        else:
            break
    if t.startswith('لل') and len(t) - 2 >= 3:
        t = t[2:]                       # ل + ال gemination: للكتاب -> كتاب
    elif len(t) > 3 and t[0] in 'بلك' and t[1:].startswith('ال') and len(t) - 3 >= 3:
        t = t[3:]                       # بالحديث -> حديث ; كالبيت -> بيت
    elif t.startswith('ال') and len(t) - 2 >= 3 and t != 'الله':
        t = t[2:]
    if t.endswith('الله'):
        return t  # the ه of الله is not a pronoun suffix
    for suf in _PRON:
        if t.endswith(suf) and len(t) - len(suf) >= 3:
            t = t[:len(t) - len(suf)]
            break
    return t
