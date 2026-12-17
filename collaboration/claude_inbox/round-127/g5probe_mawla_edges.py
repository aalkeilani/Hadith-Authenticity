"""mawla_edges.py: for Tahdhīb al-Kamāl list items with «مولاه / مولاته / مولاها» (first or last word), is the
edge in g4? The entry's row: the ksc row whose 'entries' holds the entry number. The named man: the rows whose
header core starts with the item's name once the relational word is stripped (a prefix match, no
scoring); an item counts as "edge present" when g4 links the entry's row to any of them in the right
direction. Read-only diagnostic for decision 127 ask 2."""
import json, re, unicodedata
from collections import Counter
C = r'C:\Hadith-Authenticity\data\canonical'
P = r'C:\Hadith-Authenticity\data\artifacts\tahdhib_pages.jsonl'
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[\u064B-\u0670\u065F]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()
D = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
rows = [json.loads(l) for l in open(C + r'\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
G = {}
for l in open(C + r'\graph_v49g4.jsonl', encoding='utf-8'):
    r = json.loads(l)
    G[r['row']] = (set(r.get('teachers') or []), set(r.get('students') or []))
ent2row = {}
for i, r in enumerate(rows):
    for e in r.get('entries') or []:
        ent2row.setdefault(str(e).translate(D), i)
def core(h):
    h = norm(h)
    h = re.sub(r'^[\d\s\-–:،.]*', '', h)
    h = re.sub(r'^[خمدتسقعهابج\s]+:', '', h).strip()
    return h
cores = [core(r.get('header')) for r in rows]
pages = [json.loads(l) for l in open(P, encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
t = norm(' '.join(p.get('body', '') for p in pages).translate(D))
REL = ('مولاه', 'مولاته', 'مولاها')
c = Counter(); ex = []
for m in re.finditer(r'(\d+) - [^:]{0,12}: (.*?)روي عن: (.*?)روي عنه: (.*?)(?:\.|قال )', t):
    own = ent2row.get(m.group(1))
    if own is None:
        continue
    for zone, lst in (('T', m.group(3)), ('S', m.group(4))):
        for it in lst.split('،'):
            w = re.sub(r'\([^)]*\)', '', it).strip()
            w = re.sub(r'^و', '', w).strip()
            tok = w.split()
            if len(tok) < 2:
                continue
            if tok[0] in REL:
                name, pos = ' '.join(tok[1:]), 'first'
            elif tok[-1] in REL:
                name, pos = ' '.join(tok[:-1]), 'last'
            else:
                continue
            tgt = [j for j, cj in enumerate(cores) if j != own and cj.startswith(name + ' ') or cj == name]
            if not tgt:
                c[(zone, pos, 'no row by prefix')] += 1
                continue
            tea, stu = G.get(own, (set(), set()))
            hit = any(j in (tea if zone == 'T' else stu) for j in tgt)
            c[(zone, pos, 'edge present' if hit else 'EDGE MISSING')] += 1
            if not hit and len(ex) < 25:
                ex.append('%s %s row %d «%s» -> %d prefix rows' % (zone, pos, own, w, len(tgt)))
for k, n in sorted(c.items()):
    print(k, n)
print('\n'.join(ex))
