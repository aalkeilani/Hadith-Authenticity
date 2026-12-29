"""Build the whole stack of decision 139 (binder e22) from the repository alone: narrator table, Pass 1, Pass 2, Layer 3, Six Books, Musnad, Item-6 books, labels, clusters, columns, intervals.
The table is made from the archived v49ksc once that is no longer in data/canonical.
Run: python build_139.py REPO WORK     WORK is a directory of its own; at most three jobs at a time.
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
put(C + 'graph_v49g6.jsonl'); put(C + 'graph_v49g6.jsonl', 'graph_v49g2.jsonl'); put(C + 'header_names_v2.jsonl'); put(A + 'sama_e4.jsonl')
for f in ('tadlis_tiers_e4_flat.json', 'itemA_stub_audit.json', 'tirmidhi_grades.json', 'muslim.txt'): put(A + f)
for f in os.listdir(f'{R}/{A}ordered_131'): put(f'{A}ordered_131/{f}')
BOOKS = ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban')
for b in BOOKS: put(f'{A}routes_137/item6_units_{b}_prod.jsonl')
for f in ('fit_pass1_ent22', 'fit_pass2_rank11', 'layer3_build_ent24', 'fusion_v49e22', 'muslim_attach', 'musnad_fusion17', 'item6_fusion13', 'a2_run13', 'a2_classify3', 'cluster_stem20', 'cluster_fuse28', 'itemD_build15', 'itemG_mc15',
          'itemG_calibrate15', 'stemmer', 'tirmidhi_validate_v62', 'six_books_fusion10', 'musnad_segment', 'musnad_segment2'): put(f'engine/{f}.py')

GROUPS = {'six_a': 'bukhari,ibnmajah', 'six_b': 'muslim,tirmidhi', 'six_c': 'abudawud,nasai'}
for n, g in GROUPS.items():      # the Six Books, three groups of about equal length
    with open(f'{W}/{n}.py', 'w', encoding='utf-8') as f:
        f.write(f"""import json, sys
sys.argv = ['x']
import fusion_v49e22 as F
for b in '{g}'.split(','):
    s, o = F.run_book(b); print(s)
    json.dump([s, o], open(f'part6_{{b}}.json', 'w', encoding='utf-8'), ensure_ascii=False)
""")
for b in BOOKS:                  # item6_fusion13's main, for one book, into a file of its own
    with open(f'{W}/i6_{b}.py', 'w', encoding='utf-8') as f:
        f.write(f"""import item6_fusion13 as I, json as J, builtins
class Out:
    dump = staticmethod(lambda o, f, **k: J.dump(o, builtins.open('part_{b}.json', 'w', encoding='utf-8'), **k)); dumps = J.dumps; loads = J.loads
I.json = Out; I.BOOKS = ['{b}']; I.open = lambda p, *a, **k: builtins.open('unused_{b}.json' if p == 'item6_books_fused_v13.json' else p, *a, **k)
I.main()
""")
def join6():                     # «seconds» is left empty so that two builds give the same bytes
    p = {b: json.load(open(f'{W}/part6_{b}.json', encoding='utf-8')) for b in ('bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah')}
    for s, _ in p.values(): s['seconds'] = None
    json.dump({'summaries': [s for s, _ in p.values()], 'units': {b: o for b, (_, o) in p.items()}},
              open(f'{W}/six_books_fused_v72.json', 'w', encoding='utf-8'), ensure_ascii=False)
def join4():
    p = [json.load(open(f'{W}/part_{b}.json', encoding='utf-8')) for b in BOOKS]
    for x in p: x['summaries'][0]['seconds'] = None
    json.dump({'summaries': [x['summaries'][0] for x in p], 'units': {b: x['units'][b] for b, x in zip(BOOKS, p)}},
              open(f'{W}/item6_books_fused_v13.json', 'w', encoding='utf-8'), ensure_ascii=False)
def job(name):
    t = time.time(); done = f'{W}/{name}.done'
    if os.path.exists(done): return 0
    with open(f'{W}/{name}.log', 'w', encoding='utf-8') as o, open(f'{W}/{name}.err', 'w', encoding='utf-8') as e:
        rc = subprocess.run([sys.executable, '-X', 'utf8', f'{name}.py'], cwd=W, stdout=o, stderr=e, env={**os.environ, 'PYTHONHASHSEED': '0'}).returncode
    if rc == 0: open(done, 'w').close()
    print(f'{name}: exit {rc}, {time.time() - t:.0f}s', flush=True); return rc

def job_table():
    if os.path.exists(f'{W}/table.done'): return
    rc = subprocess.run([sys.executable, '-X', 'utf8', f'{R}/engine/synth_verdicts.py', R], cwd=W).returncode
    if rc: sys.exit('stopped')
    open(f'{W}/table.done', 'w').close()
job_table()
for name in ('fit_pass1_ent22', 'fit_pass2_rank11', 'layer3_build_ent24'):
    if job(name): sys.exit('stopped')
for a, b in (('tahdhib_merged_v49kt.jsonl', 'tahdhib_merged_v49ks.jsonl'), ('fit_pass1_ent22_posteriors.json', 'fit_pass1_ent19_posteriors.json'),
             ('pass2_delta_pair_rank11.jsonl', 'pass2_delta_pair_rank5b.jsonl'), ('layer3_edges_ent24.jsonl', 'layer3_edges_ent20h.jsonl')): shutil.copyfile(f'{W}/{a}', f'{W}/{b}')
for js in (['musnad_fusion17', *GROUPS, 'i6_ibn_hibban', 'i6_darimi', 'i6_ibn_khuzayma', 'i6_muwatta'], ['a2_run13', 'cluster_stem20', 'itemG_mc15'],
           ['itemD_build15', 'cluster_fuse28'], ['itemG_calibrate15']):
    with ThreadPoolExecutor(3) as p: rcs = list(p.map(job, js))
    if any(rcs): sys.exit('stopped')
    if js[0] == 'musnad_fusion17': join6(); join4()
print(f'built in {time.time() - T0:.0f}s')
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16].upper()
for n in ('tahdhib_merged_v49kt.jsonl', 'fit_pass1_ent22_posteriors.json', 'pass2_delta_pair_rank11.jsonl', 'layer3_edges_ent24.jsonl', 'six_books_fused_v72.json', 'musnad_ahmad_scored_v14.json', 'item6_books_fused_v13.json', 'a2_labels_v13.jsonl', 'eleven_books_clusters_stem20.json', 'item7_cluster_units_v15.jsonl',
          'eleven_books_clusters_fused_stem20.json', 'tahdhib_core_columns_v15.jsonl', 'report_layer_intervals_v15.jsonl'):
    p = f'{R}/{C}{n}'
    print(n, h(f'{W}/{n}'), 'not in the repository yet' if not os.path.exists(p) else 'canonical bytes equal' if h(p) == h(f'{W}/{n}') else 'differs from canonical')
