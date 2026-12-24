#!/usr/bin/env python3
"""How much does the stored cluster list depend on chance? (C3)

cluster_stem6.py files each unit under its rarest stem, chosen with `min()`
over a Python set. When several stems are equally rare, the winner is the one
the set yields first, and that order changes with Python's hash seed, which
is random unless PYTHONHASHSEED is set. This runs the script unchanged under
fixed seeds and compares each cluster list with the stored one.

    python tools/audits/provenance_seeds.py --work <scratch> [--seeds 8]
"""
import argparse
import concurrent.futures
import json
import os
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from provenance_replay import prepare, stored  # noqa: E402

SCRIPT, OUTPUT = 'cluster_stem6.py', 'eleven_books_clusters_stem6.json'


def clusters(path):
    rows = json.loads(path.read_text(encoding='utf-8'))['clusters']
    both = sum({'bukhari', 'muslim'} <= set(c['books']) for c in rows)
    return {frozenset((m['book'], m['num'], m['companion']) for m in c['members']) for c in rows}, len(rows), both


def run(work, seed):
    folder, missing = prepare(work / f'seed{seed}', SCRIPT, [OUTPUT])
    env = {**os.environ, 'PYTHONUTF8': '1', 'PYTHONHASHSEED': str(seed)}
    done = subprocess.run([sys.executable, SCRIPT], cwd=folder, env=env, capture_output=True, text=True,
                          encoding='utf-8', timeout=600)
    if done.returncode:
        raise RuntimeError(f'seed {seed} (missing {missing}): {done.stderr[-500:]}')
    return clusters(folder / OUTPUT)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--work', required=True, type=pathlib.Path)
    parser.add_argument('--seeds', type=int, default=8)
    parser.add_argument('--jobs', type=int, default=4)
    args = parser.parse_args()
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        runs = list(pool.map(lambda s: run(args.work.resolve(), s), range(args.seeds)))
    old, count, both = clusters(stored(OUTPUT))
    result = {
        'stored': {'clusters': count, 'bukhari_and_muslim': both},
        'runs': [{'seed': s, 'clusters': n, 'bukhari_and_muslim': b, 'same_as_stored': len(sets & old)}
                 for s, (sets, n, b) in enumerate(runs)],
        'in_every_run': len(set.intersection(*(r[0] for r in runs))),
        'stored_found_in_no_run': len(old - set.union(*(r[0] for r in runs))),
    }
    (args.work.resolve() / 'seeds.json').write_text(json.dumps(result, indent=1), encoding='utf-8')
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
