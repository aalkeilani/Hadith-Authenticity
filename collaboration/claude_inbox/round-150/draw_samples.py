"""The two hand-read samples of ruling 148 (decision 135). Run in a work directory with both binders: python draw_samples.py SEED
wave 1: 50 units whose first chain differs between e19 and e20 without rule F, at least 5 a book (rules A to E, G to K).
wave 2: 50 chains that rule F lengthens: 25 after a man who is no Companion, 15 after a Companion, 10 with «سئل», «كان يقول», «سمع»."""
import sys, random, re
sys.path.insert(0, '.'); SEED = int(sys.argv[1]); sys.argv = ['x']
import fusion_v49e19 as A, fusion_v49e20 as B
from class_counts_units import units
R = random.Random(SEED); W1, W2 = [], {'plain': [], 'companion': [], 'asked': []}
for b in ('bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah', 'ahmad'):
    U = list(units(b)); R.shuffle(U); n1 = n2 = 0
    for n, t in U[:9000 if b == 'ahmad' else None]:
        if n1 >= 60 and n2 >= 60: break
        B.WAVE2 = False; v = B.extract_all_chains(t); B.WAVE2 = True; y = B.extract_all_chains(t)
        if n1 < 60:
            o = A.extract_all_chains(t)
            if v and (not o or o[0] != v[0]): W1.append((b, n, o[0] if o else [], v[0], A.norm(t))); n1 += 1
        if n2 < 60 and y and v and len(y[0]) > len(v[0]) and y[0][:len(v[0])] == v[0]:
            T = B.norm(t); p = T.find(y[0][len(v[0])]); q = T[p:p + 90]; e = B.bind_chain(v[0])[-1]
            k = 'asked' if re.search(r'(?:سئل|كان يقول|كانت تقول|يحدث)', q[:60]) else 'companion' if e is not None and B.rows[e].get('is_sahabi') else 'plain'
            W2[k].append((b, n, v[0], y[0], T)); n2 += 1
def show(x):
    b, n, o, v, t = x; z = max([t.find(m.split(' - ')[0]) + len(m) for m in v[-1:]] + [150])
    print(f"{b} {n} | {' < '.join(o)}\n   >> {' < '.join(v)}\n   {re.sub(chr(10), ' ', t[:min(z + 110, 420)])}")
S = [x for b in {w[0] for w in W1} for x in [w for w in W1 if w[0] == b][:5]]; rest = [w for w in W1 if w not in S]
print('### WAVE 1'); [print(i + 1, end=' ') or show(x) for i, x in enumerate(S + R.sample(rest, 50 - len(S)))]
print('### WAVE 2', {k: len(v) for k, v in W2.items()})
for k, n in (('plain', 25), ('companion', 15), ('asked', 10)): print('##', k); [print(i + 1, end=' ') or show(x) for i, x in enumerate(R.sample(W2[k], min(n, len(W2[k]))))]