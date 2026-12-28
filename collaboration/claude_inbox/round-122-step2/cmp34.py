"""ent3 vs ent4 'Ilal bindings: counts, and every changed position with both rows' headers.
ent3 uids index tahdhib_merged_v38e; ent4 uids index the staged ksc. Positions are compared by
header core (the uid spaces differ), so a 'change' is a different man, not a renumbering."""
import json, re, sys, collections, unicodedata
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
d = sys.argv[1] if len(sys.argv) > 1 else S + r'\ilal4g4'
def norm(s):
    s = unicodedata.normalize('NFKC', s or ''); s = re.sub(r'[ً-ٰٟ]', '', s)
    return re.sub(r'\s+', ' ', s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')).strip()
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]'); NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def core(h): return re.split(r'[،(]', CD.sub('', NUM.sub('', norm(h))).strip())[0].strip()
v38 = [json.loads(l) for l in open(r'C:\Hadith-Authenticity\data\artifacts\tahdhib_merged_v38e.jsonl', encoding='utf-8')] \
    if __import__('os').path.exists(r'C:\Hadith-Authenticity\data\artifacts\tahdhib_merged_v38e.jsonl') else None
ksc = [json.loads(l) for l in open(d + r'\tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
e3 = {json.loads(l)['case']: json.loads(l) for l in open(d + r'\ilal_bound_ent3.jsonl', encoding='utf-8')}
e4 = {json.loads(l)['case']: json.loads(l) for l in open(d + r'\ilal_bound_ent4.jsonl', encoding='utf-8')}
c = collections.Counter(); changed = []
for k in e3:
    a, b = e3[k], e4[k]
    c['mode_' + a['mode']] += 1
    c[('fb3', a['fully_bound'], 'fb4', b['fully_bound'])] += 1
    if a['fully_bound'] and b['fully_bound']:
        diff = [j for j, (x, y) in enumerate(zip(a['bound_rows'], b['bound_rows']))
                if v38 is None or core(v38[x].get('header')) != core(ksc[y].get('header'))]
        if diff:
            c['both_bound_changed'] += 1; changed.append((k, diff))
        else:
            c['both_bound_same'] += 1
print(dict(c))
print('v38e available:', v38 is not None)
for k, diff in changed:
    a, b = e3[k], e4[k]
    print(f'== case {k} mode {a["mode"]} cat {a["category"]} blamed_idx {a["blamed_student_index"]}')
    for j in diff:
        print(f'   [{j}] {a["chain_names"][j][:26]:26} ent3 {core(v38[a["bound_rows"][j]].get("header"))[:34]:34} | ent4 {b["bound_rows"][j]} {core(ksc[b["bound_rows"][j]].get("header"))[:34]}')
