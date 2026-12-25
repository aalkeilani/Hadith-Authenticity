"""Compare six-books chain extraction between two fusion sources (extractor only; no stack loaded).
Usage: chaindiff.py <fusion_a.py> <fusion_b.py> <dir with book txts> [n_examples]"""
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
N = int(sys.argv[4]) if len(sys.argv) > 4 else 12
st = collections.Counter(); lost, gained, changed, shorter = [], [], [], []
for b in A['BOOKS']:
    for num, body in A['load_units'](b):
        ca, cb = A['extract_all_chains'](body), B['extract_all_chains'](body)
        st['units'] += 1
        st['a_with_chain'] += bool(ca); st['b_with_chain'] += bool(cb)
        st['a_chains'] += len(ca); st['b_chains'] += len(cb)
        st['a_mentions'] += sum(map(len, ca)); st['b_mentions'] += sum(map(len, cb))
        if ca and not cb:
            lost.append((b, num, body, ca))
        elif cb and not ca:
            gained.append((b, num, body, cb))
        elif ca != cb:
            changed.append((b, num, ca, cb))
            st['changed'] += 1
            if ca and cb:
                la, lb = ca[0], cb[0]
                if lb[:len(la) - 1] == la[:-1] and len(lb) > len(la):
                    st['first_chain_extended'] += 1
                elif len(lb) < len(la):
                    st['first_chain_shorter'] += 1; shorter.append((b, num, ca, cb))
for k in ('units', 'a_with_chain', 'b_with_chain', 'a_chains', 'b_chains', 'a_mentions', 'b_mentions', 'changed',
          'first_chain_extended', 'first_chain_shorter'):
    print(f'{k:22s} {st[k]}')
print('lost units', len(lost), 'gained units', len(gained))
random.seed(7)
nm = A['norm']
for lab, L in (('LOST', lost), ('GAINED', gained)):
    print('====', lab, collections.Counter(x[0] for x in L))
    for b, num, body, ch in random.sample(L, min(N, len(L))):
        print('--', b, num, '| chains:', ' / '.join(' > '.join(c) for c in ch[:2]))
        print('   ', nm(body)[:230])
for lab, L in (('CHANGED', changed), ('SHORTER', shorter)):
  print('==== ' + lab + ' (first chain a | b)')
  for b, num, ca, cb in random.sample(L, min(N, len(L))):
    print('--', b, num)
    print('   a:', ' > '.join(ca[0]) if ca else '-')
    print('   b:', ' > '.join(cb[0]) if cb else '-')
