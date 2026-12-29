"""cluster_stem20 (decision 139): cluster_stem19 on fusion_v49e22, where every man has his own rating. Method unchanged.
Writes eleven_books_clusters_stem20.json and item7_cluster_units_v15.jsonl. cluster_stem19 header:

cluster_stem19 (decision 138): cluster_stem18 on fusion_v49e21, whose reader knows more second routes and more ways of introducing a man. Method unchanged.
Writes eleven_books_clusters_stem19.json and item7_cluster_units_v14.jsonl. cluster_stem18 header:
cluster_stem18 (decision 137): cluster_stem17 on the Item-6 chains of decision 137. Method unchanged.
Reads item6_books_fused_v11.json. Writes eleven_books_clusters_stem18.json and item7_cluster_units_v13.jsonl. cluster_stem17 header:

cluster_stem17 (decision 136): cluster_stem16 on the Item-6 chains of decision 136. Method unchanged. Reads item6_books_fused_v10.json. Writes eleven_books_clusters_stem17.json and item7_cluster_units_v12.jsonl. cluster_stem16 header:

cluster_stem16 (decision 135): cluster_stem15 on fusion_v49e20, which skips fewer narrators and keeps the last one of «أن عائشة قالت». The texts of the Muwatta, Darimi and
Ibn Khuzayma are those without chapter headings (decision 134). Method unchanged. Writes eleven_books_clusters_stem16.json and item7_cluster_units_v11.jsonl. cluster_stem15 header:

cluster_stem15 (decision 133): cluster_stem14 on fusion_v49e19, which reads Muslim's records one by one and attaches those without a number of
their own to the unit with their serial. Method unchanged; the matn of a Muslim unit is that of its own record.
Writes eleven_books_clusters_stem15.json and item7_cluster_units_v10.jsonl.
cluster_stem14 header:

cluster_stem14 (decision 132): cluster_stem13 with Ibn Hibban's units from his text in page order (engine/page_order_hibban.py). Method unchanged.
Reads item6_books_fused_v9.json. Writes eleven_books_clusters_stem14.json and item7_cluster_units_v9.jsonl.
cluster_stem13 header:

cluster_stem13 (decisions 130, 131): cluster_stem12 on fusion_v49e18, which reads «زيد، هو: ابن أسلم» as one man, and on the source texts in page
order. Method unchanged. Writes eleven_books_clusters_stem13.json and item7_cluster_units_v8.jsonl.
cluster_stem12 header:

cluster_stem12 (decision 129): cluster_stem11 on fusion_v49e17, i.e. with the names of decision 129 (a man headed «ليث» is also read as «الليث», and names cut at 120
characters get their nisba and kunya back from header_names_v2.jsonl, a new input).
Method unchanged. Reads six_books_fused_v67, musnad_ahmad_scored_v10, item6_books_fused_v7. Outputs:
eleven_books_clusters_stem12.json, item7_cluster_units_v7.jsonl.
cluster_stem11 header:

cluster_stem11 (decision 127): cluster_stem10 on the e16 outputs (six_books_fused_v66,
musnad_ahmad_scored_v9, item6_books_fused_v6), replaying fusion_v49e16 (the tie rescue of decision 127 (a candidate cut by the ten-best prune re-enters the DP when the graph
links it to a kept candidate of a neighbouring mention and its name score equals the best kept one, so
the prune cut it on the degree term alone: «عن أبي وائل، عن عبد الله» binds Ibn Masʿūd, no longer Ibn
ʿUmar)).
Method unchanged. Outputs: eleven_books_clusters_stem11.json, item7_cluster_units_v6.jsonl.
cluster_stem10 header:

cluster_stem10 (decision 126): cluster_stem9 on the e15 outputs (six_books_fused_v65,
musnad_ahmad_scored_v8, item6_books_fused_v5), replaying fusion_v49e15 (the Companion-identity rules of decision 126: kunya gender («أم سلمة» no longer binds Abū Salama),
own kunya, list-fragment and kunya-pointer rows read for the man they name («أبي سعيد الخدري» no
longer binds the fragment 7286), a kunya matches only a kunya («أبي صالح» binds Dhakwān, not
Abū Ṣāliḥ al-Ashʿarī or Ṣāliḥ b. Abī Ṣāliḥ), and, after review 126, «فصل» headings and bare
relational words («عن عمه») never bind)).
Method unchanged. Outputs: eleven_books_clusters_stem10.json, item7_cluster_units_v5.jsonl.
cluster_stem9 header:

cluster_stem9 (decision 124 Q6): cluster_stem8 on the e14 outputs (six_books_fused_v64,
musnad_ahmad_scored_v7, item6_books_fused_v4), replaying fusion_v49e14. Method unchanged; e14 changes
scores only, so the clusters should equal stem8's. Outputs: eleven_books_clusters_stem9.json,
item7_cluster_units_v4.jsonl.
Fix (determinism): the rarest-token index took min(sig, key=freq) over a Python set of strings, so a
tie in frequency was broken by set order, which follows the per-process string hash seed. Candidate
pairs of Companion groups larger than 60 units, and so the unions and cluster ids, could differ between
two runs of the same script on the same inputs. Ties now break on the token itself: key=(freq, token).
The candidate pairs are also visited in sorted order (review 124 finding 2). The pairs are int tuples,
whose hashes do not follow the seed, so this guards only against set-order changes across CPython
versions. Visiting order picks the union-find root, which is the cluster id; membership does not change.
cluster_stem8 header:

cluster_stem8 (ruling 123): cluster_stem7 on the e13 outputs (six_books_fused_v63,
musnad_ahmad_scored_v6, item6_books_fused_v3), replaying fusion_v49e13's load_units + extract_all_chains
for the alignment. Method unchanged. Outputs: eleven_books_clusters_stem8.json,
item7_cluster_units_v3.jsonl. cluster_stem7 header:

cluster_stem7 (decision 122 run-order step 7): cluster_stem6 on the rescore outputs, with the
unit-text alignment repaired. Clustering method unchanged: speech-frame matn slicing with
fusion_v49e9's norm / CHAIN_RE fallback, ihala inheritance, Companion-anchor groups, stem
signatures, Jaccard >= 0.55, rarest-token index, no legacy seeding. The slicing helpers are
frozen copies of e9's.

The repair. cluster_stem6 looked up each fused unit's text by its printed num:
- Six Books: raw.setdefault(num, body) keeps the FIRST body of a num. Muslim repeats nums
  (in v62, 5,185 of 5,315 fused Muslim units share a num, 368 distinct), so nearly every Muslim
  unit got another unit's matn. The same happens in Abu Dawud (38 units), Ibn Majah (8),
  Bukhari (4) and Nasa'i (3).
- Musnad: rawA.setdefault(f'{num}#2', body) also kept the first body, so a unit keyed «n#2»
  took the text of «n».
stem7 aligns by text order instead. run_book() writes a Six-Book unit exactly when
extract_all_chains(body) is non-empty, so replaying fusion_v49e12's load_units +
extract_all_chains gives each fused unit its own body; every num and n_chains is asserted.
Musnad units get musnad_fusion8's own key (num, then «num#k» for the k-th repeat). Item-6 units
were already aligned by seq.
Members carry 'pos' (index in their book's fused unit list) beside 'num', so successors can find
the unit without the num ambiguity.

Inputs (cwd): six_books_fused_v62.json, musnad_ahmad_scored_v5.json, musnad_units.jsonl,
item6_books_fused_v2.json, item6_units_<book>_prod.jsonl (step-1 guard-on units),
tahdhib_merged_v49ks.jsonl (stage ksc under this name), fusion_v49e12.py (alignment replay)
with the inputs it opens at import, the six book texts, stemmer.py.
Outputs: eleven_books_clusters_stem7.json, item7_cluster_units_v2.jsonl.
"""
import json, re, sys, unicodedata
import importlib.util
from types import SimpleNamespace
from collections import defaultdict, Counter
from stemmer import stem as _stem
sys.argv = ['x']
spec12 = importlib.util.spec_from_file_location('fus12', 'fusion_v49e22.py')
fus12 = importlib.util.module_from_spec(spec12)
spec12.loader.exec_module(fus12)

