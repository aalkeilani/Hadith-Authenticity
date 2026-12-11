#!/usr/bin/env python3
# merge_stage2.py — Hadith Authenticity Engine
# Role: Merges Stage-2 constrained-LLM results (wave 1) onto the Stage-1 v19 dataset, re-pooling over the union (round-18 lock). NOTE: imports the prototype's extract12 module for shared helpers.
# Inputs: tahdhib_stage1_v19.jsonl; stage2_results/ shard outputs; critic_whitelist.json.
# Outputs: tahdhib_merged_v20.jsonl + side streams (bt_stage2, link_stage2, doctrinal_stage2, unresolved_stage2).
# Prototype origin: ~/workspace/hadith-library/prototype/merge_stage2.py
#
"""Merge Stage-2 LLM results into the Stage-1 v19 dataset (self-contained).

Round-18 lock: the (Critic, Narrator, Scope) pooling reducer runs over the
Stage-1 ∪ Stage-2 union — no verdict counted twice for being captured by
two extractors. Canon / remap / role logic mirrors pipeline_finalize.py.

Inputs : tahdhib_stage1_v19.jsonl, stage2_results/shard_*_results.jsonl,
         stage2_deterministic.jsonl, critic_whitelist.json
Outputs: tahdhib_merged_v20.jsonl, bt_stage2.jsonl, link_stage2.jsonl,
         doctrinal_stage2.jsonl, unresolved_stage2.jsonl,
         frontmatter_stage2.jsonl
"""
import json, glob, re, sys
from collections import Counter

sys.path.insert(0, '.')
import extract12 as E

CANON = {'أبو حاتم الرازي': 'أبو حاتم', 'العجلي': 'أحمد بن عبد الله العجلي',
         'أبو عبيد الأجري': 'أبو عبيد الآجري', 'علي ابن المديني': 'علي بن المديني',
         'ابن خراش': 'عبد الرحمن بن يوسف بن خراش', 'النسائي في موضع آخر': 'النسائي',
         'أبي داود': 'أبو داود'}
JOINT_SPLIT = re.compile(r'^(.*?)،\s*و(.*)$')
REMAP = {'عبد الله بن أحمد بن حنبل': 'أحمد بن حنبل', 'صالح بن أحمد بن حنبل': 'أحمد بن حنبل',
         'حنبل بن إسحاق': 'أحمد بن حنبل', 'أبو بكر المروذي': 'أحمد بن حنبل',
         'المروذي': 'أحمد بن حنبل', 'عبد الملك الميموني': 'أحمد بن حنبل',
         'الميموني': 'أحمد بن حنبل', 'أبو طالب': 'أحمد بن حنبل',
         'مهنا بن يحيى الشامي': 'أحمد بن حنبل', 'مهنا': 'أحمد بن حنبل',
         'إسحاق بن إبراهيم بن هانئ': 'أحمد بن حنبل', 'ابن هانئ': 'أحمد بن حنبل',
         'أبو بكر الأثرم': 'أحمد بن حنبل', 'الأثرم': 'أحمد بن حنبل',
         'عباس الدوري': 'يحيى بن معين', 'عباس بن محمد الدوري': 'يحيى بن معين',
         'الدوري': 'يحيى بن معين'}
RELATOR_ONLY = {'أبو بكر المروذي', 'المروذي', 'أبو بكر الأثرم', 'الأثرم', 'أبو طالب',
                'مهنا بن يحيى الشامي', 'مهنا', 'صالح بن أحمد بن حنبل',
                'عبد الله بن أحمد بن حنبل', 'إسحاق بن منصور الكوسج', 'الكوسج',
                'حنبل بن إسحاق', 'عبد الملك الميموني', 'الميموني',
                'إسحاق بن إبراهيم بن هانئ', 'ابن هانئ', 'عباس الدوري',
                'عباس بن محمد الدوري'}
BIO_ONLY = {'الواقدي', 'محمد بن إسحاق الواقدي', 'خليفة بن خياط', 'الهيثم بن عدي',
            'علي بن محمد المدائني', 'المدائني', 'أبو الحسن المدائني'}
WHITELIST = set(json.load(open('critic_whitelist.json', encoding='utf-8'))['whitelist'])

def role_of(c):
    if c in RELATOR_ONLY: return 'RELATOR_ONLY'
    if c in BIO_ONLY: return 'BIO_ONLY'
    return 'CRITIC'

def canon_names(raw):
    """Canonical critic name(s): joint attributions split, aliases merged,
    relators remapped to principals. Returns a list of 1+ names."""
    if not raw:
        return []
    m = JOINT_SPLIT.match(raw)
    parts = [m.group(1), m.group(2)] if m else [raw]
    out = []
    for p in parts:
        n = p.strip().lstrip('و').strip(' ،')
        n = CANON.get(n, n)
        n = REMAP.get(n, n)
        if n and n not in out:
            out.append(n)
    return out

PHRASE_KEYS = sorted(E.SEMANTIC_DEFAULT.keys(), key=len, reverse=True)

def tokens_for(critic, snippet):
    if not snippet:
        return []
    found = [k for k in PHRASE_KEYS if k in snippet]
    if not found:
        return ['STAGE2_UNTAGGED']
    return sorted(set(E.semantic_tokens(critic, found)))

def phrase_text(p):
    if p is None: return None
    if isinstance(p, list): return ' '.join(x for x in p if x)
    return p

