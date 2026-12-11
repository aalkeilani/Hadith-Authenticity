"""Rank 3 v2: قلت-zone extraction with listing-first checks, colon and
فيه attributions, subject guards, and restricted synthesis.
Anything uncertain -> residue for the Stage-2 pass."""
import json, re
from collections import Counter
import importlib.util, sys
spec = importlib.util.spec_from_file_location('r2r', 'rank2_reduce.py')
r2r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r2r)
reduce_group = r2r.reduce_group
from daraq_bind import bind

lex = json.load(open('lexicon_axis.json', encoding='utf-8'))
PHRASES = sorted({e['phrase'] for e in lex if not e.get('override_for')}, key=len, reverse=True)
ptab = json.load(open('phrase_table_2d.json', encoding='utf-8'))
if isinstance(ptab, dict): PHRASES = sorted(set(PHRASES) | set(ptab.keys()), key=len, reverse=True)

CRITICS = [
    ('أبو الحسن الدارقطني', 'الدارقطني'), ('الدارقطني', 'الدارقطني'),
    ('أحمد بن عبد الله العجلي', 'أحمد بن عبد الله العجلي'), ('العجلي', 'العجلي'),
    ('ابن حبان', 'ابن حبان'), ('الحاكم أبو عبد الله', 'الحاكم'), ('الحاكم', 'الحاكم'),
    ('الذهبي', 'الذهبي'), ('ابن عدي', 'ابن عدي'), ('ابن القطان', 'ابن القطان'),
    ('ابن شاهين', 'ابن شاهين'), ('ابن خزيمة', 'ابن خزيمة'), ('ابن عبد البر', 'ابن عبد البر'),
    ('الخطيب', 'الخطيب'), ('البيهقي', 'البيهقي'), ('ابن الجوزي', 'ابن الجوزي'),
    ('النسائي', 'النسائي'), ('البخاري', 'البخاري'), ('أبو حاتم', 'أبو حاتم'),
    ('يحيى بن معين', 'يحيى بن معين'), ('ابن معين', 'يحيى بن معين'),
    ('أحمد بن حنبل', 'أحمد بن حنبل'), ('علي بن المديني', 'علي بن المديني'), ('ابن المديني', 'علي بن المديني'),
    ('أبو زرعة', 'أبو زرعة'), ('ابن سعد', 'ابن سعد'), ('الساجي', 'زكريا بن يحيى الساجي'),
    ('العقيلي', 'أبو جعفر العقيلي'), ('الجوزجاني', 'إبراهيم بن يعقوب الجوزجاني'),
    ('ابن حزم', 'ابن حزم'), ('المزي', 'المزي'), ('أبو داود', 'أبو داود'),
    ('الترمذي', 'الترمذي'), ('مسلم', 'مسلم'), ('ابن أبي حاتم', 'عبد الرحمن بن أبي حاتم'),
    ('وكيع', 'وكيع'), ('شعبة', 'شعبة'), ('سفيان الثوري', 'سفيان الثوري'), ('ابن المبارك', 'ابن المبارك'),
    ('يعقوب بن سفيان', 'يعقوب بن سفيان'), ('ابن عمار', 'ابن عمار'), ('دحيم', 'دحيم'), ('أبو نعيم', 'أبو نعيم'),
    ('أحمد', 'أحمد بن حنبل'),
]
ATTR = re.compile(r'(وقال|قال|وذكر|ذكره|وذكره|وقال أيضا)\s+')
LISTING = re.compile(r'ذكر.{0,3}ابن حبان في (كتاب )?الثقات|ابن حبان في الثقات|ذكره في الثقات')
EVAL_HINT = re.compile(r'ثقه|ضعيف|صدوق|ليس|وهم|خطا|منكر|متروك|مجهول|شيخ|صالح|حجه|ثبت|لين|واهي|كذاب|متهم|يكتب حديثه|لا باس|سيئ|مضطرب|يغرب|ينفرد|يخالف|يحتج|لا يعرف|متوسط')

def find_phrases(text):
    found = [p for p in PHRASES if p and p in text]
    return [p for p in found if not any(p != q and p in q for q in found)]

