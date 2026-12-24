#!/usr/bin/env python3
"""Provenance map of data/canonical and data/units (C3).

Reads every top-level script in engine/ without running it
(tools/audits/engine_io.py), then answers for each stored file: which script
writes it, what that script reads, and where each input comes from in turn.

    python tools/audits/provenance_map.py          # print the map
    python tools/audits/provenance_map.py --write  # refresh the JSON and the
                                                   # tables in docs/PROVENANCE.md

The scan covers engine/*.py. The subfolders of engine/ hold older or curated
copies of the same scripts and are only counted.
"""
import argparse
import collections
import fnmatch
import functools
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from engine_io import scan  # noqa: E402

JSON_OUT = ROOT / 'docs/proposals/provenance_map.json'
DOC = ROOT / 'docs/PROVENANCE.md'
FOLDERS = ('data/canonical', 'data/units')

# Names that reach `open` through the command line, read from the scripts by
# hand. ref_parse.py accepts only the four book names, so it cannot write a
# *_prod file; the parse_<book>.py scripts take both paths as arguments.
ITEM6 = ('darimi', 'ibn_hibban', 'ibn_khuzayma', 'muwatta')
BY_HAND = {f'parse_{b}.py': {'reads': [f'{b}_raw.txt'], 'writes': [f'item6_units_{b}_prod.jsonl']}
           for b in ITEM6}
SIX_TEXTS = [b + '.txt' for b in ('bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah')]


@functools.lru_cache(maxsize=None)
def engine():
    sources = {p.name: p.read_text(encoding='utf-8-sig')
               for p in sorted((ROOT / 'engine').glob('*.py'))}
    scans = {name: scan(text, sources) for name, text in sources.items()}
    return {name: {**found, 'files': corrected(name, sources[name], found['files'])}
            for name, found in scans.items()}


def by_hand(files, mode, function=None):
    return [{'file': f, 'mode': mode, 'line': None, 'scope': 'main', 'function': function}
            for f in files]


def corrected(name, source, records):
    """The scanned records plus the names that only the command line gives."""
    if name == 'ref_parse.py':
        return (by_hand([f'{b}_raw.txt' for b in ITEM6], 'r')
                + by_hand([f'item6_units_{b}.jsonl' for b in ITEM6], 'w'))
    extra = BY_HAND.get(name, {'reads': [], 'writes': []})
    texts = SIX_TEXTS if 'BOOKS[book]' in source and "'bukhari.txt'" in source else []
    kept = [r for r in records if not r['file'].endswith('.py')]
    return [*kept, *by_hand(texts, 'r', 'load_units'),
            *by_hand(extra['reads'], 'r'), *by_hand(extra['writes'], 'w')]


@functools.lru_cache(maxsize=None)
def tracked():
    """File name -> path in the repository, for everything outside engine/."""
    out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True,
                         encoding='utf-8', check=True).stdout.splitlines()
    rank = ('data/canonical/', 'data/units/', 'data/artifacts/', 'data/texts/', 'results/')
    found = {}
    for path in out:
        order = next((i for i, r in enumerate(rank) if path.startswith(r)), None)
        name = path.rsplit('/', 1)[-1]
        if order is not None and (name not in found or order < found[name][0]):
            found[name] = (order, path)
    return {name: path for name, (_, path) in found.items()}


def expand(name):
    """The stored files a run-time pattern can mean; the name itself if none."""
    if '*' not in name:
        return [name]
    return sorted(fnmatch.filter(tracked(), name)) or [name]


@functools.lru_cache(maxsize=None)
def reads_of(script, borrowed=None):
    """File -> how it is read: 'direct', or the script it is inherited from.

    `borrowed` is None for a script that is started itself. For a script that
    another one loads, it holds the functions the other one calls.
    """
    out = {}
    for record in engine()[script]['files']:
        if 'r' in record['mode'] and record['file'] != '?' and (
                borrowed is None or record['scope'] == 'module' or record['function'] in borrowed):
            for name in expand(record['file']):
                out[name] = 'direct'
    for link in engine()[script]['scripts']:
        if link['script'] == script:
            continue
        called = frozenset(engine()[script]['called'])
        if link['how'] == 'copies code from':
            continue
        for name in reads_of(link['script'], called):
            out.setdefault(name, link['script'])
    return out


