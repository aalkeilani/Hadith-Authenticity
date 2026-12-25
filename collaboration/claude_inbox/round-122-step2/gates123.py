"""Decision-122 D4 re-baseline: Daraqutni, Mode A (ent28, full grid + frozen point (-0.5, 1.0)) and
Mode B (b_ent26) on the canonical stack (dq0: v49ks + g2 + ent19 + ent20h) and on the rescore stack
(dq6: v49ksc + g4, with fit_pass1_ent21 posteriors, Layer 3 ent22 and Pass-2 rank9 staged under the
scorers' names), each with the ent3 and the ent4 'Ilal bindings. Writes gates123.json."""
import os, shutil, subprocess, sys, json, collections
from concurrent.futures import ThreadPoolExecutor
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
E4 = S + r'\ilal4g4\ilal_bound_ent4.jsonl'
VAR = {'can3': ('dq0', 'ilal_bound_ent3.jsonl'), 'can4': ('dq0', 'ilal_bound_ent4.jsonl'),
       'res3': ('dq6', 'ilal_bound_ent3.jsonl'), 'res4': ('dq6', 'ilal_bound_ent4.jsonl')}
def run(v):
    base, ib = VAR[v]
    d = S + r'\dq12' + v
    if os.path.isdir(d):
        shutil.rmtree(d)
    shutil.copytree(S + '\\' + base, d)
    shutil.copy(E4, os.path.join(d, 'ilal_bound_ent4.jsonl'))
    if v.startswith('res'):
        shutil.copy(S + r'\ent21\fit_pass1_ent21_posteriors.json', os.path.join(d, 'fit_pass1_ent19_posteriors.json'))
        shutil.copy(S + r'\l3e22\layer3_edges_ent22.jsonl', os.path.join(d, 'layer3_edges_ent20h.jsonl'))
        shutil.copy(S + r'\rank9\pass2_delta_pair_rank9.jsonl', os.path.join(d, 'pass2_delta_pair_ent6.jsonl'))
    env = dict(os.environ, PYTHONIOENCODING='utf-8', ILAL_BOUND=ib)
    src = open(os.path.join(d, 'ilal_score_ent28.py'), encoding='utf-8').read()
    fz = src.replace('for tau in (-0.5, 0.0, 0.5, 1.0):', 'for tau in (-0.5,):', 1).replace(
        'for lam in (0.0, 0.25, 0.5, 0.75, 1.0):', 'for lam in (1.0,):', 1).replace(
        "open('item5d_modeA_grid.json', 'w'", "open('modeA_frozen.json', 'w'", 1)
    assert "open('modeA_frozen.json', 'w'" in fz and 'for tau in (-0.5,):' in fz
    open(os.path.join(d, '_modeA_frozen.py'), 'w', encoding='utf-8').write(fz)
    log = open(os.path.join(d, 'g12.log'), 'w', encoding='utf-8')
    for cmd in ('daraqutni_eval_item5d.py', 'ilal_score_ent28.py', '_modeA_frozen.py', 'ilal_score_b_ent26.py'):
        log.write(f'### {cmd}\n'); log.flush()
        subprocess.run([sys.executable, '-X', 'utf8', cmd], cwd=d, env=env, stdout=log, stderr=subprocess.STDOUT)
    log.close()
    return v
with ThreadPoolExecutor(4) as ex:
    for v in ex.map(run, list(VAR)):
        print('done', v, flush=True)
out = {}
for v, (base, ib) in VAR.items():
    d = S + r'\dq12' + v
    L = open(os.path.join(d, 'g12.log'), encoding='utf-8').read().splitlines()
    dq = [l.split(':', 1)[1].split('|')[0].strip() for l in L if l.startswith(('baseline (', 'divergence (', 'divergence +'))]
    best = [l for l in L if l.startswith('BEST:')]
    mb = [l for l in L if l.startswith('Mode B branch-side accuracy')]
    ncase = [l for l in L if l.startswith('Mode A cases')]
    cat = {json.loads(l)['case']: json.loads(l) for l in open(os.path.join(d, ib), encoding='utf-8')}
    det = json.load(open(os.path.join(d, 'modeA_frozen.json'), encoding='utf-8'))['details']
    c1, n = collections.Counter(), collections.Counter()
    for x in det:
        n[cat[x['case']]['category']] += 1; c1[cat[x['case']]['category']] += bool(x['hit1'])
    out[v] = {'stack': base, 'bindings': ib, 'daraqutni_base_div_mursal': dq, 'modeA_cases': ncase,
              'modeA_frozen_-0.5_1.0': {'top1': sum(bool(x['hit1']) for x in det), 'top2': sum(bool(x.get('hit2')) for x in det),
                                        'cat': sum(bool(x.get('cat_ok')) for x in det), 'n': len(det),
                                        'top1_by_category': {k: f'{c1[k]}/{n[k]}' for k in sorted(n)}},
              'modeA_grid_best': best, 'modeB': mb,
              'hit1_cases': sorted(x['case'] for x in det if x['hit1'])}
json.dump(out, open(S + r'\gates123.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for v, o in out.items():
    print(v, o['daraqutni_base_div_mursal'], o['modeA_cases'], o['modeA_frozen_-0.5_1.0'], o['modeA_grid_best'], o['modeB'])
