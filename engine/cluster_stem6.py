"""Item 4 (Phase 3): stem clustering v2 — speech-boundary matn slicing +
Muslim ihala (مثله/بنحوه) referent-signature inheritance.
Same union-find method as cluster_stem.py (Companion anchor groups,
stem signatures, Jaccard >= 0.55, rarest-token index, NO legacy seeding),
on the canonical v60/v3 stack. Differences are ONLY in matn extraction:
(1) matn starts after the first Prophetic-speech frame (قال رسول الله /
سمعت ... يقول / ان رسول الله قال ...) found at offset >= 60 within the
first 4,000 chars; fallback = the legacy 1,400-char chain-window rule.
(2) ihala stubs (referral marker present AND < 8 content stems after
removing the formula) inherit the stem signature of the nearest preceding
full-matn unit in the same book with the same Companion anchor — or, for
بمثل حديث <name>, the named shaykh's nearest preceding unit. Unresolvable
stubs are left un-clustered (empty signature).
Outputs: eleven_books_clusters_stem6.json + item7_cluster_units_v0.jsonl + stats.
"""
import json, re, sys
import importlib.util
from collections import defaultdict, Counter
from stemmer import stem as _stem
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e9.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)

STOPW = set('قال عن ان الله رسول النبي صلي عليه وسلم حدثنا حدثني اخبرنا اخبرني انبانا حدث سمعت باب كتاب ما في من الي علي هو هي كان يكون لم لن لا ذا ذلك هذه هذا ثم او بل قد لقد انه انها به بها له لها فيه فيها منه منها عند بين غير كل اي يا ابا ابو ابن بن ام'.split())
FRAME_RE = re.compile(r'(قال رسول الله|قال النبي|سمعت رسول الله يقول|سمعت النبي يقول|ان رسول الله قال|ان النبي قال|رسول الله صلي الله عليه وسلم قال|يقول رسول الله|قال صلي الله عليه وسلم|امرنا رسول الله|نهانا رسول الله|خطبنا رسول الله|حدثنا رسول الله)')
IHALA_RE = re.compile(r'(^|[\s،.])(مثله|بنحوه|بنحو|بمثله|بمثل|نحو حديث|مثل حديث)([\s،.]|$)')
NAMED_RE = re.compile(r'(?:بمثل|مثل|نحو)\s+حديث\s+([^\s،.؛]{2,})(?:\s+(بن|ابن)\s+([^\s،.؛]{2,}))?')

def matn_of_old(body):
    body = fus.norm(body)
    last_end = 0
    for m in fus.CHAIN_RE.finditer(body[:1400]):
        last_end = max(last_end, m.end())
    matn = body[last_end:]
    return re.sub(r'^(?:قال\s*)?["“]?', '', matn.strip(' ،'))

def matn_of_v2(body):
    body = fus.norm(body)
    m = None
    for cand in FRAME_RE.finditer(body[:4000]):
        if cand.start() >= 60:
            m = cand; break
    if m is not None:
        matn = body[m.end():]
    else:
        last_end = 0
        for mm in fus.CHAIN_RE.finditer(body[:1400]):
            last_end = max(last_end, mm.end())
        matn = body[last_end:]
    return re.sub(r'^(?:قال\s*)?["“]?', '', matn.strip(' ،'))

def signature(matn):
    toks = re.findall(r'[^\s،.؛:!\"“”()«»]+', matn)
    out = set()
    for t in toks:
        if t in STOPW: continue
        st = _stem(t)
        if len(st) >= 3 and st not in STOPW: out.add(st)
    return out

EDITORIAL_RE = re.compile(r'(قال الأعظمي|قال الألباني|قال المحقق|قال الشيخ|تنبيه هام|قال أبو بكر: هذا الخبر|قال أبو بكر: هذا الحديث)')
def _sig_for(body, chains, m_new):
    if not chains and body and EDITORIAL_RE.search(body[:400]):
        return set()
    return signature(m_new)

def companion_of(chains):
    for b in chains:
        bb = [x for x in b if x is not None]
        if bb: return bb[-1]
    return None

