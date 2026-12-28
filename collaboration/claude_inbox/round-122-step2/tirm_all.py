"""Run engine/tirmidhi_validate_v62.py (check only: Tirmidhi's grades are never fitted) on the fused
output of each D6 run dir, from scratch dir tv62 (which holds tirmidhi_grades.json). Prints one row
per run: n, Spearman (both triple variants) and the strong/weak strata AUC."""
import sys, os, json, glob, subprocess
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
V = r'C:\Hadith-Authenticity\engine\tirmidhi_validate_v62.py'
out = {}
for arg in sys.argv[1:]:
    lab, d = arg.split('=', 1)
    f = sorted(glob.glob(os.path.join(d, 'six_books_fused_v6*.json')), key=os.path.getmtime)[-1]
    r = subprocess.run([sys.executable, '-X', 'utf8', V, f], cwd=os.path.join(S, 'tv62'), capture_output=True,
                       text=True, encoding='utf-8')
    stem = os.path.splitext(os.path.basename(f))[0]
    res = json.load(open(os.path.join(S, 'tv62', f'tirmidhi_validation_{stem}.json'), encoding='utf-8'))
    os.replace(os.path.join(S, 'tv62', f'tirmidhi_validation_{stem}.json'),
               os.path.join(S, 'tv62', f'tirmidhi_validation_{lab}.json'))
    out[lab] = res
    print(lab, json.dumps({k: v for k, v in res.items() if not isinstance(v, (list, dict))}, ensure_ascii=False)[:400])
    if r.returncode:
        print('  ERR', r.stderr[-300:])
json.dump(out, open(os.path.join(S, 'd6', 'tirmidhi_d6.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
