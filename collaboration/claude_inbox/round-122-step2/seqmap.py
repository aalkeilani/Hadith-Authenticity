"""Text-order alignment for Six-Book fused outputs. run_book() writes a unit only when
extract_all_chains(body) is non-empty, and Muslim (and others) repeat printed numbers, so neither
the output position nor (num, k-th occurrence) identifies a unit across runs whose extractors
differ. This replays the run's own extractor over load_units(book) and returns, per book, the
text-order index (seq) of each output unit, checked against the output's num and n_chains
(n_chains counts extracted chains before dedupe). The map is cached in the run dir.
Engine: the run dir's fusion_v49e1*.py that reproduces the output (tried newest-first), or the
file named in ENGINES below."""
import os, re, json, glob
ENGINES = {'fuseC0': 'fusion_v49e10.py', 'fuseC1': 'fusion_v49e11.py', 'fuseC3': 'fusion_v49e11.py'}
_cache = {}

def _load_extractor(path):
    if path in _cache:
        return _cache[path]
    src = open(path, encoding='utf-8').read()
    i = src.index('def extract_all_chains')
    m = re.compile(r'\n(?=[^\s#])').search(src, src.index('\n', i))
    ns = {}
    exec(src[:m.start()], ns)
    _cache[path] = ns
    return ns

def output_file(d):
    return sorted(glob.glob(os.path.join(d, 'six_books_fused_v6*.json')), key=os.path.getmtime)[-1]

def seq_units(d):
    """{book: {seq: unit}} for the run in dir d."""
    out = json.load(open(output_file(d), encoding='utf-8'))['units']
    name = os.path.basename(os.path.normpath(d))
    cache = os.path.join(d, 'seqmap.json')
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(output_file(d)):
        sm = json.load(open(cache, encoding='utf-8'))
    else:
        cands = [ENGINES[name]] if name in ENGINES else sorted(
            (os.path.basename(p) for p in glob.glob(os.path.join(d, 'fusion_v49e1*.py'))), reverse=True)
        sm = None
        cwd = os.getcwd()
        for eng in cands:
            ns = _load_extractor(os.path.join(d, eng))
            os.chdir(d)
            try:
                trial, ok = {}, True
                for b, us in out.items():
                    seqs = []
                    for k, (num, body) in enumerate(ns['load_units'](b)):
                        n = len(ns['extract_all_chains'](body))
                        if n:
                            seqs.append((k, num, n))
                    if len(seqs) != len(us) or any(s[1] != u['num'] or s[2] != u['n_chains'] for s, u in zip(seqs, us)):
                        ok = False
                        break
                    trial[b] = [s[0] for s in seqs]
            finally:
                os.chdir(cwd)
            if ok:
                sm = trial
                break
        assert sm is not None, ('no engine reproduces', d, cands)
        json.dump(sm, open(cache, 'w', encoding='utf-8'))
    return {b: dict(zip(sm[b], us)) for b, us in out.items()}
