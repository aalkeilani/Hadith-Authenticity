"""term_check.py SAMPLE.jsonl VERDICTS.txt UNITS.jsonl: for the τ-grid pairs flagged TERM, each side's Companion
(the 'companion' field B0 reads: the last bound narrator) in the sample, drawn on the first e15 build, and in
the cluster units of a given build (item7_cluster_units_vN.jsonl), matched on (book, pos). Label-free: it reads
only the build outputs and the TERM flags."""
import json, sys, re
sample = {json.loads(l)['id']: json.loads(l) for l in open(sys.argv[1], encoding='utf-8')}
term = [int(m.group(1)) for m in (re.match(r'^(\d+) [YN?]\s+TERM', l) for l in open(sys.argv[2], encoding='utf-8')) if m]
idx = {}
for l in open(sys.argv[3], encoding='utf-8'):
    u = json.loads(l)
    idx[(u['book'], u['pos'])] = u.get('companion')
same = 0
for i in term:
    a, b = sample[i]['A'], sample[i]['B']
    na, nb = idx.get((a['book'], a['pos']), '?'), idx.get((b['book'], b['pos']), '?')
    s = 'one Companion now' if na is not None and na == nb else ''
    same += bool(s)
    print('#%d  A %s %s: %s -> %s | B %s %s: %s -> %s  %s' % (i, a['book'], a['num'], a['companion'], na,
                                                         b['book'], b['num'], b['companion'], nb, s))
print('TERM pairs:', len(term), '| both sides on one Companion in this build:', same)
