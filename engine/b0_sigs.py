"""b0_sigs (decision 125, review 127 ruling Q7): B0-only matn signatures with signature hygiene. The
cluster stack is untouched: this script imports cluster_stem11 for its matn slicing (matn_of_v2), its
stemmer signature and its ihala inheritance rule, rebuilds every unit's matn as cluster_stem11 does, cuts
the non-matn text below, and writes the B0 units file that b0_pairs2.py reads.

Cuts (each pattern is matched on the normalized matn; the matn is cut from the match to its end, except
where stated):
- editor apparatus: «[تعليق المحقق]», «قال الأعظمي», «قال الألباني» (all books);
- Tirmidhī commentary: «وفي الباب عن», «هذا حديث حسن / صحيح / غريب …», «حديث X حديث حسن …» (all books);
  «والعمل على هذا», «قال أبو عيسى» (Tirmidhī);
- Ibn Ḥibbān's headings «ذكر الخبر / البيان / الزجر …» after the start of the matn, its taxonomy list
  «النوع <ordinal>:», and its «[n:n]» references (removed in place);
- Ibn Khuzayma commentary «قال أبو بكر:», a matn that opens with «أبو بكر:» (cut whole), and its
  unnumbered headings «باب ذكر / الزجر / الرخصة / إباحة …»: a fixed list of heading words after «باب»,
  so that «باب» meaning a door («باب الجنة», «باب المسجد») is kept (Ibn Khuzayma);
- «N - باب» chapter titles and «#####» volume markers (all books);
- follow-on chains: Muslim's numbered «N - م - » sub-hadiths and its « - وحدثنا / - حدثني …» sub-isnads
  (whose links are separated by periods), and «حدثنا / حدثني / أخبرنا … بهذا الإسناد /
  في هذا الإسناد / مثله / نحوه» after the start of the matn (all books).
Ihala inheritance is cluster_stem11's rule run on the cut matn: a stub takes its parent's signature as
cleaned here, and a follow-on chain that the cuts removed no longer makes its unit a stub.

Inputs (cwd): cluster_stem11.py with everything it opens (six_books_fused_v66.json,
musnad_ahmad_scored_v9.json, musnad_units.jsonl, item6_books_fused_v6.json, item6_units_<book>_prod.jsonl,
fusion_v49e16.py and its inputs, the six book texts, stemmer.py), tahdhib_merged_v49ks.jsonl.
Outputs: b0_units_v1.jsonl (book, num, pos, companion, sig, matn (cleaned), inherited_from, stub_unresolved,
cut (the names of the cuts applied)), b0_sigs_stats.json (per book and cut: units cut, stems removed).
Stdlib only (with cluster_stem11's stemmer). Deterministic.
"""
import json, re, sys
from collections import Counter, defaultdict
sys.argv = ['x']
import importlib.util
spec = importlib.util.spec_from_file_location('cs11', 'cluster_stem11.py')
cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)

ALL = None
TO_END = [
    ('editor', ALL, re.compile(r'\[تعليق المحقق\]|قال الاعظمي|قال الالباني')),
    ('tirmidhi_note', ALL, re.compile(r'وفي الباب عن|هذا حديث (?:حسن|صحيح|غريب|منكر|ليس|لا نعرفه)'
                                      r'|حديث [^.،]{2,40} حديث (?:حسن|صحيح|غريب)')),
    ('tirmidhi_note', ('tirmidhi',), re.compile(r'والعمل علي هذا|قال ابو عيسي')),
    ('heading_dhikr', ('ibn_hibban',), re.compile(
        r'(?<=[\s.\]»"])ذكر (?:الخبر|خبر|البيان|الزجر|الامر|الاباحه|ما |وصف|العله|الاخبار|الدليل|السبب|نفي|اثبات|الاستحباب)')),
    ('taxonomy', ('ibn_hibban',), re.compile(r'النوع (?:ال)?[^\s:]{2,12}(?: و[^\s:]{2,12})?:')),
    ('khuzayma_note', ('ibn_khuzayma',), re.compile(r'قال ابو بكر:')),
    ('khuzayma_bab', ('ibn_khuzayma',), re.compile(
        r'(?<![^\s.:»"\]])باب (?:ذكر|الزجر|الرخصه|اباحه|استحباب|الامر|النهي|صفه|فضل|ايجاب|الدليل|البيان|اسقاط'
        r'|كراهه|اختيار|التغليظ|الخبر|المختصر|المفسر|اثبات|نفي|السنه|جماع|العله|التسويه|الفرق|المسح|اللفظه)')),
    ('chapter', ALL, re.compile(r'[٠-٩\d]+\s*-\s*باب\s|#####')),
    ('follow_on', ('muslim',), re.compile(r'[٠-٩\d]+\s*-\s*م\s*-\s|(?<=\s)-\s+و?(?:حدثن[اي]|اخبرن[اي])')),
    ('follow_on', ALL, re.compile(r'(?:حدثنا|حدثني|اخبرنا|وحدثنا|وحدثني|واخبرنا)[^.]{0,200}?'
                                  r'(?:بهذا الاسناد|في هذا الاسناد|بمثله|بنحوه|مثله|نحوه)')),
]
REF = re.compile(r'\[[٠-٩\d]+:[٠-٩\d]+\]')
LEAD_KHUZ = re.compile(r'^\s*ابو بكر:')

