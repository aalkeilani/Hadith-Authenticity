"""b0_v2_diag: diagnostic only. The 200 pairs of the round-128 τ sample (b0_units_v1), each looked up on
b0_units_v2.jsonl: does the pair still exist (both sides flagged Companion with >= 6 stems, different
Companions, containment >= 0.5), and in which bin? Tabulated by the round-128 verdict (Claude's, with the
two adjudicated pairs 36 and 105 as Y). Some b0_sigs2 rules were drawn from this same sample (the
Ibn Ḥibbān «عن» paragraph cut, the interleave block, the 8-newline Musnad block), so this read is
optimistic. It is not the Q12 reading.

Inputs (cwd): b0_units_v2.jsonl, tahdhib_merged_v49ks.jsonl, b0_tau2_sample.jsonl, b0_tau2_verdicts.txt,
b0_pairs2_v2_counts.json. Output: stdout.
"""
import json, re
from collections import Counter, defaultdict

rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
units = {}
for l in open('b0_units_v2.jsonl', encoding='utf-8'):
    u = json.loads(l); units[(u['book'], u['pos'])] = u
sah = lambda uid: uid is not None and uid < len(rows) and bool(rows[uid].get('is_sahabi'))
VER = re.compile(r'^#?(\d+)\s+(Y|N|\?)((?:\s+(?:PARSE|TERM|DUP))*)\s*(?:\||\s|$)')
ver = {}
for l in open('b0_tau2_verdicts.txt', encoding='utf-8'):
    m = VER.match(l)
    if m:
        ver[int(m.group(1))] = (m.group(2), set(m.group(3).split()))
for k in (36, 105):
    ver[k] = ('Y', ver[k][1])
TAUS = [0.5, 0.6, 0.7, 0.8, 0.9]
# bin pair counts from the B0_COUNTS_ONLY=1 log of b0_pairs2.py on b0_units_v2.jsonl
weights = [int(m.group(1)) for m in re.finditer(r"^\s+\[[0-9.]+, [0-9.]+[)\]]: \{'pairs': (\d+)",
                                                 open('b0_pairs2_v2.log', encoding='utf-8').read(), re.M)]
assert len(weights) == len(TAUS), weights

def cls(v):
    y, flags = v
    if y == 'Y':
        return 'Y TERM' if 'TERM' in flags else 'Y'
    return 'N PARSE' if 'PARSE' in flags else 'N'

def status(rec):
    a, b = units[(rec['A']['book'], rec['A']['pos'])], units[(rec['B']['book'], rec['B']['pos'])]
    for u in (a, b):
        if not sah(u['companion']):
            return 'no flagged Companion', None
        if len(u['sig']) < 6:
            return 'under 6 stems', None
    if a['companion'] == b['companion']:
        return 'same Companion', None
    sa, sb = set(a['sig']), set(b['sig'])
    c = len(sa & sb) / min(len(sa), len(sb))
    if c < 0.5 - 1e-12:
        return 'below 0.5', c
    j = max(i for i, t in enumerate(TAUS) if c >= t - 1e-12)
    return f'bin {TAUS[j]}', c

tab = defaultdict(Counter)
surv = defaultdict(list)          # v2 bin -> [class]
for l in open('b0_tau2_sample.jsonl', encoding='utf-8'):
    rec = json.loads(l)
    k = cls(ver[rec['id']])
    st, c = status(rec)
    tab[k][st] += 1
    if c is not None and c >= 0.5 - 1e-12:
        surv[max(i for i, t in enumerate(TAUS) if c >= t - 1e-12)].append(k)
order = ['no flagged Companion', 'under 6 stems', 'same Companion', 'below 0.5'] + [f'bin {t}' for t in TAUS]
print('round-128 verdict -> fate on b0_units_v2 (counts of the 200 sampled pairs)')
print(f'{"":10s}' + ''.join(f'{o:>22s}' for o in order))
for k in ('Y', 'Y TERM', 'N PARSE', 'N'):
    print(f'{k:10s}' + ''.join(f'{tab[k][o]:22d}' for o in order) + f'   total {sum(tab[k].values())}')
print('\nsurviving pairs by v2 bin, with the round-128 verdicts (what-if: verdicts unchanged)')
for j, t in enumerate(TAUS):
    c = Counter(surv[j]); n = len(surv[j])
    print(f'  bin {t}: n {n}  ' + '  '.join(f'{x} {c[x]}' for x in ('Y', 'Y TERM', 'N PARSE', 'N')))
print('\nwhat-if weighted precision on v2 bin counts (optimistic: the sample was drawn on v1 bins)')
for k0, t in enumerate(TAUS):
    num = den = numc = 0.0
    for j in range(k0, len(TAUS)):
        n = len(surv[j])
        if not n:
            continue
        c = Counter(surv[j])
        w = weights[j]
        num += w * (c['Y'] + c['Y TERM']) / n; numc += w * c['Y'] / n; den += w
    if den:
        print(f'  tau >= {t}: matcher {num / den:.3f}  cross-Companion {numc / den:.3f}')
