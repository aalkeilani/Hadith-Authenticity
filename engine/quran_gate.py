"""Item 10: Qur'an screen Stage A (deterministic lexical gate, round-78 design).
Candidate = matn and verse share >=2 rare content tokens (verse-df <= 30)
AND exactly one side carries a negation marker. Stage B (LLM jam' filter)
adjudicates candidates; Stage A emits no LR by itself.
Output: quran_gate_candidates.jsonl
"""
import json, re, sys
import importlib.util
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)
sys.path.insert(0, '.')
from cluster_matn import STOPW

verses = []
for i, line in enumerate(open('quran_uthmani.txt', encoding='utf-8')):
    line = line.strip()
    if line: verses.append((i + 1, fus.norm(line)))
print('verses:', len(verses))
def toks(t):
    return {x for x in re.findall(r'[^\s،.؛:!؟?()«»"]+', t) if len(x) >= 3 and x not in STOPW}
from collections import Counter, defaultdict
df = Counter(); vtoks = []
for _, v in verses:
    s = toks(v); vtoks.append(s)
    for t in s: df[t] += 1
inv = defaultdict(list)
for vi, s in enumerate(vtoks):
    for t in s:
        if df[t] <= 30: inv[t].append(vi)
NEG = re.compile(r'(^|\s)(لا|ما|لم|لن|ليس|ليست|غير|حرام|لا يحل|لا يجوز|نهي|يحرم)(\s|$)')
units = [json.loads(l) for l in open('matn_units.jsonl', encoding='utf-8')]
out = open('quran_gate_candidates.jsonl', 'w', encoding='utf-8')
n_cand = 0
for u in units:
    if len(u['matn']) < 10 or not u.get('has_chain'): continue
    mt = toks(u['matn'])
    rare = {t for t in mt if df.get(t, 999) <= 30}
    if len(rare) < 2: continue
    cand = Counter()
    for t in rare:
        for vi in inv[t]: cand[vi] += 1
    # windowed negation: a negation marker within +-6 tokens of a shared rare token
    mtoks = re.findall(r'[^\s،.؛:!؟?()«»"]+', u['matn'])
    negpos = {i for i, t in enumerate(mtoks) if t in ('لا', 'ما', 'لم', 'لن', 'ليس', 'ليست', 'حرام', 'يحرم', 'نهي')}
    rarepos = [i for i, t in enumerate(mtoks) if t in rare]
    mneg = any(abs(i - j) <= 6 for i in negpos for j in rarepos)
    for vi, shared in cand.most_common(1):
        mindf = min((df[t] for t in rare if vi in inv[t]), default=99)
        if shared < 3: continue
        vneg = bool(NEG.search(' ' + verses[vi][1] + ' '))
        if mneg != vneg:
            out.write(json.dumps({'book': u['book'], 'idx': u['idx'], 'num': u['num'],
                                  'verse_line': verses[vi][0], 'shared': shared,
                                  'matn_neg': mneg, 'verse_neg': vneg,
                                  'matn': u['matn'][:300], 'verse': verses[vi][1][:200]},
                                 ensure_ascii=False) + '\n')
            n_cand += 1
out.close()
print('Stage A candidates:', n_cand)
