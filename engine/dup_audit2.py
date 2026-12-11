#!/usr/bin/env python3
"""Step 5D part 1: Item-1B synthesis-duplicate audit (Gemini round 107).
For each class-(b) synthesis row (9875-11046), find backbone rows (0-9874)
that are the same person: normalized core comparison with ibn/bin mapping,
gated by death-year (±10) or tabaqa (±1) agreement.
Classes: CONFIRMED (core token-set equal + gate), PROBABLE (one core a
token-prefix of the other + gate), AMBIG (name match but gate fails or
multiple targets), NONE.
"""
import json, re, unicodedata, collections

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'[،(\[]', h)[0].strip()
    return ' '.join(t.replace('ابن', 'بن') for t in h.split())

rows = [json.loads(l) for l in open('tahdhib_merged_v49js.jsonl', encoding='utf-8')]
cores = [core(r.get('header') or '') for r in rows]
def tab(r):
    return (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
def gate(a, b):
    da, db = rows[a].get('med_death'), rows[b].get('med_death')
    if da and db:
        return abs(da - db) <= 10
    ta, tb = tab(rows[a]), tab(rows[b])
    if ta and tb and abs(ta - tb) <= 1: return True
    return False

# index backbone by token set and by first-3-token prefix
by_set = collections.defaultdict(list)
by_prefix = collections.defaultdict(list)
for i in range(9875):
    toks = cores[i].split()
    if not toks: continue
    by_set[frozenset(toks)].append(i)
    by_prefix[' '.join(toks[:3])].append(i)

out = []
counts = collections.Counter()
for s in range(9875, 11047):
    toks = cores[s].split()
    if not toks:
        counts['NONE'] += 1; continue
    cands = {}
    for i in by_set.get(frozenset(toks), []): cands[i] = 'set_equal'
    for i in by_prefix.get(' '.join(toks[:3]), []):
        ct = cores[i].split()
        pfx = 0
        for a, b in zip(toks, ct):
            if a == b: pfx += 1
            else: break
        jac = len(set(toks) & set(ct)) / max(len(set(toks) | set(ct)), 1)
        if pfx >= 12: cands[i] = 'prefix_long'
        elif pfx >= 8 or jac >= 0.55: cands.setdefault(i, 'prefix')
    rec = {'synth': s, 'core': cores[s][:60], 'groups': len(rows[s].get('groups') or []),
           'teachers_n': rows[s].get('teachers_n'), 'students_n': rows[s].get('students_n'),
           'med_death': rows[s].get('med_death'), 'targets': []}
    gated = [(i, k) for i, k in cands.items() if gate(s, i)]
    if len(gated) == 1:
        i, kind = gated[0]
        cls = 'CONFIRMED' if kind in ('set_equal', 'prefix_long') else 'PROBABLE'
        rec['targets'] = [{'row': i, 'kind': kind, 'core': cores[i][:60],
                           'groups': len(rows[i].get('groups') or []), 'med_death': rows[i].get('med_death')}]
        rec['class'] = cls; counts[cls] += 1
    elif len(gated) > 1:
        rec['targets'] = [{'row': i, 'kind': k, 'core': cores[i][:60]} for i, k in gated]
        rec['class'] = 'AMBIG'; counts['AMBIG'] += 1
    elif cands:
        rec['targets'] = [{'row': i, 'kind': k, 'core': cores[i][:60]} for i, k in cands.items()]
        rec['class'] = 'GATE_FAIL'; counts['GATE_FAIL'] += 1
    else:
        rec['class'] = 'NONE'; counts['NONE'] += 1
    out.append(rec)

print('audit classes over 1,172 syntheses:', dict(counts))
with open('dup_audit2.jsonl', 'w', encoding='utf-8') as f:
    for r in out: f.write(json.dumps(r, ensure_ascii=False) + '\n')
for r in out:
    if r['class'] in ('CONFIRMED', 'PROBABLE'):
        t = r['targets'][0]
        print(f"  {r['class']:9s} {r['synth']} (d.{r['med_death']}, {r['groups']} groups) -> {t['row']} (d.{t['med_death']}, {t['groups']} groups) | {r['core'][:45]}")
tot_groups = sum(r['groups'] for r in out if r['class'] in ('CONFIRMED', 'PROBABLE'))
print('verdict groups carried by confirmed/probable duplicates:', tot_groups)
json.dump({'classes': dict(counts), 'dup_groups': tot_groups}, open('dup_audit2_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
