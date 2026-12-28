"""b0_pairs2 (decision 125, review 127 rulings Q7-Q9): b0_pairs's cross-Companion containment matcher and
label-free tau-grid sample, run on the B0-only clean signatures of b0_sigs.py (b0_units_v1.jsonl).

Matcher: unchanged from b0_pairs (ruling 125 Q1 (b) with its conditions): units whose last bound narrator
is a flagged Companion row and whose signature has >= 6 stems; pair test containment |A n B| / min(|A|, |B|)
>= tau with |A n B| >= 4, the two Companions different; exact prefix filtering, prefix stems with
df > B0_DF_MAX not probed (the count of units this touches is printed).
Sample: SAMPLE_N pairs per containment bin of TAUS, drawn with random.Random(1271) (a new seed, ruling Q7;
b0_pairs drew with 125) from each bin's pairs in a fixed order. No grade, no وفي الباب pointer and no
apparatus label is read. Each side shows its cleaned matn (an inherited ihala unit shows its parent's
cleaned matn, since its signature is the parent's).
Rubric (fixed in the sheet header before any pair is read): ruling Q7 adds PARSE = N; ruling Q9 sets the
two-part bar.
Blind subset: B0_BLIND_N pairs per bin, shuffled with random.Random(12710), without the bin, the
containment or any verdict, for the reviewer's blind re-read.

Inputs (cwd): B0_UNITS (default b0_units_v1.jsonl), tahdhib_merged_v49ks.jsonl.
Outputs: b0_pairs2_counts.json, b0_tau2_sample.jsonl, b0_tau2_sample.txt (the reading sheet),
b0_tau2_blind.txt.
Env: B0_UNITS, B0_SAMPLE_N (40), B0_BLIND_N (12), B0_DF_MAX (400), B0_COUNTS_ONLY=1 (counts only).
Stdlib only. Deterministic.
"""
import json, math, os, random, sys
from collections import Counter, defaultdict

UNITS = os.environ.get('B0_UNITS', 'b0_units_v1.jsonl')
TAUS = (0.5, 0.6, 0.7, 0.8, 0.9)
SAMPLE_N = int(os.environ.get('B0_SAMPLE_N', '40'))
BLIND_N = int(os.environ.get('B0_BLIND_N', '12'))
MIN_SIG, MIN_INTER = 6, 4
DF_MAX = int(os.environ.get('B0_DF_MAX', '400'))
COUNTS_ONLY = os.environ.get('B0_COUNTS_ONLY') == '1'
EXCERPT = 420
SEED, BLIND_SEED = 1271, 12710

rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
units = [json.loads(l) for l in open(UNITS, encoding='utf-8')]
at = {(u['book'], u['pos']): i for i, u in enumerate(units)}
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

rng = random.Random(SEED)
sample = []
for j in range(len(TAUS)):
    ps = sorted(bins[j], key=lambda p: (units[p[2]]['book'], units[p[2]]['pos'], units[p[3]]['book'], units[p[3]]['pos']))
    pick = ps if len(ps) <= SAMPLE_N else rng.sample(ps, SAMPLE_N)
    for p in pick:
        sample.append((j, p))

def text(i):
    u = units[i]
    if u.get('inherited_from'):
        b, n, pos = u['inherited_from']
        return units[at[(b, pos)]]['matn']
    return u['matn']

def name(uid):
    h = (rows[uid].get('header') or '').replace('\n', ' ')
    return f'{uid} {h[:60]}'

def side(i):
    u = units[i]
    return {'book': u['book'], 'num': u['num'], 'pos': u['pos'], 'companion': u['companion'],
            'companion_name': name(u['companion']), 'n_sig': len(sig[i]), 'cut': u.get('cut'),
            'inherited_from': u.get('inherited_from'), 'matn': (text(i) or '')[:EXCERPT]}

RUBRIC = """Rubric, fixed before any pair is read (decision 125; review 127 rulings Q7 and Q9):
  Y = the same hadith: the same saying or event of the Prophet; one may be part of the other; the
      wording may differ.
  N = different hadiths that share topic, vocabulary or formulas.
  ? = the excerpt cannot tell. Counted as N.
  PARSE = the match rests on text that is not this unit's matn: a merged tail of another hadith (a
      unit-boundary error) or apparatus the cuts missed. Counted as N.
  Flags, which do not change the verdict:
  TERM = the two units' real Companion is one person, and a terminal binding error makes the pair look
      cross-Companion.
  DUP = the two Companion rows are one person (a duplicate row).
Matcher precision at tau = the pair-count-weighted mean of the bin precisions for the bins >= tau.
Cross-Companion precision at tau = the same, with Y TERM counted false.
tau = the lowest grid value with matcher precision >= 0.90; at that tau the cross-Companion precision
must be >= 0.80, or B0 pauses for the dominant TERM source (review 127 Q9)."""
with open('b0_tau2_sample.jsonl', 'w', encoding='utf-8', newline='\n') as f, \
     open('b0_tau2_sample.txt', 'w', encoding='utf-8', newline='\n') as g:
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
rb = random.Random(BLIND_SEED)
blind = []
for j in range(len(TAUS)):
    ids_j = [k for k, (jj, _) in enumerate(sample, 1) if jj == j]
    blind += ids_j if len(ids_j) <= BLIND_N else rb.sample(ids_j, BLIND_N)
rb.shuffle(blind)
recs = {}
for l in open('b0_tau2_sample.jsonl', encoding='utf-8'):
    r = json.loads(l); recs[r['id']] = r
with open('b0_tau2_blind.txt', 'w', encoding='utf-8', newline='\n') as g:
    g.write(RUBRIC.split('\nMatcher precision at tau')[0] + '\n\nBlind subset: the bin, the containment and the first '
            'reader\'s verdicts are not shown. Write one line per pair: id verdict [PARSE] [TERM] [DUP] [note].\n\n')
    for k in blind:
        r = recs[k]
        g.write(f'#{k}\n')
        for s in ('A', 'B'):
            x = r[s]
            inh = f" (ihala, matn of {x['inherited_from'][0]} pos {x['inherited_from'][2]})" if x['inherited_from'] else ''
            g.write(f"  {s} {x['book']} {x['num']} | {x['companion_name']}{inh}\n     {x['matn']}\n")
        g.write('\n')
json.dump({'units_file': UNITS, 'eligible_units': len(elig), 'pairs': len(pairs), 'prefix_capped_units': capped,
           'bins': counts, 'cumulative': cum, 'sample_per_bin': SAMPLE_N, 'sample': len(sample),
           'seed': SEED, 'blind_seed': BLIND_SEED, 'blind': len(blind)},
          open('b0_pairs2_counts.json', 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print('sample', len(sample), '-> b0_tau2_sample.txt | blind', len(blind))
