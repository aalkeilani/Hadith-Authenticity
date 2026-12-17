"""Label-free prevalence of non-matn text inside the cluster matns (cluster_stem10's matn_of_v2), per book:
editor apparatus, Ibn Hibban headings, Tirmidhi commentary, chapter titles, volume markers, follow-on
chains (Muslim / Ibn Majah), and the share of the signature that such text contributes."""
import json, re, sys
from collections import Counter, defaultdict
sys.argv = ['x']
import importlib.util
spec = importlib.util.spec_from_file_location('cs10', 'cluster_stem10.py')
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
PAT = {
    'editor note': re.compile(r'\[تعليق المحقق\]|قال الاعظمي|قال الالباني'),
    'Ibn Hibban heading «ذكر ...»': re.compile(r'(^|[\s.\]»"])ذكر (?:الخبر|خبر|البيان|الزجر|الامر|الاباحه|ما |وصف|العله|الاخبار|الدليل|السبب|نفي|اثبات|الاستحباب)'),
    'Tirmidhi commentary': re.compile(r'هذا حديث|وفي الباب عن'),
    'chapter title «N - باب»': re.compile(r'[٠-٩\d]+\s*-\s*باب\s'),
    'volume marker «#####»': re.compile(r'#####'),
    'follow-on chain «حدثنا ... بهذا الاسناد»': re.compile(r'(?:حدثنا|حدثني|اخبرنا)[^.]{0,200}?(?:بهذا الاسناد|في هذا الاسناد|نحوه|مثله)'),
}
f6 = json.load(open('six_books_fused_v65.json', encoding='utf-8'))
fa = json.load(open('musnad_ahmad_scored_v8.json', encoding='utf-8'))
fn = json.load(open('item6_books_fused_v5.json', encoding='utf-8'))
matns = []
for b in cs.fus.BOOKS:
    for body in cs.six_bodies(b, f6['units'][b]):
        matns.append((b, cs.matn_of_v2(body) if body else ''))
rawA, seen = {}, {}
for l in open('musnad_units.jsonl', encoding='utf-8'):
    u = json.loads(l); num = u['num']; seen[num] = seen.get(num, 0) + 1
    rawA[str(num) if seen[num] == 1 else f'{num}#{seen[num]}'] = u['body']
for u in fa['units']['ahmad']:
    if u.get('continuation'):
        continue
    body = rawA.get(u['num'], '')
    matns.append(('ahmad', cs.matn_of_v2(body) if body else ''))
for b in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
    raw = {}
    for l in open(f'item6_units_{b}_prod.jsonl', encoding='utf-8'):
        u = json.loads(l); raw[u['seq']] = u['body']
    for u in fn['units'][b]:
        body = '' if u.get('sludge') else raw.get(u['seq'], '')
        matns.append((b, cs.matn_of_v2(body) if body else ''))
print('matns', len(matns))
tot = Counter(); hit = defaultdict(Counter)
for b, m in matns:
    tot[b] += 1
    for k, p in PAT.items():
        if p.search(m):
            hit[k][b] += 1
books = list(tot)
print('pattern'.ljust(44), ' '.join(f'{b[:8]:>8s}' for b in books), '   all')
for k in PAT:
    print(k.ljust(44), ' '.join(f'{hit[k][b] / tot[b]:8.3f}' for b in books), f'{sum(hit[k].values()) / len(matns):6.3f}')
print('units'.ljust(44), ' '.join(f'{tot[b]:8d}' for b in books), f'{len(matns):6d}')
