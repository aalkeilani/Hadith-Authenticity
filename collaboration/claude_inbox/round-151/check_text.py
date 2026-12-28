"""What leaves the texts of Ibn Hibban (decision 136): python check_text.py OLDDIR NEWDIR [SHOW]
A dropped first printing must be repeated by the kept text; a dropped ending must be headings. Prints counts and what fits neither."""
import sys, json, re, random
from collections import Counter
D = re.compile('[\u064B-\u0652\u0670\u0640]')
W = re.compile('[ء-ي]+')
old, new = ([json.loads(l) for l in open(f'{d}/item6_units_ibn_hibban_prod.jsonl', encoding='utf-8')] for d in sys.argv[1:3])
c, odd, tails, short = Counter(), [], [], []
for a, b in zip(old, new):
    x, y = a['body'], b['body']
    if x == y:
        c['same'] += 1
        continue
    lead = re.match(r'^[٠-٩0-9]+[ \t]*[-–ـ]?\s*', y).group(0)
    core = y[len(lead):].strip()
    again = re.search(r'^\[' + re.escape(lead.split('-')[0].strip(' ـ–')) + r'\]\s*', x, re.M)
    p = again.end() if again and not x.startswith(y[:len(y) // 2]) else 0
    if p > len(lead) + 5:                       # first printing dropped
        c['first printing dropped'] += 1
        A, B = W.findall(D.sub('', x[:p])), W.findall(D.sub('', core))
        A = A[:-1]                              # the last word is cut or carries the glued heading
        n = 0
        while n < min(len(A), len(B)) and A[n] == B[n]:
            n += 1
        if n < 0.5 * len(A) and n < 12:
            odd.append((a['num'], ' '.join(A)[:200], ' '.join(B)[:120]))
    end = x[x.rfind(core[-40:]) + len(core[-40:]):].strip() if core[-40:] in x else None
    if end is None:
        c['ending not found'] += 1
    elif end:
        c['ending dropped'] += 1
        tails.append((a['num'], D.sub('', end).replace('\n', ' / ')))
    if len(W.findall(y)) < 12:
        short.append((a['num'], D.sub('', y)[:150]))
print(dict(c), '| texts under 12 words:', len(short))
print('first printings that differ from the second:', len(odd), *odd[:8], sep='\n  ')
T = [t for t in tails if not re.match(r'^(?:\[[^\]]*\]\s*/?\s*)?(?:/\s*)*(?:ذكر|باب|كتاب|فصل|النوع|القسم|\*\*\*|…|\.\.\.)', t[1])]
print('endings that do not open like a heading:', len(T), *T[:10], sep='\n  ')
Q = [t for t in tails if re.search(r'(?<![ء-ي])(?:قال أبو حاتم|رسول الله ﷺ يقول|قال رسول الله|أخبرنا|حدثنا)', t[1])]
print('endings with hadith words:', len(Q), *Q[:12], sep='\n  ')
random.seed(1362)
print('sample of endings:', *random.sample(tails, int((sys.argv[3:] or ['20'])[0])), sep='\n  ')
