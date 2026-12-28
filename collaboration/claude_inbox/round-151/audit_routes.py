"""The auditor of decision 136: audit_chains.py (kept as it is, for before and after) with fewer false alarms, every route, and one more check.
Run in a directory with the unit files and the binder's inputs:  python audit_routes.py AUDIT_CHAINS_DIR BOOK[,BOOK…] [plant]
- not flagged any more: «سألت X عن <topic>», «قلت لـX», a kin word whose name follows it, the Muwatta's Ziyad;
- texts with several routes are read too: each chain for unlocated names and for its end, the gaps only where no other route lies in them;
- «unintroduced»: a man of the chain before whom no word of transmission stands (a word of the hadith's text taken for a man).
With «plant» it spoils 200 clean chains by adding one to three words of the text that follows the chain, and 200 routes of several-route units
by removing their last man, and counts what it catches."""
import sys, re, json, random
from collections import Counter
D, BOOKS, MODE = sys.argv[1], sys.argv[2].split(','), (sys.argv[3:] or [''])[0]
sys.path.insert(0, D); sys.argv = ['audit_chains.py', 'fusion_v49e20', 'muwatta']
import audit_chains as A
ASK = {'سالت', 'سالنا', 'سال', 'سالته', 'قلت', 'قلنا', 'سيل', 'سئل', 'لقيت', 'اتيت', 'اتينا', 'رايت', 'صليت', 'شهدت'}
BEFORE = A.VERB | A.TOLD | ASK | {'ان', 'انا', 'نا', 'ثنا', 'انبا', 'ابنا', 'حدثناه', 'اخبرناه', 'او', 'قرات', 'اسمه', 'له', 'لها', 'ح', 'انه', 'حدثنيه', 'اخبرنيه', 'عمن'}
SAYS = {'قال', 'قالت', 'حدث', 'اخبر', 'ذكر', 'زعم', 'يحدث', 'يخبر', 'يقال', 'علي', 'الي', 'مع', 'خلف', 'وراء', 'من'}      # only without a mark in between, «قال: رسول الله» is no introduction
NOT_MEN = {'رسول', 'النبي', 'نبي', 'كان', 'كانت', 'كنا', 'كنت', 'هكذا', 'هذا', 'هذه', 'لا', 'ما', 'اذا', 'لما', 'من', 'اهل', 'الناس', 'ان', 'انه', 'الا', 'ثم', 'في', 'يا', 'الله', 'لم', 'انما', 'وسلم', 'تعليق', 'قد', 'فقد', 'لو', 'هو', 'هي'}
KIN = {'اب', 'ابي', 'ابيه', 'ابيها', 'امه', 'امها', 'امي', 'جده', 'جدي', 'جدته', 'جدتي', 'جدها', 'عمه', 'عمي', 'عمته', 'عمتي', 'خاله', 'خالي', 'خالته', 'خالتي', 'اخيه', 'اخي', 'اخته', 'اختها', 'امراته', 'زوجها', 'مولاه', 'مولاته', 'صاحبه', 'صاحب', 'ابنه', 'ابنته'}
HON = {'رضي', 'الله', 'عنه', 'عنها', 'عنهما', 'رحمه', 'ﷺ'}


def places(T, c):
    """where each name stands: the first place after the name before it, one with a word of transmission before it if there is any; or None"""
    K, pos, out = [A.key(w) for w in T], 0, []
    for n in A.names(c):
        hit = None
        for p in range(pos, len(T)):
            q = p; k = 0
            while q < len(T) and k < len(n):
                x = K[q]
                if x == n[k] or (x[:1] == 'و' and (x[1:] == n[k] or A.key(x[1:]) == n[k])) or (k == 0 and x[:1] == 'ل' and len(x) > 3 and x[1:] == n[k]): k += 1; q += 1
                elif x in A.DROP or (k and not x[0].isalpha()): q += 1
                else: break
            if n and k == len(n):
                hit = hit or (p, q)
                if introduced(T, p): hit = (p, q); break
                if p > hit[1] + 40: break
        out.append(hit)
        if hit: pos = hit[1]
    return out


