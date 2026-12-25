"""b0_pairs (decision 125, ruling Q1 (b)): the cross-Companion containment matcher behind B0's C, and
the label-free tau-grid sample that sets tau by precision.

Matcher (ruling 125 Q1 (b) with its conditions):
- units: the 11-book cluster units (item7_cluster_units_vN.jsonl, stem signatures of cluster_stem*).
  A unit counts only when its 'companion' (last bound narrator) is a flagged Companion row
  (is_sahabi, condition (i)) and its signature has at least 6 stems (condition (iii)).
- pair test: containment |A n B| / min(|A|, |B|) >= tau, with |A n B| >= 4 (condition (iii)), on
  two units whose Companions differ (both flagged).
- candidates: exact prefix filtering (condition (ii)). Stems are ordered rarest first (df, then the
  stem). With A the smaller unit (length, then index), a pair at tau needs o = max(4, ceil(tau |A|))
  shared stems, so A's o-prefix (its |A| - o + 1 rarest stems) must meet B. A probes the inverted
  index with that prefix, at the lowest grid tau. Prefix stems with df > 400 are not probed (the
  bounded-df bound the ruling allows); the count of units this touches is printed.
Sample (label-free): pairs are binned by containment on the grid TAUS; SAMPLE_N pairs per bin are drawn
with random.Random(125) from the bin's pairs in a fixed order. No grade, no وفي الباب pointer and no
apparatus label is read. Each pair is printed with both matns (an inherited ihala unit shows its
parent's matn, since its signature is the parent's) for the precision reading. The rubric is fixed
in the sheet header before any pair is read.

Inputs (cwd): B0_UNITS (default item7_cluster_units_v5.jsonl), tahdhib_merged_v49ks.jsonl, and, for
the matn text, cluster_stem10.py with the inputs it opens (six_books_fused_v65.json,
musnad_ahmad_scored_v8.json, musnad_units.jsonl, item6_books_fused_v5.json,
item6_units_<book>_prod.jsonl, fusion_v49e15.py and its inputs, the six book texts, stemmer.py).
Outputs: b0_pairs_counts.json, b0_tau_sample.jsonl, b0_tau_sample.txt (the reading sheet),
b0_tau_blind.txt (B0_BLIND_N = 12 pairs per bin, shuffled with seed 1250, without the bin or the
containment, for the reviewer's blind re-read).
Env: B0_UNITS, B0_SAMPLE_N (40), B0_BLIND_N (12), B0_DF_MAX (400), B0_COUNTS_ONLY=1 (counts only).
Stdlib only. Deterministic.
"""
import json, math, os, random, sys
from collections import Counter, defaultdict

UNITS = os.environ.get('B0_UNITS', 'item7_cluster_units_v5.jsonl')
TAUS = (0.5, 0.6, 0.7, 0.8, 0.9)
SAMPLE_N = int(os.environ.get('B0_SAMPLE_N', '40'))
MIN_SIG, MIN_INTER = 6, 4
DF_MAX = int(os.environ.get('B0_DF_MAX', '400'))     # a larger value measures what the bound loses
COUNTS_ONLY = os.environ.get('B0_COUNTS_ONLY') == '1'  # stop after the pair counts (no sample files)
EXCERPT = 420

rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
units = [json.loads(l) for l in open(UNITS, encoding='utf-8')]
sah = lambda uid: uid is not None and uid < len(rows) and bool(rows[uid].get('is_sahabi'))
elig = [i for i, u in enumerate(units) if sah(u.get('companion')) and len(u.get('sig') or []) >= MIN_SIG]
print(f'units {len(units)} | flagged Companion and >= {MIN_SIG} stems: {len(elig)} '
      f'| not flagged: {sum(1 for u in units if u.get("companion") is not None and not sah(u["companion"]))} '
      f'| no Companion: {sum(1 for u in units if u.get("companion") is None)}')

sig = {i: frozenset(units[i]['sig']) for i in elig}
df = Counter(t for i in elig for t in sig[i])
order = lambda t: (df[t], t)
inv = defaultdict(list)
for i in elig:
    for t in sig[i]:
        inv[t].append(i)
key = {i: (len(sig[i]), i) for i in elig}