def clean(book, m):
    """Return (cleaned matn, [cut names])."""
    cuts = []
    if book == 'ibn_khuzayma' and LEAD_KHUZ.match(m):
        return '', ['khuzayma_note']
    if book == 'ibn_hibban':
        m2 = REF.sub(' ', m)
        if m2 != m:
            cuts.append('ref'); m = m2
    end, which = len(m), None
    for name, books, rx in TO_END:
        if books is not None and book not in books:
            continue
        for x in rx.finditer(m):
            if x.start() == 0 and name in ('heading_dhikr', 'follow_on'):
                continue   # a heading or chain at the very start is not a tail
            if x.start() < end:
                end, which = x.start(), name
            break
    if which:
        cuts.append(which)
        m = m[:end]
    return m.strip(' ،.'), cuts

def main():
    fused6 = json.load(open('six_books_fused_v66.json', encoding='utf-8'))
    fusedA = json.load(open('musnad_ahmad_scored_v9.json', encoding='utf-8'))
    fusedN = json.load(open('item6_books_fused_v6.json', encoding='utf-8'))
    rawA, seen = {}, {}
    for l in open('musnad_units.jsonl', encoding='utf-8'):
        u = json.loads(l); num = u['num']; seen[num] = seen.get(num, 0) + 1
        rawA[str(num) if seen[num] == 1 else f'{num}#{seen[num]}'] = u['body']
    rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
    def name_of(uid):
        if uid is None or uid >= len(rows): return ''
        return re.sub(r'^[٠-٩0-9]{1,4}\s*-\s*', '', rows[uid].get('header') or '')
    units = []
    def add(book, num, pos, u, body):
        chains = u.get('bound_chains') or []
        m0 = cs.matn_of_v2(body) if body else ''
        m, cuts = clean(book, m0)
        sig = cs._sig_for(body, chains, m) if body else set()
        sig0 = cs._sig_for(body, chains, m0) if body else set()
        units.append({'book': book, 'num': num, 'pos': pos, 'companion': cs.companion_of(chains), 'sig': sig,
                      'matn': m, 'matn0': m0, 'chains': chains, 'cut': cuts, 'removed': len(sig0 - sig)})
    for book in cs.fus.BOOKS:
        fu = fused6['units'][book]
        for pos, (u, body) in enumerate(zip(fu, cs.six_bodies(book, fu))):
            add(book, u['num'], pos, u, body)
    for pos, u in enumerate(fusedA['units']['ahmad']):
        if u.get('continuation'): continue
        add('ahmad', u['num'], pos, u, rawA.get(u['num'], ''))
    for book in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
        raw = {}
        for l in open(f'item6_units_{book}_prod.jsonl', encoding='utf-8'):
            u0 = json.loads(l); raw[u0['seq']] = u0['body']
        for pos, u in enumerate(fusedN['units'][book]):
            add(book, str(u['seq']), pos, u, '' if u.get('sludge') else raw.get(u['seq'], ''))
    # ihala inheritance, as cluster_stem11, on the cut matn (a follow-on chain the cuts removed is no ihala)
    book_order = defaultdict(list)
    for i, u in enumerate(units): book_order[u['book']].append(i)
    inh = unres = 0
    for book, ids in book_order.items():
        for pos, i in enumerate(ids):
            u = units[i]
            if not cs.IHALA_RE.search(u['matn'] or ''): continue
            if len(cs.signature(cs.IHALA_RE.sub(' ', u['matn']))) >= 8: continue
            parent = None
            nm = cs.NAMED_RE.search(u['matn'])
            if nm:
                want = [t for t in (nm.group(1), nm.group(3)) if t]
                for j in range(pos - 1, -1, -1):
                    v = units[ids[j]]
                    if len(v['sig']) < 8: continue
                    if want and all(t in ' '.join(name_of(x) for ch in v['chains'] for x in ch if x is not None) for t in want):
                        parent = ids[j]; break
            if parent is None:
                for j in range(pos - 1, -1, -1):
                    v = units[ids[j]]
                    if v['companion'] == u['companion'] and len(v['sig']) >= 8:
                        parent = ids[j]; break
            if parent is not None:
                u['sig'] = set(units[parent]['sig'])
                u['inherited_from'] = (units[parent]['book'], units[parent]['num'], units[parent]['pos'])
                inh += 1
            else:
                u['sig'] = set(); u['stub_unresolved'] = True; unres += 1
    stats = defaultdict(lambda: Counter())
    for u in units:
        stats[u['book']]['units'] += 1
        for c in u['cut']:
            stats[u['book']][c] += 1
        stats[u['book']]['stems_removed'] += u['removed']
    print('units', len(units), '| ihala inherited', inh, '| unresolved', unres)
    for b, c in stats.items():
        print(b, dict(c))
    with open('b0_units_v1.jsonl', 'w', encoding='utf-8', newline='\n') as f:
        for u in units:
            f.write(json.dumps({'book': u['book'], 'num': u['num'], 'pos': u['pos'], 'companion': u['companion'],
                                'sig': sorted(u['sig']), 'matn': u['matn'], 'inherited_from': u.get('inherited_from'),
                                'stub_unresolved': bool(u.get('stub_unresolved')), 'cut': u['cut']},
                               ensure_ascii=False) + '\n')
    json.dump({b: dict(c) for b, c in stats.items()}, open('b0_sigs_stats.json', 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
