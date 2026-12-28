"""Build the e18 stack (decisions 130 and 131) from the repository alone, and compare it with an earlier build.
Run: python build_e18.py REPO WORK [REVIEWED_BUILD]     WORK is a directory of its own; about 25 minutes, three jobs at a time.
A second run on the same WORK skips the jobs that finished (NAME.done).
Staging names: data/canonical/MANIFEST.md. REVIEWED_BUILD is the staged build of review 140, whose files carry the e17 names."""
import hashlib, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
R, W = map(os.path.abspath, sys.argv[1:3]); T0 = time.time()
os.makedirs(W, exist_ok=True)
put = lambda src, name=None: shutil.copyfile(os.path.join(R, src), os.path.join(W, name or os.path.basename(src)))
C, A, U = 'data/canonical/', 'data/artifacts/', 'data/units/'
put(C + 'tahdhib_merged_v49ksc.jsonl', 'tahdhib_merged_v49ks.jsonl'); put(C + 'graph_v49g6.jsonl', 'graph_v49g2.jsonl')
put(C + 'fit_pass1_ent21_posteriors.json', 'fit_pass1_ent19_posteriors.json'); put(C + 'pass2_delta_pair_rank10.jsonl', 'pass2_delta_pair_rank5b.jsonl')
put(C + 'layer3_edges_ent23.jsonl', 'layer3_edges_ent20h.jsonl'); put(C + 'header_names_v2.jsonl')
for f in ('tadlis_tiers_e4_flat.json', 'itemA_stub_audit.json', 'tirmidhi_grades.json', 'muslim.txt'): put(A + f)
for b in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'): put(U + f'item6_units_{b}_prod.jsonl')
for f in ('fusion_v49e18', 'musnad_fusion14', 'item6_fusion8', 'a2_run6', 'a2_classify3', 'cluster_stem13', 'cluster_fuse21', 'itemD_build8', 'itemG_mc8',
          'itemG_calibrate8', 'stemmer', 'tirmidhi_validate_v62', 'six_books_fusion10', 'page_order', 'musnad_segment', 'musnad_segment2'): put(f'engine/{f}.py')

def job(a):
    name, args = a; t = time.time(); done = f'{W}/{name}.done'
    if os.path.exists(done): return 0
    with open(f'{W}/{name}.log', 'w', encoding='utf-8') as o, open(f'{W}/{name}.err', 'w', encoding='utf-8') as e:
        rc = subprocess.run([sys.executable, '-X', 'utf8'] + args, cwd=W, stdout=o, stderr=e, env={**os.environ, 'PYTHONHASHSEED': '0'}).returncode
    if rc == 0: open(done, 'w').close()
    print(f'{name}: exit {rc}, {time.time() - t:.0f}s', flush=True); return rc

def stage(js):
    with ThreadPoolExecutor(3) as p: rcs = list(p.map(job, js))
    if any(rcs): sys.exit('stopped')

stage([(f'order_{b}', ['page_order.py', b, f'{R}/{A}{b}.txt', f'{b}.txt']) for b in ('bukhari', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah')]
      + [('order_ahmad', ['page_order.py', 'ahmad', f'{R}/data/texts/musnad_ahmad_raw.txt', 'musnad_ahmad_raw.txt'])])
stage([('segment', ['musnad_segment2.py'])])
stage([('six', ['fusion_v49e18.py']), ('musnad', ['musnad_fusion14.py']), ('item6', ['item6_fusion8.py'])])
stage([('stem13', ['cluster_stem13.py']), ('a2', ['a2_run6.py']), ('itemD', ['itemD_build8.py']), ('itemG', ['itemG_mc8.py'])])
stage([('fuse21', ['cluster_fuse21.py']), ('itemGcal', ['itemG_calibrate8.py'])])
print(f'built in {time.time() - T0:.0f}s')
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16].upper()
NEW = {'six_books_fused_v68.json': 'six_books_fused_v67.json', 'musnad_ahmad_scored_v11.json': 'musnad_ahmad_scored_v10.json', 'item6_books_fused_v8.json': 'item6_books_fused_v7.json',
       'a2_labels_v6.jsonl': 'a2_labels_v5.jsonl', 'eleven_books_clusters_stem13.json': 'eleven_books_clusters_stem12.json', 'item7_cluster_units_v8.jsonl': 'item7_cluster_units_v7.jsonl',
       'eleven_books_clusters_fused_stem13.json': 'eleven_books_clusters_fused_stem12.json', 'tahdhib_core_columns_v8.jsonl': 'tahdhib_core_columns_v7.jsonl',
       'report_layer_intervals_v8.jsonl': 'report_layer_intervals_v7.jsonl', 'musnad_units.jsonl': 'musnad_units.jsonl'}
load = lambda p: [json.loads(x) for x in open(p, encoding='utf-8')] if p.endswith('l') else {k: v for k, v in json.load(open(p, encoding='utf-8')).items() if k != 'summaries'}
for n, o in NEW.items():
    line = f'{n} {h(f"{W}/{n}")}'
    if len(sys.argv) > 3: line += f' | reviewed bytes equal: {h(f"{W}/{n}") == h(f"{sys.argv[3]}/{o}")}, content equal: {load(f"{W}/{n}") == load(f"{sys.argv[3]}/{o}")}'
    print(line, flush=True)
