"""Extract verdicts from al-Kamil entries (de-vocalized text).

Two channels:
  1. Ibn Adi's own closing assessment (critic = ibn 'adi): the LAST
     summary formula in the entry.
  2. Short attributions (qala/wa-qala X) with Jarh-ladder phrases.
Chain-embedded verdicts are wave 2 (not extracted here).
Output: kamil_verdicts.jsonl
"""
import re, json

CRITICS = ['يحيى بن معين', 'ابن معين', 'احمد بن حنبل', 'ابو حاتم', 'ابو زرعه', 'البخاري', 'النسائي',
           'الدارقطني', 'ابن حبان', 'ابو داود', 'علي بن المديني', 'وكيع', 'شعبه',
           'عبد الرحمن بن مهدي', 'يحيى بن سعيد', 'ابن سعد', 'العجلي', 'الترمذي']
TRIGGERS = []
for c in CRITICS:
    TRIGGERS.append((re.compile(r'قال ' + re.escape(c) + r'[،:\s]'), c))
    TRIGGERS.append((re.compile(r'وقال ' + re.escape(c) + r'[،:\s]'), c))

PHRASES = [
    ('كذاب', (0, 0)), ('يضع الحديث', (0, 0)),
    ('متروك الحديث', (1, 0)), ('متروك', (1, 0)), ('ذاهب الحديث', (1, 0)),
    ('منكر الحديث', (2, 1)), ('ضعيف الحديث', (2, 1)), ('ضعيف', (2, 1)),
    ('ليس بقوي', (2, 1)), ('ليس بالقوي', (2, 1)), ('ليس بشيء', (2, 1)), ('ليس بذاك', (2, 1)),
    ('لين', (2, 1)), ('لا يحتج به', (2, 1)), ('فيه نظر', (2, 1)),
    ('مجهول', (2, 2)), ('شيخ', (2, 2)), ('صالح الحديث', (2, 2)), ('يكتب حديثه', (2, 2)),
    ('لا باس به', (2, 3)), ('ليس به باس', (2, 3)), ('صدوق', (2, 3)),
    ('ثقه ثبت', (2, 4)), ('ثقه', (2, 3)),
]
ADI_SUMMARIES = [
    ('الى الضعف اقرب', (2, 1)), ('احاديثه مناكير', (2, 1)), ('منكر الحديث', (2, 1)),
    ('وهو ضعيف', (2, 1)), ('في بعض رواياته نظر', (2, 1)), ('وهو لين', (2, 1)),
    ('ممن يكتب حديثه', (2, 2)), ('يكتب حديثه', (2, 2)), ('وهو شيخ', (2, 2)),
    ('ارجو ان لا باس به', (2, 3)), ('ارجو انه لا باس به', (2, 3)), ('لا باس به', (2, 3)),
    ('الى الصدق اقرب', (2, 3)), ('وهو صدوق', (2, 3)), ('وهو ثقه', (2, 3)),
]

def map_phrase(window, table):
    for p, obs in table:
        if p in window:
            return p, obs
    return None, None

def main():
    ents = [json.loads(l) for l in open('kamil_entries.jsonl', encoding='utf-8')]
    out = []
    for e in ents:
        body = e['body']
        # channel 1: Ibn Adi's own — last summary match in the entry
        best = None
        for p, obs in ADI_SUMMARIES:
            j = body.rfind(p)
            if j >= 0 and (best is None or j > best[0]):
                best = (j, p, obs)
        if best:
            out.append({'entry_idx': e['idx'], 'num': e['num'], 'header_raw': e['header_raw'],
                        'critic': 'ابن عدي', 'phrase': best[1], 'obs_2d': list(best[2])})
        # channel 2: short attributions
        hits = []
        for pat, critic in TRIGGERS:
            for m in pat.finditer(body):
                hits.append((m.start(), m.end(), critic))
        hits.sort()
        kept, last_end = [], -1
        for s, en, c in hits:
            if s >= last_end:
                kept.append((s, en, c))
                last_end = en
        for i, (s, en, critic) in enumerate(kept):
            seg_end = kept[i + 1][0] if i + 1 < len(kept) else len(body)
            phrase, obs = map_phrase(body[en:seg_end][:70], PHRASES)
            if phrase is None:
                continue
            out.append({'entry_idx': e['idx'], 'num': e['num'], 'header_raw': e['header_raw'],
                        'critic': critic, 'phrase': phrase, 'obs_2d': list(obs)})
    with open('kamil_verdicts.jsonl', 'w', encoding='utf-8') as f:
        for v in out:
            f.write(json.dumps(v, ensure_ascii=False) + '\n')
    from collections import Counter
    print('kamil verdicts:', len(out), '| entries covered:', len({v['entry_idx'] for v in out}))
    for k, v in Counter(x['critic'] for x in out).most_common(10):
        print(f'  {v:6d}  {k}')

if __name__ == '__main__':
    main()
