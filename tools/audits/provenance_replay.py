#!/usr/bin/env python3
"""Re-run the engine scripts that write data/canonical and compare (C3).

A static scan says which script *names* a file. This says whether that
script, given the inputs stored in the repository, still *produces* it.

Every step runs in its own scratch folder that holds copies of the engine
scripts and of the stored inputs, so nothing in the repository is written.
Each step reads the stored inputs, not the output of an earlier replay, so
one difference does not spread to the next step.

    python tools/audits/provenance_replay.py --work <scratch> [--jobs N] [step ...]

Needs numpy and scipy. Each result goes to <scratch>/replay-<step>.json.
The steps six-e10, six-e11, item6, ahmad and intervals take 15 to 25 minutes
each; provenance_sample.py checks them on a sample in about a minute.
"""
import argparse
import concurrent.futures
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCES = ('data/canonical', 'data/units', 'data/artifacts', 'data/texts', 'results')

ITEM6 = ('darimi', 'ibn_hibban', 'ibn_khuzayma', 'muwatta')

# step name -> (script, arguments, files to compare)
STEPS = {
    'rows': ('tombstone_synth_dups.py', [], ['tahdhib_merged_v49ks.jsonl']),
    'graph': ('graph_rebuild_g8.py', [], ['graph_v49g2.jsonl', 'graph_v49g2_edges.jsonl']),
    'fit': ('fit_pass1_ent19.py', [], ['fit_pass1_ent19_posteriors.json']),
    'fit-overrides': ('fit_pass1_ent20ovr.py', [], ['fit_pass1_ent20ovr_posteriors.json']),
    'bt': ('bt_bind_rank5.py', [], ['pass2_bt_rank5.json']),
    'layer3': ('layer3_build_ent20h.py', [], ['layer3_edges_ent20h.jsonl']),
    'six-e10': ('fusion_v49e10.py', [], ['six_books_fused_v61.json']),
    'six-e11': ('fusion_v49e11.py', [], ['six_books_fused_v61.json']),
    'ahmad': ('musnad_fusion7.py', [], ['musnad_ahmad_scored_v4.json']),
    'item6': ('item6_fusion.py', [], ['item6_books_fused.json']),
    'clusters': ('cluster_stem6.py', [], ['eleven_books_clusters_stem6.json',
                                          'item7_cluster_units_v0.jsonl']),
    'cluster-scores': ('cluster_fuse14.py', [], ['eleven_books_clusters_fused_stem6.json']),
    'core': ('itemD_build.py', [], ['tahdhib_core_columns.jsonl']),
    'intervals': ('itemG_mc.py', [], ['report_layer_intervals.jsonl']),
    'six-units': ('matn_extract.py', [], ['matn_units.jsonl']),
    'ahmad-units': ('musnad_segment.py', [], ['musnad_units.jsonl']),
    'clusters-2': ('cluster_stem2.py', [], ['item4_units.jsonl']),
    'clusters-3': ('cluster_stem3.py', [], ['item6_cluster_units.jsonl']),
    'clusters-4': ('cluster_stem4.py', [], ['item7_cluster_units.jsonl']),
    'clusters-5': ('cluster_stem5.py', [], ['item7_cluster_units_v1.jsonl']),
    **{f'ref-{b}': ('ref_parse.py', [b], [f'item6_units_{b}.jsonl']) for b in ITEM6},
    **{f'parse-{b}': (f'parse_{b}.py', [f'{b}_raw.txt', f'item6_units_{b}_prod.jsonl'],
                      [f'item6_units_{b}_prod.jsonl']) for b in ITEM6},
    **{f'parse-{b}-as-stored': ('run_parser.py', [b], [f'item6_units_{b}_prod.jsonl']) for b in ITEM6},
}
# The stored *_prod files predate two later edits of the parsers: the terminal
# guard (switched on after the Item 6 scores were made) and the an_subject
# field. Ibn Hibban was parsed with split_undashed (design record, Item 6).
RUN_PARSER = '''import importlib, json, sys
book = sys.argv[1]
parser = importlib.import_module('parse_' + book)
parser.TERMINAL_GUARD = False
options = {'split_undashed': True} if book == 'ibn_hibban' else {}
units = parser.parse(open(book + '_raw.txt', encoding='utf-8').read(), **options)
with open('item6_units_' + book + '_prod.jsonl', 'w', encoding='utf-8') as out:
    for unit in units:
        unit = {k: v for k, v in unit.items() if k != 'an_subject'}
        out.write(json.dumps(unit, ensure_ascii=False) + chr(10))
'''
TIMING_KEYS = {'seconds'}
TOLERANCE = 1e-9


def stored(name):
    for folder in SOURCES:
        path = ROOT / folder / name
        if path.exists():
            return path
    return None


