"""Rebuild what depends on Ibn Hibban after decision 132 (page order of his text) and compare it with data/canonical.
Run: python build_132.py REPO WORK     WORK is a directory of its own; three jobs at a time.
A second run on the same WORK skips the jobs that finished (NAME.done). Nothing is written into REPO.
The Six Books, the Musnad and their texts do not change: they are staged from data/canonical and data/artifacts/ordered_131.
The scripts are those of decision 131 and write their v8/stem13 names; new names come with the promotion."""
import importlib.util, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
R, W = map(os.path.abspath, sys.argv[1:3]); T0 = time.time()
os.makedirs(W, exist_ok=True)
def put(src, name=None):
    dst = os.path.join(W, name or os.path.basename(src))
    if not os.path.exists(dst): shutil.copyfile(os.path.join(R, src), dst)
C, A, U = 'data/canonical/', 'data/artifacts/', 'data/units/'
put(C + 'tahdhib_merged_v49ksc.jsonl', 'tahdhib_merged_v49ks.jsonl'); put(C + 'graph_v49g6.jsonl', 'graph_v49g2.jsonl')
put(C + 'fit_pass1_ent21_posteriors.json', 'fit_pass1_ent19_posteriors.json'); put(C + 'pass2_delta_pair_rank10.jsonl', 'pass2_delta_pair_rank5b.jsonl')
put(C + 'layer3_edges_ent23.jsonl', 'layer3_edges_ent20h.jsonl'); put(C + 'header_names_v2.jsonl')
for f in ('six_books_fused_v68.json', 'musnad_ahmad_scored_v11.json', 'a2_labels_v6.jsonl'): put(C + f)
for f in ('tadlis_tiers_e4_flat.json', 'itemA_stub_audit.json', 'tirmidhi_grades.json', 'muslim.txt'): put(A + f)
for f in os.listdir(f'{R}/{A}ordered_131'): put(f'{A}ordered_131/{f}')
for b in ('muwatta', 'darimi', 'ibn_khuzayma'): put(U + f'item6_units_{b}_prod.jsonl')
for f in ('fusion_v49e18', 'musnad_fusion14', 'item6_fusion8', 'cluster_stem13', 'cluster_fuse21', 'itemD_build8', 'itemG_mc8', 'itemG_calibrate8',
          'stemmer', 'tirmidhi_validate_v62', 'six_books_fusion10', 'page_order', 'page_order_hibban', 'musnad_segment', 'musnad_segment2', 'parse_ibn_hibban'): put(f'engine/{f}.py')

UNITS = f'{W}/item6_units_ibn_hibban_prod.jsonl'
if not os.path.exists(UNITS):
    subprocess.run([sys.executable, '-X', 'utf8', 'page_order_hibban.py', f'{R}/data/texts/ibn_hibban_raw.txt', 'ibn_hibban_ordered.txt'], cwd=W, check=True)
    sp = importlib.util.spec_from_file_location('p', f'{W}/parse_ibn_hibban.py'); P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    with open(f'{W}/ibn_hibban_ordered.txt', encoding='utf-8') as f: units = P.parse(f.read(), True)
    with open(UNITS, 'w', encoding='utf-8', newline='\n') as f: f.writelines(json.dumps(u, ensure_ascii=False) + '\n' for u in units)
    print('units', len(units), flush=True)

def job(name):
    t = time.time(); done = f'{W}/{name}.done'
    if os.path.exists(done): return 0
    with open(f'{W}/{name}.log', 'w', encoding='utf-8') as o, open(f'{W}/{name}.err', 'w', encoding='utf-8') as e:
        rc = subprocess.run([sys.executable, '-X', 'utf8', f'{name}.py'], cwd=W, stdout=o, stderr=e, env={**os.environ, 'PYTHONHASHSEED': '0'}).returncode
    if rc == 0: open(done, 'w').close()
    print(f'{name}: exit {rc}, {time.time() - t:.0f}s', flush=True); return rc

for js in (['item6_fusion8'], ['cluster_stem13', 'itemD_build8', 'itemG_mc8'], ['cluster_fuse21', 'itemG_calibrate8']):
    with ThreadPoolExecutor(3) as p: rcs = list(p.map(job, js))
    if any(rcs): sys.exit('stopped')
print(f'built in {time.time() - T0:.0f}s')
load = lambda p: json.load(open(p, encoding='utf-8'))
old, new = load(f'{R}/{C}item6_books_fused_v8.json')['units'], load(f'{W}/item6_books_fused_v8.json')['units']
for b in old:
    s = lambda us: sum(u.get('fused') is not None for u in us)
    print(b, 'units', len(old[b]), len(new[b]), 'scored', s(old[b]), s(new[b]), 'identical', old[b] == new[b])