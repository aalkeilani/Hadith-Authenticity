"""Extract Ibn Hibban's own verdicts from al-Majruhin entries.

His verdict prose sits at the entry head, before the quoted evidence
(أخبرنا/حدثنا isnads). Scan the head window (~400 chars) with
word-boundary phrase matching; critic is ابن حبان throughout.
Output: majruhin_verdicts.jsonl (one row per distinct phrase)
"""
import re, json

PHRASES = [
    ('كذاب', (0, 0)), ('يضع الحديث', (0, 0)), ('يروي الموضوعات', (0, 0)), ('وضاع', (0, 0)),
    ('متروك الحديث', (1, 0)), ('متروك', (1, 0)), ('ذاهب الحديث', (1, 0)),
    ('ساقط', (1, 0)), ('واه', (1, 0)), ('هالك', (1, 0)), ('متهم', (1, 1)),
    ('منكر الحديث', (2, 1)), ('ضعيف الحديث', (2, 1)), ('ضعيف', (2, 1)),
    ('ليس بقوي', (2, 1)), ('ليس بالقوي', (2, 1)), ('ليس بشيء', (2, 1)), ('ليس بذاك', (2, 1)),
    ('لا يجوز الاحتجاج', (2, 1)), ('لا يحتج به', (2, 1)), ('لا يكتب حديثه', (2, 1)),
    ('يروي المناكير', (2, 1)), ('ينفرد بالمناكير', (2, 1)), ('ينفرد بمناكير', (2, 1)),
    ('يخطئ كثيرا', (2, 1)), ('كثير الخطأ', (2, 1)), ('فاحش الخطأ', (2, 1)),
    ('كثير الوهم', (2, 1)), ('سيئ الحفظ', (2, 1)), ('ساء حفظه', (2, 1)),
    ('لا يشبه حديثه', (2, 1)), ('فيه نظر', (2, 1)), ('اختلط', (2, 1)), ('لين', (2, 1)),
    ('مجهول', (2, 2)), ('لا يعرف', (2, 2)), ('شيخ', (2, 2)),
    ('صالح الحديث', (2, 2)), ('يكتب حديثه', (2, 2)), ('ربما أخطأ', (2, 2)), ('ربما خالف', (2, 2)),
    ('لا بأس به', (2, 3)), ('ليس به بأس', (2, 3)), ('صدوق', (2, 3)),
    ('مستقيم الحديث', (2, 3)), ('حسن الحديث', (2, 3)),
    ('ثقة ثبت', (2, 4)), ('ثقة متقن', (2, 4)), ('حجة', (2, 4)), ('ثقة', (2, 3)),
]
PATS = [(p, obs, re.compile(r'(?<![أ-ي])' + re.escape(p) + r'(?![أ-ي])')) for p, obs in PHRASES]

def main():
    ents = [json.loads(l) for l in open('majruhin_entries.jsonl', encoding='utf-8')]
    out = []
    for e in ents:
        body = re.sub(r'\([^)]{0,14}\)', ' ', e['body'])
        cut = len(body)
        for marker in ['أخبرنا', 'حدثنا', 'سمعت جعفر', 'قال أبو حاتم']:
            j = body.find(marker)
            if 0 <= j < cut: cut = j
        head = body[:min(cut, 400)]
        seen = set()
        for p, obs, pat in PATS:
            if p in seen: continue
            if pat.search(head):
                seen.add(p)
                out.append({'entry_idx': e['idx'], 'num': e['num'], 'header_raw': e['header_raw'],
                            'critic': 'ابن حبان', 'phrase': p, 'obs_2d': list(obs)})
    with open('majruhin_verdicts.jsonl', 'w', encoding='utf-8') as f:
        for v in out: f.write(json.dumps(v, ensure_ascii=False) + '\n')
    from collections import Counter
    print('majruhin verdicts:', len(out), '| entries covered:', len({v['entry_idx'] for v in out}))
    for k, v in Counter(x['phrase'] for x in out).most_common(12): print(f'  {v:6d}  {k}')

if __name__ == '__main__': main()
