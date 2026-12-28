"""Run the decision-121 grid: tables x sigma_beta modes x folds, 10 at a time, resumable
(a run whose cv_result.json exists is skipped)."""
import os, subprocess, sys, itertools, time
from concurrent.futures import ThreadPoolExecutor
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
D = S + r'\fitcv'
TABLES = {'is': r'C:\Hadith-Authenticity\data\artifacts\tahdhib_merged_v49is.jsonl',
          'ksc': S + r'\g10D\tahdhib_merged_v49ksc.jsonl',
          'ks': r'C:\Hadith-Authenticity\data\canonical\tahdhib_merged_v49ks.jsonl',
          'js': r'C:\Hadith-Authenticity\data\artifacts\tahdhib_merged_v49js.jsonl',
          'jsmv': r'C:\Hadith-Authenticity\data\artifacts\tahdhib_merged_v49js_moved_rejected.jsonl'}
MODES = ['zero', 'free', 'box'] + [f'fixed:{s}' for s in (0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0)]
jobs = []
for tb, md in itertools.product(TABLES, MODES):
    if tb in ('js', 'jsmv') and md not in ('free', 'zero', 'fixed:1.0'):
        continue
    for fold in ([-1, 0, 1, 2, 3, 4] if tb in ('is', 'ksc') else [-1]):
        jobs.append((tb, md, fold))
def run(j):
    tb, md, fold = j
    out = os.path.join(D, 'runs', f"{tb}_{md.replace(':', '')}_{fold}")
    if os.path.exists(os.path.join(out, 'cv_result.json')):
        return j, 'skip'
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, TABLE=TABLES[tb], OUT=out, SB_MODE=md, FOLD=str(fold), PYTHONIOENCODING='utf-8',
               OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', MKL_NUM_THREADS='2')
    with open(os.path.join(out, 'fit.log'), 'w', encoding='utf-8') as lg:
        r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(D, 'fit_pass1_ent19_cv.py')],
                           env=env, stdout=lg, stderr=subprocess.STDOUT, cwd=out)
    return j, r.returncode
t0 = time.time()
with ThreadPoolExecutor(10) as ex:
    for j, rc in ex.map(run, jobs):
        print(j, rc, round(time.time() - t0), flush=True)
print('done', len(jobs))
