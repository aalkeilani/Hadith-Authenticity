"""D4 requirement (i): a fixed-seed sample of 25 'Ilal chains whose binding changed ent3 -> ent4
(both fully bound and different, newly fully bound, or no longer fully bound). Prints every
position: mention, ent3 row core, ent4 row core (partial bindings shown, '-' = unbound)."""
import json, random, sys
sys.path.insert(0, r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\ilal4g4')
from cmp34 import core, v38, ksc, e3, e4
pool = []
for k in sorted(e3):
    a, b = e3[k], e4[k]
    r3 = a['bound_rows'] or [None] * len(a['chain_names'])
    r4 = b['bound_rows_partial']
    c3 = [core(v38[u].get('header')) if u is not None else '-' for u in r3]
    c4 = [core(ksc[u].get('header')) if u is not None else '-' for u in r4]
    if c3 != c4 and (a['fully_bound'] or b['fully_bound']):
        pool.append((k, c3, c4, r4))
rng = random.Random(123)
S = sorted(rng.sample(pool, 25))
print('pool of changed chains:', len(pool))
for k, c3, c4, r4 in S:
    a = e3[k]
    print(f'== case {k} mode {a["mode"]} cat {a["category"]} fb3 {a["fully_bound"]} fb4 {e4[k]["fully_bound"]}')
    for j, n in enumerate(a['chain_names']):
        mark = ' ' if c3[j] == c4[j] else '*'
        print(f' {mark}[{j}] {n[:24]:24} | e3 {c3[j][:36]:36} | e4 {r4[j]} {c4[j][:36]}')
