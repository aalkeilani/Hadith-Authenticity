"""Extract attributed verdicts from Mizan al-I'tidal entries.

Triggers: 'qala X' attributions, verb forms (da''afahu/waththaqahu/
kadhdhabahu X), and al-Dhahabi's own voice ('qultu' / summary
clauses). Phrase tiers mirror the Jarh/Tahdhib ladders.
Output: uqayli_verdicts.jsonl
"""
import re, json

CRITICS = ['يحيى بن معين', 'أحمد بن حنبل', 'أبو حاتم', 'أبو زرعة', 'البخاري', 'النسائي',
           'الدارقطني', 'ابن عدي', 'ابن حبان', 'الخطيب', 'الحاكم', 'ابن الجوزي',
           'العقيلي', 'ابن شاهين', 'علي بن المديني', 'وكيع', 'شعبة', 'مالك',
           'سفيان الثوري', 'سفيان بن عيينة', 'يحيى بن سعيد', 'عبد الرحمن بن مهدي',
           'أبو داود', 'الترمذي', 'ابن سعد', 'العجلي', 'الفسوي', 'يعقوب بن سفيان',
           'ابن خراش', 'الساجي', 'الأزدي', 'ابن عبد البر', 'مسلم', 'أبو نعيم']
TRIGGERS = []
for c in CRITICS:
    TRIGGERS.append((re.compile(r'قال ' + re.escape(c) + r'[،:\s]'), c))
    TRIGGERS.append((re.compile(r'وقال ' + re.escape(c) + r'[،:\s]'), c))
VERBS = [(re.compile(r'ضعفه ([^\s،.]{2,}(?: [^\s،.]{2,}){0,2})'), (2, 1), 'ضعيف'),
         (re.compile(r'وثقه ([^\s،.]{2,}(?: [^\s،.]{2,}){0,2})'), (2, 3), 'ثقة'),
         (re.compile(r'كذبه ([^\s،.]{2,}(?: [^\s،.]{2,}){0,2})'), (0, 0), 'كذاب'),
         (re.compile(r'تركه ([^\s،.]{2,}(?: [^\s،.]{2,}){0,2})'), (1, 0), 'متروك')]
TRIGGERS.append((re.compile(r'قلت[:\s]'), 'العقيلي'))
for c in CRITICS:
    TRIGGERS.append((re.compile(r'سمعت ' + re.escape(c) + r' (?:قال|يقول)'), c))
UQAYLI_OWN = {'لا يتابع عليه': (2, 1), 'لا يتابع على حديثه': (2, 1),
              'غير محفوظ': (2, 1), 'ليس بمحفوظ': (2, 1), 'منكر الحديث': (2, 1),
              'لا يعرف': (2, 2), 'مجهول': (2, 2)}

PHRASES = [
    ('كذاب', (0, 0)), ('يضع الحديث', (0, 0)), ('وضاع', (0, 0)),
    ('متروك الحديث', (1, 0)), ('متروك', (1, 0)), ('ذاهب الحديث', (1, 0)), ('ساقط الرواية', (1, 0)),
    ('ساقط', (1, 0)), ('واه', (1, 0)), ('هالك', (1, 0)), ('متهم', (1, 1)),
    ('منكر الحديث', (2, 1)), ('ضعيف الحديث', (2, 1)), ('ضعيف', (2, 1)),
    ('ليس بقوي', (2, 1)), ('ليس بالقوي', (2, 1)), ('ليس بشيء', (2, 1)), ('ليس بذاك', (2, 1)),
    ('لين', (2, 1)), ('سيئ الحال', (2, 1)), ('لا يكتب حديثه', (2, 1)), ('لا يحتج به', (2, 1)),
    ('فيه نظر', (2, 1)), ('مجهول', (2, 2)), ('لا يعرف', (2, 2)), ('شيخ', (2, 2)),
    ('صالح الحديث', (2, 2)), ('يكتب حديثه', (2, 2)),
    ('لا بأس به', (2, 3)), ('ليس به بأس', (2, 3)), ('صدوق', (2, 3)), ('حسن الحديث', (2, 3)),
    ('ثقة ثبت', (2, 4)), ('ثقة متقن', (2, 4)), ('حجة', (2, 4)), ('ثقة', (2, 3)),
]

def map_phrase(window):
    for p, obs in PHRASES:
        if p in window:
            return p, obs
    return None, None

def clean(body):
    body = re.sub(r'\([^)]{0,14}\)', ' ', body)
    body = re.sub(r'\[[^\]]{0,30}\]', ' ', body)
    return body

def main():
    ents = [json.loads(l) for l in open('uqayli_entries.jsonl', encoding='utf-8')]
    out = []
    for e in ents:
        body = clean(e['body'])
        hits = []
        for pat, critic in TRIGGERS:
            for m in pat.finditer(body):
                hits.append((m.start(), m.end(), critic, None))
        for pat, obs, phrase in VERBS:
            for m in pat.finditer(body):
                name = m.group(1).strip()
                hits.append((m.start(), m.end(), name, (phrase, obs)))
        hits.sort()
        kept, last_end = [], -1
        for s, en, c, fixed in hits:
            if s >= last_end:
                kept.append((s, en, c, fixed))
                last_end = en
        for i, (s, en, critic, fixed) in enumerate(kept):
            if fixed:
                phrase, obs = fixed
            else:
                seg_end = kept[i + 1][0] if i + 1 < len(kept) else len(body)
                phrase, obs = map_phrase(body[en:seg_end][:80])
                if phrase is None:
                    continue
            out.append({'entry_idx': e['idx'], 'num': e['num'], 'header_raw': e['header_raw'],
                        'critic': critic, 'phrase': phrase, 'obs_2d': list(obs)})
        for p, obs in UQAYLI_OWN.items():
            if p in body and not any(v['phrase'] == p for v in out if v['entry_idx'] == e['idx']):
                out.append({'entry_idx': e['idx'], 'num': e['num'], 'header_raw': e['header_raw'],
                            'critic': 'العقيلي', 'phrase': p, 'obs_2d': list(obs)})
    with open('uqayli_verdicts.jsonl', 'w', encoding='utf-8') as f:
        for v in out:
            f.write(json.dumps(v, ensure_ascii=False) + '\n')
    from collections import Counter
    print('uqayli verdicts:', len(out), '| entries covered:', len({v['entry_idx'] for v in out}))
    for k, v in Counter(x['critic'] for x in out).most_common(12):
        print(f'  {v:6d}  {k}')

if __name__ == '__main__':
    main()
