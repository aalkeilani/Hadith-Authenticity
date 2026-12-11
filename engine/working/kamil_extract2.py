"""Al-Kamil wave 2: chain-embedded verdicts.
Backward attribution: for every ladder-phrase occurrence, search
the preceding ~140 chars for the NEAREST attribution (قال X /
سمعت X يقول / عن X قال / ذكر عن X / سئل X / قيل لـX / قال أبو أحمد
= Ibn Adi self-reference). Subject guard: if a name directly
follows the attribution colon, it must share a token with the
entry subject's header core, else the verdict is about someone
else and is rejected. Deduped against wave 1 on
(entry_idx, critic, phrase). Output: kamil_verdicts2.jsonl
"""
import re, json
from collections import Counter

CRITICS = ['يحيى بن معين', 'ابن معين', 'احمد بن حنبل', 'ابو حاتم', 'ابو زرعه', 'البخاري', 'النسائي',
           'الدارقطني', 'ابن حبان', 'ابو داود', 'علي بن المديني', 'وكيع', 'شعبه',
           'عبد الرحمن بن مهدي', 'يحيى بن سعيد', 'ابن سعد', 'العجلي', 'الترمذي', 'ابن عدي']
PHRASES = [
    ('كذاب', (0, 0)), ('يضع الحديث', (0, 0)),
    ('متروك الحديث', (1, 0)), ('متروك', (1, 0)), ('ذاهب الحديث', (1, 0)),
    ('منكر الحديث', (2, 1)), ('ضعيف الحديث', (2, 1)), ('ضعيف', (2, 1)),
    ('ليس بقوي', (2, 1)), ('ليس بالقوي', (2, 1)), ('ليس بشيء', (2, 1)), ('ليس بذاك', (2, 1)),
    ('لين', (2, 1)), ('لا يحتج به', (2, 1)), ('فيه نظر', (2, 1)),
    ('مجهول', (2, 2)), ('شيخ', (2, 2)), ('صالح الحديث', (2, 2)),
    ('لا يكتب حديثه', (2, 1)), ('يكتب حديثه', (2, 2)),
    ('لا باس به', (2, 3)), ('ليس به باس', (2, 3)), ('صدوق', (2, 3)),
    ('ليس بثقه', (2, 1)), ('ثقه ثبت', (2, 4)), ('ثقه', (2, 3)),
]
PHR_MAP = dict(PHRASES)
PHR_RE = re.compile('|'.join(re.escape(p) for p in sorted(PHR_MAP, key=len, reverse=True)))
MAJHUL_RE = re.compile(r'مجهول(?!ين|ون|ات)')

ATTR_PATTERNS = []
for c in CRITICS:
    ec = re.escape(c).replace('ى', '[ىي]')
    ATTR_PATTERNS.append(re.compile(r'(?:^|[،.\s])و?قال ' + ec + r'[،:\s]'))
    ATTR_PATTERNS.append(re.compile(r'سمعت ' + ec + r' (?:يقول|قال)'))
    ATTR_PATTERNS.append(re.compile(r'عن ' + ec + r' قال'))
    ATTR_PATTERNS.append(re.compile(r'ذكر عن ' + ec))
    ATTR_PATTERNS.append(re.compile(r'سئل ' + ec))
    ATTR_PATTERNS.append(re.compile(r'قيل ل' + ec))
    ATTR_PATTERNS.append(re.compile(ec + r' قال[،:\s]'))
ATTR_PATTERNS.append(re.compile(r'(?:^|[،.\s])و?قال ابو احمد[،:\s]'))
ATTR_PATTERNS.append(re.compile(r'(?:^|[،.\s])و?قال الشيخ[،:\s]'))
CRITIC_OF = {}
for c in CRITICS:
    CRITIC_OF[c] = c
SELF_REF = 'ابو احمد'

def find_attribution(window):
    best = None  # (start, critic)
    for pat in ATTR_PATTERNS:
        for m in pat.finditer(window):
            if best is None or m.end() > best[1]:
                txt = m.group(0)
                critic = None
                for c in CRITICS:
                    if c in txt:
                        critic = c; break
                if critic is None and (SELF_REF in txt or 'الشيخ' in txt):
                    critic = 'ابن عدي'
                if critic:
                    best = (m.start(), m.end(), critic)
    return best

def main():
    ents = [json.loads(l) for l in open('kamil_entries.jsonl', encoding='utf-8')]
    wave1 = [json.loads(l) for l in open('kamil_verdicts.jsonl', encoding='utf-8')]
    seen = {(v['entry_idx'], v['critic'], v['phrase']) for v in wave1}
    out = []
    stats = Counter()
    for e in ents:
        body = e['body']
        hdr_core = set(re.split(r'[،\s]+', e['header_raw'])[:4])
        for m in PHR_RE.finditer(body):
            phrase = m.group(0)
            if phrase == 'مجهول' and not MAJHUL_RE.match(body, m.start()):
                stats['majhul_suffix'] += 1
                continue
            if phrase == 'ثقه' and m.start() > 0 and body[m.start() - 1] in ('ق', 'و'):
                stats['waththaqahu_verb'] += 1
                continue
            if phrase == 'لين':
                before = body[m.start() - 1] if m.start() > 0 else ' '
                after = body[m.end()] if m.end() < len(body) else ' '
                if before not in ' ،.؛:' or after not in ' ،.؛:':
                    stats['layn_substring'] += 1
                    continue
            # skip شيخ as standalone (narrative opener noise, as in majruhin)
            if phrase == 'شيخ':
                continue
            win_start = max(0, m.start() - 140)
            window = body[win_start:m.start()]
            att = find_attribution(window)
            if not att:
                stats['no_attribution'] += 1
                continue
            a_start, a_end, critic = att
            between = window[a_end:]
            if 'عندي' in between:
                critic = 'ابن عدي'
            # subject guard: name right after a colon
            nm = re.match(r'\s*[:：]\s*([^\s،.]{2,20}(?:\s+بن\s+[^\s،.]{2,20})?)', between)
            if nm:
                named = set(re.split(r'[،\s]+', nm.group(1)))
                if named and not (named & hdr_core):
                    stats['other_subject'] += 1
                    continue
            nm2 = re.search(r'قال\s+([^\s،.]{2,20})\s+بن\s', between)
            if nm2 and nm2.group(1) not in hdr_core:
                stats['other_subject_named'] += 1
                continue
            nm3 = re.search(r'([^\s،.]{2,20})\s+بن\s+[^\s،.]{2,20}(?:\s+[^\s،.]{2,20})?[،\s]*$', between[-45:])
            if nm3 and nm3.group(1) not in hdr_core and nm3.group(1) not in ('ابو', 'ابا'):
                stats['other_subject_proximity'] += 1
                continue
            key = (e['idx'], critic, phrase)
            if key in seen:
                stats['dup_wave1_or_self'] += 1
                continue
            seen.add(key)
            out.append({'entry_idx': e['idx'], 'num': e['num'], 'header_raw': e['header_raw'],
                        'critic': critic, 'phrase': phrase, 'obs_2d': list(PHR_MAP[phrase]),
                        'wave': 2, 'pos': m.start()})
            stats['kept'] += 1
    with open('kamil_verdicts2.jsonl', 'w', encoding='utf-8') as f:
        for v in out:
            f.write(json.dumps(v, ensure_ascii=False) + '\n')
    print('wave-2 new verdicts:', len(out), '| entries:', len({v['entry_idx'] for v in out}))
    print('stats:', dict(stats))
    print('by critic:', Counter(v['critic'] for v in out).most_common(10))

if __name__ == '__main__':
    main()