def obs_of(critic, phrase):
    g = {'critic': critic, 'phrases': [phrase]}
    obs, _ = reduce_group(g)
    return obs

entries = [json.loads(l) for l in open('tt_entries.jsonl', encoding='utf-8')]
tmap = {int(k): v for k, v in json.load(open('tt_entity_map.json', encoding='utf-8')).items()}
verdicts, listings, residue, pairs = [], [], [], []
stats = Counter()
for e in entries:
    if 'قلت' not in e['body']: continue
    ent = tmap.get(e['tt_idx'])
    for zone in e['body'].split('قلت')[1:]:
        zone = zone.strip(' :\n')
        if len(zone) < 8: continue
        stats['zones'] += 1
        marks = list(ATTR.finditer(zone))
        segs = []
        if marks:
            if zone[:marks[0].start()].strip(): segs.append((None, zone[:marks[0].start()]))
            for i, m in enumerate(marks):
                segs.append((m.group(0), zone[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(zone)]))
        else:
            segs = [(None, zone)]
        for marker, tail in segs:
            raw = (marker or '') + ' ' + tail
            if LISTING.search(raw):
                listings.append({'tt_idx': e['tt_idx'], 'entity': ent, 'window': raw[:150]})
                stats['listings'] += 1
                continue
            critic = None; seg = tail
            if marker is not None:
                joined = ' '.join(tail.strip().split()[:5])
                for surf, canon in sorted(CRITICS, key=lambda x: -len(x[0])):
                    if joined.startswith(surf):
                        critic = canon; seg = tail.strip()[len(surf):].lstrip(' :في')
                        break
            if critic is None:
                m2 = re.match(r'\s*فيه\s+(\S+(?:\s+\S+)?)', tail)
                if m2:
                    for surf, canon in CRITICS:
                        if m2.group(1).startswith(surf): critic = canon; break
            phrases = find_phrases(seg if critic else tail)
            if phrases and critic is not None:
                # subject guard: phrase zone names another narrator as subject before the phrase
                first_phrase_pos = min(seg.find(p) for p in phrases)
                pre = seg[:first_phrase_pos]
                if re.search(r'حدثنا|حدثني|أخبرنا|سمعت|عن\s+\S+\s+بن\s', pre) and len(pre) > 25:
                    residue.append({'tt_idx': e['tt_idx'], 'entity': ent, 'critic_hint': critic,
                                    'segment': raw[:300], 'why': 'subject_guard'})
                    stats['residue_guard'] += 1
                    continue
                for p in phrases:
                    obs = obs_of(critic, p)
                    if obs != [None, None]:
                        verdicts.append({'tt_idx': e['tt_idx'], 'entity': ent, 'critic': critic,
                                         'phrase': p, 'obs_2d': obs, 'window': raw[:170]})
                        stats['verdicts'] += 1
            elif phrases and critic is None:
                clean = not re.search(r'حدثنا|حدثني|أخبرنا|سمعت|وقال|قال\s', tail)
                if clean and len(tail) <= 220:
                    for p in phrases:
                        obs = obs_of('ابن حجر', p)
                        if obs != [None, None]:
                            verdicts.append({'tt_idx': e['tt_idx'], 'entity': ent, 'critic': 'ابن حجر',
                                             'phrase': p, 'obs_2d': obs, 'window': tail[:170], 'synthesis': True})
                            stats['verdicts_synthesis'] += 1
                else:
                    residue.append({'tt_idx': e['tt_idx'], 'entity': ent, 'critic_hint': None,
                                    'segment': tail[:300], 'why': 'phrase_no_attribution'})
                    stats['residue_noattr'] += 1
            elif critic is not None and EVAL_HINT.search(seg) and len(seg) >= 15:
                residue.append({'tt_idx': e['tt_idx'], 'entity': ent, 'critic_hint': critic,
                                'segment': raw[:300], 'why': 'no_lexicon_phrase'})
                stats['residue_nophrase'] += 1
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
print('verdict critics:', Counter(v['critic'] for v in verdicts).most_common(10))
print('residue total:', len(residue))
