"""item6_fusion13 (decision 139): item6_fusion12 on fusion_v49e22, where every man has his own rating. Method unchanged.
Writes item6_books_fused_v13.json. item6_fusion12 header:

item6_fusion12 (decision 138): item6_fusion11 on fusion_v49e21, whose reader knows more second routes and more ways of introducing a man. Method unchanged.
Writes item6_books_fused_v12.json. item6_fusion11 header:
item6_fusion11 (decision 137): item6_fusion10 on the units of the four parsers after decision 137, which split joined routes. Method unchanged.
Writes item6_books_fused_v11.json. item6_fusion10 header:

item6_fusion10 (decision 136): item6_fusion9 on fusion_v49e20 and on the units of the repaired parsers: chains no longer stop before their end, men of the
story are no longer read as narrators, and Ibn Hibban's texts lose a repeated opening and the heading of the next hadith. Method unchanged. Writes item6_books_fused_v10.json. item6_fusion9 header:

item6_fusion9 (decision 132): item6_fusion8 with Ibn Hibban's units from his text in page order (engine/page_order_hibban.py). Method unchanged.
Writes item6_books_fused_v9.json.
item6_fusion8 header:

item6_fusion8 (decisions 130, 131): item6_fusion7 on fusion_v49e18, which reads «زيد، هو: ابن أسلم» as one man, and on the source texts in page
order. Method unchanged. Writes item6_books_fused_v8.json.
item6_fusion7 header:

item6_fusion7 (decision 129): item6_fusion6 on fusion_v49e17, i.e. with the names of decision 129 (a man headed «ليث» is also read as «الليث», and names cut at 120
characters get their nisba and kunya back from header_names_v2.jsonl, a new input).
Method unchanged. Writes item6_books_fused_v7.json.
item6_fusion6 header:

item6_fusion6 (decision 127): item6_fusion5 on fusion_v49e16, i.e. with the tie rescue of decision 127 (a candidate cut by the ten-best prune re-enters the DP when the graph
links it to a kept candidate of a neighbouring mention and its name score equals the best kept one, so
the prune cut it on the degree term alone: «عن أبي وائل، عن عبد الله» binds Ibn Masʿūd, no longer Ibn
ʿUmar).
Same staging. Writes item6_books_fused_v6.json. item6_fusion5 header:

item6_fusion5 (decision 126): item6_fusion4 on fusion_v49e15, i.e. with the Companion-identity rules of decision 126: kunya gender («أم سلمة» no longer binds Abū Salama),
own kunya, list-fragment and kunya-pointer rows read for the man they name («أبي سعيد الخدري» no
longer binds the fragment 7286), a kunya matches only a kunya («أبي صالح» binds Dhakwān, not
Abū Ṣāliḥ al-Ashʿarī or Ṣāliḥ b. Abī Ṣāliḥ), and, after review 126, «فصل» headings and bare
relational words («عن عمه») never bind).
Same staging. Writes item6_books_fused_v5.json. item6_fusion4 header:

item6_fusion4 (decision 124 Q6): item6_fusion3 on fusion_v49e14, i.e. with the sink rule of decision 124 Q6 (every used chain's collector-side end is a sink; through e13 a
chain extended by one front link took the sink away from the shorter chain).
Same staging. Writes item6_books_fused_v4.json. item6_fusion3 header:

item6_fusion3 (ruling 123): item6_fusion2 on fusion_v49e13 (review 122s2-123 findings 1, 4, 6 and 7 bind
or score here; Q6 variant B: a non-Companion source enters with its own F * TH) instead of
fusion_v49e12. Same staging, under the names fusion_v49e13 opens. Writes item6_books_fused_v3.json.
item6_fusion2 header:

item6_fusion2 (decision 122 run-order step 5): item6_fusion with fusion_v49e12's binder and
fusion instead of fusion_v49e10, on the rescore stack staged under the names fusion_v49e12
opens. Inputs: item6_units_<book>_prod.jsonl regenerated with the round-13b terminal guard on
(round-122 step 1; sha256 in collaboration/claude_inbox/round-122-step1/
item6_prod_guard_summary.json). Chains come from the parsers, so the D11/D12 extractor does
not apply here. Writes item6_books_fused_v2.json. item6_fusion header:

Item 6: bind + fuse Muwatta, Darimi, Ibn Khuzayma, Ibn Hibban on the
canonical 5D stack (v49ks + graph_v49g2 + layer3 ent20h + ent19 + rank5b),
reusing fusion_v49e10's machinery exactly (Musnad v4 pattern). Chains come
from Claude's accepted parsers (production files); Muwatta chains root at
Malik (uid 9459, in-chain transmitter via the Yahya recension); the other
three root at the collector's shaykh per the Six-Books convention.
Balagha units carry chains [[9459]] and stay unscored (mursal isolation).
Sludge units (body > 20k chars, appendix material) are flagged, unscored."""
import json, sys, time
import importlib.util
import numpy as np
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e22.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)

BOOKS = ['muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban']

def main():
    all_out, summaries = {}, []
    for book in BOOKS:
        units = [json.loads(l) for l in open(f'item6_units_{book}_prod.jsonl', encoding='utf-8')]
        t0 = time.time()
        out, fused_scores, deltas = [], [], []
        multi = n_bal = n_sludge = 0
        for u in units:
            rec = {'seq': u['seq'], 'num': u['num'], 'balagha': u['balagha']}
            if len(u['body']) > 20000:
                rec.update({'fused': None, 'sludge': True, 'bound_chains': []})
                n_sludge += 1; out.append(rec); continue
            if u['balagha']: n_bal += 1
            chains = u['chains']
            if not chains:
                rec.update({'fused': None, 'bound_chains': []}); out.append(rec); continue
            bound_chains = [fus.bind_chain(m) for m in chains]
            uniq, seen = [], set()
            for b in bound_chains:
                key = tuple(-1 if x is None else x for x in b)
                if key not in seen: seen.add(key); uniq.append(b)
            fused, single, bn, n_used = fus.fuse_unit(uniq)
            rec['bound_chains'] = uniq
            if fused is None:
                rec['fused'] = None; out.append(rec); continue
            if len(chains) > 1: multi += 1
            fused_scores.append(fused)
            if single is not None: deltas.append(fused - single)
            rec.update({'n_chains': len(chains), 'n_used': n_used, 'fused': fused,
                        'best_single': single, 'bottleneck': bn})
            out.append(rec)
        summ = {'book': book, 'units': len(units), 'multi_chain_units': multi,
                'scored_units': len(fused_scores), 'balagha_units': n_bal,
                'sludge_units': n_sludge,
                'fused_p10': float(np.percentile(fused_scores, 10)) if fused_scores else None,
                'fused_p50': float(np.percentile(fused_scores, 50)) if fused_scores else None,
                'fused_p90': float(np.percentile(fused_scores, 90)) if fused_scores else None,
                'median_gain': float(np.median(deltas)) if deltas else None,
                'seconds': round(time.time() - t0, 1)}
        summaries.append(summ); all_out[book] = out
        print(json.dumps(summ, ensure_ascii=False), flush=True)
    json.dump({'summaries': summaries, 'units': all_out},
              open('item6_books_fused_v13.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('WROTE item6_books_fused_v13.json', flush=True)

if __name__ == '__main__':
    main()