def prepare(work, script, outputs, label=()):
    """A folder with every engine script and only the inputs that exist."""
    from provenance_map import reads_of
    folder = work / '-'.join([script[:-3], *label])
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    for path in (ROOT / 'engine').glob('*.py'):
        shutil.copy(path, folder)
    (folder / 'run_parser.py').write_text(RUN_PARSER, encoding='utf-8')
    needed = [f'{b}_raw.txt' for b in label] if script == 'run_parser.py' else reads_of(script)
    missing = []
    for name in sorted(needed):
        path = stored(name)
        if path:
            shutil.copy(path, folder / name)
        else:
            missing.append(name)
    for name in outputs:  # never compare a stored copy with itself
        (folder / name).unlink(missing_ok=True)
    return folder, missing


def load(path):
    text = path.read_text(encoding='utf-8')
    if path.suffix == '.jsonl':
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    return json.loads(text)


def differences(a, b):
    """(numbers beyond the tolerance, other differences, largest gap)."""
    if isinstance(a, dict) and isinstance(b, dict):
        pairs = [(a.get(k), b.get(k)) for k in a.keys() | b.keys() if k not in TIMING_KEYS]
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return 0, 1, 0.0
        pairs = list(zip(a, b))
    elif (isinstance(a, (int, float)) and isinstance(b, (int, float))
          and not isinstance(a, bool) and not isinstance(b, bool)):
        gap = 0.0 if a == b or (math.isnan(a) and math.isnan(b)) else abs(a - b)
        return int(gap > TOLERANCE), 0, gap
    else:
        return 0, int(a != b), 0.0
    numbers = other = 0
    largest = 0.0
    for x, y in pairs:
        n, o, gap = differences(x, y)
        numbers, other, largest = numbers + n, other + o, max(largest, gap)
    return numbers, other, largest


def compare(new_path, old_path):
    if not new_path.exists():
        return {'verdict': 'not written'}
    if new_path.read_bytes().replace(b'\r\n', b'\n') == old_path.read_bytes().replace(b'\r\n', b'\n'):
        return {'verdict': 'identical'}
    numbers, other, largest = differences(load(old_path), load(new_path))
    same = numbers == 0 and other == 0
    return {'verdict': 'same values' if same else 'different',
            'numbers_off': numbers, 'other_differences': other, 'largest_gap': largest}


def replay(work, step, timeout):
    script, arguments, outputs = STEPS[step]
    folder, missing = prepare(work, script, outputs, arguments[:1])
    env = {**os.environ, 'PYTHONUTF8': '1', 'PYTHONHASHSEED': os.environ.get('PYTHONHASHSEED', '0')}
    started = time.time()
    try:
        run = subprocess.run([sys.executable, script, *arguments], cwd=folder, env=env,
                             capture_output=True, text=True, encoding='utf-8', timeout=timeout)
        code, tail = run.returncode, (run.stdout[-1500:], run.stderr[-1500:])
    except subprocess.TimeoutExpired:
        code, tail = 'timeout', ('', '')
    return {'script': script, 'exit': code, 'seconds': round(time.time() - started),
            'missing_inputs': missing, 'stdout': tail[0], 'stderr': tail[1],
            'outputs': {name: compare(folder / name, stored(name)) for name in outputs}}


def collect(work):
    """One file with every result found in the scratch folder."""
    def read(path):
        return json.loads(path.read_text(encoding='utf-8'))
    steps = {p.stem[len('replay-'):]: read(p) for p in sorted(work.glob('replay-*.json'))}
    return {
        'full_replays': {name: {k: r[k] for k in ('script', 'exit', 'missing_inputs', 'outputs')}
                         for name, r in steps.items()},
        'samples': {p.stem[len('sample-'):]: read(p) for p in sorted(work.glob('sample-*.json'))},
        **{key: read(work / name) for key, name in (('cluster_seeds', 'seeds.json'),
                                                    ('graph_seeds', 'graph-seeds.json'))
           if (work / name).exists()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--work', required=True, type=pathlib.Path)
    parser.add_argument('--timeout', type=int, default=1500)
    parser.add_argument('--jobs', type=int, default=1, help='steps run at the same time')
    parser.add_argument('--collect', type=pathlib.Path,
                        help='run nothing; gather the results in --work into this file')
    parser.add_argument('steps', nargs='*', help='default: all of ' + ', '.join(STEPS))
    args = parser.parse_args()
    unknown = set(args.steps) - set(STEPS)
    if unknown:
        parser.error('unknown step: ' + ', '.join(sorted(unknown)))
    work = args.work.resolve()
    if work == ROOT or ROOT in work.parents:
        parser.error('--work must be outside the repository')
    if args.collect:
        args.collect.write_text(json.dumps(collect(work), ensure_ascii=False, indent=1) + '\n',
                                encoding='utf-8', newline='\n')
        return

    def run(step):
        result = replay(work, step, args.timeout)
        (work / f'replay-{step}.json').write_text(
            json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
        print(step, result['exit'], f"{result['seconds']}s", 'missing', result['missing_inputs'],
              result['outputs'], flush=True)

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(run, args.steps or STEPS))


if __name__ == '__main__':
    main()
