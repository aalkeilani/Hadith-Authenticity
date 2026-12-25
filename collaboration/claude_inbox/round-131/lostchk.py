"""lostchk: (1) raw list items behind the doubtful W-sample edges; (2) for true-looking edges that v removed, where
v has the pair now (rows whose header shares the given words). Read-only. Usage: python lostchk.py"""
import json, re, collections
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
print('== W items')
for r, k, pat in [(5075, 's', 'هارون'), (5241, 't', 'عتاب|اعين'), (5267, 's', 'ابراهيم'), (194, 't', 'يزيد'), (4558, 't', 'خباب|حباب'),
                  (2951, 's', 'القاسم'), (8792, 't', 'محمد بن صالح'), (4952, 's', 'زيد'), (4955, 's', 'زيد')]:
    print(r, H[r][:60], k, len(items(r, k)), '->', [f'{i}:{str(x)[:70]}' for i, x in enumerate(items(r, k)) if re.search(pat, nz(str(x)))][:6])
print('rows «محمد بن هارون»:', [(i, h[:75]) for i, h in enumerate(H) if re.search(r'محمد (بن|ابن) هارون', h[:60])])
print('== lost edges')
W = [(10568, 8826, 'علي (بن|ابن) داود|المتوكل', 'سعد بن مالك|سعيد الخدري'), (6423, 10207, 'يزيد (بن|ابن) هارون', 'شريك (بن|ابن) عبد الله'),
     (344, 9086, 'اسحاق (بن|ابن) ابراهيم', 'عبد الله (بن|ابن) ادريس'), (9362, 10119, 'محمد (بن|ابن) خازم|معاويه الضرير', 'داود (بن|ابن) ابي هند'),
     (9064, 10568, 'عاصم (بن|ابن) سليمان', 'علي (بن|ابن) داود|المتوكل'), (9365, 2284, 'محمد (بن|ابن) راشد', 'سليمان (بن|ابن) موسي'),
     (10775, 9338, 'محمد (بن|ابن) عبيد', 'محمد (بن|ابن) اسحاق'), (4297, 2398, 'عمران.{0,12}داور|القطان', 'قتاده'),
     (11002, 9225, 'بكر (بن|ابن) عياش', 'عمرو (بن|ابن) عبد الله (بن|ابن) (عبيد|ابي)|اسحاق السبيعي'), (10119, 9152, 'داود (بن|ابن) ابي هند', 'عكرمه'),
     (2282, 5479, 'سليمان (بن|ابن) مهران', 'مسلم (بن|ابن) (صبيح|عمران|كيسان)'), (3836, 3192, 'عطاء (بن|ابن) يسار', 'الصنابحي'),
     (6995, 9717, 'الحبلي|عبد الله (بن|ابن) يزيد المعافري', 'عبد الله (بن|ابن) عمرو (بن|ابن) العاص'), (1156, 9106, 'الحسن (بن|ابن) عبد', 'عبد الله (بن|ابن) عباس')]
for s, t, ps, pt in W:
    now = [(a, b, p) for (a, b), p in v.items() if re.search(ps, H[a][:130]) and re.search(pt, H[b][:130])]
    print(f'{s}->{t} g4={g4.get((s, t))} | {H[s][:45]} -> {H[t][:45]}')
    print('     v:', [(a, b, p, H[a][:28], H[b][:28]) for a, b, p in now][:4] or 'NONE')
print('== kin list on g4')
