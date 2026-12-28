"""artb129 <book>: rule C trial. Rebind the chains where a mention opens «الX» and most rows of that ism are headed X."""
import collections, json, sys
P = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
src = open('fusion_v49e16.py', encoding='utf-8').read(); g = {'__name__': 'x'}; exec(compile(src, 'f', 'exec'), g)
N = g['norm']; F = g['_acc_fold']; SG = g['_SIGLA']
def ism(i):
    c = [x.strip('.,؛:،-()') for x in g['cores'][i].split()]
    while c and (not c[0] or c[0] in SG or any(ch.isdigit() for ch in c[0]) or len(c[0]) == 1): c = c[1:]
    return F(c[0]) if c else ''
I = collections.Counter(ism(i) for i in range(9831))
def art(m):
    w = N(m).split()
    if w and w[0].startswith('ال') and len(w[0]) > 4 and I[F(w[0])[2:]] > I[F(w[0])]:
        return ' '.join([w[0][2:]] + w[1:])
    return m
ch = collections.Counter(); ex = {}; n = 0
for u in g['load_units'](sys.argv[1]):
    for c in g['extract_all_chains'](u['body'] if isinstance(u, dict) else u[-1]):
        d = [art(m) for m in c]
        if d == list(c): continue
        n += 1; o = g['bind_chain'](c); b = g['bind_chain'](d)
        for m, x, y in zip(c, o, b):
            if x != y: ch[(m, x, y)] += 1; ex.setdefault((m, x, y), ' > '.join(c[:6]))
json.dump([n, [[*k, v, ex[k]] for k, v in ch.items()]], open(P + rf'\art129_{sys.argv[1]}.json', 'w', encoding='utf-8'), ensure_ascii=False)