# Matn slicing helpers copied verbatim from fusion_v49e9 (cluster_stem6's import), so the
# clustering method stays stem6's. Importing e9 itself would load its whole v49is stack.
def _devoc9(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    return s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')

def _norm9(s):
    return re.sub(r'\s+', ' ', _devoc9(s)).strip()

_VERBS9 = r'(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حدث|سمعت)'
_CHAIN_RE9 = re.compile(
    r'(?:قال[:\s]*)?' + _VERBS9 + r'\s+([^،.؛]{2,60}?)(?=\s*(?:،\s*)?(?:قال[:\s]*)?(?:' + _VERBS9 + r'|عن\s|،\s*عن\s|ﷺ|رسول الله|النبي\s|قال[:\s]*["“]|$))'
    r'|عن\s+([^،.؛]{2,60}?)(?=\s*(?:،\s*)?(?:قال[:\s]*)?(?:' + _VERBS9 + r'|عن\s|ﷺ|رسول الله|قال[:\s]*["“]|$))')
fus = SimpleNamespace(norm=_norm9, CHAIN_RE=_CHAIN_RE9, BOOKS=fus12.BOOKS)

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

def six_bodies(book, fused_units):
    """The body of each fused unit, by replaying run_book's selection in text order."""
    return [body for _, body, _ in fus12.fused_units(book, fused_units)]

def main():
    fused6 = json.load(open('six_books_fused_v72.json', encoding='utf-8'))
    fusedA = json.load(open('musnad_ahmad_scored_v14.json', encoding='utf-8'))
    rawA, seen = {}, {}
    for l in open('musnad_units.jsonl', encoding='utf-8'):
        u = json.loads(l)
        num = u['num']
        seen[num] = seen.get(num, 0) + 1
        rawA[str(num) if seen[num] == 1 else f'{num}#{seen[num]}'] = u['body']
    rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
    def name_of(uid):
        if uid is None or uid >= len(rows): return ''
        h = rows[uid].get('header') or ''
        h = re.sub(r'^[٠-٩0-9]{1,4}\s*-\s*', '', h)
        return h
    units = []
    changed = 0
    for book in fus.BOOKS:
        fu = fused6['units'][book]
        bodies = six_bodies(book, fu)
        for pos, (u, body) in enumerate(zip(fu, bodies)):
            chains = u.get('bound_chains') or []
            if body:
                m_old, m_new = matn_of_old(body), matn_of_v2(body)
                if m_old != m_new: changed += 1
                sig = _sig_for(body, chains, m_new)
            else:
                m_new, sig = '', set()
            units.append({'book': book, 'num': u['num'], 'pos': pos, 'companion': companion_of(chains),
                          'sig': sig, 'matn': m_new, 'chains': chains, 'fused': u.get('fused')})
    n6 = len(units)
    for pos, u in enumerate(fusedA['units']['ahmad']):
        if u.get('continuation'): continue
        chains = u.get('bound_chains') or []
        body = rawA.get(u['num'], '')
        if body:
            m_old, m_new = matn_of_old(body[:3000]), matn_of_v2(body)
            if m_old != m_new: changed += 1
            sig = _sig_for(body, chains, m_new)
        else:
            m_new, sig = '', set()
        units.append({'book': 'ahmad', 'num': u['num'], 'pos': pos, 'companion': companion_of(chains),
                      'sig': sig, 'matn': m_new, 'chains': chains, 'fused': u.get('fused')})
    fusedN = json.load(open('item6_books_fused_v13.json', encoding='utf-8'))
    for book in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
        raw = {}
        for l in open(f'item6_units_{book}_prod.jsonl', encoding='utf-8'):
            u0 = json.loads(l); raw[u0['seq']] = u0['body']
        for pos, u in enumerate(fusedN['units'][book]):
            chains = u.get('bound_chains') or []
            body = '' if u.get('sludge') else raw.get(u['seq'], '')
            if body:
                m_new = matn_of_v2(body); sig = _sig_for(body, chains, m_new)
            else:
                m_new, sig = '', set()
            units.append({'book': book, 'num': str(u['seq']), 'pos': pos, 'companion': companion_of(chains),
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
                u['inherited_from'] = (units[parent]['book'], units[parent]['num'], units[parent]['pos'])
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
            inv[min(units[i]['sig'], key=lambda t: (freq[t], t))].append(i)   # stem9: deterministic tie-break
        cand = set()
        for t, lst in inv.items():
            for a in range(len(lst)):
                for b in range(a + 1, len(lst)):
                    cand.add((lst[a], lst[b]))
        if len(ids) <= 60:
            for a in range(len(ids)):
                for b in range(a + 1, len(ids)):
                    cand.add((ids[a], ids[b]))
        for a, b in sorted(cand):   # stem9: fixed visiting order (review 124 finding 2)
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
        members = [{'book': units[i]['book'], 'num': units[i]['num'], 'pos': units[i]['pos'],
                    'companion': units[i]['companion']} for i in ids]
        books = sorted({m['book'] for m in members})
        has_a = 'ahmad' in books
        has_6 = any(b != 'ahmad' for b in books)
        if has_a and has_6: gained += 1
        if has_a and not has_6: ahmad_only += 1
        if has_a: ahmad_clustered += sum(1 for m in members if m['book'] == 'ahmad')
        clusters.append({'cluster': root, 'members': members, 'books': books, 'n_units': len(members)})
    json.dump({'clusters': clusters}, open('eleven_books_clusters_stem20.json', 'w', encoding='utf-8'), ensure_ascii=False)
    bm = [c for c in clusters if 'bukhari' in c['books'] and 'muslim' in c['books']]
    print(f'clusters total {len(clusters)} | gaining ahmad {gained} | ahmad-only {ahmad_only} | ahmad units clustered {ahmad_clustered}')
    print('B&M (muttafaq) clusters:', len(bm))
    with open('item7_cluster_units_v15.jsonl', 'w', encoding='utf-8') as f:
        for u in units:
            f.write(json.dumps({'book': u['book'], 'num': u['num'], 'pos': u['pos'], 'companion': u['companion'],
                                'sig': sorted(u['sig']), 'fused': u['fused'],
                                'inherited_from': u.get('inherited_from'),
                                'stub_unresolved': bool(u.get('stub_unresolved'))}, ensure_ascii=False) + '\n')

if __name__ == '__main__':
    main()
