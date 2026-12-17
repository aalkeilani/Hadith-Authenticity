"""laythchk: g4 edges on Shuʿayb b. al-Layth 8990 that g6 lacks and has on al-Layth 4727, with e16 hops."""
import json, collections
def load(f):
    return {(o['student'], o['teacher']): o['prov'] for o in map(json.loads, open(f, encoding='utf-8'))}
B, G = load('canon_g4_edges.jsonl'), load('graph_v49g6_fin_edges.jsonl')
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
hop = collections.Counter()
for p in ('six_books_fused_v66.json', 'musnad_ahmad_scored_v9.json', 'item6_books_fused_v6.json'):
    for us in json.load(open(p, encoding='utf-8'))['units'].values():
        for u in us:
            for ch in u.get('bound_chains') or []:
                bb = [x for x in ch if x is not None]
                for k in range(len(bb) - 1): hop[(bb[k], bb[k + 1])] += 1
out = []
for (s, t), p in B.items():
    if 8990 not in (s, t) or (s, t) in G: continue
    moved = (4727, t) in G if s == 8990 else (s, 4727) in G
    out.append((hop[(s, t)], s, t, p, moved))
out.sort(reverse=True)
print('g4 edges on 8990 that g6 lacks:', len(out), '| moved to 4727:', sum(1 for x in out if x[4]),
      '| e16 hops:', sum(x[0] for x in out))
for h, s, t, p, m in out[:14]:
    o = t if s == 8990 else s
    print(f'{h:4d} {s}->{t} [{p}] moved={m} other end: {o} «{(rows[o].get("header") or "")[:40]}»')
print('4727 -> 5837:', G.get((4727, 5837)), '| 4727 -> 3879:', G.get((4727, 3879)), '| 8990 -> 4727:', G.get((8990, 4727)))
