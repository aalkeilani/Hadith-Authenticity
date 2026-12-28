"""Sample of changed units with both texts and chains (decision 131). Run in the staged build: MODE SEED N; MODE six, mus, sixlost, muslost, sixdown, musdown."""
import importlib.util, json, random, re, sys
O = sys.argv[1:]; sys.argv = ['x']
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
import musnad_fusion13 as M
F = M.fus
D = json.load(open('changed_units.json', encoding='utf-8'))
mode, seed, n = O[0], int(O[1]), int(O[2])
six = {}
def body(k, i, j):
    if k == 'ahmad':
        return mo[i]['body'], mn[j]['body'], mn[j]['section']
    if k not in six:
        import os
        b = F.load_units(k); os.chdir(S + r'\e18b'); a = F.load_units(k); os.chdir(S + r'\e19'); six[k] = tuple([u for u in q if F.extract_all_chains(u[1])] for q in (a, b)); print(k, [len(q) for q in six[k]])
    return six[k][0][i][1], six[k][1][j][1], ''
rd = lambda p: [json.loads(x) for x in open(p, encoding='utf-8')]
mo, mn = rd(S + r'\e18b\musnad_units.jsonl'), rd('musnad_units.jsonl')
s = lambda x: x is not None
P = [d for d in D if (d[0] == 'ahmad') == (mode[0] == 'm') and (not mode.endswith('lost') or s(d[6]) and not s(d[7])) and (not mode.endswith('down') or s(d[6]) and s(d[7]) and d[7] < d[6] - .1)]
print('pool', len(P)); h = lambda c: ' < '.join('-' if x is None else f'{x} ' + re.sub(r'^.{0,14}?-\s*[^:]{0,24}:', '', F.rows[x]['header'] or '').strip()[:24] for x in c)
for k, i, j, num, a, b, fa, fb in random.Random(seed).sample(P, min(n, len(P))):
    x, y, sec = body(k, i, j); print(f'\n### {k} {num} {fa and round(fa,3)} -> {fb and round(fb,3)} section {sec}\n  text old …{x[:150]!r}\n  text new {y[:330]!r}')
    for t, q in (('old', a), ('new', b)):
        for c in (q or [])[:3]: print('   ', t, h(c))