def main():
    row_list = []
    by_entry = {}
    for l in open('tahdhib_stage1_v19.jsonl', encoding='utf-8'):
        d = json.loads(l)
        by_entry.setdefault(d['entry'], []).append(len(row_list))
        row_list.append(d)
    rows = {}
    collisions = 0
    for e, idxs in by_entry.items():
        rows[e] = row_list[idxs[0]]          # first chunk row for the entry
        if len(idxs) > 1:
            collisions += len(idxs) - 1

    index = {}
    for no, d in rows.items():
        for g in d.get('groups', []):
            key = (no, g['critic'], g.get('scope_kind', 'GLOBAL'),
                   g.get('scope_teacher'), g.get('scope_teacher_name'))
            index[key] = g

    stats = Counter()
    new_groups = 0

    def add_verdict(entry, critic_names, phrases, scope_kind, scope_name):
        nonlocal new_groups
        pt = phrase_text(phrases)
        for critic in critic_names:
            toks = tokens_for(critic, pt)
            key = (entry, critic, scope_kind,
                   None, scope_name if scope_kind == 'PAIR' else None)
            g = index.get(key)
            if g is None:
                role = role_of(critic)
                g = {'critic': critic, 'critic_role': role,
                     'feeds': 'GRM' if scope_kind == 'GLOBAL' else 'GRM+DELTA',
                     'grm_eligible': critic in WHITELIST and role == 'CRITIC',
                     'n_obs': 0, 'phrases': [], 'scope_kind': scope_kind,
                     'scope_teacher': None, 'scope_target': None,
                     'scope_teacher_name': scope_name if scope_kind == 'PAIR' else None,
                     'semantics': [], 'vias': [], 'sources': ['stage2']}
                rows[entry].setdefault('groups', []).append(g)
                index[key] = g
                new_groups += 1
            g['n_obs'] = g.get('n_obs', 0) + 1
            if pt and pt not in g['phrases']:
                g['phrases'].append(pt)
            for t in toks:
                if t not in g['semantics']:
                    g['semantics'].append(t)
            if 'stage2' not in g.setdefault('sources', []):
                g['sources'].append('stage2')
            stats['obs_merged'] += 1

    bt, links, doctrinal, unresolved, front = [], [], [], [], []

    def process(d):
        cls = d.get('class')
        stats['rows_' + str(cls)] += 1
        entry = str(d.get('entry') or '')
        if entry == '' or entry not in rows:
            front.append(d)
            stats['frontmatter'] += 1
            return
        if d.get('doctrinal_label'):
            doctrinal.append({'entry': entry, 'critic': d.get('critic_id'),
                              'label': d['doctrinal_label'],
                              'is_proselytizer': d.get('is_proselytizer'),
                              'class': cls, 'note': d.get('note')})
        if cls == 'SCOPED_VERDICT':
            cid = d.get('critic_id')
            if cid in (None, 'UNRESOLVED_RAW'):
                unresolved.append(d)
                stats['unresolved'] += 1
            else:
                sk = 'PAIR' if d.get('scope') == 'PAIR' else 'GLOBAL'
                add_verdict(entry, canon_names(cid), d.get('phrases'),
                            sk, d.get('scope_target_name'))
        elif cls == 'COMPARATIVE_RANK':
            cid = d.get('critic_id')
            if cid in (None, 'UNRESOLVED_RAW'):
                unresolved.append(d)
                stats['unresolved'] += 1
            else:
                for c in canon_names(cid):
                    bt.append({'entry': entry, 'critic': c,
                               'phrases': phrase_text(d.get('phrases')),
                               'over_student_name': d.get('over_student_name'),
                               'direction': d.get('direction'),
                               'source': 'stage2'})
                stats['bt'] += 1
        elif cls == 'LINK_ATTESTATION':
            links.append({'entry': entry, 'link': d.get('link'),
                          'critic': d.get('critic_id'), 'note': d.get('note')})
            stats['links'] += 1

    for l in open('stage2_deterministic.jsonl', encoding='utf-8'):
        process(json.loads(l))
    for f in sorted(glob.glob('stage2_results/shard_*_results.jsonl')):
        for l in open(f, encoding='utf-8'):
            process(json.loads(l))

    with open('tahdhib_merged_v20.jsonl', 'w', encoding='utf-8') as f:
        for d in row_list:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    for name, data in [('bt_stage2.jsonl', bt), ('link_stage2.jsonl', links),
                       ('doctrinal_stage2.jsonl', doctrinal),
                       ('unresolved_stage2.jsonl', unresolved),
                       ('frontmatter_stage2.jsonl', front)]:
        with open(name, 'w', encoding='utf-8') as fh:
            for d in data:
                fh.write(json.dumps(d, ensure_ascii=False) + '\n')

    tot = sum(len(r.get('groups', [])) for r in row_list)
    elig = sum(1 for r in row_list for g in r.get('groups', [])
               if g.get('grm_eligible'))
    untagged = sum(1 for r in row_list for g in r.get('groups', [])
                   if 'STAGE2_UNTAGGED' in g.get('semantics', []))
    print(dict(stats))
    print(f'new groups: {new_groups} | entry-number collisions (extra rows): {collisions}')
    print(f'TOTAL groups: {tot} | GRM-eligible: {elig} | quarantined: {tot - elig}')
    print(f'groups w/ STAGE2_UNTAGGED semantics: {untagged}')
    print(f'streams: BT {len(bt)} | links {len(links)} | doctrinal {len(doctrinal)} '
          f'| unresolved {len(unresolved)} | frontmatter {len(front)}')

if __name__ == '__main__':
    main()
