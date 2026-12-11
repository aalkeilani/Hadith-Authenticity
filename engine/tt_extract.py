"""Rank 3: extract verdicts from Tahdhib al-Tahdhib قلت zones ONLY.
Attribution: quoted critic inside the zone (Gemini guardrail 3);
unattributed lexicon verdicts -> Ibn Hajar's synthesis voice.
Ibn Hibban Thiqat mentions -> listings (excluded from verdicts).
Relational defect templates -> pair candidates (guardrail 4)."""
import json, re
from collections import Counter, defaultdict
import importlib.util, sys
spec = importlib.util.spec_from_file_location('r2r', 'rank2_reduce.py')
r2r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r2r)
reduce_group = r2r.reduce_group
from daraq_bind import bind, rows as V48E

lex = json.load(open('lexicon_axis.json', encoding='utf-8'))
PHRASES = sorted({e['phrase'] for e in lex if not e.get('override_for')}, key=len, reverse=True)
ptab = json.load(open('phrase_table_2d.json', encoding='utf-8'))
if isinstance(ptab, dict): PHRASES = sorted(set(PHRASES) | set(ptab.keys()), key=len, reverse=True)
print('phrase inventory:', len(PHRASES))

CRITICS = [
    ('أبو الحسن الدارقطني', 'الدارقطني'), ('الدارقطني', 'الدارقطني'),
    ('أحمد بن عبد الله العجلي', 'أحمد بن عبد الله العجلي'), ('العجلي', 'العجلي'),
    ('ابن حبان', 'ابن حبان'), ('الحاكم أبو عبد الله', 'الحاكم'), ('الحاكم', 'الحاكم'),
    ('الذهبي', 'الذهبي'), ('ابن عدي', 'ابن عدي'), ('ابن القطان', 'ابن القطان'),
    ('ابن شاهين', 'ابن شاهين'), ('ابن خزيمة', 'ابن خزيمة'), ('ابن عبد البر', 'ابن عبد البر'),
    ('الخطيب', 'الخطيب'), ('البيهقي', 'البيهقي'), ('ابن الجوزي', 'ابن الجوزي'),
    ('النسائي', 'النسائي'), ('البخاري', 'البخاري'), ('أبو حاتم', 'أبو حاتم'),
    ('يحيى بن معين', 'يحيى بن معين'), ('ابن معين', 'يحيى بن معين'),
    ('أحمد بن حنبل', 'أحمد بن حنبل'), ('أحمد', 'أحمد بن حنبل'),
    ('علي بن المديني', 'علي بن المديني'), ('ابن المديني', 'علي بن المديني'),
    ('أبو زرعة', 'أبو زرعة'), ('ابن سعد', 'ابن سعد'), ('الساجي', 'زكريا بن يحيى الساجي'),
    ('العقيلي', 'أبو جعفر العقيلي'), ('الجوزجاني', 'إبراهيم بن يعقوب الجوزجاني'),
    ('ابن حزم', 'ابن حزم'), ('المزي', 'المزي'), ('أبو داود', 'أبو داود'),
    ('الترمذي', 'الترمذي'), ('مسلم', 'مسلم'), ('ابن أبي حاتم', 'عبد الرحمن بن أبي حاتم'),
    ('وكيع', 'وكيع'), ('شعبة', 'شعبة'), ('سفيان الثوري', 'سفيان الثوري'), ('ابن المبارك', 'ابن المبارك'),
    ('الفسوي', 'يعقوب بن سفيان'), ('يعقوب بن سفيان', 'يعقوب بن سفيان'),
    ('ابن عمار', 'ابن عمار'), ('دحيم', 'دحيم'), ('أبو نعيم', 'أبو نعيم'),
]
ATTR = re.compile(r'(وقال|قال|وذكر|ذكره|وذكره|وقال أيضا|وفي الثقات عن|وقال في موضع آخر)\s+')
LISTING = re.compile(r'ذكره? ابن حبان في (كتاب )?الثقات|ذكره? في الثقات')
EVAL_HINT = re.compile(r'ثقه|ضعيف|صدوق|ليس|وهم|خطا|منكر|متروك|مجهول|شيخ|صالح|حجه|ثبت|لين|واهي|كذاب|متهم|يكتب حديثه|لا باس|سيئ|رديء|مضطرب|يغرب|ينفرد|يخالف|يعتبر|يحتج')

def find_phrases(text):
    found = []
    for p in PHRASES:
        if p and p in text: found.append(p)
    # drop phrases that are substrings of a longer found phrase at the same place
    out = []
    for p in found:
        if not any(p != q and p in q for q in found): out.append(p)
    return out

