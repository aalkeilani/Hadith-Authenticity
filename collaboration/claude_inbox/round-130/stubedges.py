"""stubedges: edges of a graph that touch list-less cross-reference rows: header says «تقدم» (pointer:
«X. هو ابن Y. تقدم», «وقد تقدم») or the first sentence ends «ايضا» (a man's second entry), and the row has
no teacher/student list. Counts edges, e16 hop instances, and prints the top stubs by edge count.
Usage: python stubedges.py EDGES"""
import json, sys, re, collections, unicodedata
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
raw = json.load(open('graph_g12_raw_lists_fin.json', encoding='utf-8'))
def is_stub(i):
    rl = raw.get(str(i)) or {}
    if rl.get('t') or rl.get('s'): return None
    h = norm(rows[i].get('header') or '')
    first = re.split(r'[.•]', h)[0]
    if re.search(r'(?<!\S)ايضا$', first.strip()): return 'aydan'
    if 'تقدم' in h[:200]: return 'pointer'
    return None
STUB = {i: k for i in range(len(rows)) for k in [is_stub(i)] if k}
print('stub rows:', collections.Counter(STUB.values()))
hop = collections.Counter()
for p in ('six_books_fused_v66.json', 'musnad_ahmad_scored_v9.json', 'item6_books_fused_v6.json'):
    d = json.load(open(p, encoding='utf-8'))
    for us in d['units'].values():
        for u in us:
            for ch in u.get('bound_chains') or []:
                bb = [x for x in ch if x is not None]
                for k in range(len(bb) - 1): hop[(bb[k], bb[k + 1])] += 1
E = [json.loads(l) for l in open(sys.argv[1], encoding='utf-8')]
te = [(o['student'], o['teacher'], o['prov']) for o in E if o['student'] in STUB or o['teacher'] in STUB]
print('edges touching stubs:', len(te), '| e16 hops:', sum(hop[(s, t)] for s, t, _ in te),
      '| by prov:', dict(collections.Counter(p for _, _, p in te)))
per = collections.Counter()
for s, t, _ in te:
    per[s if s in STUB else t] += 1
for i, n in per.most_common(15):
    print(f'{n:4d}  {i} [{STUB[i]}] «{(rows[i].get("header") or "")[:60]}»')
