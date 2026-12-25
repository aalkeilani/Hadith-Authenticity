"""Which parser setting produced each stored item6_units_<book>_prod.jsonl? Compare stored chains to
parse(split in {F,T}) x TERMINAL_GUARD in {F,T} for the four Item-6 books; write guard-on prod candidates."""
import json, importlib.util, sys, os
R = r'C:\Hadith-Authenticity'
OUT = sys.argv[1]
for book in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
    spec = importlib.util.spec_from_file_location('p_' + book, R + rf'\engine\parse_{book}.py')
    P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
    text = open(R + rf'\data\texts\{book}_raw.txt', encoding='utf-8').read()
    prod = [json.loads(l) for l in open(R + rf'\data\units\item6_units_{book}_prod.jsonl', encoding='utf-8')]
    import inspect
    has_split = 'split_undashed' in inspect.signature(P.parse).parameters
    match, cand = [], {}
    for s in ((False, True) if has_split else (None,)):
        for g in (False, True):
            P.TERMINAL_GUARD = g
            u = P.parse(text, split_undashed=s) if has_split else P.parse(text)
            cand[(s, g)] = u
            same_n = len(u) == len(prod)
            nd = sum(a['chains'] != b['chains'] for a, b in zip(u, prod)) if same_n else None
            match.append(((s, g), len(u), nd))
    print(book, 'stored prod', len(prod), '| (split, guard) -> units, chain diffs vs stored:', match)
    exact = [k for k, n, nd in match if nd == 0]
    if exact:
        s = exact[0][0]
        on = cand[(s, True)]
        with open(os.path.join(OUT, f'item6_units_{book}_prod.jsonl'), 'w', encoding='utf-8') as f:
            for x in on: f.write(json.dumps(x, ensure_ascii=False) + '\n')
        ch = sum(a['chains'] != b['chains'] for a, b in zip(on, prod))
        print('   stored = split %s guard off; guard-on candidate written: %d units, %d chain changes' % (s, len(on), ch))
