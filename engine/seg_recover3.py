#!/usr/bin/env python3
"""Phrase recovery v3: twin inheritance + PTAB-key extraction from segs."""
import json, glob, re, sys, collections, importlib.util
sys.path.insert(0, '.')
plan = json.load(open('/tmp/sweep_plan2.json', encoding='utf-8'))
inp = [json.loads(l) for l in open('unresolved_all.jsonl', encoding='utf-8')]
audit = {r['line']: r for r in plan['audit']}
spec = importlib.util.spec_from_file_location('rp', 'reduce_patched.py')
rp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rp)
spec2 = importlib.util.spec_from_file_location('r2r', 'rank2_reduce.py')
r2r = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(r2r)
ns = r2r._ns
PTAB, LEXBP, normp = ns['PTAB'], ns['LEX_BY_PHRASE'], ns['normp']
surf = {}
for s in LEXBP: surf.setdefault(normp(s), s)
import extract12 as E
for s in E.SEMANTIC_DEFAULT: surf.setdefault(normp(s), s)
KEYS = sorted((k for k in PTAB if len(k) >= 3), key=len, reverse=True)
print('PTAB keys:', len(KEYS))
segs = collections.defaultdict(list)
for f in glob.glob('stage2_wave2_shards/*.jsonl'):
    for l in open(f, encoding='utf-8'):
        r = json.loads(l)
        if r.get('seg'): segs[str(r.get('entry'))].append(r['seg'])
def phrases_of(a):
    ph = a.get('phrases', a.get('phrase'))
    if isinstance(ph, list): return [p for p in ph if p]
    return [ph] if ph else []
# twin inheritance: winner line -> loser phrases
inherit = {}
for r in plan['audit']:
    if r['action'] == 'drop_duplicate' and r.get('twin_of_line'):
        inherit.setdefault(r['twin_of_line'], []).extend(phrases_of(inp[r['line']-1]))
out, hold = {}, {}
pend = [g for g in plan['plan_groups'] if not g[4]]
for row_idx, critic, sk, st, _ph, ln in pend:
    a = inp[ln-1]; entry = str(a['entry'])
    phrases = list(dict.fromkeys(inherit.get(ln, [])))
    if not phrases:
        cands = segs.get(entry, [])
        ctoks = [t for t in set(re.sub(r'[\u064B-\u0652]', '', critic).replace('أ', 'ا').replace('إ', 'ا').split()) if len(t) >= 3]
        def score(seg): return sum(1 for t in ctoks if t in seg)
        cands = sorted(cands, key=score, reverse=True)
        for seg in cands:
            if score(seg) == 0 and len(cands) > 1: continue
            nseg = normp(seg)
            pos = max((nseg.rfind(t) for t in ctoks if t in nseg), default=0)
            win = nseg[pos:pos + 320]
            phrases = [surf.get(k, k) for k in KEYS if k in win]
            if phrases: break
    if phrases:
        obs, spread = rp.reduce_group({'critic': critic, 'phrases': phrases})
        out[ln] = {'phrases': phrases, 'obs': obs, 'spread': spread}
    else:
        hold[ln] = 'no reducible phrase (seg/inheritance)'
print('recovered:', len(out), '| obs non-null:', sum(1 for v in out.values() if v['obs'] != [None, None]), '| holdouts:', len(hold))
json.dump({'recovered': out, 'holdouts': hold}, open('/tmp/seg_recovery3.json', 'w', encoding='utf-8'), ensure_ascii=False)
for ln in list(out)[:14]:
    print(f"line {ln} e{inp[ln-1]['entry']}: {out[ln]['phrases']} -> {out[ln]['obs']}")
