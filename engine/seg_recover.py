#!/usr/bin/env python3
"""Recover Arabic verdict phrases for raw (wave-2) group plans from shard segs."""
import json, glob, re, sys, collections
sys.path.insert(0, '.')
plan = json.load(open('/tmp/sweep_plan2.json', encoding='utf-8'))
inp = [json.loads(l) for l in open('unresolved_all.jsonl', encoding='utf-8')]
import importlib.util
spec = importlib.util.spec_from_file_location('r2r', 'rank2_reduce.py')
r2r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r2r)
LEX = set(r2r._ns.get('LEX_BY_PHRASE', {}).keys()) if hasattr(r2r, '_ns') else set()
import extract12 as E
LEX |= set(E.SEMANTIC_DEFAULT.keys())
LEX |= {'ليس بثقة', 'غير ثقة', 'ضعيف الحديث', 'متروك الحديث'}
LEX = sorted((k for k in LEX if len(k) >= 3), key=len, reverse=True)
print('phrase dictionary:', len(LEX))
segs = collections.defaultdict(list)
for f in glob.glob('stage2_wave2_shards/*.jsonl'):
    for l in open(f, encoding='utf-8'):
        r = json.loads(l)
        if r.get('seg'): segs[str(r.get('entry'))].append(r['seg'])
def otoks(s):
    s = re.sub(r'[\u064B-\u0652]', '', s or '')
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return [t for t in re.split(r'[\s،,.]+', s) if t and t not in ('بن', 'ابن')]
def find_phrases(text):
    return [k for k in LEX if k in text]
out, hold = {}, {}
pend = [g for g in plan['plan_groups'] if not g[4]]
for row_idx, critic, sk, st, _ph, ln in pend:
    a = inp[ln-1]
    entry = str(a['entry'])
    cands = segs.get(entry, [])
    ctoks = [t for t in otoks(critic) if len(t) >= 3]
    def score(seg):
        return sum(1 for t in set(ctoks) if t in seg)
    cands_sorted = sorted(cands, key=score, reverse=True)
    chosen, phrases = None, []
    if cands_sorted:
        top = cands_sorted[0]
        if score(top) > 0 or len(cands) == 1:
            chosen = top
            # window: from last critic-token mention to +260 chars (or whole seg if short)
            pos = max((chosen.rfind(t) for t in set(ctoks) if t in chosen), default=-1)
            win = chosen[pos:pos + 300] if pos != -1 else chosen
            phrases = find_phrases(win)
            if not phrases and pos != -1: phrases = find_phrases(chosen)
    if not phrases:
        # note Arabic quotes
        note = a.get('note') or ''
        quotes = re.findall(r'[\u0600-\u06FF][\u0600-\u06FF\s]{5,}', note)
        for q in quotes:
            phrases = find_phrases(q)
            if phrases: break
    if phrases: out[ln] = phrases
    else: hold[ln] = 'no lexicon phrase in seg' if cands else 'no seg for entry'
print('recovered:', len(out), '| holdouts:', len(hold))
print(collections.Counter(hold.values()))
json.dump({'recovered': out, 'holdouts': hold}, open('/tmp/seg_recovery.json', 'w', encoding='utf-8'), ensure_ascii=False)
for ln in list(out)[:10]:
    a = inp[ln-1]
    print(f"line {ln} entry {a['entry']}: phrases={out[ln]} | note={(a.get('note') or '')[:70]}")
