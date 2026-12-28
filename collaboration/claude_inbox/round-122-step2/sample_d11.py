"""Hand-check sample for D11 + D12: 25 Six-Book units whose extracted chains change between
fusion_v49e12 without D11/D12 (a) and with them (b). Seed 123. Prints the normalized unit head and
both chain sets; with a third fusion file (c) it also prints c's chains for the same units.
Usage: sample_d11.py <fusion_a.py> <fusion_b.py> <dir with book txts> [n] [seed] [fusion_c.py]"""
import sys, os, re, random
def load(path):
    src = open(path, encoding='utf-8').read()
    i = src.index('def extract_all_chains')
    m = re.compile(r'\n(?=[^\s#])').search(src, src.index('\n', i))
    ns = {}
    exec(src[:m.start()], ns)
    return ns
A, B = load(sys.argv[1]), load(sys.argv[2])
C = load(sys.argv[6]) if len(sys.argv) > 6 else None
os.chdir(sys.argv[3])
n = int(sys.argv[4]) if len(sys.argv) > 4 else 25
random.seed(int(sys.argv[5]) if len(sys.argv) > 5 else 123)
pool = []
for b in A['BOOKS']:
    for idx, (num, body) in enumerate(A['load_units'](b)):
        ca, cb = A['extract_all_chains'](body), B['extract_all_chains'](body)
        if ca != cb:
            pool.append((b, idx, num, body, ca, cb))
print('pool', len(pool))
for k, (b, idx, num, body, ca, cb) in enumerate(random.sample(pool, n), 1):
    print(f'== {k}. {b} {num} (unit index {idx})')
    print('   TEXT:', A['norm'](body)[:330])
    print('   a:', ' / '.join(' > '.join(c) for c in ca) or '-')
    print('   b:', ' / '.join(' > '.join(c) for c in cb) or '-')
    if C:
        cc = C['extract_all_chains'](body)
        print('   c:', ' / '.join(' > '.join(c) for c in cc) or '-', '' if cc == cb else '  [c differs from b]')
