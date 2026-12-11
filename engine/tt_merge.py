"""Rank 3 merge -> tahdhib_merged_v49e_clean.jsonl.
Inputs: (1) TT Stage-1 clean verdicts (2,694); (2) TT Stage-2 verdicts
(1,383, critics canonicalized via the explicit CANON table, phrases
reduced); (3) verdicts on the 36 newly resolved ambiguous links across
the six strict-linked books; (4) Kamil wave-2 verdicts on the 5 newly
bound entries. Pooling/dedup follow jarh_merge3 (round-53b): pool per
(entity, critic), phrases unioned, obs = elementwise min; an existing
group with the same critic and identical phrase set absorbs the new
copy as an added source instead of duplicating."""
import json, re
from collections import defaultdict, Counter
import importlib.util, sys
spec = importlib.util.spec_from_file_location('r2r', 'reduce_patched.py')
r2r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r2r)
reduce_group = r2r.reduce_group

CANON = {
    'ابن معين': 'يحيى بن معين', 'يحيى': 'يحيى بن معين', 'أحمد': 'أحمد بن حنبل',
    'الأزدي': 'أبو الفتح الأزدي', 'ابن قانع': 'عبدا لباقي بن قانع',
    'البزار': 'البزار', 'أبو بكر البزار': 'البزار',
    'ابن خراش': 'عبد الرحمن بن يوسف بن خراش',
    'أبو أحمد الحاكم': 'الحاكم أبو أحمد', 'الحاكم أبو أحمد': 'الحاكم أبو أحمد',
    'ابن نمير': 'محمد بن عبد الله بن نمير', 'العقيلي': 'أبو جعفر العقيلي',
    'صالح بن محمد': 'صالح بن محمد الأسدي', 'صالح جزرة': 'صالح بن محمد الأسدي',
    'صالح بن محمد جزرة': 'صالح بن محمد الأسدي', 'الساجي': 'زكريا بن يحيى الساجي',
    'ابن يونس': 'أبو سعيد بن يونس', 'علي بن الجنيد': 'علي بن الحسين بن الجنيد',
    'ابن المديني': 'علي بن المديني', 'أحمد بن صالح': 'أحمد بن صالح المصري',
    'مسلمة': 'مسلمة بن قاسم', 'الفسوي': 'يعقوب بن سفيان', 'يعقوب الفسوي': 'يعقوب بن سفيان',
    'أبو أحمد بن عدي': 'ابن عدي', 'ابن أبي حاتم': 'عبد الرحمن بن أبي حاتم',
    'القطان': 'يحيى بن سعيد القطان', 'محمد بن يحيى': 'محمد بن يحيى الذهلي',
    'الدرقطني': 'الدارقطني', 'الدولابي': 'أبو بشر الدولابي',
    'العجلي': 'أحمد بن عبد الله العجلي', 'ابن سعد': 'محمد بن سعد', 'ابن عدي': 'أبو أحمد بن عدي',
}
DROP_CRITICS = {'يعقوب', 'البرقي', 'ابن البرقي', 'الجوزقاني', 'أبو هشام', 'سعيد بن عثمان', 'أبو أحمد الفراء'}


def phrase_obs(critic, phrase):
    """Reduce a verbatim Stage-2 phrase: exact first; then strip leading
    كان/وكان/وهو; then compound split (all components must reduce,
    elementwise min — the pooling convention)."""
    import re as _re
    def red(ph):
        g = {'critic': critic, 'phrases': [ph]}
        o, _ = reduce_group(g)
        return o
    o = red(phrase)
    if o != [None, None]: return o
    p2 = _re.sub(r'^(وكان|كان|وهو|فهو)\s+', '', phrase).strip()
    if p2 != phrase:
        o = red(p2)
        if o != [None, None]: return o
    parts = [p.strip() for p in _re.split(r'[،,]', phrase) if p.strip()]
    if len(parts) == 1:
        toks = phrase.split()
        if len(toks) > 1:
            tok_obs = [red(t) for t in toks]
            if all(o != [None, None] for o in tok_obs):
                hon = min((o[0] for o in tok_obs if o[0] is not None), default=None)
                mem = min((o[1] for o in tok_obs if o[1] is not None), default=None)
                return [hon, mem]
        subs = set()
        for a in range(len(toks)):
            for b in range(a + 1, len(toks) + 1):
                subs.add(' '.join(toks[a:b]))
        reds = []
        for sp in subs:
            o = red(sp)
            if o != [None, None]: reds.append((len(sp), o))
        if reds:
            reds.sort(key=lambda x: x[0], reverse=True)
            return reds[0][1]
        return [None, None]
    obs_list = []
    for p in parts:
        o = red(p)
        if o == [None, None]: return [None, None]
        obs_list.append(o)
    hon = min((o[0] for o in obs_list if o[0] is not None), default=None)
    mem = min((o[1] for o in obs_list if o[1] is not None), default=None)
    return [hon, mem]

rows = [json.loads(l) for l in open('tahdhib_merged_v48e_clean.jsonl', encoding='utf-8')]
def frag(i):
    if i is None: return True
    h = rows[i].get('header') or ''
    return not re.match(r'\s*[٠-٩0-9]{1,4}\s*-', h)