@functools.lru_cache(maxsize=None)
def writers():
    out = collections.defaultdict(list)
    for script, found in engine().items():
        for record in found['files']:
            if 'w' in record['mode'] and '*' not in record['file'] and record['file'] != '?':
                if script not in out[record['file']]:
                    out[record['file']].append(script)
    return dict(out)


def entry(name):
    made_by = writers().get(name, [])
    return {
        'file': name,
        'stored_at': tracked().get(name),
        'writers': [{
            'script': s,
            'loads': [f"{x['script']} ({x['how']})" for x in engine()[s]['scripts']],
            'reads': {f: how for f, how in sorted(reads_of(s).items())},
        } for s in made_by]}


def upstream(names):
    """Everything the given files were made from, as far back as it goes."""
    seen, queue = {}, list(names)
    while queue:
        name = queue.pop()
        if name in seen:
            continue
        seen[name] = entry(name)
        for writer in seen[name]['writers']:
            queue.extend(f for f in writer['reads'] if f not in seen)
    return seen


def targets():
    return [p.name for folder in FOLDERS for p in sorted((ROOT / folder).iterdir()) if p.is_file()]


def build():
    names = targets()
    graph = upstream(names)
    ends = {n: e for n, e in graph.items() if not e['writers']}
    several = {n: [w['script'] for w in e['writers']] for n, e in graph.items() if len(e['writers']) > 1}
    unresolved = [{'script': s, **r} for s, found in engine().items()
                  for r in found['files'] if r['file'] == '?']
    return {
        'scripts_scanned': len(engine()),
        'targets': names,
        'files': {n: graph[n] for n in sorted(graph)},
        'no_writer_stored': sorted(n for n, e in ends.items() if e['stored_at']),
        'no_writer_not_stored': sorted(n for n, e in ends.items() if not e['stored_at']),
        'not_stored_but_rebuildable': sorted(
            n for n, e in graph.items() if e['writers'] and not e['stored_at']),
        'several_writers': dict(sorted(several.items())),
        'unresolved_opens': unresolved,
    }


def table(result, folder):
    lines = ['| File | Written by | Reads directly | Inherited from the script it loads |',
             '|---|---|---|---|']
    for name in result['targets']:
        item = result['files'][name]
        if not item['stored_at'].startswith(folder):
            continue
        if not item['writers']:
            lines.append(f'| `{name}` | **no script in `engine/`** | | |')
        for writer in item['writers']:
            direct = [f'`{f}`' for f, how in writer['reads'].items() if how == 'direct']
            via = collections.defaultdict(list)
            for f, how in writer['reads'].items():
                if how != 'direct':
                    via[how].append(f'`{f}`')
            passed = '; '.join(f'via `{s}`: {", ".join(fs)}' for s, fs in via.items())
            lines.append(f"| `{name}` | `{writer['script']}` | {', '.join(direct)} | {passed} |")
    return '\n'.join(lines)


def write_doc(result):
    text = DOC.read_text(encoding='utf-8')
    for key, folder in (('canonical', 'data/canonical'), ('units', 'data/units')):
        start, end = f'<!-- {key}:start -->', f'<!-- {key}:end -->'
        head, rest = text.split(start)
        text = f'{head}{start}\n{table(result, folder)}\n{end}{rest.split(end)[1]}'
    DOC.write_text(text, encoding='utf-8', newline='\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = build()
    if args.write:
        JSON_OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + '\n',
                            encoding='utf-8', newline='\n')
        write_doc(result)
    for name in result['targets']:
        made_by = [w['script'] for w in result['files'][name]['writers']]
        print(f"{name:42s} {', '.join(made_by) or 'NO WRITER'}")
    print('scripts scanned', result['scripts_scanned'], '| files in the map', len(result['files']))
    for key in ('no_writer_stored', 'no_writer_not_stored', 'not_stored_but_rebuildable'):
        print(key, len(result[key]), ', '.join(result[key]))
    print('several_writers', json.dumps(result['several_writers'], ensure_ascii=False))
    print('unresolved opens', len(result['unresolved_opens']))


if __name__ == '__main__':
    main()