tau0 = TAUS[0]
pairs = []            # (c, inter, a, b) with a the smaller unit
capped = 0
for a in elig:
    sa = sig[a]
    o = max(MIN_INTER, math.ceil(tau0 * len(sa) - 1e-9))
    pref = sorted(sa, key=order)[:len(sa) - o + 1]
    if any(df[t] > DF_MAX for t in pref):
        capped += 1
    cand = set()
    ca = units[a]['companion']
    for t in pref:
        if df[t] > DF_MAX:
            continue
        for b in inv[t]:
            if b != a and key[b] > key[a] and units[b]['companion'] != ca:
                cand.add(b)
    for b in sorted(cand):
        inter = len(sa & sig[b])
        if inter >= o:
            pairs.append((inter / len(sa), inter, a, b))
print(f'cross-Companion pairs at containment >= {tau0}: {len(pairs)} | units with a prefix stem of df > {DF_MAX} '
      f'(not probed): {capped}')

def bin_of(c):
    k = 0
    for j, t in enumerate(TAUS):
        if c >= t - 1e-12:
            k = j
    return k

bins = defaultdict(list)
for p in pairs:
    bins[bin_of(p[0])].append(p)
counts = {}
for j, t in enumerate(TAUS):
    hi = TAUS[j + 1] if j + 1 < len(TAUS) else 1.0
    lab = f'[{t:.1f}, {hi:.1f})' if j + 1 < len(TAUS) else f'[{t:.1f}, 1.0]'
    ps = bins[j]
    counts[lab] = {'pairs': len(ps), 'units': len({x for p in ps for x in p[2:]}),
                   'same_book': sum(1 for p in ps if units[p[2]]['book'] == units[p[3]]['book'])}
    print(f'  {lab}: {counts[lab]}')
cum = {f'>= {t:.1f}': sum(len(bins[j]) for j in range(k, len(TAUS))) for k, t in enumerate(TAUS)}
print('cumulative:', cum)
if COUNTS_ONLY:
    sys.exit(0)

rng = random.Random(125)
sample = []
for j in range(len(TAUS)):
    ps = sorted(bins[j], key=lambda p: (units[p[2]]['book'], units[p[2]]['pos'], units[p[3]]['book'], units[p[3]]['pos']))
    pick = ps if len(ps) <= SAMPLE_N else rng.sample(ps, SAMPLE_N)
    for p in pick:
        sample.append((j, p))

# matn text, replayed as cluster_stem10 builds it
sys.argv = ['x']
import importlib.util
spec = importlib.util.spec_from_file_location('cs10', 'cluster_stem10.py')
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
need = defaultdict(set)
def src(i):
    u = units[i]
    if u.get('inherited_from'):
        b, n, pos = u['inherited_from']
        return b, pos
    return u['book'], u['pos']
for _, p in sample:
    for i in p[2:]:
        b, pos = src(i); need[b].add(pos)
text = {}
f6 = json.load(open('six_books_fused_v65.json', encoding='utf-8'))
for b in cs.fus.BOOKS:
    if not need[b]:
        continue
    bodies = cs.six_bodies(b, f6['units'][b])
    for pos in need[b]:
        text[(b, pos)] = cs.matn_of_v2(bodies[pos])
if need['ahmad']:
    fa = json.load(open('musnad_ahmad_scored_v8.json', encoding='utf-8'))
    rawA, seen = {}, {}
    for l in open('musnad_units.jsonl', encoding='utf-8'):
        u = json.loads(l); num = u['num']; seen[num] = seen.get(num, 0) + 1
        rawA[str(num) if seen[num] == 1 else f'{num}#{seen[num]}'] = u['body']
    for pos in need['ahmad']:
        text[('ahmad', pos)] = cs.matn_of_v2(rawA.get(fa['units']['ahmad'][pos]['num'], ''))
fn = json.load(open('item6_books_fused_v5.json', encoding='utf-8'))
for b in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
    if not need[b]:
        continue
    raw = {}
    for l in open(f'item6_units_{b}_prod.jsonl', encoding='utf-8'):
        u = json.loads(l); raw[u['seq']] = u['body']
    for pos in need[b]:
        text[(b, pos)] = cs.matn_of_v2(raw.get(fn['units'][b][pos]['seq'], ''))