def main():
    fused6 = json.load(open('six_books_fused_v61.json', encoding='utf-8'))
    fusedA = json.load(open('musnad_ahmad_scored_v4.json', encoding='utf-8'))
    rawA = {}
    for l in open('musnad_units.jsonl', encoding='utf-8'):
        u = json.loads(l)
        rawA.setdefault(str(u['num']), u['body'])
        rawA.setdefault(f"{u['num']}#2", u['body'])
    rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
    def name_of(uid):
        if uid is None or uid >= len(rows): return ''
        h = rows[uid].get('header') or ''
        h = re.sub(r'^[٠-٩0-9]{1,4}\s*-\s*', '', h)
        return h
    units = []
    changed = 0
    for book in fus.BOOKS:
        raw = {}
        for num, body in fus.load_units(book):
            raw.setdefault(num, body)
        for u in fused6['units'][book]:
            chains = u.get('bound_chains') or []
            body = raw.get(u['num'], '')
            if body:
                m_old, m_new = matn_of_old(body), matn_of_v2(body)
                if m_old != m_new: changed += 1
                sig = _sig_for(body, chains, m_new)
            else:
                m_new, sig = '', set()
            units.append({'book': book, 'num': u['num'], 'companion': companion_of(chains),
                          'sig': sig, 'matn': m_new, 'chains': chains, 'fused': u.get('fused')})
    n6 = len(units)
    for u in fusedA['units']['ahmad']:
        if u.get('continuation'): continue
        chains = u.get('bound_chains') or []
        body = rawA.get(u['num'], '')
        if body:
            m_old, m_new = matn_of_old(body[:3000]), matn_of_v2(body)
            if m_old != m_new: changed += 1
            sig = _sig_for(body, chains, m_new)
        else:
            m_new, sig = '', set()
        units.append({'book': 'ahmad', 'num': u['num'], 'companion': companion_of(chains),
                      'sig': sig, 'matn': m_new, 'chains': chains, 'fused': u.get('fused')})
    fusedN = json.load(open('item6_books_fused.json', encoding='utf-8'))
    for book in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
        raw = {}
        for l in open(f'item6_units_{book}_prod.jsonl', encoding='utf-8'):
            u0 = json.loads(l); raw[u0['seq']] = u0['body']
        for u in fusedN['units'][book]:
            chains = u.get('bound_chains') or []
            body = '' if u.get('sludge') else raw.get(u['seq'], '')
            if body:
                m_new = matn_of_v2(body); sig = _sig_for(body, chains, m_new)
            else:
                m_new, sig = '', set()
            units.append({'book': book, 'num': str(u['seq']), 'companion': companion_of(chains),
                          'sig': sig, 'matn': m_new, 'chains': chains, 'fused': u.get('fused')})
    print('units total:', len(units), '| ahmad:', len(units) - n6, '| matns changed by slicing:', changed)
    # ---- ihala inheritance ----
    book_order = defaultdict(list)
    for i, u in enumerate(units): book_order[u['book']].append(i)
    stubs = inherited = unresolved = 0
    for book, ids in book_order.items():
        for pos, i in enumerate(ids):
            u = units[i]
            matn = u['matn'] or ''
            if not IHALA_RE.search(matn): continue
            core = IHALA_RE.sub(' ', matn)
            if len(signature(core)) >= 8: continue
            stubs += 1
            parent = None
            nm = NAMED_RE.search(matn)
            if nm:
                want = [t for t in (nm.group(1), nm.group(3)) if t]
                for j in range(pos - 1, -1, -1):
                    v = units[ids[j]]
                    if len(v['sig']) < 8: continue
                    chain_names = ' '.join(name_of(x) for ch in v['chains'] for x in ch if x is not None)
                    if want and all(t in chain_names for t in want):
                        parent = ids[j]; break
            if parent is None:
                for j in range(pos - 1, -1, -1):
                    v = units[ids[j]]
                    if v['companion'] == u['companion'] and len(v['sig']) >= 8:
                        parent = ids[j]; break
            if parent is not None:
                u['sig'] = set(units[parent]['sig'])
                u['inherited_from'] = (units[parent]['book'], units[parent]['num'])
                inherited += 1
            else:
                u['sig'] = set()
                u['stub_unresolved'] = True
                unresolved += 1
    print(f'ihala stubs: {stubs} | inherited: {inherited} | unresolved (left un-clustered): {unresolved}')
    # ---- clustering (identical to cluster_stem) ----
    parent = list(range(len(units)))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb
    by_comp = {}
    for i, u in enumerate(units):
        if u['companion'] is not None and len(u['sig']) >= 4:
            by_comp.setdefault(u['companion'], []).append(i)
    n_union = 0
    for comp, ids in by_comp.items():
        freq = Counter()
        for i in ids: freq.update(units[i]['sig'])
        inv = defaultdict(list)
        for i in ids:
            inv[min(units[i]['sig'], key=lambda t: freq[t])].append(i)
        cand = set()
        for t, lst in inv.items():
            for a in range(len(lst)):
                for b in range(a + 1, len(lst)):
                    cand.add((lst[a], lst[b]))
        if len(ids) <= 60:
            for a in range(len(ids)):
                for b in range(a + 1, len(ids)):
                    cand.add((ids[a], ids[b]))
        for a, b in cand:
            sa, sb = units[a]['sig'], units[b]['sig']
            j = len(sa & sb) / max(1, len(sa | sb))
            if j >= 0.55:
                if find(a) != find(b): n_union += 1
                union(a, b)
    print('new unions:', n_union)
    groups = {}
    for i, u in enumerate(units):
        groups.setdefault(find(i), []).append(i)
    clusters, gained, ahmad_only, ahmad_clustered = [], 0, 0, 0
    for root, ids in groups.items():
        if len(ids) < 2: continue
        members = [{'book': units[i]['book'], 'num': units[i]['num'],
                    'companion': units[i]['companion']} for i in ids]
        books = sorted({m['book'] for m in members})
        has_a = 'ahmad' in books
        has_6 = any(b != 'ahmad' for b in books)
        if has_a and has_6: gained += 1
        if has_a and not has_6: ahmad_only += 1
        if has_a: ahmad_clustered += sum(1 for m in members if m['book'] == 'ahmad')
        clusters.append({'cluster': root, 'members': members, 'books': books, 'n_units': len(members)})
    json.dump({'clusters': clusters}, open('eleven_books_clusters_stem6.json', 'w', encoding='utf-8'), ensure_ascii=False)
    bm = [c for c in clusters if 'bukhari' in c['books'] and 'muslim' in c['books']]
    print(f'clusters total {len(clusters)} | gaining ahmad {gained} | ahmad-only {ahmad_only} | ahmad units clustered {ahmad_clustered}')
    print('B&M (muttafaq) clusters:', len(bm))
    with open('item7_cluster_units_v0.jsonl', 'w', encoding='utf-8') as f:
        for u in units:
            f.write(json.dumps({'book': u['book'], 'num': u['num'], 'companion': u['companion'],
                                'sig': sorted(u['sig']), 'fused': u['fused'],
                                'inherited_from': u.get('inherited_from'),
                                'stub_unresolved': bool(u.get('stub_unresolved'))}, ensure_ascii=False) + '\n')

if __name__ == '__main__':
    main()
