"""spotsample: uniform random samples for the review-130 precision re-check. S_add = one-sided (Tier B:
teachers_only / students_only) edges of FINAL that the leave-S-out graph lacks; W_add = edges of FINAL that
the leave-W-out graph lacks. Seeds fixed. Prints the score-band split of each set and writes the sampled
pairs (S:T) one per line to spot_S.txt / spot_W.txt, for g12diag.
Usage: python spotsample.py FINAL LNOS LNOW [N [SEED_S SEED_W [TAG]]]   (TAG suffixes the two files)
Round 131: the first draw (seeds 13101 / 13102) found the errors that rule V and F's era-fallback guard
fix; the fresh draw on the final graph uses seeds 13201 / 13202."""
import json, sys, random
fin, lnos, lnow = sys.argv[1:4]
N = int(sys.argv[4]) if len(sys.argv) > 4 else 20
SEED_S = int(sys.argv[5]) if len(sys.argv) > 5 else 13101
SEED_W = int(sys.argv[6]) if len(sys.argv) > 6 else 13102
TAG = ('_' + sys.argv[7]) if len(sys.argv) > 7 else ''
def load(f):
    E = {}
    for l in open(f, encoding='utf-8'):
        o = json.loads(l); E[(o['student'], o['teacher'])] = o['prov']
    return E
F, S, W = load(fin), load(lnos), load(lnow)
s_add = sorted(e for e, p in F.items() if e not in S and p in ('teachers_only', 'students_only'))
s_all = sorted(e for e in F if e not in S)
w_add = sorted(e for e in F if e not in W)
print('S adds', len(s_all), '| of them Tier B', len(s_add), '| W adds', len(w_add))
rs, rw = random.Random(SEED_S), random.Random(SEED_W)
ss = rs.sample(s_add, min(N, len(s_add))); ws = rw.sample(w_add, min(N, len(w_add)))
open(f'spot_S{TAG}.txt', 'w', encoding='utf-8').write('\n'.join(f'{a}:{b}' for a, b in ss) + '\n')
open(f'spot_W{TAG}.txt', 'w', encoding='utf-8').write('\n'.join(f'{a}:{b}' for a, b in ws) + '\n')
print('S sample:', ' '.join(f'{a}:{b}' for a, b in ss))
print('W sample:', ' '.join(f'{a}:{b}' for a, b in ws))
