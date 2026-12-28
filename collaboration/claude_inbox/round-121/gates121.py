"""Decision 121 downstream check: on the E2 stack (v49ksc + graph_v49g4 staged as v49ks / v49is /
graph_v49g2), rebuild Layer 3 (layer3_build_ent20h) with each Pass-1 posterior set, then run the
Daraqutni eval, Mode A (ilal_score_ent28) and Mode B (ilal_score_b_ent26). Pass-2 deltas stay
frozen (a posterior swap, not a full cascade)."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
R = r'C:\Hadith-Authenticity'
VAR = {'canon': R + r'\data\canonical\fit_pass1_ent19_posteriors.json',
       'sb1': S + r'\fitcv\runs\ksc_fixed1.0_-1\fit_pass1_ent19_posteriors.json',
       'box': S + r'\fitcv\runs\ksc_box_-1\fit_pass1_ent19_posteriors.json',
       'zero': S + r'\fitcv\runs\ksc_zero_-1\fit_pass1_ent19_posteriors.json'}
ONLY = sys.argv[1:] or list(VAR)
def run(v):
    d = S + r'\dq8' + v
    if not os.path.isdir(d):
        shutil.copytree(S + r'\dq6', d)
    shutil.copy(R + r'\data\canonical\pass2_delta_pair_rank5b.jsonl', d)
    shutil.copy(R + r'\engine\layer3_build_ent20h.py', d)
    shutil.copy(VAR[v], os.path.join(d, 'fit_pass1_ent19_posteriors.json'))
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    log = open(os.path.join(d, 'g121.log'), 'w', encoding='utf-8')
    for cmd, e in ((['layer3_build_ent20h.py'], {}), (['daraqutni_eval_item5d.py'], {}),
                   (['ilal_score_ent28.py'], {}), (['ilal_score_b_ent26.py'], {'ILAL_BOUND': 'ilal_bound_ent3.jsonl'})):
        log.write(f'### {cmd[0]}\n'); log.flush()
        subprocess.run([sys.executable, '-X', 'utf8'] + cmd, cwd=d, env=dict(env, **e), stdout=log, stderr=subprocess.STDOUT)
    log.close()
    return v
with ThreadPoolExecutor(3) as ex:
    for v in ex.map(run, ONLY):
        print('done', v, flush=True)
