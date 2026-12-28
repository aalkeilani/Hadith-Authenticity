"""remchk: edges of the base graph that the new graph removes and the e16 chains use (and the reverse),
by hop count, with the row names; for each removed edge, what the student's / teacher's edges became."""
import json, sys, collections, random
base_f, new_f = sys.argv[1], sys.argv[2]
K = int(sys.argv[3]) if len(sys.argv) > 3 else 40
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def nm(i): return (rows[i].get('header') or '')[:38].replace('\n', ' ')
def load(f):
    E = {}
    for l in open(f, encoding='utf-8'):
        o = json.loads(l); E[(o['student'], o['teacher'])] = o.get('prov')
    return E
B, G = load(base_f), load(new_f)
hop = collections.Counter()
for p in ('six_books_fused_v66.json', 'musnad_ahmad_scored_v9.json', 'item6_books_fused_v6.json'):
    d = json.load(open(p, encoding='utf-8'))
    for us in d['units'].values():
        for u in us:
            for ch in u.get('bound_chains') or []:
                bb = [x for x in ch if x is not None]
                for k in range(len(bb) - 1): hop[(bb[k], bb[k + 1])] += 1
rem = sorted(((hop[e], e) for e in B if e not in G and hop[e] > 0), reverse=True)
print(f'removed & attested: {len(rem)} edges, {sum(c for c, _ in rem)} hop instances')
byprov = collections.Counter(B[e] for _, e in rem)
print(' by base provenance:', dict(byprov))
print(f'--- top {K} by hops')
for c, (s, t) in rem[:K]:
    print(f'{c:5d}  {s} «{nm(s)}» -> {t} «{nm(t)}»  [{B[(s, t)]}]')
random.seed(128)
print(f'--- random {K} (hops 1-4)')
low = [x for x in rem if x[0] < 5]
for c, (s, t) in random.sample(low, min(K, len(low))):
    print(f'{c:5d}  {s} «{nm(s)}» -> {t} «{nm(t)}»  [{B[(s, t)]}]')
