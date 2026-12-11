#!/usr/bin/env python3
"""Clause-slice phrase recovery for raw group plans + reduction."""
import json, glob, re, sys, collections, importlib.util
sys.path.insert(0, '.')
plan = json.load(open('/tmp/sweep_plan2.json', encoding='utf-8'))
inp = [json.loads(l) for l in open('unresolved_all.jsonl', encoding='utf-8')]
spec = importlib.util.spec_from_file_location('rp', 'reduce_patched.py')
rp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rp)
segs = collections.defaultdict(list)
for f in glob.glob('stage2_wave2_shards/*.jsonl'):
    for l in open(f, encoding='utf-8'):
        r = json.loads(l)
        if r.get('seg'): segs[str(r.get('entry'))].append(r['seg'])
def otoks(s):
    s = re.sub(r'[\u064B-\u0652]', '', s or '')
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return [t for t in re.split(r'[\s،,.]+', s) if t and t not in ('بن', 'ابn', 'ابن')]
def clause_from(seg, critic):
    ctoks = [t for t in set(otoks(critic)) if len(t) >= 3]
    pos = max((seg.rfind(t) for t in ctoks if t in seg), default=-1)
    if pos == -1: return None
    rest = seg[pos:]
    colon = rest.find(':')
    if colon != -1 and colon < 60: rest = rest[colon + 1:]
    else:
        # skip the name itself + following verb
        m = re.match(r'[\S]+\s*(بن\s*\S+)?\s*', rest)
        rest = rest[m.end():] if m else rest
    cut = len(rest)
    for sep in ('وقال', 'فقال', 'قال:', 'قال '):
        j = rest.find(sep, 12)
        if j != -1: cut = min(cut, j)
    clause = rest[:min(cut, 170)].strip(' .،')
    clause = re.sub(r'^(أن|انه|إنه|كان يقول|يقول)\s+', '', clause)
    return clause or None
out, hold = {}, {}
pend = [g for g in plan['plan_groups'] if not g[4]]
for row_idx, critic, sk, st, _ph, ln in pend:
    a = inp[ln-1]; entry = str(a['entry'])
    cands = segs.get(entry, [])
    ctoks = [t for t in set(otoks(critic)) if len(t) >= 3]
    def score(seg): return sum(1 for t in ctoks if t in seg)
    cands = sorted(cands, key=score, reverse=True)
    clause = None
    for seg in cands:
        if score(seg) == 0 and len(cands) > 1: continue
        clause = clause_from(seg, critic)
        if clause: break
    if not clause:
        hold[ln] = 'no clause sliced'; continue
    obs, spread = rp.reduce_group({'critic': critic, 'phrases': [clause]})
    out[ln] = {'phrase': clause, 'obs': obs, 'spread': spread}
print('recovered:', len(out), '| holdouts:', len(hold))
print('obs non-null:', sum(1 for v in out.values() if v['obs'] != [None, None]))
json.dump({'recovered': out, 'holdouts': hold}, open('/tmp/seg_recovery2.json', 'w', encoding='utf-8'), ensure_ascii=False)
for ln in list(out)[:12]:
    a = inp[ln-1]
    print(f"line {ln} e{a['entry']}: {out[ln]['phrase'][:80]!r} -> {out[ln]['obs']}")
