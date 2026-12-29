"""itemD_build15 (decision 139): itemD_build14 on fusion_v49e22, where every man has his own rating. Method unchanged.
Writes tahdhib_core_columns_v15.jsonl and itemD_stats_v15.json. itemD_build14 header:

itemD_build14 (decision 138): itemD_build13 on fusion_v49e21, whose reader knows more second routes and more ways of introducing a man. Method unchanged.
Writes tahdhib_core_columns_v14.jsonl and itemD_stats_v14.json. itemD_build13 header:
itemD_build13 (decision 137): itemD_build12 on the Item-6 chains of decision 137. Method unchanged.
Reads item6_books_fused_v11.json. Writes tahdhib_core_columns_v13.jsonl and itemD_stats_v13.json. itemD_build12 header:

itemD_build12 (decision 136): itemD_build11 on the Item-6 chains of decision 136. Method unchanged. Reads item6_books_fused_v10.json. Writes tahdhib_core_columns_v12.jsonl and itemD_stats_v12.json. itemD_build11 header:

itemD_build11 (decision 135): itemD_build10 on fusion_v49e20, which skips fewer narrators and keeps the last one of «أن عائشة قالت». The texts of the Muwatta, Darimi and
Ibn Khuzayma are those without chapter headings (decision 134). Method unchanged. Writes tahdhib_core_columns_v11.jsonl and itemD_stats_v11.json. itemD_build10 header:

itemD_build10 (decision 133): itemD_build9 on fusion_v49e19, which reads Muslim's records one by one and attaches those without a number of
their own to the unit with their serial. Method unchanged.
Writes tahdhib_core_columns_v10.jsonl and itemD_stats_v10.json.
itemD_build9 header:

itemD_build9 (decision 132): itemD_build8 with Ibn Hibban's units from his text in page order (engine/page_order_hibban.py). Method unchanged.
Reads item6_books_fused_v9.json. Writes tahdhib_core_columns_v9.jsonl and itemD_stats_v9.json.
itemD_build8 header:

itemD_build8 (decisions 130, 131): itemD_build7 on fusion_v49e18, which reads «زيد، هو: ابن أسلم» as one man, and on the source texts in page
order. Method unchanged. Writes tahdhib_core_columns_v8.jsonl and itemD_stats_v8.json.
itemD_build7 header:

itemD_build7 (decision 129): itemD_build6 on fusion_v49e17, i.e. with the names of decision 129 (a man headed «ليث» is also read as «الليث», and names cut at 120
characters get their nisba and kunya back from header_names_v2.jsonl, a new input).
Method unchanged. Columns and gate unchanged. Outputs: tahdhib_core_columns_v7.jsonl, itemD_stats_v7.json.
itemD_build6 header:

Item D v6 (decision 127): itemD_build5 on the e16 outputs, importing fusion_v49e16. Columns and gate
unchanged. Outputs: tahdhib_core_columns_v6.jsonl, itemD_stats_v6.json. v5 header:

Item D v5 (decision 126): itemD_build4 on the e15 outputs, importing fusion_v49e15. Columns and gate
unchanged. Outputs: tahdhib_core_columns_v5.jsonl, itemD_stats_v5.json. v4 header:

Item D v4 (decision 124 Q6): itemD_build3 on the e14 outputs, importing fusion_v49e14. Columns and gate
unchanged. Outputs: tahdhib_core_columns_v4.jsonl, itemD_stats_v4.json. v3 header:

Item D v3 (ruling 123): itemD_build2 on the e13 outputs, importing fusion_v49e13. Columns and gate
unchanged. Outputs: tahdhib_core_columns_v3.jsonl, itemD_stats_v3.json. v2 header:

Item D v2 (decision 122 run-order step 7): itemD_build on the rescore outputs, importing
fusion_v49e12. Columns and gate unchanged:

For every scored unit in the 11 books: a narrator is IN-CORE iff his uid is a
Tahdhib backbone row (uid <= 9830) with an observed posterior (the Pass-1 posteriors staged
under fit_pass1_ent19_posteriors.json; ent21 on the rescore stack).
n_post_horizon_hops = the leading run of non-core links in the unit's FIRST
bound chain (position 0 = the collector's shaykh side). score_tahdhib_core =
fuse_unit over all chains, each trimmed of its own leading non-core run
(chains left with <2 links dropped; if none survive, null). Production fused
scores are NOT modified; this is a metadata sidecar for the report layer (G).
Gate: units with 0 hops on every chain must reproduce fused exactly.

Change from itemD_build: rows carry 'pos' (index in the book's fused unit list) and 'num'.
For the Six Books 'key' is now pos, because printed nums repeat (5,185 of 5,315 fused Muslim
units in v62 share a num), so a num key could not identify the unit. Ahmad keeps its unique
num key, Item-6 its seq.
Inputs (cwd): six_books_fused_v62.json, musnad_ahmad_scored_v5.json, item6_books_fused_v2.json,
fusion_v49e12.py and the stack it opens. Outputs: tahdhib_core_columns_v2.jsonl,
itemD_stats_v2.json.
"""
import json, sys, importlib.util
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e22.py')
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

out = open('tahdhib_core_columns_v15.jsonl', 'w', encoding='utf-8')
stats = {}
def run(corpus, book, units, key):
    n = gate_bad = 0
    hop_hist = {}
    for pos, u in enumerate(units):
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
        out.write(json.dumps({'corpus': corpus, 'book': book, 'key': pos if key == 'pos' else u.get(key),
                              'pos': pos, 'num': u.get('num', u.get('seq')),
                              'fused': fused, 'score_tahdhib_core': core_score,
                              'n_post_horizon_hops': hops0}, ensure_ascii=False) + '\n')
        n += 1
    stats[f'{corpus}/{book}'] = {'units': n, 'gate_bad': gate_bad, 'hops': hop_hist}
    print(corpus, book, 'units', n, 'gate_bad', gate_bad, 'hops', hop_hist, flush=True)

f6 = json.load(open('six_books_fused_v72.json', encoding='utf-8'))
for book, units in f6['units'].items(): run('six', book, units, 'pos')
fa = json.load(open('musnad_ahmad_scored_v14.json', encoding='utf-8'))
run('ahmad', 'ahmad', fa['units']['ahmad'], 'num')
fN = json.load(open('item6_books_fused_v13.json', encoding='utf-8'))
for book, units in fN['units'].items(): run('item6', book, units, 'seq')
out.close()
json.dump(stats, open('itemD_stats_v15.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('DONE', flush=True)
