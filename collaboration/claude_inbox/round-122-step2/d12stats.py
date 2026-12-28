"""D12 effect at unit level: join statistics and short chains among several, D11 vs D11+D12.
Usage: d12stats.py <fusion_d11.py> <fusion_d12.py> <dir with book txts> [n_examples]"""
import sys, os, re, random, collections
def load(path):
    src = open(path, encoding='utf-8').read()
    i = src.index('def extract_all_chains')
    m = re.compile(r'\n(?=[^\s#])').search(src, src.index('\n', i))
    ns = {}
    exec(src[:m.start()], ns)
    return ns
A, B = load(sys.argv[1]), load(sys.argv[2])
os.chdir(sys.argv[3])
N = int(sys.argv[4]) if len(sys.argv) > 4 else 6
c = collections.Counter(); ex = []
for b in A['BOOKS']:
    for num, body in A['load_units'](b):
        ca, cb = A['extract_all_chains'](body), B['extract_all_chains'](body)
        for lab, ch in (('d11', ca), ('d12', cb)):
            if len(ch) > 1 and any(len(x) <= 2 for x in ch):
                c[(lab, b, 'units with a <=2 chain among several')] += 1
            c[(lab, b, 'chains')] += len(ch)
            c[(lab, b, 'units with chain')] += bool(ch)
        if ca != cb and b == 'muslim':
            ex.append((num, ca, cb))
print('D12_STATS', dict(B['D12_STATS']))
for b in A['BOOKS']:
    print(b, ' | '.join(f"{k}: d11 {c[('d11', b, k)]} d12 {c[('d12', b, k)]}"
                        for k in ('units with chain', 'chains', 'units with a <=2 chain among several')))
random.seed(11)
for num, ca, cb in random.sample(ex, min(N, len(ex))):
    print('--', num)
    print('   d11:', ' / '.join(' > '.join(x) for x in ca))
    print('   d12:', ' / '.join(' > '.join(x) for x in cb))
