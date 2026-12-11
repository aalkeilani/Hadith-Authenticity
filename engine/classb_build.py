#!/usr/bin/env python3
"""Phase 3 Item 1 Step 1B: class-(b) synthesis (round-95 Q1).
Synthesis set = Trigger-2 (verdict presence, 787) UNION Trigger-3 (graph
neighborhood >=2 rows, 1,121) = 1,172 Taqrib entries with no Tahdhib row.
Groups: the matched pools' verdict records pooled per critic (min-per-axis
over the records' own obs_2d; NOT re-reduced — provenance logged). Taqrib
grade held out (never a group). Zero-traffic remainder (1,323) goes to the
passive manifest tahdhib_absent_zero_traffic.json — no dummy rows."""
import json, sys, collections
sys.path.insert(0, '.')
import extract13 as ex

WHITELIST = set(json.load(open('critic_whitelist.json', encoding='utf-8'))['whitelist'])
CITY = [('البصري', 'basra'), ('الكوفي', 'kufa'), ('الحمصي', 'homs'), ('الشامي', 'sham'),
        ('الدمشقي', 'damascus'), ('المكي', 'makka'), ('المدني', 'madina'), ('البغدادي', 'baghdad')]
def city_tags(name):
    return [c for ar, c in CITY if ar in (name or '')]

POOLS = {'jarh': 'jarh_verdicts.jsonl', 'mizan': 'mizan_verdicts.jsonl',
         'kamil': 'kamil_verdicts.jsonl', 'uqayli': 'uqayli_verdicts.jsonl',
         'lisan': 'lisan_verdicts.jsonl', 'tarikh': 'tarikh_verdicts.jsonl',
         'majruhin': 'majruhin_verdicts.jsonl'}
pool_recs = {}
for pool, vf in POOLS.items():
    by_entry = collections.defaultdict(list)
    for l in open(vf, encoding='utf-8'):
        v = json.loads(l)
        by_entry[v['entry_idx']].append(v)
    pool_recs[pool] = by_entry

t2 = json.load(open('classb_trigger2.json', encoding='utf-8'))
t3 = json.load(open('classb_trigger3.json', encoding='utf-8'))
pool = {int(t['no']): t for t in json.load(open('taqrib_unlinked.json', encoding='utf-8'))}
union = sorted({int(k) for k in t2} | {int(k) for k in t3}, key=int)

new_rows = []
for no in union:
    t = pool[no]
    triggers = []
    if str(no) in t2:
        triggers.append('T2_verdict')
    if str(no) in t3:
        triggers.append('T3_graph')
    # groups from T2 pool verdicts
    pooled = {}
    if str(no) in t2:
        seen = set()
        for hit in t2[str(no)]['hits']:
            key_pe = (hit['pool'], hit['entry_idx'])
            if key_pe in seen:
                continue
            seen.add(key_pe)
            for v in pool_recs[hit['pool']].get(hit['entry_idx'], []):
                critic = v.get('critic')
                phrase = v.get('phrase')
                if not critic or not phrase:
                    continue
                o = v.get('obs_2d') or [None, None]
                g = pooled.setdefault(critic, {'critic': critic, 'scope_kind': 'GLOBAL',
                                               'scope_teacher': None, 'feeds': 'GLOBAL_VERDICT',
                                               'phrases': [], 'vias': [], 'semantics': [],
                                               'n_obs': 0, '_hon': [], '_mem': []})
                if phrase not in g['phrases']:
                    g['phrases'].append(phrase)
                for s in ex.semantic_tokens(critic, [phrase]):
                    if s not in g['semantics']:
                        g['semantics'].append(s)
                g['n_obs'] += 1
                if o[0] is not None:
                    g['_hon'].append(o[0])
                if len(o) > 1 and o[1] is not None:
                    g['_mem'].append(o[1])
    groups = []
    for g in pooled.values():
        hon = g.pop('_hon'); mem = g.pop('_mem')
        g['obs_2d'] = [min(hon) if hon else None, min(mem) if mem else None]
        g['obs_spread'] = 0
        g['fit_weight'] = 1.0
        g['obs_2d_conflict'] = False
        g['grm_eligible'] = g['critic'] in WHITELIST
        g['critic_role'] = 'CRITIC'
        groups.append(g)
    death = t.get('death')
    new_rows.append({
        'entry': None, 'entries': [], 'header': t['name'],
        'is_sahabi': False, 'death': death, 'birth': None,
        'death_candidates': [{'value': death, 'source': 'taqrib', 'snippet': ''}] if death else [],
        'teachers_n': 0, 'students_n': 0, 'groups': groups,
        'comparatives': [], 'sama_notes': [], 'cross_book_refs': [],
        'canonical_usage': [], 'failures_n': 0,
        'taqrib': {'no': t['no'], 'name': t['name'], 'tabaqa': t.get('tabaqa'),
                   'death': death, 'tadlis': t.get('tadlis'),
                   'grade_raw': t.get('grade_raw'), 'codes': t.get('codes')},
        'taqrib_purged': False, 'member_rows': [],
        'city_tags': city_tags(t['name']),
        'recovery_source': 'taqrib_crossbook_recovery', 'triggers': triggers,
        'stub': not any(g['grm_eligible'] and (g['obs_2d'][0] is not None or g['obs_2d'][1] is not None)
                        for g in groups),
        '_teachers': [], '_students': []})
json.dump(new_rows, open('classb_new_rows.json', 'w'), ensure_ascii=False)
zero = [pool[no] for no in sorted(pool, key=int) if no not in set(union)]
json.dump([{'no': t['no'], 'name': t['name'], 'tabaqa': t.get('tabaqa'),
            'death': t.get('death'), 'grade_raw': t.get('grade_raw')} for t in zero],
          open('tahdhib_absent_zero_traffic.json', 'w'), ensure_ascii=False)
ng = sum(1 for r in new_rows if r['groups'])
print('class-b syntheses:', len(new_rows), '| with verdict groups:', ng,
      '| total groups:', sum(len(r['groups']) for r in new_rows),
      '| zero-traffic manifest:', len(zero))
