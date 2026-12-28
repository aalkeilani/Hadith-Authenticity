"""lost2: every row that could be each man of a lost true pair, its list sizes in v, the items naming the other
man, and the edges between any of those rows in g4 and v. Read-only."""
import json, re
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def nz(s):
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s or '')
    return re.sub('[أإآ]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
H = [nz(r.get('header')).replace('\n', ' ') for r in rows]
L = json.load(open('graph_g12_raw_lists_v.json', encoding='utf-8'))
def items(r, k): return (L.get(str(r)) or {}).get(k, [])
def E(f):
    d = {}
    for l in open(f, encoding='utf-8'):
        o = json.loads(l); d[(o['student'], o['teacher'])] = o['prov']
    return d
g4, v = E('graph_v49g4_edges.jsonl'), E('graph_v49g6_v_edges.jsonl')
P = [('Abu Bakr b. Ayyash -> Abu Ishaq', r'بكر (بن|ابن) عياش', r'عمرو (بن|ابن) عبد الله (بن|ابن) (عبيد|ابي شعيره)|اسحاق السبيعي', 'اسحاق السبيعي', 'عياش'),
     ('Ishaq b. Rahawayh -> Ibn Idris', r'راهويه|اسحاق (بن|ابن) ابراهيم (بن|ابن) مخلد', r'عبد الله (بن|ابن) ادريس', 'ادريس', 'راهويه|اسحاق بن ابراهيم'),
     ('Dawud b. Abi Hind -> Ikrima', r'داود (بن|ابن) ابي هند', r'عكرمه (القرشي|مولي|ابو)', 'عكرمه', 'داود بن ابي هند'),
     ('Asim al-Ahwal -> Abu al-Mutawakkil', r'عاصم (بن|ابن) سليمان', r'علي (بن|ابن) (داود|دؤاد)|المتوكل الناجي', 'المتوكل', 'عاصم'),
     ('Abu al-Mutawakkil -> Abu Said', r'علي (بن|ابن) (داود|دؤاد)|المتوكل الناجي', r'سعد بن مالك بن سنان|سعيد الخدري', 'الخدري', 'المتوكل|علي بن د'),
     ('Muhammad b. Rashid -> Sulayman b. Musa', r'محمد (بن|ابن) راشد', r'سليمان (بن|ابن) موسي', 'سليمان بن موسي', 'راشد')]
for name, ps, pt, it, is_ in P:
    S = [i for i, h in enumerate(H) if re.search(ps, h[:110])]; T = [i for i, h in enumerate(H) if re.search(pt, h[:110])]
    print('##', name)
    for i in S[:8]: print('  S', i, H[i][:55], 't', len(items(i, 't')), [f'{k}:{str(x)[:45]}' for k, x in enumerate(items(i, 't')) if re.search(it, nz(str(x)))][:3])
    for i in T[:8]: print('  T', i, H[i][:55], 's', len(items(i, 's')), [f'{k}:{str(x)[:45]}' for k, x in enumerate(items(i, 's')) if re.search(is_, nz(str(x)))][:3])
    for lab, g in (('g4', g4), ('v', v)): print('  ', lab, [(a, b, g[(a, b)]) for a in S for b in T if (a, b) in g])
