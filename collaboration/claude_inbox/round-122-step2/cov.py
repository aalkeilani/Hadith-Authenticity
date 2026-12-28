"""Coverage gate (ruling 122 Q3.2) for the Six Books: units scored in run A and unscored in run B,
per book, by cause. Units are aligned by text-order index (seqmap.py). The cause comes from B's
bound chains (deduped bound vectors; dedupe keeps which terminals are unbound) and B's extractor
for the terminal mention text:
  no chain        - B extracts no chain for the unit (D12 drops chains of < 3 names)
  kin             - every chain's terminal is unbound and is a bare «أبيه / جده …» reference
  anon            - … an anonymous terminal («رجل», «امرأة» …), kept unbound by rule
  other terminal  - … any other unbound terminal mention
  inner gap       - some terminal is bound, but an unbound mention inside the chain (or < 50 %
                    bound) leaves no usable chain
Usage: cov.py <A dir> <B dir> [n examples]"""
import sys, os, json, collections, re, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seqmap import seq_units
A, B = seq_units(sys.argv[1]), seq_units(sys.argv[2])
src = open(os.path.join(sys.argv[2], 'fusion_v49e12.py'), encoding='utf-8').read()
i = src.index('def extract_all_chains')
m = re.compile(r'\n(?=[^\s#])').search(src, src.index('\n', i))
ns = {}
exec(src[:m.start()], ns)
KIN = {'ابيه', 'ابي', 'اباه', 'جده', 'جدي', 'جدته', 'جدها', 'ابيهما', 'امه', 'عمه', 'خاله', 'خالته', 'عمته'}
kin = lambda s: ns['norm'](s).strip(' ،.').split()[:1] and ns['norm'](s).strip(' ،.').split()[0] in KIN
ANON = {'رجل', 'امراه', 'نسوه', 'مصدق', 'اعرابي', 'يهوديه', 'رجلا', 'بعض'}
os.chdir(sys.argv[2])
print('book'.ljust(10), 'A scored', 'B scored', ' change', '  A->B unscored: total, no chain, kin, anon, other terminal, inner gap')
ex = collections.defaultdict(list)
tot = collections.Counter()
for b in A:
    bodies = ns['load_units'](b)
    sa = sum(u.get('fused') is not None for u in A[b].values())
    sb = sum(u.get('fused') is not None for u in B[b].values())
    c = collections.Counter()
    for k, u in A[b].items():
        if u.get('fused') is None: continue
        v = B[b].get(k)
        if v is not None and v.get('fused') is not None: continue
        if v is None or not v.get('bound_chains'):
            c['no chain'] += 1; continue
        chs = ns['extract_all_chains'](bodies[k][1])
        if all(bc and bc[-1] is None for bc in v['bound_chains']):
            terms = [ch[-1] for ch in chs]
            if all(kin(t) for t in terms): w = 'kin'
            elif all(set(ns['norm'](t).split()) & ANON for t in terms): w = 'anon'
            else: w = 'other terminal'
            c[w] += 1; ex[w].append((b, u['num'], ' | '.join(terms[:2])))
        else:
            c['inner gap'] += 1
            ex['inner gap'].append((b, u['num'], ' / '.join(' > '.join(f'{x}[{y}]' for x, y in zip(ch, bc))
                                                        for ch, bc in zip(chs[:1], v['bound_chains'][:1]))))
    n = sum(c.values()); tot.update(c)
    print(b.ljust(10), str(sa).rjust(8), str(sb).rjust(8), f'{(sb - sa) / sa:+7.1%}', str(n).rjust(7),
          *(str(c[x]).rjust(6) for x in ('no chain', 'kin', 'anon', 'other terminal', 'inner gap')))
print('total'.ljust(35), str(sum(tot.values())).rjust(6), *(str(tot[x]).rjust(6) for x in ('no chain', 'kin', 'anon', 'other terminal', 'inner gap')))
random.seed(7)
N = int(sys.argv[3]) if len(sys.argv) > 3 else 8
for w, xs in ex.items():
    print('==', w, len(xs), collections.Counter(x[2].split(' | ')[0] for x in xs).most_common(15) if w != 'inner gap' else '')
    for x in random.sample(xs, min(N, len(xs))): print('  ', *x)
