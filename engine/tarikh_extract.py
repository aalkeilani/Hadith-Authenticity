"""Extract verdicts from al-Tarikh al-Kabir entries.

Al-Bukhari's own voice is the default sensor: his characteristic
phrases (فيه نظر، منكر الحديث، لا يتابع عليه...) are verdicts even
without قال البخاري. Attributed quotes (قال ابن معين...) override.
Silence (سكتوا عنه) is NOT extracted — it is not a verdict.
Output: tarikh_verdicts.jsonl
"""
import re, json, unicodedata

def devoc(s):
    s = unicodedata.normalize('NFKD', s)
    return ''.join(c for c in s if not unicodedata.combining(c))

CRITICS = ['يحيى بن معين', 'أحمد بن حنبل', 'أبو حاتم', 'أبو زرعة', 'النسائي',
           'الدارقطني', 'ابن عدي', 'ابن حبان', 'علي بن المديني', 'وكيع', 'شعبة',
           'سفيان الثوري', 'سفيان بن عيينة', 'يحيى بن سعيد', 'عبد الرحمن بن مهدي',
           'أبو داود', 'ابن سعد', 'العجلي', 'مسلم']
TRIGGERS = []
for c in CRITICS:
    TRIGGERS.append((re.compile(r'قال ' + re.escape(c) + r'[،:\s]'), c))
    TRIGGERS.append((re.compile(r'وقال ' + re.escape(c) + r'[،:\s]'), c))

PHRASES = [
    ('كذاب', (0, 0)), ('يضع الحديث', (0, 0)), ('وضاع', (0, 0)),
    ('متروك الحديث', (1, 0)), ('متروك', (1, 0)), ('ذاهب الحديث', (1, 0)),
    ('ساقط', (1, 0)), ('واه', (1, 0)), ('هالك', (1, 0)), ('متهم', (1, 1)),
    ('منكر الحديث', (2, 1)), ('فيه نظر', (2, 1)), ('ضعيف الحديث', (2, 1)), ('ضعيف', (2, 1)),
    ('ليس بقوي', (2, 1)), ('ليس بالقوي', (2, 1)), ('ليس بشيء', (2, 1)), ('ليس بذاك', (2, 1)),
    ('لا يتابع على حديثه', (2, 1)), ('لا يتابع عليه', (2, 1)), ('لا يحتج به', (2, 1)),
    ('لين', (2, 1)), ('لا يكتب حديثه', (2, 1)),
    ('مجهول', (2, 2)), ('لا يعرف', (2, 2)), ('شيخ', (2, 2)),
    ('صالح الحديث', (2, 2)), ('يكتب حديثه', (2, 2)),
    ('لا بأس به', (2, 3)), ('ليس به بأس', (2, 3)), ('صدوق', (2, 3)), ('حسن الحديث', (2, 3)),
    ('ثقة ثبت', (2, 4)), ('ثقة متقن', (2, 4)), ('حجة', (2, 4)), ('ثقة', (2, 3)),
]
BUKHARI_PHRASES = {'فيه نظر', 'منكر الحديث', 'لا يتابع على حديثه', 'لا يتابع عليه'}

def map_phrase(window):
    for p, obs in PHRASES:
        if p in window: return p, obs
    return None, None

def clean(body):
    body = devoc(body)
    body = re.sub(r'\([^)]{0,14}\)', ' ', body)
    body = re.sub(r'\[[^\]]{0,30}\]', ' ', body)
    return body

def main():
    ents = [json.loads(l) for l in open('tarikh_entries.jsonl', encoding='utf-8')]
    out = []
    for e in ents:
        body = clean(e['body'])
        hits = []
        for pat, critic in TRIGGERS:
            for m in pat.finditer(body):
                hits.append((m.start(), m.end(), critic))
        hits.sort()
        kept, last_end = [], -1
        for s, en, c in hits:
            if s >= last_end: kept.append((s, en, c)); last_end = en
        found = set()
        for i, (s, en, critic) in enumerate(kept):
            seg_end = kept[i + 1][0] if i + 1 < len(kept) else len(body)
            phrase, obs = map_phrase(body[en:seg_end][:80])
            if phrase is None: continue
            key = (critic, phrase)
            if key in found: continue
            found.add(key)
            out.append({'entry_idx': e['idx'], 'num': e['num'], 'header_raw': e['header_raw'],
                        'critic': critic, 'phrase': phrase, 'obs_2d': list(obs)})
        # al-Bukhari's own unattributed phrases
        for p, obs in PHRASES:
            if p in BUKHARI_PHRASES and p in body:
                key = ('البخاري', p)
                if key not in found:
                    found.add(key)
                    out.append({'entry_idx': e['idx'], 'num': e['num'], 'header_raw': e['header_raw'],
                                'critic': 'البخاري', 'phrase': p, 'obs_2d': list(obs)})
    with open('tarikh_verdicts.jsonl', 'w', encoding='utf-8') as f:
        for v in out: f.write(json.dumps(v, ensure_ascii=False) + '\n')
    from collections import Counter
    print('tarikh verdicts:', len(out), '| entries covered:', len({v['entry_idx'] for v in out}))
    for k, v in Counter(x['critic'] for x in out).most_common(10): print(f'  {v:6d}  {k}')
    for k, v in Counter(x['phrase'] for x in out).most_common(8): print(f'  phrase {v:6d}  {k}')

if __name__ == '__main__': main()
