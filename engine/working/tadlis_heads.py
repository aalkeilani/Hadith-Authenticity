#!/usr/bin/env python3
"""Extract the narrator name-head from each Tabaqat entry body."""
import json, re
entries = json.load(open('tabaqat_entries.json', encoding='utf-8'))
SIGLA = {'ع', 'خ', 'م', 'د', 'ت', 'س', 'ق', '٤', 'بخ', 'مق', 'خت', 'ل', 'تمييز', 'ر', 'زه', 'مد', 'عخ', 'فق', '٤'}
STOP = {'الحافظ', 'صاحب', 'محدث', 'عالم', 'الفقيه', 'القاضي', 'شيخ', 'تابعي', 'مشهور', 'أحد',
        'كان', 'ضعفه', 'مختلف', 'أكثر', 'سمع', 'يروى', 'يروي', 'روى', 'له', 'وقد', 'وصفه',
        'ثقة', 'صدوق', 'ضعيف', 'متفق', 'نسبه', 'إمام', 'الإمام', 'من', 'في',
        'وهو', 'وهي', 'المعروف', 'المشهور', 'المكثر', 'أخو', 'نزيل', 'صاحبهم', 'قال', 'قالوا', 'عن', 'وعن', 'صح'}
def head_of(body):
    toks = body.replace('\n', ' ').split()
    out = []
    i = 0
    # skip bleed remnants and sigla
    while i < len(toks) and (toks[i] in ('الله', 'تعالى', 'رحمه') or toks[i] in SIGLA):
        i += 1
    for t in toks[i:]:
        if t in STOP and len(out) >= 2: break
        out.append(t)
        if len(out) >= 9: break
    return ' '.join(out)
for e in entries:
    e['head'] = head_of(e['body'])
json.dump(entries, open('tabaqat_entries.json', 'w', encoding='utf-8'), ensure_ascii=False)
for e in entries:
    print(e['num'], '| t', e['tier'], '|', e['head'])
