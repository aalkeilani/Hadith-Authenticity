"""Round-113b homework: TERMINAL_GUARD diff on the Ibn Hibban SPLIT parse (split_undashed=True).
Compares guard off/on on split and default parses; checks the stored prod units; lists split-only changes."""
import json, hashlib, importlib.util, sys
R = r'C:\Hadith-Authenticity'
spec = importlib.util.spec_from_file_location('pih', R + r'\engine\parse_ibn_hibban.py')
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
text = open(R + r'\data\texts\ibn_hibban_raw.txt', encoding='utf-8').read()

def run(split, guard):
    P.TERMINAL_GUARD = guard
    return P.parse(text, split_undashed=split)

def h(units): return hashlib.sha256('\n'.join(json.dumps(u, ensure_ascii=False) for u in units).encode()).hexdigest()[:12]
res = {(s, g): run(s, g) for s in (False, True) for g in (False, True)}
for k, v in res.items(): print('split=%s guard=%s units=%d hash=%s' % (k[0], k[1], len(v), h(v)))
prod = [json.loads(l) for l in open(R + r'\data\units\item6_units_ibn_hibban_prod.jsonl', encoding='utf-8')]
dflt = [json.loads(l) for l in open(R + r'\data\units\item6_units_ibn_hibban.jsonl', encoding='utf-8')]
print('stored prod', len(prod), h(prod), '| stored default', len(dflt), h(dflt))
for name, st in (('prod', prod), ('default', dflt)):
    for k, v in res.items():
        if len(v) == len(st) and all(a['chains'] == b['chains'] for a, b in zip(v, st)):
            print('  stored', name, 'chains == split=%s guard=%s' % k)

def diff(a, b):
    out = []
    for x, y in zip(a, b):
        if x['chains'] != y['chains'] or x.get('an_subject') != y.get('an_subject'):
            out.append((x, y))
    return out
d_def = diff(res[(False, False)], res[(False, True)])
d_spl = diff(res[(True, False)], res[(True, True)])
print('guard changes: default parse', len(d_def), '| split parse', len(d_spl))
# key a unit by (num, first 60 chars of body) so default and split units can be matched
key = lambda u: (u['num'], u['body'][:60])
def_keys = {key(x): (x, y) for x, y in d_def}
def_all = {key(u) for u in res[(False, True)]}
only_split = [(x, y) for x, y in d_spl if key(x) not in def_keys]
new_units = [(x, y) for x, y in only_split if key(x) not in def_all]
moved = [(x, y) for x, y in only_split if key(x) in def_all]
lost = [k for k in def_keys if k not in {key(x) for x, _ in d_spl}]
print('split changes also in default diff:', len(d_spl) - len(only_split), '| split-only:', len(only_split),
      '(on units new in split:', len(new_units), '; on units whose body changed under split:', len(moved), ')',
      '| default changes absent from split:', len(lost))
with open(sys.argv[1], 'w', encoding='utf-8') as f:
    for x, y in only_split:
        f.write(json.dumps({'seq': x['seq'], 'num': x['num'], 'new_in_split': key(x) not in def_all,
                            'chains_off': x['chains'], 'chains_on': y['chains'],
                            'an_off': x.get('an_subject'), 'an_on': y.get('an_subject'),
                            'head': x['body'][:260]}, ensure_ascii=False) + '\n')
    for k in lost:
        x, y = def_keys[k]
        f.write(json.dumps({'lost_from_split': True, 'num': x['num'], 'chains_on_default': y['chains'],
                            'head': x['body'][:200]}, ensure_ascii=False) + '\n')