def introduced(T, p):
    """does a word of transmission stand before T[p]?"""
    if T[p][:1] == 'و' and T[p] not in NOT_MEN and T[p][1:] not in NOT_MEN and len(T[p]) > 3 and not T[p].startswith(('وهب', 'وكيع', 'واصل', 'وائل', 'واقد', 'وليد', 'ورقاء', 'وضاح', 'وابصه', 'وبره', 'وردان', 'واثله')): return True      # «وفلان», a second man beside the first
    q = p - 1
    while q >= 0 and (not T[q][0].isalpha() or T[q] in HON or T[q] in A.DROP): q -= 1
    if q < 0: return True
    w = T[q]
    if T[p] in NOT_MEN: return False
    if w in KIN and q and T[q - 1][0].isalpha(): return introduced(T, q)      # «عن جدته عمرة»
    if (w in SAYS or w[:1] in ('و', 'ف') and w[1:] in SAYS) and q == p - 1: return True
    return w in BEFORE or w[:1] in ('و', 'ف') and w[1:] in BEFORE or T[p][:1] == 'ل'


def audit(b, T, ch, i=0):
    c, at, found = ch[i], places(T, ch[i]), []
    kin = lambda w: A.key(w) in ('اب', 'عم', 'جد', 'ام', 'اخ', 'خال', 'خالته', 'جدته', 'عمته', 'امراته')
    others = {h for j, o in enumerate(ch) if j != i for h in places(T, o) if h}
    for n, h in zip(c, at):
        if h is None: found.append(('unlocated', n))
    if at[0] and i == 0 and b != 'muwatta' and 'ح' not in T[:at[0][0]]:
        I = [p for p in A.intro(T, 0, at[0][0]) if p + 1 < at[0][0]]
        if I: found.append(('first', ' '.join(T[I[0]:at[0][0]][:14])))
    for a, z, n in zip(at, at[1:], c[1:]):
        if not z: continue
        if not introduced(T, z[0]) and not (a and all(not w[0].isalpha() or kin(w) for w in T[a[1]:z[0]])) and not kin(T[z[0]]): found.append(('unintroduced', n))
        if a and 'ح' not in T[a[1]:z[0]] and not any(a[1] <= h[0] < z[0] for h in others):
            I = [p for p in A.intro(T, a[1], z[0]) if not (p + 1 < len(T) and kin(T[p + 1]) and p + 3 >= z[0])]
            if [p for p in I if T[p + 1:z[0]]]: found.append(('skipped', ' '.join(T[a[1]:z[0]][:14])))
    if at[-1]:
        e = p = at[-1][1]; s = at[-1][0]
        asked = any(w in ASK or w[:1] in 'فو' and w[1:] in ASK for w in T[max(0, s - 3):s])
        while p < len(T) and (T[p] in A.SOFT or T[p] in A.TOLD or not T[p][0].isalpha()): p += 1
        if p < len(T) and p in A.intro(T, p, p + 1) and not (asked and T[p] == 'عن') and not any(h[0] >= e for h in others): found.append(('end', ' '.join(T[e:e + 12])))
    return found


clean, multi = [], []
for b in BOOKS:
    c, rows = Counter(), []
    for n, t, ch in A.units(b):
        T = A.toks(t); c['units'] += 1; f = []
        for i in range(len(ch) if len(ch) <= 12 else 1):
            g = audit(b, T, ch, i); f += [x for x in g if x not in f]
            if not g and len(ch[i]) >= 3: (clean if len(ch) == 1 else multi).append((b, n, T, ch, i))
        for k in {x[0] for x in f}: c[k] += 1
        rows += [{'b': b, 'num': n, 'kind': k, 'what': w, 'routes': len(ch), 'chain': ch[0]} for k, w in f]
    print(b, dict(c), flush=True)
    if MODE != 'plant':
        with open(f'routes_{b}.jsonl', 'w', encoding='utf-8') as o: o.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
if MODE == 'plant':
    random.seed(15107); got = Counter(); miss = []
    for b, n, T, ch, i in random.sample(clean, 200):
        e = places(T, ch[0])[-1][1]; words = [(p, w) for p, w in enumerate(T[e:e + 45], e) if w.isalpha() and w not in A.SOFT and len(w) > 2]
        if not words: got['nothing to add'] += 1; continue
        p = random.choice(words)[0]; k = random.choice((1, 1, 2)); add = ' '.join(w for w in T[p:p + k] if w.isalpha())
        ok = bool(audit(b, T, [ch[0] + [add]])); got['word of the text added'] += ok
        if not ok: miss.append((b, n, add, ' '.join(T[max(0, p - 4):p + 3])))
    for b, n, T, ch, i in random.sample(multi, min(200, len(multi))):
        d = [list(x) for x in ch]; last = d[i][-1]; d = [x[:-1] if x[-1] == last else x for x in d]
        got['end of the routes removed'] += bool(audit(b, T, d, i))
    print('caught of 200:', dict(got), 'of', min(200, len(multi)), 'routes'); print(*miss[:14], sep='\n')
