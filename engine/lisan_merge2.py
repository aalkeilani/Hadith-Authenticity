"""Merge linked Mizan verdicts into the entity dataset -> v39e.
Same pooling + cross-source dedup rules as the Jarh merge.
"""
import json
from collections import defaultdict

CANON = {'ابن معين': 'يحيى بن معين', 'الخطيب': 'أبو بكر الخطيب', 'الأزدي': 'أبو الفتح الأزدي',
         'العقيلي': 'أبو جعفر العقيلي', 'وكيع': 'وكيع بن الجراح', 'شعبة': 'شعبة بن الحجاج',
         'مالك': 'مالك بن أنس', 'يحيى بن سعيد': 'يحيى بن سعيد القطان',
         'ابن المديني': 'علي بن المديني', 'ابن مهدي': 'عبد الرحمن بن مهدي',
         'ابن أبي حاتم': 'عبد الرحمن بن أبي حاتم'}
NEW_SENSORS = {'الذهبي', 'ابن الجوزي', 'الحاكم', 'ابن حجر'}

def main():
    rows = [json.loads(l) for l in open('tahdhib_merged_v40e_clean.jsonl', encoding='utf-8')]
    known = set()
    for r in rows:
        for g in r.get('groups', []):
            if g.get('critic'):
                known.add(g['critic'])
    links = {}
    for l in open('lisan_links_clean.jsonl', encoding='utf-8'):
        d = json.loads(l)
        links[d['entry_idx']] = d
    verdicts = [json.loads(l) for l in open('lisan_verdicts.jsonl', encoding='utf-8')]
    by_entry = defaultdict(list)
    for v in verdicts:
        by_entry[v['entry_idx']].append(v)
    added = deduped = dropped = 0
    thickened = set()
    for idx, vs in by_entry.items():
        lk = links.get(idx)
        if not lk or lk['status'] != 'LINKED':
            continue
        eid = lk['entity']
        row = rows[eid]
        by_critic = defaultdict(list)
        for v in vs:
            c = CANON.get(v['critic'], v['critic'])
            if c not in known and c not in NEW_SENSORS:
                dropped += 1
                continue
            by_critic[c].append(v)
        for critic, cvs in by_critic.items():
            phrases = sorted({v['phrase'] for v in cvs})
            hon = min(v['obs_2d'][0] for v in cvs)
            mem = min(v['obs_2d'][1] for v in cvs)
            dup = False
            for g in row.get('groups', []):
                if g.get('critic') == critic and sorted(g.get('phrases') or []) == phrases:
                    srcs = g.setdefault('sources', ['tahdhib'])
                    if 'lisan' not in srcs:
                        srcs.append('lisan')
                    deduped += 1
                    dup = True
                    break
            if dup:
                continue
            row.setdefault('groups', []).append({
                'critic': critic, 'phrases': phrases, 'obs_2d': [hon, mem],
                'scope_kind': 'GLOBAL', 'scope_teacher': None, 'grm_eligible': True,
                'sources': ['lisan']})
            added += 1
            thickened.add(eid)
    with open('tahdhib_merged_v41e_clean.jsonl', 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('lisan(strict) groups added:', added, '| duplicates absorbed:', deduped, '| unresolvable critics dropped:', dropped)
    print('entities thickened:', len(thickened))

if __name__ == '__main__':
    main()
