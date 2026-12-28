"""Build the whole scored stack of decision 138 (binder e21) from the repository alone: Six Books, Musnad, Item-6 books, labels, clusters, columns, intervals.
Run: python build_138.py REPO WORK     WORK is a directory of its own; at most three jobs at a time.
The Six Books run in three processes and the Item-6 books in four; the parts are joined as the scripts' own mains write them.
A second run on the same WORK skips the jobs that finished (NAME.done). Nothing is written into REPO."""
import hashlib, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
R, W = map(os.path.abspath, sys.argv[1:3]); T0 = time.time()
os.makedirs(W, exist_ok=True)
def put(src, name=None):
    dst = os.path.join(W, name or os.path.basename(src))
    if not os.path.exists(dst): shutil.copyfile(os.path.join(R, src), dst)
C, A = 'data/canonical/', 'data/artifacts/'
put(C + 'tahdhib_merged_v49ksc.jsonl', 'tahdhib_merged_v49ks.jsonl'); put(C + 'graph_v49g6.jsonl', 'graph_v49g2.jsonl')
put(C + 'fit_pass1_ent21_posteriors.json', 'fit_pass1_ent19_posteriors.json'); put(C + 'pass2_delta_pair_rank10.jsonl', 'pass2_delta_pair_rank5b.jsonl')
put(C + 'layer3_edges_ent23.jsonl', 'layer3_edges_ent20h.jsonl'); put(C + 'header_names_v2.jsonl')
for f in ('tadlis_tiers_e4_flat.json', 'itemA_stub_audit.json', 'tirmidhi_grades.json', 'muslim.txt'): put(A + f)
for f in os.listdir(f'{R}/{A}ordered_131'): put(f'{A}ordered_131/{f}')
BOOKS = ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban')
for b in BOOKS: put(f'{A}routes_137/item6_units_{b}_prod.jsonl')
for f in ('fusion_v49e21', 'muslim_attach', 'musnad_fusion16', 'item6_fusion12', 'a2_run12', 'a2_classify3', 'cluster_stem19', 'cluster_fuse27', 'itemD_build14', 'itemG_mc14',
          'itemG_calibrate14', 'stemmer', 'tirmidhi_validate_v62', 'six_books_fusion10', 'musnad_segment', 'musnad_segment2'): put(f'engine/{f}.py')

GROUPS = {'six_a': 'bukhari,ibnmajah', 'six_b': 'muslim,tirmidhi', 'six_c': 'abudawud,nasai'}
for n, g in GROUPS.items():      # the Six Books, three groups of about equal length
    with open(f'{W}/{n}.py', 'w', encoding='utf-8') as f:
        f.write(f"""import json, sys
sys.argv = ['x']
import fusion_v49e21 as F
for b in '{g}'.split(','):
    s, o = F.run_book(b); print(s)
    json.dump([s, o], open(f'part6_{{b}}.json', 'w', encoding='utf-8'), ensure_ascii=False)
""")
for b in BOOKS:                  # item6_fusion12's main, for one book, into a file of its own
    with open(f'{W}/i6_{b}.py', 'w', encoding='utf-8') as f:
        f.write(f"""import item6_fusion12 as I, json as J, builtins
class Out:
    dump = staticmethod(lambda o, f, **k: J.dump(o, builtins.open('part_{b}.json', 'w', encoding='utf-8'), **k)); dumps = J.dumps; loads = J.loads
I.json = Out; I.BOOKS = ['{b}']; I.open = lambda p, *a, **k: builtins.open('unused_{b}.json' if p == 'item6_books_fused_v12.json' else p, *a, **k)
I.main()
""")
def join6():                     # «seconds» is left empty so that two builds give the same bytes
    p = {b: json.load(open(f'{W}/part6_{b}.json', encoding='utf-8')) for b in ('bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah')}
    for s, _ in p.values(): s['seconds'] = None
    json.dump({'summaries': [s for s, _ in p.values()], 'units': {b: o for b, (_, o) in p.items()}},
              open(f'{W}/six_books_fused_v71.json', 'w', encoding='utf-8'), ensure_ascii=False)
def join4():
    p = [json.load(open(f'{W}/part_{b}.json', encoding='utf-8')) for b in BOOKS]
    for x in p: x['summaries'][0]['seconds'] = None
    json.dump({'summaries': [x['summaries'][0] for x in p], 'units': {b: x['units'][b] for b, x in zip(BOOKS, p)}},
              open(f'{W}/item6_books_fused_v12.json', 'w', encoding='utf-8'), ensure_ascii=False)
def job(name):
    t = time.time(); done = f'{W}/{name}.done'
    if os.path.exists(done): return 0
    with open(f'{W}/{name}.log', 'w', encoding='utf-8') as o, open(f'{W}/{name}.err', 'w', encoding='utf-8') as e:
        rc = subprocess.run([sys.executable, '-X', 'utf8', f'{name}.py'], cwd=W, stdout=o, stderr=e, env={**os.environ, 'PYTHONHASHSEED': '0'}).returncode
    if rc == 0: open(done, 'w').close()
    print(f'{name}: exit {rc}, {time.time() - t:.0f}s', flush=True); return rc

for js in (['musnad_fusion16', *GROUPS, 'i6_ibn_hibban', 'i6_darimi', 'i6_ibn_khuzayma', 'i6_muwatta'], ['a2_run12', 'cluster_stem19', 'itemG_mc14'],
           ['itemD_build14', 'cluster_fuse27'], ['itemG_calibrate14']):
    with ThreadPoolExecutor(3) as p: rcs = list(p.map(job, js))
    if any(rcs): sys.exit('stopped')
    if js[0] == 'musnad_fusion16': join6(); join4()
print(f'built in {time.time() - T0:.0f}s')
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16].upper()
for n in ('six_books_fused_v71.json', 'musnad_ahmad_scored_v13.json', 'item6_books_fused_v12.json', 'a2_labels_v12.jsonl', 'eleven_books_clusters_stem19.json', 'item7_cluster_units_v14.jsonl',
          'eleven_books_clusters_fused_stem19.json', 'tahdhib_core_columns_v14.jsonl', 'report_layer_intervals_v14.jsonl'):
    p = f'{R}/{C}{n}'
    print(n, h(f'{W}/{n}'), 'not in the repository yet' if not os.path.exists(p) else 'canonical bytes equal' if h(p) == h(f'{W}/{n}') else 'differs from canonical')