entries = [json.loads(l) for l in open('tt_entries.jsonl', encoding='utf-8')]
tmap = {int(k): v for k, v in json.load(open('tt_entity_map.json', encoding='utf-8')).items()}
verdicts, listings, residue, pairs = [], [], [], []
stats = Counter()
for e in entries:
    body = e['body']
    if 'قلت' not in body: continue
    stats['entries_with_qult'] += 1
    zones = body.split('قلت')[1:]
    for zone in zones:
        zone = zone.strip(' :\n')
        if len(zone) < 8: continue
        stats['zones'] += 1
        # split into attribution segments
        segs = []
        marks = list(ATTR.finditer(zone))
        if marks:
            head = zone[:marks[0].start()]
            if head.strip(): segs.append((None, head))
            for i, m in enumerate(marks):
                tail = zone[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(zone)]
                segs.append((tail, m.group(0)))
        else:
            segs = [(None, zone)]
        for tail, marker in segs:
            if tail is None: continue
            seg = tail
            critic = None
            if marker is not None:
                head_tokens = seg.strip().split()
                joined = ' '.join(head_tokens[:5])
                for surf, canon in sorted(CRITICS, key=lambda x: -len(x[0])):
                    if joined.startswith(surf) or seg.strip().startswith(surf):
                        critic = canon; seg = seg.strip()[len(surf):].lstrip(' :في')
                        break
                if critic is None and ('ابن حبان' in seg[:30] or 'الثقات' in seg[:40]):
                    critic = 'ابن حبان'
            if LISTING.search((marker or '') + ' ' + tail) and (critic == 'ابن حبان' or 'ابن حبان' in tail[:40]):
                listings.append({'tt_idx': e['tt_idx'], 'entity': tmap.get(e['tt_idx']), 'window': tail[:160]})
                stats['listings'] += 1
                continue
            phrases = find_phrases(seg)
            if phrases and critic is not None:
                for p in phrases:
                    g = {'critic': critic, 'phrases': [p]}
                    obs, spread = reduce_group(g)
                    if obs != [None, None]:
                        verdicts.append({'tt_idx': e['tt_idx'], 'entity': tmap.get(e['tt_idx']),
                                         'critic': critic, 'phrase': p, 'obs_2d': obs,
                                         'window': (marker or '') + ' ' + tail[:170]})
                        stats['verdicts'] += 1
            elif phrases and critic is None:
                for p in phrases:
                    g = {'critic': 'ابن حجر', 'phrases': [p]}
                    obs, spread = reduce_group(g)
                    if obs != [None, None]:
                        verdicts.append({'tt_idx': e['tt_idx'], 'entity': tmap.get(e['tt_idx']),
                                         'critic': 'ابن حجر', 'phrase': p, 'obs_2d': obs,
                                         'window': tail[:170], 'synthesis': True})
                        stats['verdicts_synthesis'] += 1
            elif critic is not None and EVAL_HINT.search(seg) and len(seg) >= 15:
                residue.append({'tt_idx': e['tt_idx'], 'entity': tmap.get(e['tt_idx']),
                                'critic_hint': critic, 'segment': seg[:300]})
                stats['residue'] += 1
        # relational templates over the whole zone
        ent = tmap.get(e['tt_idx'])
        if ent is not None:
            for pat, kind in ((r'يروي عن ([^،.؛]{3,40}?) المناكير', 'narrates_manakir'),
                              (r'روى عن ([^،.؛]{3,40}?) المناكير', 'narrates_manakir'),
                              (r'يخطئ في حديث ([^،.؛]{3,40})', 'errs_in_hadith_of'),
                              (r'مضطرب الحديث عن ([^،.؛]{3,40})', 'mudtarib_from'),
                              (r'مضطرب في حديث ([^،.؛]{3,40})', 'mudtarib_from'),
                              (r'في حديثه عن ([^،.؛]{3,40}?)(?: ضعف| وهم| خطأ| مناكير| اضطراب)', 'defect_in_hadith_of')):
                for m in re.finditer(pat, zone):
                    pairs.append({'tt_idx': e['tt_idx'], 'entity': ent, 'kind': kind,
                                  'teacher_raw': m.group(1).strip(), 'window': zone[max(0, m.start()-40):m.end()+30]})
                    stats['pair_candidates'] += 1
print(stats)
for name, data in (('tt_verdicts.jsonl', verdicts), ('tt_listings.jsonl', listings),
                   ('tt_residue.jsonl', residue), ('tt_pairs_raw.jsonl', pairs)):
    with open(name, 'w', encoding='utf-8') as f:
        for r in data: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('verdict critics:', Counter(v['critic'] for v in verdicts).most_common(12))
