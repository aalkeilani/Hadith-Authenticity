"""Audit of chains against their own text (decision 135, ruling 148; round 151 = round-150/audit_chains.py + names normalized like the text,
and «first»: a man introduced before the first name of the chain). It shares no pattern with the reader it checks.
Run in a built work directory:  python audit_chains.py BINDER BOOK[,BOOK…] [plant | wave1]
BINDER is a module name (fusion_v49e19, fusion_v49e20); BOOK one of the Six Books, ahmad (its unit bodies as musnad_fusion reads them)
or muwatta, darimi, ibn_khuzayma, ibn_hibban (chains of the unit files).
For the first chain of a unit whose text has no second path (ح): are its names in the text, in order (else «unlocated»)? Do the words between two neighbours
introduce another man («skipped»)? Do the words after the last one («end»)? With «plant» it spoils 200 clean chains in four ways and counts what it catches."""
import sys, re, json, random
from collections import Counter
BINDER, BOOKS, MODE = sys.argv[1], sys.argv[2].split(','), (sys.argv[3:] or [''])[0]
sys.path.insert(0, '.'); sys.argv = ['x']
import importlib
F = importlib.import_module(BINDER)
if MODE == 'wave1': F.WAVE2 = False
VERB = {'حدثنا', 'حدثني', 'اخبرنا', 'اخبرني', 'انبانا', 'انباني', 'حدثتني', 'حدثتنا', 'اخبرتني', 'اخبرتنا', 'سمعت', 'سمع', 'سمعا', 'سمعنا', 'عن'}
TOLD = {'حدثه', 'حدثهم', 'حدثها', 'حدثته', 'حدثهما', 'حدثاه', 'اخبره', 'اخبرهم', 'اخبرها', 'اخبرته', 'اخبرهما', 'اخبراه'}
SAID = {'قال', 'قالت', 'يقول', 'تقول', 'سئل', 'سئلت'}
SOFT = {'قال', 'قالت', 'قالا', 'قالوا', 'يقول', 'تقول', 'انه', 'انها', 'انهم', 'انهما', 'يحدث', 'يخبر', 'رضي', 'الله', 'عنه', 'عنها', 'عنهما', 'عنهم', 'جميعا', 'كلاهما', 'كلهم', 'ثم', 'و'}
NOBODY = {'رسول', 'النبي', 'نبي', 'رجل', 'رجلا', 'امراه', 'اعرابيا', 'اعرابي', 'ذلك', 'هذا', 'هذه', 'ناس', 'ناسا', 'قوما', 'قوم', 'يهوديا', 'غلاما', 'جبريل', 'الناس', 'النساء', 'بعض', 'اهل', 'من', 'ما', 'كل', 'جده', 'ها'}
DROP = {'بن', 'ابن', 'هو', 'وهو', 'يعني', 'بنت', 'ابنه'}
TOK = re.compile(r'[^\W\d_]+|[،.؛:"“”()\-–]|[\ufd40-\ufd4f\ufdfa\ufdfb]')
def key(w):
    w = {'ابي': 'اب', 'ابا': 'اب', 'ابو': 'اب', 'ابيه': 'اب', 'اباه': 'اب', 'ابوه': 'اب', 'عمي': 'عم', 'عمه': 'عم', 'جدي': 'جد', 'جده': 'جد', 'امي': 'ام', 'امه': 'ام', 'اخي': 'اخ', 'اخيه': 'اخ'}.get(w, w)  # the parsers turn «حدثني أبي» into «أبيه»
    return w[:-1] if len(w) > 3 and w.endswith('ا') else w
def toks(t): return TOK.findall(F.norm(t)[:1400])
def names(c): return [[key(w) for w in re.findall(r'[^\W\d_]+', F.norm(n)) if w not in DROP] for n in c]
def intro(T, i, j):
    """Positions in T[i:j] where a man is introduced: «عن X», «حدثنا X», «أن X أخبره», «أن X قال»."""
    out = []
    for p in range(i, min(j, len(T) - 1)):
        w, n = T[p], T[p + 1]
        if len(w) > 3 and w[0] == 'و' and w[1:] in VERB: w = w[1:]
        if n in NOBODY or n in VERB or n in SOFT or not n[0].isalpha(): continue
        if w in VERB: out.append(p)
        elif w == 'ان':
            q = [x for x in T[p + 1:p + 12]]
            k = next((k for k, x in enumerate(q) if x in TOLD or x in SAID or x == 'كان' and q[k + 1:k + 2] and q[k + 1] in ('يقول', 'يحدث')), None)
            if k is not None and 1 <= k <= 8 and not any(x in ',،.؛:"' for x in q[:k - 1]) and not any(x in ('ان', 'لما', 'اذا', 'في', 'الي', 'علي') and k > 2 for x in q[1:k]): out.append(p)
    return out
