"""Build the stack of decisions 134 and 135 (headings, skipped narrators) from the repository alone; compare it with data/canonical or an older build.
Run: python build_e20_135.py REPO WORK     WORK is a directory of its own; about 12 minutes, three jobs at a time.
A second run on the same WORK skips the jobs that finished (NAME.done). Nothing is written into REPO.
The Item-6 scores do not change and are staged from data/canonical. The Six Books run in three processes, then the Musnad beside A2.
E20_BYFORM=0 (rule H off) or E20_WAVE2=0 (rule F off) in the environment stops after the scores: they only measure what each rule does."""
import hashlib, json, os, shutil, subprocess, sys, time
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
put(C + 'item6_books_fused_v9.json')
for f in ('tadlis_tiers_e4_flat.json', 'itemA_stub_audit.json', 'tirmidhi_grades.json', 'muslim.txt'): put(A + f)
for f in os.listdir(f'{R}/{A}ordered_131'): put(f'{A}ordered_131/{f}')
for b in ('muwatta', 'darimi', 'ibn_khuzayma'): put(A + f'headings_134/item6_units_{b}_prod.jsonl')
put(A + 'ordered_132/item6_units_ibn_hibban_prod.jsonl')
for f in ('fusion_v49e20', 'muslim_attach', 'musnad_fusion15', 'a2_run9', 'a2_classify3', 'cluster_stem16', 'cluster_fuse24', 'itemD_build11', 'itemG_mc11',
          'itemG_calibrate11', 'stemmer', 'tirmidhi_validate_v62', 'six_books_fusion10', 'musnad_segment', 'musnad_segment2'): put(f'engine/{f}.py')

# the Six Books, three groups of about equal length; joined as fusion_v49e20's own main writes them
GROUPS = {'six_a': 'bukhari,ibnmajah', 'six_b': 'muslim,tirmidhi', 'six_c': 'abudawud,nasai'}
for n, g in GROUPS.items():
    with open(f'{W}/{n}.py', 'w', encoding='utf-8') as f:
        f.write(f"""import json, sys
sys.argv = ['x']
import fusion_v49e20 as F
for b in '{g}'.split(','):
    s, o = F.run_book(b); print(s)
    json.dump([s, o], open(f'part_{{b}}.json', 'w', encoding='utf-8'), ensure_ascii=False)
""")
def join():
    p = {b: json.load(open(f'{W}/part_{b}.json', encoding='utf-8')) for b in ('bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah')}
    for s, _ in p.values(): s['seconds'] = None  # so that two builds give the same bytes
    json.dump({'summaries': [s for s, _ in p.values()], 'units': {b: o for b, (_, o) in p.items()}},
              open(f'{W}/six_books_fused_v70.json', 'w', encoding='utf-8'), ensure_ascii=False)

def job(name):
    t = time.time(); done = f'{W}/{name}.done'
    if os.path.exists(done): return 0
    with open(f'{W}/{name}.log', 'w', encoding='utf-8') as o, open(f'{W}/{name}.err', 'w', encoding='utf-8') as e:
        rc = subprocess.run([sys.executable, '-X', 'utf8', f'{name}.py'], cwd=W, stdout=o, stderr=e, env={**os.environ, 'PYTHONHASHSEED': '0'}).returncode
    if rc == 0: open(done, 'w').close()
    print(f'{name}: exit {rc}, {time.time() - t:.0f}s', flush=True); return rc

for js in (list(GROUPS), ['musnad_fusion15'], ['a2_run9', 'cluster_stem16', 'itemG_mc11'], ['itemD_build11', 'cluster_fuse24'], ['itemG_calibrate11']):
    with ThreadPoolExecutor(3) as p: rcs = list(p.map(job, js))
    if any(rcs): sys.exit('stopped')
    if js[0] == 'six_a': join()
    if js[0] == 'musnad_fusion15' and '0' in (os.environ.get('E20_WAVE2'), os.environ.get('E20_BYFORM')): sys.exit('scores without all the rules built')
print(f'built in {time.time() - T0:.0f}s')
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16].upper()
for n in ('six_books_fused_v70.json', 'musnad_ahmad_scored_v12.json', 'a2_labels_v9.jsonl', 'eleven_books_clusters_stem16.json', 'item7_cluster_units_v11.jsonl', 'eleven_books_clusters_fused_stem16.json',
          'tahdhib_core_columns_v11.jsonl', 'report_layer_intervals_v11.jsonl'):
    p = next((x for x in (f'{R}/{C}{n}',) if os.path.exists(x)), None)
    print(n, h(f'{W}/{n}'), 'canonical bytes equal' if p and h(p) == h(f'{W}/{n}') else 'differs from canonical' if p else 'not in the repository yet')
