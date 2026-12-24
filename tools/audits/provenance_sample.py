#!/usr/bin/env python3
"""Do the engine's scoring scripts still give the stored scores? (C3)

Binding and scoring all eleven books takes about an hour. Every unit is
scored on its own, so an evenly spaced sample answers the question in about
a minute per run. For each sampled unit the chains are extracted, bound and
fused again with the engine's own functions, then compared with the stored
`bound_chains` and `fused`.

    python tools/audits/provenance_sample.py --work <scratch> e10 six
    python tools/audits/provenance_sample.py --work <scratch> e11 six
    python tools/audits/provenance_sample.py --work <scratch> e10 item6 ahmad intervals

The engine runs from a scratch copy (provenance_replay.prepare); nothing in
the repository is written. Needs numpy and scipy.
"""
import argparse
import importlib.util
import json
import os
import pathlib
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from provenance_replay import prepare, stored  # noqa: E402

BINDERS = {'e10': 'fusion_v49e10.py', 'e11': 'fusion_v49e11.py'}
TOLERANCE = 1e-9


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.argv = ['x']
    spec.loader.exec_module(module)
    return module


def stored_json(name):
    return json.loads(stored(name).read_text(encoding='utf-8'))


def spaced(count, size):
    if count <= size:
        return list(range(count))
    return sorted({i * count // size for i in range(size)})


def unique(chains):
    out = []
    for chain in chains:
        if chain not in out:
            out.append(chain)
    return out


def verdict(fus, bound, old):
    """(same chains?, same score?) for one unit."""
    bound = unique([list(b) for b in bound])
    score = fus.fuse_unit(bound)[0]
    was = old.get('fused')
    same = score is None and was is None or (
        score is not None and was is not None and abs(score - was) <= TOLERANCE)
    return bound == [list(b) for b in old['bound_chains']], same


def summary(results):
    return {'sampled': len(results), 'same_chains': sum(c for c, _ in results),
            'same_score': sum(s for _, s in results)}


def six(fus, folder, size):
    units = stored_json('six_books_fused_v61.json')['units']
    out = {}
    for book, old in units.items():
        texts = [(num, chains) for num, body in fus.load_units(book)
                 if (chains := fus.extract_all_chains(body))]
        aligned = [n for n, _ in texts] == [u['num'] for u in old]
        if not aligned:
            out[book] = {'aligned': False, 'units_now': len(texts), 'units_stored': len(old)}
            continue
        out[book] = {'aligned': True, **summary([
            verdict(fus, [fus.bind_chain(c) for c in texts[i][1]], old[i])
            for i in spaced(len(old), size)])}
    return out


def item6(fus, folder, size):
    out = {}
    for book, old in stored_json('item6_books_fused.json')['units'].items():
        lines = stored(f'item6_units_{book}_prod.jsonl').read_text(encoding='utf-8').splitlines()
        units = [json.loads(line) for line in lines if line.strip()]
        pairs = [(units[i], old[i]) for i in spaced(len(old), size)]
        usable = [(u, o) for u, o in pairs if u['chains'] and not o.get('sludge')]
        out[book] = {'aligned': [u['seq'] for u in units] == [u['seq'] for u in old],
                     **summary([verdict(fus, [fus.bind_chain(c) for c in u['chains']], o)
                                for u, o in usable])}
    return out


def ahmad(fus, folder, size):
    musnad = load_module('musnad', folder / 'musnad_fusion7.py')
    engine = musnad.fus
    old = stored_json('musnad_ahmad_scored_v4.json')['units']['ahmad']
    lines = stored('musnad_units.jsonl').read_text(encoding='utf-8').splitlines()
    units = [json.loads(line) for line in lines if line.strip()]
    results = []
    for i in spaced(len(old), size):
        if units[i].get('continuation'):
            continue
        body, _ = musnad.normalize_unit(units[i]['body'][:3000])
        chains = engine.extract_all_chains(body)
        if not chains:
            results.append((old[i]['bound_chains'] == [], old[i]['fused'] is None))
            continue
        companion = musnad.resolve_section(units[i].get('section'))
        bound = [musnad.clamp_chain(engine.bind_chain(c), companion)[0] for c in chains]
        results.append(verdict(engine, bound, old[i]))
    return {'ahmad': {'aligned': len(units) == len(old), **summary(results)}}


def intervals(fus, folder, size):
    """The Monte Carlo draws do not depend on the units, so a subset is exact."""
    source = (folder / 'itemG_mc.py').read_text(encoding='utf-8')
    for name in ('six_books_fused_v61.json', 'musnad_ahmad_scored_v4.json',
                 'item6_books_fused.json', 'tirmidhi_grades.json'):
        shutil.copy(stored(name), folder / name)
    line = 'units = list(sample.items())'
    if source.count(line) != 1:
        raise ValueError('itemG_mc.py changed: cannot take a subset')
    exec(compile(source.replace(line, f'{line}[::11]'), 'itemG_mc.py', 'exec'), {'__name__': 'x'})
    lines = stored('report_layer_intervals.jsonl').read_text(encoding='utf-8').splitlines()
    old = {(r['corpus'], r['book'], r['key']): r for r in map(json.loads, lines)}
    new = [json.loads(line) for line in
           (folder / 'report_layer_intervals.jsonl').read_text(encoding='utf-8').splitlines()]
    same = [all(abs(r[k] - old[r['corpus'], r['book'], r['key']][k]) <= TOLERANCE
                for k in ('fused', 'mc_mean', 'S_05', 'S_50', 'S_95')) for r in new]
    return {'stored': len(old), 'sampled': len(new), 'same_values': sum(same)}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--work', required=True, type=pathlib.Path)
    parser.add_argument('--size', type=int, default=150, help='units per book')
    parser.add_argument('binder', choices=BINDERS)
    parser.add_argument('corpora', nargs='+', choices=['six', 'item6', 'ahmad', 'intervals'])
    args = parser.parse_args()
    if {'ahmad', 'intervals'} & set(args.corpora) and args.binder != 'e10':
        parser.error('the ahmad and intervals scripts load fusion_v49e10.py; use e10')
    tag = '-'.join([args.binder, *args.corpora])
    folder, missing = prepare(args.work.resolve() / f'sample-{tag}', BINDERS[args.binder], [])
    os.chdir(folder)
    sys.path.insert(0, str(folder))
    fus = load_module('fus', folder / BINDERS[args.binder])
    result = {'binder': BINDERS[args.binder], 'missing_inputs': missing}
    for corpus in args.corpora:
        result[corpus] = globals()[corpus](fus, folder, args.size)
        print(tag, corpus, json.dumps(result[corpus]), flush=True)
    (args.work.resolve() / f'sample-{tag}.json').write_text(json.dumps(result, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
