"""Ruling-121 gate 3 on the full cascade: E2 stack (dq6: v49ksc + g4 staged under the gate scripts'
names) + fit_pass1_ent21 posteriors + Layer 3 ent21 (built on ent21 + rank8), staged under the
names the gate scripts read. Variant 'casc' keeps the scorers' own frozen pass2_delta_pair_ent6;
'cascd' also stages rank8 in its place. Runs Daraqutni, Mode A (ent28), Mode B (b_ent26)."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
E = S + r'\ent21'
def run(v):
    d = S + r'\dq10' + v
    if os.path.isdir(d):
        shutil.rmtree(d)
    shutil.copytree(S + r'\dq6', d)
    shutil.copy(E + r'\fit_pass1_ent21_posteriors.json', os.path.join(d, 'fit_pass1_ent19_posteriors.json'))
    shutil.copy(E + r'\layer3_edges_ent21.jsonl', os.path.join(d, 'layer3_edges_ent20h.jsonl'))
    if v == 'cascd':
        shutil.copy(E + r'\pass2_delta_pair_rank8.jsonl', os.path.join(d, 'pass2_delta_pair_ent6.jsonl'))
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    log = open(os.path.join(d, 'g10.log'), 'w', encoding='utf-8')
    for cmd, e in ((['daraqutni_eval_item5d.py'], {}), (['ilal_score_ent28.py'], {}),
                   (['ilal_score_b_ent26.py'], {'ILAL_BOUND': 'ilal_bound_ent3.jsonl'})):
        log.write(f'### {cmd[0]}\n'); log.flush()
        subprocess.run([sys.executable, '-X', 'utf8'] + cmd, cwd=d, env=dict(env, **e), stdout=log, stderr=subprocess.STDOUT)
    log.close()
    return v
with ThreadPoolExecutor(2) as ex:
    for v in ex.map(run, ['casc', 'cascd']):
        print('done', v, flush=True)
