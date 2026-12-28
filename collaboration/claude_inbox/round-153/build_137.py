"""Build the stack of decision 137 (Item-6 parsers that split joined routes) from the repository alone.
Run: python build_137.py REPO WORK [UNITS]     WORK is a directory of its own; at most three jobs at a time.
UNITS is the directory with the four unit files (default data/artifacts/routes_137 of REPO; make_units.py writes them).
The Six Books and the Musnad do not change: their scores are staged from data/canonical. The Item-6 books run in four processes, joined as item6_fusion11's own main does.
A second run on the same WORK skips the jobs that finished (NAME.done). Nothing is written into REPO."""
import hashlib, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
R, W = map(os.path.abspath, sys.argv[1:3]); T0 = time.time()
UN = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else f'{R}/data/artifacts/routes_137'
os.makedirs(W, exist_ok=True)
def put(src, name=None):
    dst = os.path.join(W, name or os.path.basename(src))
    if not os.path.exists(dst): shutil.copyfile(os.path.join(R, src), dst)
C, A = 'data/canonical/', 'data/artifacts/'
put(C + 'tahdhib_merged_v49ksc.jsonl', 'tahdhib_merged_v49ks.jsonl'); put(C + 'graph_v49g6.jsonl', 'graph_v49g2.jsonl')
put(C + 'fit_pass1_ent21_posteriors.json', 'fit_pass1_ent19_posteriors.json'); put(C + 'pass2_delta_pair_rank10.jsonl', 'pass2_delta_pair_rank5b.jsonl')
put(C + 'layer3_edges_ent23.jsonl', 'layer3_edges_ent20h.jsonl'); put(C + 'header_names_v2.jsonl')
put(C + 'six_books_fused_v70.json'); put(C + 'musnad_ahmad_scored_v12.json')
for f in ('tadlis_tiers_e4_flat.json', 'itemA_stub_audit.json', 'tirmidhi_grades.json', 'muslim.txt'): put(A + f)
for f in os.listdir(f'{R}/{A}ordered_131'): put(f'{A}ordered_131/{f}')
BOOKS = ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban')
for b in BOOKS: put(f'{UN}/item6_units_{b}_prod.jsonl')
for f in ('fusion_v49e20', 'muslim_attach', 'musnad_fusion15', 'item6_fusion11', 'a2_run11', 'a2_classify3', 'cluster_stem18', 'cluster_fuse26', 'itemD_build13', 'itemG_mc13',
          'itemG_calibrate13', 'stemmer', 'tirmidhi_validate_v62', 'six_books_fusion10', 'musnad_segment', 'musnad_segment2'): put(f'engine/{f}.py')
for b in BOOKS:
    with open(f'{W}/i6_{b}.py', 'w', encoding='utf-8') as f:      # item6_fusion11's main, for one book, into a file of its own
        f.write(f"""import item6_fusion11 as I, json as J, builtins
class Out:
    dump = staticmethod(lambda o, f, **k: J.dump(o, builtins.open('part_{b}.json', 'w', encoding='utf-8'), **k)); dumps = J.dumps; loads = J.loads
I.json = Out; I.BOOKS = ['{b}']; I.open = lambda p, *a, **k: builtins.open('unused_{b}.json' if p == 'item6_books_fused_v11.json' else p, *a, **k)
I.main()
""")
def join():
    p = [json.load(open(f'{W}/part_{b}.json', encoding='utf-8')) for b in BOOKS]
    for x in p: x['summaries'][0]['seconds'] = None      # so that two builds give the same bytes
    json.dump({'summaries': [x['summaries'][0] for x in p], 'units': {b: x['units'][b] for b, x in zip(BOOKS, p)}},
              open(f'{W}/item6_books_fused_v11.json', 'w', encoding='utf-8'), ensure_ascii=False)
def job(name):
    t = time.time(); done = f'{W}/{name}.done'
    if os.path.exists(done): return 0
    with open(f'{W}/{name}.log', 'w', encoding='utf-8') as o, open(f'{W}/{name}.err', 'w', encoding='utf-8') as e:
        rc = subprocess.run([sys.executable, '-X', 'utf8', f'{name}.py'], cwd=W, stdout=o, stderr=e, env={**os.environ, 'PYTHONHASHSEED': '0'}).returncode
    if rc == 0: open(done, 'w').close()
    print(f'{name}: exit {rc}, {time.time() - t:.0f}s', flush=True); return rc

for js in (['i6_ibn_hibban', 'i6_darimi', 'i6_ibn_khuzayma', 'i6_muwatta'], ['a2_run11', 'cluster_stem18', 'itemG_mc13'], ['itemD_build13', 'cluster_fuse26'], ['itemG_calibrate13']):
    with ThreadPoolExecutor(3) as p: rcs = list(p.map(job, js))
    if any(rcs): sys.exit('stopped')
    if js[0] == 'i6_ibn_hibban': join()
print(f'built in {time.time() - T0:.0f}s')
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16].upper()
for n in ('item6_books_fused_v11.json', 'a2_labels_v11.jsonl', 'eleven_books_clusters_stem18.json', 'item7_cluster_units_v13.jsonl', 'eleven_books_clusters_fused_stem18.json',
          'tahdhib_core_columns_v13.jsonl', 'report_layer_intervals_v13.jsonl'):
    p = f'{R}/{C}{n}'
    print(n, h(f'{W}/{n}'), 'not in the repository yet' if not os.path.exists(p) else 'canonical bytes equal' if h(p) == h(f'{W}/{n}') else 'differs from canonical')
