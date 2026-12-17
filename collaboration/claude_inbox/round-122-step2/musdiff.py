"""D11/D12 effect on Musnad Ahmad chain extraction (musnad_fusion8 calls fus.extract_all_chains on
normalize_unit(body[:3000])). Compares fusion a vs b extraction over data/units/musnad_units.jsonl:
units with a chain, chains, mentions, first chain extended/shorter, lost/gained units, and n random
changed units printed for hand reading. Usage: musdiff.py <fusion_a.py> <fusion_b.py> <dir> [n] [seed]"""
import sys, os, re, json, random
def load(path):
    src = open(path, encoding='utf-8').read()
    i = src.index('def extract_all_chains')
    m = re.compile(r'\n(?=[^\s#])').search(src, src.index('\n', i))
    ns = {}
    exec(src[:m.start()], ns)
    return ns
A, B = load(sys.argv[1]), load(sys.argv[2])
os.chdir(sys.argv[3])
m8 = open(r'C:\Hadith-Authenticity\engine\musnad_fusion8.py', encoding='utf-8').read()
seg = m8[m8.index('# ---------- collector frame normalization'):m8.index('def _is_companion')]
ns = {'re': re}
exec(seg, ns)
units = [json.loads(l) for l in open(r'C:\Hadith-Authenticity\data\units\musnad_units.jsonl', encoding='utf-8')]
st = dict.fromkeys(('units', 'a_with', 'b_with', 'a_chains', 'b_chains', 'a_ment', 'b_ment', 'changed',
                    'first_ext', 'first_short', 'lost', 'gained'), 0)
pool = []
for u in units:
    if u.get('continuation'):
        continue
    st['units'] += 1
    body, _ = ns['normalize_unit'](u['body'][:3000])
    ca, cb = A['extract_all_chains'](body), B['extract_all_chains'](body)
    st['a_with'] += bool(ca); st['b_with'] += bool(cb)
    st['a_chains'] += len(ca); st['b_chains'] += len(cb)
    st['a_ment'] += sum(map(len, ca)); st['b_ment'] += sum(map(len, cb))
    if ca != cb:
        st['changed'] += 1
        pool.append((u['num'], body, ca, cb))
        if ca and cb:
            st['first_ext'] += len(cb[0]) > len(ca[0]); st['first_short'] += len(cb[0]) < len(ca[0])
        st['lost'] += bool(ca) and not cb; st['gained'] += bool(cb) and not ca
for k, v in st.items():
    print(k.ljust(12), v)
random.seed(int(sys.argv[5]) if len(sys.argv) > 5 else 123)
for k, (num, body, ca, cb) in enumerate(random.sample(pool, min(len(pool), int(sys.argv[4]) if len(sys.argv) > 4 else 20)), 1):
    print(f'== {k}. ahmad {num}')
    print('   TEXT:', A['norm'](body)[:300])
    print('   a:', ' / '.join(' > '.join(c) for c in ca) or '-')
    print('   b:', ' / '.join(' > '.join(c) for c in cb) or '-')
