"""Mode A case details at the frozen grid point (-0.5, 1.0) for several gate dirs, and per-category Top-1.
Runs a patched copy of ilal_score_ent28.py (grid pinned) inside each dir; writes modeA_frozen.json there."""
import json, os, subprocess, sys, collections
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
DIRS = sys.argv[1:] or ['dq8canon', 'dq8zero', 'dq10casc', 'dq10cascd']
for d in DIRS:
    p = os.path.join(S, d)
    src = open(os.path.join(p, 'ilal_score_ent28.py'), encoding='utf-8').read()
    src = src.replace('for tau in (-0.5, 0.0, 0.5, 1.0):', 'for tau in (-0.5,):', 1).replace(
        'for lam in (0.0, 0.25, 0.5, 0.75, 1.0):', 'for lam in (1.0,):', 1).replace(
        "open('item5d_modeA_grid.json', 'w'", "open('modeA_frozen.json', 'w'", 1)
    assert "open('modeA_frozen.json', 'w'" in src and 'for tau in (-0.5,):' in src
    if not os.path.exists(os.path.join(p, '_modeA_frozen.py')): open(os.path.join(p, '_modeA_frozen.py'), 'w', encoding='utf-8').write(src)
    if not os.path.exists(os.path.join(p, 'modeA_frozen.json')):
        subprocess.run([sys.executable, '-X', 'utf8', '_modeA_frozen.py'], cwd=p, stdout=subprocess.DEVNULL,
                       env=dict(os.environ, PYTHONIOENCODING='utf-8'))
cat = {json.loads(l)['case']: json.loads(l) for l in open(S + r'\dq8canon\ilal_bound_ent3.jsonl', encoding='utf-8')}
G = {d: {x['case']: x for x in json.load(open(os.path.join(S, d, 'modeA_frozen.json'), encoding='utf-8'))['details']} for d in DIRS}
for d in DIRS:
    c1, n = collections.Counter(), collections.Counter()
    for k, x in G[d].items():
        n[cat[k]['category']] += 1; c1[cat[k]['category']] += bool(x['hit1'])
    print(d, 'Top-1 by category:', {k: f'{c1[k]}/{n[k]}' for k in sorted(n)}, '| Top-2', sum(bool(x.get('hit2')) for x in G[d].values()))
for a, b in zip(DIRS, DIRS[1:]):
    for key in ('hit1', 'hit2', 'cat_ok'):
        fl = [(k, cat[k]['category']) for k in G[a] if bool(G[a][k].get(key)) != bool(G[b][k].get(key))]
        print(f'{a} -> {b} {key} flips:', [(k, c, 'gain' if G[b][k].get(key) else 'loss') for k, c in fl])
