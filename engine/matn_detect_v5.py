"""Rank 2: anachronism detector UNMUTED under the round-81 rule.
Zone isolation: collector tails (قال أبو داود / قال الترمذي / هذا حديث...)
are stripped from the matn before term search. Chronological margin: a term
fires only when FirstAttestationYear - SpeakerDeathYear >= 75, with Prophetic
speech anchored at 11 AH and Companion speech at the Companion's death.
One-sided LR as always (presentation layer only)."""
import json, re
from collections import Counter

ANACH = [
    (r'بغداد', 145, -1.0, 'Baghdad (founded 145H)'),
    (r'القاهره', 358, -1.0, 'Cairo (founded 358H)'),
    (r'خانقاه', 500, -1.0, 'khanqah institution (~500H)'),
    (r'القهوه', 850, -1.0, 'coffee (~850H)'),
    (r'الشاي', 1000, -1.0, 'tea (~1000H)'),
    (r'الباشا', 1000, -1.0, 'Ottoman title pasha'),
    (r'الجوهر والعرض', 200, -0.7, 'kalam jawhar/arad pair (~200H)'),
    (r'المعتزله', 140, -0.6, 'Mu tazila as sect label (~140H)'),
    (r'الاشاعره|الاشعريه', 324, -0.7, 'Ash ari label (post-324H)'),
    (r'اهل السنه والجماعه', 250, -0.5, 'ahl al-sunna party label (~250H)'),
    (r'الصوفيه', 200, -0.5, 'Sufiyya movement label (~200H)'),
]
COLLECTOR = re.compile(r'قال (ابو داود|الترمذي|ابو عيسي|البخاري|مسلم|النسائي|ابن ماجه|ابو عبد الله|ابو الحسن)|هذا حديث|قال ابو عيسي الترمذي|قال غير واحد من اهل العلم|في هذا الحديث وما يشبه|الطبعه|دار طوق|مكتبه الطبري')
PROPHETIC = re.compile(r'رسول الله|النبي ﷺ|سمعت رسول|قال رسول|عن النبي')

rows = [json.loads(l) for l in open('tahdhib_merged_v48e_clean.jsonl', encoding='utf-8')]
def death_of(i):
    if i is None: return None
    r = rows[int(i)]
    dd = r.get('death')
    if isinstance(dd, list) and dd: return dd[0]
    if isinstance(dd, int): return dd
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c, dict) and isinstance(c.get('value'), int)]
    return sorted(d)[len(d) // 2] if d else None

def zone_split(matn):
    m = COLLECTOR.search(matn)
    if m: return matn[:m.start()], True
    return matn, False

SPEECH = re.compile(r'قال|يقول|سمعت|حدثنا|اخبرنا|روي|حدثني')
def speaker_death(u):
    if PROPHETIC.search(u['matn']): return 11
    if not SPEECH.search(u['matn']): return None  # no speech evidenced in text (certificates, fragments)
    return death_of(u.get('companion'))

def detect(u):
    zone, had_tail = zone_split(u['matn'])
    sd = speaker_death(u)
    flags = []
    if sd is None: return flags, had_tail, sd
    for pat, year, pen, label in ANACH:
        if re.search(pat, zone) and year - sd >= 75:
            flags.append({'detector': 'anachronism', 'lr': pen, 'evidence': label,
                          'attestation': year, 'speaker_death': sd})
    return flags, had_tail, sd

# synthetic unit tests
tests = [
    ({'matn': 'قال رسول الله صلي الله عليه وسلم: من غدا الي بغداد فله كذا', 'companion': None}, 1, 'Baghdad in Prophetic speech fires'),
    ({'matn': 'قال رسول الله: سياتي قوم من المعتزله يفعلون كذا', 'companion': None}, 1, 'Mu tazila in Prophetic speech fires'),
    ({'matn': 'حدثنا فلان قال: رايت بغداد واهلها. قال الترمذي: هذا حديث حسن', 'companion': None}, 0, 'Baghdad without Prophetic anchor and no companion: no speaker, silent'),
    ({'matn': 'عن النبي صلي الله عليه وسلم قال: كذا وكذا. قال ابو داود: روي عن القاهره كذا', 'companion': None}, 0, 'Cairo in collector tail: zone-stripped'),
]
for u, expect, label in tests:
    fl, _, _ = detect(u)
    print(('PASS' if len(fl) == expect else 'FAIL'), label, '->', len(fl), 'flags')

units = [json.loads(l) for l in open('matn_units.jsonl', encoding='utf-8')]
clusters = json.load(open('six_books_clusters.json', encoding='utf-8'))
muttafaq = {c['cluster'] for c in clusters['clusters'] if 'bukhari' in c['books'] and 'muslim' in c['books']}
out = open('matn_flags_v5.jsonl', 'w', encoding='utf-8')
side = open('speech_zones.jsonl', 'w', encoding='utf-8')
n_flag = 0; mf_total = mf_flag = 0; tails = 0
for u in units:
    if len(u['matn']) < 10 or not u.get('has_chain'): continue
    fl, had_tail, sd = detect(u)
    tails += had_tail
    side.write(json.dumps({'book': u['book'], 'idx': u['idx'], 'collector_tail': had_tail,
                           'speaker_death': sd}, ensure_ascii=False) + '\n')
    if u['cluster'] in muttafaq:
        mf_total += 1; mf_flag += bool(fl)
    if fl:
        n_flag += 1
        out.write(json.dumps({'book': u['book'], 'idx': u['idx'], 'num': u['num'],
                              'cluster': u['cluster'], 'flags': fl}, ensure_ascii=False) + '\n')
out.close(); side.close()
print(f'corpus: {n_flag} anachronism flags | collector tails stripped: {tails} | muttafaq FPR {mf_flag}/{mf_total}')
