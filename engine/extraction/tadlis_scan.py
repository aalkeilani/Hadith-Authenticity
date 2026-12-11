# tadlis_scan.py — Hadith Authenticity Engine
# Role: Deterministic tadlis (concealment) tier recovery (rounds 40-42): Taqrib grade-text hits plus subject-attached constructions in located spans, with a negation guard and stopgap overrides.
# Inputs: tahdhib_merged_v33.jsonl; tahdhib_pages.jsonl; spans.
# Outputs: tadlis_tiers.json (107 rows: tier 3 x57, tier 2 x32, tier 4 x18).
# Prototype origin: ~/workspace/hadith-library/prototype/tadlis_scan.py
#
"""Deterministic tadlis tier recovery (round 40/41).

Sources, in order:
1. Taqrib grade_raw containing the دلس root (join-carried text).
2. The narrator's located Tahdhib span text (char offsets in spans.json
   into the sequence-ordered, separator-free page concatenation),
   دلس root with a negation guard.
Tier from Taqrib grade (metadata use only): ثقة -> 2, صدوق/other -> 3,
ضعيف or كثير/فاحش التدليس -> 4. A stopgap table for the famous mudallisun
overrides, matched ONLY against the header core (first 80 chars) so
passing mentions in long headers cannot fire it.
"""
import json, re, bisect, unicodedata
from collections import Counter

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    for a, b in {'إ': 'ا', 'أ': 'ا', 'آ': 'ا', 'ة': 'ه', 'ى': 'ي', 'ؤ': 'و', 'ئ': 'ي'}.items():
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s)

rows = [json.loads(l) for l in open('tahdhib_merged_v33.jsonl', encoding='utf-8')]
DLS = re.compile(r'(يدلس|مدلس|بالتدليس|التدليس|دلس)')
NEG = re.compile(r'(لا يدلس|لم يدلس|ليس بمدلس|ترك التدليس)')
STOPGAP = {'سليمان بن مهران': 3, 'قتاده بن دعامه': 3, 'عمرو بن عبد الله السبيعي': 3,
           'عبد الملك بن عبد العزيز بن جريج': 3, 'الحسن بن ابي الحسن': 3,
           'هشيم بن بشير': 3, 'بقيه بن الوليد': 4, 'محمد بن اسحاق بن يسار': 4,
           'الوليد بن مسلم': 4, 'الحجاج بن ارطاه': 4,
           'سفيان بن سعيد': 2, 'سفيان بن عيينه': 2}

def tier_from_grade(grade, ctx):
    if 'كثير التدليس' in ctx or 'فاحش' in ctx:
        return 4
    if grade.startswith('ثقه') or grade.startswith('ثقة'):
        return 2
    if 'ضعيف' in grade:
        return 4
    return 3

tiers = {}
for i, r in enumerate(rows):
    grade = (r.get('taqrib') or {}).get('grade_raw') or ''
    if DLS.search(grade) and not NEG.search(grade):
        tiers[i] = tier_from_grade(grade, grade)

pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p['sequence_num'])
full = ''.join(p.get('body') or '' for p in pages)
spans = {int(k): v for k, v in json.load(open('spans.json', encoding='utf-8')).items()}
starts = sorted(spans.values())
for uid, st in spans.items():
    if uid in tiers:
        continue
    j = bisect.bisect_right(starts, st)
    en = starts[j] if j < len(starts) else len(full)
    text = norm(full[st:min(en, st + 60000)])
    m = DLS.search(text)
    if not m or NEG.search(text[max(0, m.start() - 40):m.start() + 10]):
        continue
    grade = (rows[uid].get('taqrib') or {}).get('grade_raw') or ''
    tiers[uid] = tier_from_grade(grade, text[m.start():m.start() + 60])

n_over = 0
for i, r in enumerate(rows):
    core_h = norm(r.get('header') or '')[:80]
    for k, v in STOPGAP.items():
        if k in core_h:
            if tiers.get(i) != v:
                tiers[i] = v
                n_over += 1
            break
print('mudallis rows:', len(tiers), '| tiers:', Counter(tiers.values()),
      '| stopgap core overrides:', n_over)
json.dump({str(k): v for k, v in tiers.items()},
          open('tadlis_tiers.json', 'w', encoding='utf-8'))
for probe in ['الاعمش', 'قتاده', 'الثوري', 'بن عيينه', 'السبيعي']:
    print(probe, '->', [(u, t) for u, t in tiers.items()
                         if probe in norm(rows[u].get('header') or '')[:80]][:4])
