"""Musnad Ahmad unit segmentation, second version (decision 131, proposed).

musnad_segment.py with one change: whose section a hadith stands in. The first version knew only the headings «مسند X».
Most Companions are headed «حديث X», so their hadiths stayed in the section of the last «مسند», and the title pages
(«مسند الإمام أحمد بن حنبل») counted as a section. Here a section is opened by a line of its own that reads
[أول | بقية | باقي | تتمة | تمام | ومن | من | زيادة في] مسند / حديث / أحاديث + a name, cut at a comma, a bracket, a honorific or «عن النبي».
Group headings («مسند الشاميين», «حديث رجل من …») close the section before them and name nobody.
The units (numbers and bodies) are cut exactly as in musnad_segment.py.

Input (cwd): musnad_ahmad_raw.txt, the output of page_order.py for ahmad. Output: musnad_units.jsonl, sorted by number:
{num, section, body, continuation}. Standard library only.
"""
import json
import re
import unicodedata
from bisect import bisect_right

DIG = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
UNIT = re.compile(r'(?m)(?:^|[•])\s*([0-9]{1,5})\s*-\s+(?=(?:قال|حدثنا|حدثني|اخبرنا|انبانا|وحدثنا|وحدثني|واخبرنا|قرات|سمعت'
                  r'|املى|كتب|وقال رسول الله|وقال النبي))')
SECT = re.compile(r'(?m)^[^\S\n]*[\[(]?(?:(?:اول|بقيه|باقي|تتمه|تمام|ومن|من|زياده|في|تابع)[^\S\n]+)*(?:مسند|حديث|احاديث)[\])]?[^\S\n]+'
                  r'([^\n:"،.(\[\]]{3,150})(?:[،(\["][^\n]{0,150}|\]|(?<=يقال لها):[^\n]{0,60}|(?<=يقال له):[^\n]{0,60})?[^\S\n]*$')
NAME_END = re.compile(r'[،(\[]|\s+(?:رضي|رضوان|عن\s+(?:النبي|رسول)|صاحب|زوج|وكان|وهو|وقال|ويقال)(?:\s|$)|[\ufd40-\ufd4f\ufdfa\ufdfb]')


def devoc(s):
    """The spelling of the stored units (same as six_books_fusion10.devoc)."""
    s = re.sub('[\u064b-\u065f\u0670]', '', unicodedata.normalize('NFKC', s or ''))
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه'), ('ـ', '')):
        s = s.replace(a, b)
    return s


def segment(raw):
    txt = re.sub(r'--- \[صفحة \d+\] ---', '\n', raw)
    txt = re.sub(r'#+\s*الجزء\s*\d+\s*#+', '\n', txt)
    txt = re.sub(r'\(\s*[٠-٩\d]+\s*\)', ' ', txt)
    txt = devoc(txt).translate(DIG)
    heads = [(m.start(), NAME_END.split(m[1])[0].strip()) for m in SECT.finditer(txt)]
    at = [p for p, _ in heads]
    marks = list(UNIT.finditer(txt))
    out = []
    for i, m in enumerate(marks):
        body = txt[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(txt)].strip()
        k = bisect_right(at, m.start()) - 1
        out.append({'num': int(m[1]), 'section': heads[k][1] if k >= 0 else None, 'body': body,
                    'continuation': body.startswith(('وقال رسول الله', 'وقال النبي'))})
    return sorted(out, key=lambda u: u['num']), heads


if __name__ == '__main__':
    units, heads = segment(open('musnad_ahmad_raw.txt', encoding='utf-8').read())
    with open('musnad_units.jsonl', 'w', encoding='utf-8', newline='\n') as f:
        for u in units:
            f.write(json.dumps(u, ensure_ascii=False) + '\n')
    print('units', len(units), 'section headings', len(heads), 'distinct', len({h for _, h in heads}))
