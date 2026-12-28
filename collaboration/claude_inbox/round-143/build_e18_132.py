"""Build the stack of decision 132 (Ibn Hibban in page order) from the repository alone; compare it with data/canonical or an older build.
Run: python build_e18_132.py REPO WORK     WORK is a directory of its own; about 20 minutes, three jobs at a time.
A second run on the same WORK skips the jobs that finished (NAME.done). Nothing is written into REPO.
The Six Books and the Musnad do not change: their scores are staged from data/canonical, their texts from data/artifacts/ordered_131."""
import hashlib, importlib.util, json, os, shutil, subprocess, sys, time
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
for f in ('six_books_fused_v68.json', 'musnad_ahmad_scored_v11.json'): put(C + f)
for f in ('tadlis_tiers_e4_flat.json', 'itemA_stub_audit.json', 'tirmidhi_grades.json', 'muslim.txt'): put(A + f)
for f in os.listdir(f'{R}/{A}ordered_131'): put(f'{A}ordered_131/{f}')
for b in ('muwatta', 'darimi', 'ibn_khuzayma'): put(U + f'item6_units_{b}_prod.jsonl')
for f in ('fusion_v49e18', 'musnad_fusion14', 'item6_fusion9', 'a2_run7', 'a2_classify3', 'cluster_stem14', 'cluster_fuse22', 'itemD_build9', 'itemG_mc9', 'itemG_calibrate9',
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

for js in (['item6_fusion9'], ['a2_run7', 'cluster_stem14', 'itemG_mc9'], ['itemD_build9'], ['cluster_fuse22', 'itemG_calibrate9']):
    with ThreadPoolExecutor(3) as p: rcs = list(p.map(job, js))
    if any(rcs): sys.exit('stopped')
print(f'built in {time.time() - T0:.0f}s')
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16].upper()
for n in ('item6_books_fused_v9.json', 'a2_labels_v7.jsonl', 'eleven_books_clusters_stem14.json', 'item7_cluster_units_v9.jsonl', 'eleven_books_clusters_fused_stem14.json',
          'tahdhib_core_columns_v9.jsonl', 'report_layer_intervals_v9.jsonl', 'item6_units_ibn_hibban_prod.jsonl'):
    p = next((x for x in (f'{R}/{C}{n}', f'{R}/{A}ordered_132/{n}') if os.path.exists(x)), None)
    print(n, h(f'{W}/{n}'), 'canonical bytes equal' if p and h(p) == h(f'{W}/{n}') else 'differs from canonical' if p else 'not in the repository yet')
