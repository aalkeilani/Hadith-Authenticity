"""Rank 4 closing measure: how many of the FROZEN 92 Daraqutni cases
now have BOTH competing routes present in the corpus (Six Books +
Musnad Ahmad)? A side is present iff some bound chain has the party
immediately before the hub (collector-first order = student, hub).
Strict variant additionally requires an erring-side unit and a
correct-side unit to share a seven-books matn cluster (the Rank-1
operationalization's matn-identity proxy). Names -> uids by exact
normalized header-core match against v49e1 (strict)."""
import json, re, sys
import importlib.util
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion10.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)
pairs = set()          # (student_uid, teacher_uid) adjacencies, 7 books
pair_units = {}        # pair -> set of (book, num)
def ingest(book, units):
    for u in units:
        for b in (u.get('bound_chains') or []):
            for j in range(len(b) - 1):
                if b[j] is not None and b[j + 1] is not None:
                    pairs.add((b[j], b[j + 1]))
                    pair_units.setdefault((b[j], b[j + 1]), set()).add((book, u['num']))
f6 = json.load(open('six_books_fused_v53.json', encoding='utf-8'))
for book, units in f6['units'].items(): ingest(book, units)
pairs6 = set(pairs)
fA = json.load(open('musnad_ahmad_scored.json', encoding='utf-8'))
ingest('ahmad', fA['units']['ahmad'])
unit2cluster = {}
try:
    cl = json.load(open('seven_books_clusters.json', encoding='utf-8'))['clusters']
    for c in cl:
        for m in c['members']:
            unit2cluster[(m['book'], m['num'])] = c['cluster']
except FileNotFoundError:
    pass
cases = [json.loads(l) for l in open('daraqutni_eval_frozen.jsonl', encoding='utf-8')]
res = {'adj_only_6': 0, 'adj_only_7': 0, 'strict_7': 0, 'unresolved_names': 0}
for c in cases:
    hub = c['hub']; err = c['erring']
    cor = list(c['correct_side'])
    e6 = (err, hub) in pairs6; c6 = any((x, hub) in pairs6 for x in cor)
    e7 = (err, hub) in pairs; c7 = any((x, hub) in pairs for x in cor)
    if e6 and c6: res['adj_only_6'] += 1
    if e7 and c7:
        res['adj_only_7'] += 1
        eu = pair_units.get((err, hub), set())
        cu = set()
        for x in cor: cu |= pair_units.get((x, hub), set())
        ec = {unit2cluster.get(u) for u in eu} - {None}
        cc = {unit2cluster.get(u) for u in cu} - {None}
        if ec & cc: res['strict_7'] += 1
print(json.dumps(res, ensure_ascii=False), '| cases:', len(cases))
