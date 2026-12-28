"""Decision 123 D13: chain-level effect of the accusative fold. Binds every extracted Six-Book chain
with e12 and with e12 minus D13 (same extractor), on the staged stack in <dir>. Reports chains whose
bound vector changes, terminals unbound -> bound, chains that become usable (bound_suffix), and a
random sample of changed positions for hand reading. Usage: d13eff.py <e12.py> <e12_noD13.py> <dir> [n]"""
import sys, os, json, random, collections
def load(p):
    src = open(p, encoding='utf-8').read()
    ns = {'__name__': 'x'}
    exec(src[:src.index('_post_by_key = {}')], ns)
    ns['bound_suffix'] = None
    s2 = src[src.index('def bound_suffix'):]
    exec(s2[:s2.index('\ndef ', 10)], ns)
    return ns
os.chdir(sys.argv[3])
A, B = load(sys.argv[1]), load(sys.argv[2])
st = collections.Counter(); ex = []
for b in A['BOOKS']:
    for num, body in A['load_units'](b):
        for ch in A['extract_all_chains'](body):
            ba, bb = A['bind_chain'](ch), B['bind_chain'](ch)
            st['chains'] += 1
            if ba == bb: continue
            st['changed'] += 1
            st['terminal None->bound'] += bb[-1] is None and ba[-1] is not None
            st['terminal bound->None'] += bb[-1] is not None and ba[-1] is None
            ua, ub = A['bound_suffix'](ba) is not None and ba[-1] is not None, B['bound_suffix'](bb) is not None and bb[-1] is not None
            st['usable gained'] += ua and not ub; st['usable lost'] += ub and not ua
            for k, (x, y) in enumerate(zip(ba, bb)):
                if x != y:
                    st['positions'] += 1
                    ex.append((b, num, ch[k], y, x))
for k, v in st.items(): print(k.ljust(24), v)
print('by mention:', collections.Counter(e[2] for e in ex).most_common(25))
random.seed(13)
rows = A['rows']
for b, num, m, y, x in random.sample(ex, min(len(ex), int(sys.argv[4]) if len(sys.argv) > 4 else 30)):
    h = lambda u: '-' if u is None else f"{u} {(rows[u].get('header') or '')[:50]}"
    print(f'{b} {num} | {m} | noD13: {h(y)} | D13: {h(x)}')
