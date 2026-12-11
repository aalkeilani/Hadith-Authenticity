"""Merge linked al-Jarh verdicts into the entity dataset -> v36e.

Pooling: per (entity, critic) across the entry's segments, phrases
unioned, obs = elementwise min (the Tahdhib pooling convention).
Cross-source dedup: an existing Tahdhib group with the same critic
and identical phrase set absorbs the Jarh copy (sources merged) —
the same verdict quoted in both books counts ONCE (round-53b rule).
"""
import json
from collections import defaultdict

CANON = {'ابن أبي حاتم': 'عبد الرحمن بن أبي حاتم'}

def main():
    rows = [json.loads(l) for l in open('tahdhib_merged_v37e.jsonl', encoding='utf-8')]
    links = {json.loads(l)['entry_idx']: json.loads(l) for l in open('jarh_links_strict.jsonl', encoding='utf-8')}
    verdicts = [json.loads(l) for l in open('jarh_verdicts.jsonl', encoding='utf-8')]
    by_entry = defaultdict(list)
    for v in verdicts:
        by_entry[v['entry_idx']].append(v)
    added = deduped = 0
    thickened = set()
    for idx, vs in by_entry.items():
        lk = links.get(idx)
        if not lk or lk['status'] != 'LINKED':
            continue
        eid = lk['entity']
        row = rows[eid]
        by_critic = defaultdict(list)
        for v in vs:
            by_critic[CANON.get(v['critic'], v['critic'])].append(v)
        for critic, cvs in by_critic.items():
            phrases = sorted({v['phrase'] for v in cvs})
            hon = min(v['obs_2d'][0] for v in cvs)
            mem = min(v['obs_2d'][1] for v in cvs)
            dup = False
            for g in row.get('groups', []):
                if g.get('critic') == critic and sorted(g.get('phrases') or []) == phrases:
                    srcs = g.setdefault('sources', ['tahdhib'])
                    if 'jarh' not in srcs:
                        srcs.append('jarh')
                    deduped += 1
                    dup = True
                    break
            if dup:
                continue
            row.setdefault('groups', []).append({
                'critic': critic, 'phrases': phrases, 'obs_2d': [hon, mem],
                'scope_kind': 'GLOBAL', 'scope_teacher': None, 'grm_eligible': True,
                'sources': ['jarh']})
            added += 1
            thickened.add(eid)
    with open('tahdhib_merged_v38e_clean.jsonl', 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    cohort = json.load(open('audit_cohort151.json', encoding='utf-8'))
    cohort_ids = {d['entity'] for d in cohort}
    thin_ids = {d['entity'] for d in cohort if d['n_obs'] <= 3}
    print('jarh groups added:', added, '| cross-source duplicates absorbed:', deduped)
    print('entities thickened:', len(thickened))
    print('audit cohort members thickened:', len(cohort_ids & thickened), 'of', len(cohort_ids))
    print('thin (n<=3) cohort members thickened:', len(thin_ids & thickened), 'of', len(thin_ids))

if __name__ == '__main__':
    main()