def name(uid):
    h = (rows[uid].get('header') or '').replace('\n', ' ')
    return f'{uid} {h[:60]}'

def side(i):
    u = units[i]
    return {'book': u['book'], 'num': u['num'], 'pos': u['pos'], 'companion': u['companion'],
            'companion_name': name(u['companion']), 'n_sig': len(sig[i]),
            'inherited_from': u.get('inherited_from'), 'matn': text.get(src(i), '')[:EXCERPT]}

RUBRIC = """Rubric, fixed before any pair is read:
  Y = the same hadith: the same saying or event of the Prophet; one may be part of the other; the
      wording may differ.
  N = different hadiths that share topic, vocabulary or formulas.
  ? = the excerpt cannot tell. Counted as N for precision.
  Separately: DUP when the two Companion rows are one person (a duplicate row); this bears on C,
  not on the matcher's precision.
Precision at tau = the pair-count-weighted mean of the bin precisions for the bins >= tau.
tau = the lowest grid value with precision >= 0.90 (ruling 125 Q1)."""
with open('b0_tau_sample.jsonl', 'w', encoding='utf-8', newline='\n') as f, \
     open('b0_tau_sample.txt', 'w', encoding='utf-8', newline='\n') as g:
    g.write(RUBRIC + '\n\n')
    for k, (j, (c, inter, a, b)) in enumerate(sample, 1):
        rec = {'id': k, 'bin': TAUS[j], 'containment': round(c, 3), 'inter': inter,
               'jaccard': round(inter / len(sig[a] | sig[b]), 3), 'A': side(a), 'B': side(b)}
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        g.write(f"#{k} bin {TAUS[j]:.1f} | c {c:.3f} | inter {inter} | J {rec['jaccard']}\n")
        for s in ('A', 'B'):
            x = rec[s]
            inh = f" (ihala, matn of {x['inherited_from'][0]} pos {x['inherited_from'][2]})" if x['inherited_from'] else ''
            g.write(f"  {s} {x['book']} {x['num']} | {x['companion_name']}{inh}\n     {x['matn']}\n")
        g.write('\n')
# the reviewer's blind subset: BLIND_N pairs per bin, shuffled, without bin, containment or verdict
BLIND_N = int(os.environ.get('B0_BLIND_N', '12'))
rb = random.Random(1250)
blind = []
for j in range(len(TAUS)):
    ids_j = [k for k, (jj, _) in enumerate(sample, 1) if jj == j]
    blind += ids_j if len(ids_j) <= BLIND_N else rb.sample(ids_j, BLIND_N)
rb.shuffle(blind)
recs = {}
for l in open('b0_tau_sample.jsonl', encoding='utf-8'):
    r = json.loads(l); recs[r['id']] = r
with open('b0_tau_blind.txt', 'w', encoding='utf-8', newline='\n') as g:
    g.write(RUBRIC.split('\nPrecision at tau')[0] + '\n\nBlind subset: the bin, the containment and the first reader\'s verdicts are '
            'not shown. Write one line per pair: id verdict [DUP|TERM] [note].\n'
            'TERM (a flag the first reader added while reading; it does not change Y / N): the two units\' real '
            'Companion is one person, and a terminal binding error makes the pair look cross-Companion.\n\n')
    for k in blind:
        r = recs[k]
        g.write(f'#{k}\n')
        for s in ('A', 'B'):
            x = r[s]
            inh = f" (ihala, matn of {x['inherited_from'][0]} pos {x['inherited_from'][2]})" if x['inherited_from'] else ''
            g.write(f"  {s} {x['book']} {x['num']} | {x['companion_name']}{inh}\n     {x['matn']}\n")
        g.write('\n')
json.dump({'units_file': UNITS, 'eligible_units': len(elig), 'pairs': len(pairs), 'prefix_capped_units': capped,
           'bins': counts, 'cumulative': cum, 'sample_per_bin': SAMPLE_N, 'sample': len(sample)},
          open('b0_pairs_counts.json', 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print('sample', len(sample), '-> b0_tau_sample.txt')