def audit(T, c, whole=True):
    N, at, found = names(c), [], []
    pos = 0
    K = [key(w) for w in T]
    for n in N:
        hit = None
        for p in range(pos, len(T)):
            q, k = p, 0
            while q < len(T) and k < len(n):
                x = K[q]
                if x == n[k] or (x[:1] == 'و' and (x[1:] == n[k] or key(x[1:]) == n[k])): k += 1; q += 1
                elif x in DROP or (k and not x[0].isalpha()): q += 1
                else: break
            if n and k == len(n): hit = (p, q); break
        if hit is None: found.append(('unlocated', ' '.join(n))); at.append(None); continue
        at.append(hit); pos = hit[1]
    if at and at[0] and 'ح' not in T[:at[0][0]]:
        I = [p for p in intro(T, 0, at[0][0]) if p + 1 < at[0][0] and T[p + 1] != 'يحيي']  # the Muwatta leaves out its transmitter Yahya
        if I: found.append(('first', ' '.join(T[I[0]:at[0][0]][:14])))
    for a, b, x in zip(at, at[1:], N[1:]):
        if a and b and 'ح' not in T[a[1]:b[0]]:
            I = [p for p in intro(T, a[1], b[0]) if p + 1 < b[0] - 0 and T[p + 1:b[0]]]
            if I: found.append(('skipped', ' '.join(T[a[1]:b[0]][:14])))
    if at and at[-1]:
        e = at[-1][1]; p = e
        while p < len(T) and (T[p] in SOFT or T[p] in TOLD or not T[p][0].isalpha()): p += 1
        if p < len(T) and p in intro(T, p, p + 1): found.append(('end', ' '.join(T[e:e + 12])))
    return found
def units(b):
    if b in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
        for u in map(json.loads, open(f'item6_units_{b}_prod.jsonl', encoding='utf-8')):
            if u['chains']: yield u['num'], u['body'], u['chains']
    elif b == 'ahmad':
        import importlib.util as iu
        src = open('musnad_fusion15.py', encoding='utf-8').read(); M = {}
        i = src.index('RE_QATII'); exec('import re\n' + src[i:src.index('KIN = ')], M)
        for u in map(json.loads, open('musnad_units.jsonl', encoding='utf-8')):
            if not u.get('continuation'):
                t = M['normalize_unit'](u['body'][:3000])[0]; ch = F.extract_all_chains(t)
                if ch: yield u['num'], t, ch
    else:
        for n, t in F.load_units(b):
            ch = F.extract_all_chains(t)
            if ch: yield n, t, ch
if __name__ == '__main__':
    clean = []
    for b in BOOKS:
        c, rows = Counter(), []
        for n, t, ch in units(b):
            T = toks(t); c['units'] += 1
            if 'ح' in T[:260] and len(ch) > 1: c['two paths, not read'] += 1; continue
            f = audit(T, ch[0])
            if not f and len(ch[0]) >= 4: clean.append((b, n, T, ch[0]))
            for k in {x[0] for x in f}: c[k] += 1
            rows += [{'b': b, 'num': n, 'kind': k, 'what': w, 'chain': ch[0]} for k, w in f]
        print(b, MODE, dict(c), flush=True)
        if not MODE == 'plant':
            with open(f'audit_{BINDER[-3:]}{MODE}_{b}.jsonl', 'w', encoding='utf-8') as o: o.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
    if MODE == 'plant':
        random.seed(14807); S = random.sample(clean, 200); pool = [n for _, _, _, c in clean for n in c]; g = Counter(); miss = []
        for b, n, T, c in S:
            i = random.randrange(1, len(c) - 1); L = len(c) - 1
            def other():
                while True:
                    x = random.choice(pool)
                    if x not in c: return x
            for k, d in (('first removed', c[1:]), ('inside removed', c[:i] + c[i + 1:]), ('end removed', c[:L]), ('inside swapped', c[:i] + [other()] + c[i + 1:]), ('end swapped', c[:L] + [other()])):
                ok = bool(audit(T, d)); g[k] += ok
                if not ok: miss.append((k, b, n, c[i] if 'inside' in k else c[0] if 'first' in k else c[L], ' '.join(T[:60])[-170:]))
        print('caught of 200:', dict(g)); [print('  missed', *m) for m in miss[:12]]