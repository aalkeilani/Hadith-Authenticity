"""Rank 3 guardrail 4: relational defect templates across pools.
Sources: Tahdhib entry texts (spans assembly), TT قلت candidates,
Mizan/Kamil verdict windows. Teacher names bound with a graph-teacher
preference; output = pair candidates for the Pass-2 Δ extension."""
import json, re
from collections import Counter
import importlib.util, sys
spec = importlib.util.spec_from_file_location('ex12', 'extract12.py')
ex12 = importlib.util.module_from_spec(spec); sys.argv = ['x']; spec.loader.exec_module(ex12)
spec2 = importlib.util.spec_from_file_location('db', 'daraq_bind.py')
db = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(db)
rows, graph = db.rows, db.graph

pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p['sequence_num'])
book = '\n'.join(ex12.norm(p['body']) for p in pages)
print('assembly chars:', len(book))
spans = json.load(open('spans_merged.json', encoding='utf-8'))
starts = sorted((int(k), v) for k, v in spans.items())
def span_text(uid):
    for i, (k, s) in enumerate(starts):
        if k == uid:
            e = starts[i + 1][1] if i + 1 < len(starts) else len(book)
            return book[s:e]
    return ''

TEMPLATES = ((r'يروي عن ([^،.؛\n]{3,40}?) المناكير', 'narrates_manakir'),
             (r'روى عن ([^،.؛\n]{3,40}?) المناكير', 'narrates_manakir'),
             (r'يخطئ في حديث ([^،.؛\n]{3,40})', 'errs_in_hadith_of'),
             (r'يخطئ عن ([^،.؛\n]{3,30})', 'errs_from'),
             (r'مضطرب الحديث عن ([^،.؛\n]{3,40})', 'mudtarib_from'),
             (r'مضطرب في حديث ([^،.؛\n]{3,40})', 'mudtarib_from'),
             (r'في حديثه عن ([^،.؛\n]{3,40}?)(?: ضعف| وهم| خطأ| مناكير| اضطراب)', 'defect_in_hadith_of'),
             (r'سيئ الحفظ لحديث ([^،.؛\n]{3,40})', 'poor_memory_for'),
             (r'لين الحديث عن ([^،.؛\n]{3,40})', 'layn_from'))

def bind_teacher(raw, student):
    raw = re.sub(r'^(الإمام|الشيخ|الحافظ)\s+', '', raw.strip())
    raw = re.split(r'\s+(?:رضي|رحمه|وغيره|وقد|قال)', raw)[0].strip()
    if len(raw) < 3: return None
    _, _, top = db._bind_inner(raw)
    if not top: return None
    teachers = set(graph.get(student, {}).get('teachers', []))
    for sc, i in top:
        if i in teachers and sc >= 1.2: return i
    sc, i = top[0]
    if sc >= 2.0 and (len(top) < 2 or sc - top[1][0] >= 0.25): return i
    return None

out = []
stats = Counter()
for ei, r in enumerate(rows):
    texts = []
    for uid in (r.get('member_rows') or []):
        t = span_text(uid)
        if t: texts.append(t)
    if not texts: continue
    text = '\n'.join(texts)
    for pat, kind in TEMPLATES:
        for m in re.finditer(pat, text):
            stats['raw_hits'] += 1
            t = bind_teacher(m.group(1), ei)
            if t is not None and t != ei:
                out.append({'student': ei, 'teacher': t, 'kind': kind, 'source': 'tahdhib',
                            'window': text[max(0, m.start()-50):m.end()+30]})
                stats['bound'] += 1
print('tahdhib scan:', stats)
# TT candidates rebind
for l in open('tt_pairs_raw.jsonl', encoding='utf-8'):
    r = json.loads(l)
    t = bind_teacher(r['teacher_raw'], r['entity'])
    if t is not None and t != r['entity']:
        out.append({'student': r['entity'], 'teacher': t, 'kind': r['kind'], 'source': 'tt_qult',
                    'window': r['window']})
        stats['tt_bound'] += 1
# Mizan/Kamil verdict windows
for fn, src in (('mizan_verdicts.jsonl', 'mizan'), ('kamil_verdicts.jsonl', 'kamil'), ('kamil_verdicts2.jsonl', 'kamil2')):
    links_f = fn.replace('_verdicts', '_links_strict').replace('verdicts2', 'links_strict')
    try:
        links = {json.loads(l)['entry_idx']: json.loads(l) for l in open(links_f.replace('kamil_links_strict', 'kamil_links_strict'), encoding='utf-8')}
    except FileNotFoundError:
        links = {}
    for l in open(fn, encoding='utf-8'):
        v = json.loads(l)
        lk = links.get(v['entry_idx'])
        ent = lk['entity'] if lk and lk.get('status') == 'LINKED' else None
        if ent is None: continue
        text = (v.get('window') or '') + ' ' + (v.get('phrase') or '')
        for pat, kind in TEMPLATES:
            for m in re.finditer(pat, text):
                t = bind_teacher(m.group(1), ent)
                if t is not None and t != ent:
                    out.append({'student': ent, 'teacher': t, 'kind': kind, 'source': src, 'window': text[:170]})
                    stats[src + '_bound'] += 1
print(stats)
pairs = {(o['student'], o['teacher']) for o in out}
print('total pair records:', len(out), '| unique (student,teacher):', len(pairs))
with open('pair_candidates.jsonl', 'w', encoding='utf-8') as f:
    for o in out: f.write(json.dumps(o, ensure_ascii=False) + '\n')