pool = defaultdict(list)  # (entity, critic) -> [(phrase, obs, source)]
def feed(entity, critic, phrase, obs, source):
    if entity is None or frag(entity) or obs == [None, None]: return
    pool[(entity, critic)].append((phrase, obs, source))

REJECTED_TT = {int(k) for k in json.load(open('tt_bind_rejected.json', encoding='utf-8'))}
CANON1 = {'العجلي': 'أحمد بن عبد الله العجلي', 'ابن سعد': 'محمد بن سعد', 'ابن عدي': 'أبو أحمد بن عدي'}
n_bind_dropped = 0
for l in open('tt_verdicts_clean.jsonl', encoding='utf-8'):
    v = json.loads(l)
    if v['tt_idx'] in REJECTED_TT: n_bind_dropped += 1; continue
    feed(v['entity'], CANON1.get(v['critic'], v['critic']), v['phrase'], v['obs_2d'], 'tt')
print('stage1 verdicts dropped by bind audit:', n_bind_dropped)
n_s2 = n_drop = 0
for l in open('tt_stage2_verdicts.jsonl', encoding='utf-8'):
    v = json.loads(l)
    raw = v['critic_raw']
    if v['tt_idx'] in REJECTED_TT: n_drop += 1; continue
    if raw in DROP_CRITICS: n_drop += 1; continue
    critic = CANON.get(raw, raw)
    obs = phrase_obs(critic, v['phrase'])
    if obs == [None, None]: n_drop += 1; continue
    feed(v['entity'], critic, v['phrase'], obs, 'tt_s2'); n_s2 += 1
print('stage2 fed:', n_s2, '| dropped (critic/reduce):', n_drop)

ambig = {tuple(k.split('|')): v for k, v in json.load(open('ambig_resolved.json', encoding='utf-8')).items()}
ambig = {(b, int(i)): e for (b, i), e in ((tuple(k.split('|')), v) for k, v in json.load(open('ambig_resolved.json', encoding='utf-8')).items())}
BOOK_CANON = {'ابن أبي حاتم': 'عبد الرحمن بن أبي حاتم'}
for book in ('jarh', 'mizan', 'kamil', 'lisan', 'tarikh', 'majruhin', 'uqayli'):
    mine = {i: e for (b, i), e in ambig.items() if b == book}
    if not mine: continue
    try: verdicts = [json.loads(l) for l in open(f'{book}_verdicts.jsonl', encoding='utf-8')]
    except FileNotFoundError: continue
    for v in verdicts:
        if v['entry_idx'] in mine:
            feed(mine[v['entry_idx']], BOOK_CANON.get(v['critic'], v['critic']), v['phrase'], v['obs_2d'], book + '_ambig')
# Kamil wave-2 on the 5 strict-bound entries (from the earlier measurement)
KAMIL_NEW = {i: e for i, e in [(None, None)]}  # placeholder, filled below
kv2 = [json.loads(l) for l in open('kamil_verdicts2.jsonl', encoding='utf-8')]
kentries = [json.loads(l) for l in open('kamil_entries.jsonl', encoding='utf-8')]
from daraq_bind import _bind_inner
bound5 = {}
links = {json.loads(l)['entry_idx']: json.loads(l) for l in open('kamil_links_strict.jsonl', encoding='utf-8')}
v2_entries = {v['entry_idx'] for v in kv2}
for i in v2_entries:
    if links.get(i, {}).get('status') == 'LINKED': continue
    hdr = kentries[i].get('header_raw') or ''
    got, sc, top = _bind_inner(hdr.split('،')[0])
    if got is not None and sc >= 2.2 and (len(top) < 2 or sc - top[1][0] >= 0.3): bound5[i] = got
for v in kv2:
    if v['entry_idx'] in bound5:
        feed(bound5[v['entry_idx']], v['critic'], v['phrase'], v['obs_2d'], 'kamil2_new')
print('kamil wave2 newly bound entries:', bound5)

added = deduped = 0; thickened = set()
for (eid, critic), items in pool.items():
    phrases = sorted({p for p, _, _ in items})
    hon = min(o[0] for _, o, _ in items if o[0] is not None) if any(o[0] is not None for _, o, _ in items) else None
    mem = min(o[1] for _, o, _ in items if o[1] is not None) if any(o[1] is not None for _, o, _ in items) else None
    if hon is None and mem is None: continue
    srcs = sorted({s for _, _, s in items})
    row = rows[eid]
    dup = False
    for g in row.get('groups', []):
        if g.get('critic') == critic and sorted(g.get('phrases') or []) == phrases:
            gs = g.setdefault('sources', ['tahdhib'])
            for s in srcs:
                if s not in gs: gs.append(s)
            deduped += 1; dup = True; break
    if dup: continue
    row.setdefault('groups', []).append({
        'critic': critic, 'phrases': phrases, 'obs_2d': [hon, mem],
        'scope_kind': 'GLOBAL', 'scope_teacher': None,
        'critic_role': 'CRITIC', 'grm_eligible': True, 'sources': srcs})
    added += 1; thickened.add(eid)
print('groups added:', added, '| duplicates absorbed:', deduped, '| entities thickened:', len(thickened))
with open('tahdhib_merged_v49e1_clean.jsonl', 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump({'added': added, 'deduped': deduped, 'thickened': len(thickened),
           'thickened_ids': sorted(thickened)}, open('tt_merge_report.json', 'w', encoding='utf-8'))
