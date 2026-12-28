"""aliaschk: rebuild the S alias sets the way graph_rebuild_g12.py does (cores from the g12 run's
prep, via exec of the script up to the ALIAS block) and print them for given rows plus summary counts."""
import os, sys, re
os.environ.setdefault('G12_RULES', 'T,C,J,E,L,K,A,M,S,W')
src = open('graph_rebuild_g12.py', encoding='utf-8').read()
cut = src.index('def candidates(')
g = {'__name__': 'aliaschk'}
exec(compile(src[:cut], 'g12_head', 'exec'), g)
ALIAS, cores = g['ALIAS'], g['cores']
for x in sys.argv[1:]:
    i = int(x)
    print(i, '| core:', cores[i], '| alias:', sorted(ALIAS[i]))
n = sum(1 for a in ALIAS if a)
print('rows with aliases:', n, '| alias tokens:', sum(len(a) for a in ALIAS))
bad = sum(1 for a in ALIAS for t in a if re.search(r'[،,:؛.()]', t))
print('alias tokens with punctuation:', bad)
