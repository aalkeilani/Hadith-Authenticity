"""Rank 2 graph fixes: revert the bogus Musaffa-6952 edge; Jubayr list
cleaning + rebind; Sa'id ibn Abi Aruba (8861) full list extraction from his
Tahdhib entry text (his graph record was near-empty: 1 teacher, 0 students,
no stored names) + bind."""
import json, re, sys
sys.path.insert(0, '.')
exec(open('rank2_graph.py', encoding='utf-8').read().split("G = {}")[0])  # reuse binders/indexes on v48e

G = {}
for l in open('graph_rank2.jsonl', encoding='utf-8'):
    g = json.loads(l); G[g['row']] = g

# 1) revert Musaffa <-> 6952
if 6952 in G[9827]['teachers']: G[9827]['teachers'].remove(6952)
if 9827 in G[6952]['students']: G[6952]['students'].remove(9827)
print('musaffa-6952 edge reverted')

def clean_item(p):
    p = re.sub(r'\([^)]*\)', '', p or '').strip(' .،')
    p = re.sub(r'^و', '', p).strip()
    p = p.replace('أبيه ', '').replace('ابنه ', '')
    return re.sub(r'\s+', ' ', p)

def bind_list(hub, names, role):
    n = 0
    for raw in names:
        nm = clean_item(raw)
        if len(nm) < 4: continue
        y, (contig, head), score = bind3(nm, hub, role)
        if y is not None and head:
            add_ok = False
            if role == 'teacher':
                if y not in G[hub]['teachers']: G[hub]['teachers'].append(y); add_ok = True
                if hub not in G[y]['students']: G[y]['students'].append(hub)
            else:
                if y not in G[hub]['students']: G[hub]['students'].append(y); add_ok = True
                if hub not in G[y]['teachers']: G[y]['teachers'].append(hub)
            n += add_ok
    return n

# 2) Jubayr rebind with cleaned lists
jb = rows[9824]
G[9824]['teachers'], G[9824]['students'] = [], []
# remove reciprocals pointing to 9824 first (rebuild cleanly)
for g in G.values():
    if 9824 in g['teachers']: g['teachers'].remove(9824)
    if 9824 in g['students']: g['students'].remove(9824)
bt = bind_list(9824, jb.get('_teachers', []), 'teacher')
bs = bind_list(9824, jb.get('_students', []), 'student')
print(f'jubayr rebound: {bt} teachers, {bs} students')

# 3) Sa'id ibn Abi Aruba: extract lists from his entry text
import extract12 as E
import extract13 as X
pages = []
for line in open('tahdhib_pages.jsonl', encoding='utf-8'):
    if line.strip(): pages.append(json.loads(line))
pages.sort(key=lambda p: p.get('sequence_num', 0))
full = '\n'.join(E.norm(p.get('body', '')) for p in pages)
TR = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ة': 'ه', 'ى': 'ي', 'ؤ': 'و', 'ئ': 'ي'})
srch = full.translate(TR)
i = srch.find('سعيد بن ابي عروبه')
print('said entry header ctx:', full[i-30:i+100].replace('\n', ' '))
INLINE = re.compile(r'(?:[٠-٩0-9]{3,4}\s*)?(?:-\s*)?(?:بخ|قد|سي|تمييز|[خمدتسقع]{1,4})\s*[:：]\s*')
nxt = INLINE.search(full, i + 300)
end = nxt.start() if nxt else i + 6000
text = full[i:end]
sec, tuples, comps, sama, failures, bio, usage = X.extract_entry(text)
print(f'said slice len {len(text)}: teachers {len(sec["teachers"])} students {len(sec["students"])} groups {len(X.pool(tuples))}')
bt = bind_list(8861, sec['teachers'], 'teacher')
bs = bind_list(8861, sec['students'], 'student')
G[8861]['teacher_names'] = sec['teachers']; G[8861]['student_names'] = sec['students']
print(f'said 8861 bound: {bt} teachers (record now {len(G[8861]["teachers"])}), {bs} students (record now {len(G[8861]["students"])})')

with open('graph_rank2.jsonl', 'w', encoding='utf-8') as f:
    for i in range(len(rows)):
        f.write(json.dumps(G[i], ensure_ascii=False) + '\n')
print('graph_rank2 updated')
