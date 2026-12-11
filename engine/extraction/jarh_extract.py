"""Extract attributed verdicts from segmented al-Jarh entries.

Triggers (critic-resolution rules), scanned left-to-right; a verdict
segment runs from its trigger to the next trigger. 'sami'tu abi
yaqulu dhalik' is a BIO attestation and is explicitly NOT a verdict.
Phrase -> (hon, mem) tiers mirror the Tahdhib lexicon ladders.
Output: jarh_verdicts.jsonl
"""
import re, json

# (pattern, critic) — order matters: first match wins at each position
TRIGGERS = [
    (r'سألت أبا زرعة[^.]{0,40}?فقال', 'أبو زرعة'),
    (r'سئل أبو زرعة[^.]{0,30}?فقال', 'أبو زرعة'),
    (r'قال أبو زرعة', 'أبو زرعة'),
    (r'سمعت أبا زرعة يقول', 'أبو زرعة'),
    (r'سمعت يحيى بن معين يقول', 'يحيى بن معين'),
    (r'سألت أبي[^.]{0,40}?فقال', 'أبو حاتم'),
    (r'سألته عنه فقال', 'أبو حاتم'),
    (r'سألته فقال', 'أبو حاتم'),
    (r'سئل أبي[^.]{0,30}?فقال', 'أبو حاتم'),
    (r'وسمعته يقول', 'أبو حاتم'),
    (r'سمعت أبي يقول(?! ذلك)', 'أبو حاتم'),
    (r'قال أبي', 'أبو حاتم'),
    (r'قال أبو محمد', 'ابن أبي حاتم'),
    (r'عن يحيى بن معين[^.]{0,20}?(?:أنه قال|فقال|قال)', 'يحيى بن معين'),
    (r'قال يحيى بن معين', 'يحيى بن معين'),
    (r'يعني ابن المديني[^.]{0,15}?قال', 'علي بن المديني'),
    (r'قال علي بن المديني', 'علي بن المديني'),
    (r'يعني ابن مهدي[^.]{0,15}?يقول', 'عبد الرحمن بن مهدي'),
    (r'قال عبد الرحمن بن مهدي', 'عبد الرحمن بن مهدي'),
    (r'قال أحمد بن حنبل', 'أحمد بن حنبل'),
    (r'قال مالك بن أنس', 'مالك بن أنس'),
    (r'قال وكيع', 'وكيع بن الجراح'),
    (r'قال شعبة', 'شعبة بن الحجاج'),
    (r'قال سفيان الثوري', 'سفيان الثوري'),
    (r'قال سفيان بن عيينة', 'سفيان بن عيينة'),
    (r'قال يحيى بن سعيد', 'يحيى بن سعيد القطان'),
    (r'قال الأوزاعي', 'الأوزاعي'),
    (r'قال البخاري', 'البخاري'),
    (r'قال أبو داود', 'أبو داود'),
    (r'قال النسائي', 'النسائي'),
]
TRIGGERS = [(re.compile(p), c) for p, c in TRIGGERS]

# phrase -> (hon, mem); searched in order, first hit in the window wins
PHRASES = [
    ('كذاب', (0, 0)), ('يضع الحديث', (0, 0)), ('وضاع', (0, 0)),
    ('متروك الحديث', (1, 0)), ('متروك', (1, 0)), ('ذاهب الحديث', (1, 0)), ('ساقط', (1, 0)),
    ('منكر الحديث', (2, 1)), ('ضعيف الحديث', (2, 1)), ('ضعيف', (2, 1)),
    ('ليس بقوي', (2, 1)), ('ليس بالقوي', (2, 1)), ('لين الحديث', (2, 1)), ('لين', (2, 1)),
    ('فيه نظر', (2, 1)), ('تكلموا فيه', (2, 1)), ('يتكلمون فيه', (2, 2)),
    ('مجهول', (2, 2)), ('لا أعرفه', (2, 2)), ('لا يعرف', (2, 2)),
    ('شيخ', (2, 2)), ('صالح الحديث', (2, 2)), ('يكتب حديثه', (2, 2)),
    ('لا بأس به', (2, 3)), ('ليس به بأس', (2, 3)), ('ما بحديثه بأس', (2, 3)),
    ('مستقيم الحديث', (2, 3)), ('أحاديثه مستقيمة', (2, 3)), ('حسن الحديث', (2, 3)),
    ('يدل حديثه على الصدق', (2, 3)),
    ('محله الصدق', (2, 3)), ('صدوق', (2, 3)),
    ('لا يحتج به', (2, 1)), ('لا يحتج بحديثه', (2, 1)), ('ليس بذاك', (2, 1)),
    ('لا يحمد حديثه', (2, 1)), ('صالح', (2, 2)),
    ('ثقة ثبت', (2, 4)), ('ثقة متقن', (2, 4)), ('ثقة حافظ', (2, 4)), ('حجة', (2, 4)),
    ('ثقة', (2, 3)), ('مأمون', (2, 3)), ('خيار', (2, 3)),
    ('لا أعلم إلا خيرا', (2, 3)), ('لا أعلم به بأسا', (2, 3)),
]

def map_phrase(window):
    for p, obs in PHRASES:
        if p in window:
            return p, obs
    return None, None

def main():
    ents = [json.loads(l) for l in open('jarh_entries.jsonl', encoding='utf-8')]
    out = []
    for e in ents:
        body = re.sub(r'\([^)]{0,14}\)', ' ', e['body'])
        body = re.sub(r'\[[^\]]{0,30}\]', ' ', body)
        hits = []
        for pat, critic in TRIGGERS:
            for m in pat.finditer(body):
                hits.append((m.start(), m.end(), critic))
        hits.sort()
        # dedup overlapping: keep earliest-start, drop hits starting inside a kept span's trigger
        kept = []
        last_end = -1
        for s, en, c in hits:
            if s >= last_end:
                kept.append((s, en, c))
                last_end = en
        for i, (s, en, critic) in enumerate(kept):
            seg_end = kept[i + 1][0] if i + 1 < len(kept) else len(body)
            window = body[en:seg_end][:90]
            phrase, obs = map_phrase(window)
            if phrase is None:
                continue
            out.append({'entry_idx': e['idx'], 'num': e['num'], 'header_raw': e['header_raw'],
                        'critic': critic, 'phrase': phrase, 'obs_2d': list(obs),
                        'window': window[:60]})
    with open('jarh_verdicts.jsonl', 'w', encoding='utf-8') as f:
        for v in out:
            f.write(json.dumps(v, ensure_ascii=False) + '\n')
    from collections import Counter
    print('verdicts extracted:', len(out), '| entries covered:', len({v['entry_idx'] for v in out}))
    for k, v in Counter(x['critic'] for x in out).most_common(12):
        print(f'  {v:6d}  {k}')
    for k, v in Counter(x['phrase'] for x in out).most_common(10):
        print(f'  {v:6d}  {k}')

if __name__ == '__main__':
    main()
