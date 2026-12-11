"""Item D: score_tahdhib_core + n_post_horizon_hops sidecar columns.

For every scored unit in the 11 books: a narrator is IN-CORE iff his uid is a
Tahdhib backbone row (uid <= 9830) with an observed ent19 posterior.
n_post_horizon_hops = the leading run of non-core links in the unit's FIRST
bound chain (position 0 = the collector's shaykh side). score_tahdhib_core =
fuse_unit over all chains, each trimmed of its own leading non-core run
(chains left with <2 links dropped; if none survive, null). Production fused
scores are NOT modified; this is a metadata sidecar for the report layer (G).
Gate: units with 0 hops on every chain must reproduce fused exactly.
"""
import json, sys, importlib.util
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e10.py')
fus = importlib.util.module_from_spec(spec); spec.loader.exec_module(fus)

CORE = {uid for uid, p in fus.post.items()
        if uid <= 9830 and not p.get('listing_only') and (p.get('n_obs') or 0) >= 1}
print('core narrators:', len(CORE), flush=True)

def hops_of(chain):
    h = 0
    for uid in chain:
        if uid is not None and int(uid) in CORE: break
        h += 1
    return h

out = open('tahdhib_core_columns.jsonl', 'w', encoding='utf-8')
stats = {}
def run(corpus, book, units, key):
    n = gate_bad = 0
    hop_hist = {}
    for u in units:
        fused = u.get('fused')
        chs = u.get('bound_chains') or []
        if fused is None or not chs: continue
        per = [(hops_of(ch), ch) for ch in chs if len(ch) >= 2]
        if not per: continue
        hops0 = per[0][0]
        trimmed = [ch[h:] for h, ch in per if len(ch) - h >= 2]
        core_score = None
        if trimmed:
            s, _b, _bn, _n = fus.fuse_unit(trimmed)
            core_score = s
        if all(h == 0 for h, _ in per):
            if core_score is None or abs(core_score - fused) > 1e-9: gate_bad += 1
        hop_hist[hops0] = hop_hist.get(hops0, 0) + 1
        out.write(json.dumps({'corpus': corpus, 'book': book, 'key': u.get(key),
                              'fused': fused, 'score_tahdhib_core': core_score,
                              'n_post_horizon_hops': hops0}, ensure_ascii=False) + '\n')
        n += 1
    stats[f'{corpus}/{book}'] = {'units': n, 'gate_bad': gate_bad, 'hops': hop_hist}
    print(corpus, book, 'units', n, 'gate_bad', gate_bad, 'hops', hop_hist, flush=True)

f6 = json.load(open('six_books_fused_v61.json', encoding='utf-8'))
for book, units in f6['units'].items(): run('six', book, units, 'num')
fa = json.load(open('musnad_ahmad_scored_v4.json', encoding='utf-8'))
run('ahmad', 'ahmad', fa['units']['ahmad'], 'num')
fN = json.load(open('item6_books_fused.json', encoding='utf-8'))
for book, units in fN['units'].items(): run('item6', book, units, 'seq')
out.close()
json.dump(stats, open('itemD_stats.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('DONE', flush=True)
