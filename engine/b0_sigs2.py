"""b0_sigs2 (decision 125; review 127b findings 1-4, review 128 rulings): B0-only matn signatures, version 2.
b0_sigs.py stays as the record of the round-128 τ reading; this version adds three things.

1. Body cuts before `matn_of_v2` (review 127b finding 2). `matn_of_v2` starts the matn at the first
   «قال رسول الله»-type frame. In a unit whose body holds another hadith's text, that frame can be the
   other hadith's, so the matn jumps past the boundary into it. The raw body is cut first:
   - volume: «########## الجزء N ##########» markers come in pairs. The text between a pair is another
     volume's (a hadith, tafsīr, the editor's introduction, a dotted line) and is removed; the unit's own
     text resumes after the second marker (Ibn Māja 2745, Abū Dāwūd 2114, Bukhārī 2105). An unpaired last
     marker cuts to the end; what follows it is a heading or nothing (Muslim, 227 units) (all books);
   - numbered: another hadith number inside the body. In the Musnad («° / * / • NNNN -», «NNNN/ n -»; review
     128 ruling on the variant) the foreign block starts at the run of 8+ newlines before the marker, if
     there is one, else at the marker. If a run of 8+ newlines follows the marker and the text before the
     block does not end with «.», only the block up to that run is removed: the unit's own text resumes
     after it (Ahmad 10874, 80 units). Otherwise the cut runs to the end (the own hadith had ended, and
     what follows is foreign: 35 units). In the other books the cut runs to the end (Ibn Māja
     «،NNNN - حدثنا», «NNNN م- حدثنا», a chapter number after «* * *»);
   - chapter: «N - باب» after body text, cut to the end (all books);
   - ref_end: Ibn Ḥibbān's first «[n: n]» reference (spaces allowed, finding 1). The unit's own hadith ends
     there; what follows is Abū Ḥātim's comment, a heading, or the next abridged entry. Cut to the end;
   - ih_para (Ibn Ḥibbān, review 128): a blank line followed by «عن», when the text before it already holds
     «ﷺ / صلى الله عليه وسلم» or ends with «.»: the next, unnumbered abridged entry, which has no «[n: n]»
     before it (Ibn Ḥibbān 2238, sample pair 121). Cut to the end. Here and in the Musnad rule a dotted
     page-break line («. . . .») is not a sentence end (Ibn Ḥibbān 2349);
   - ih_block (Ibn Ḥibbān): a run of 4+ newlines after a mid-sentence word, followed by a block that holds a
     «[n: n]» and ends at the next run of 4+ newlines, is a page interleave (another hadith's comment and
     reference). It is removed and the two sides are joined (Ibn Ḥibbān 816: «حدثنا محمد بن» … «عبد الله بن
     نمير»). This runs before ref_end.
   Not cut: runs of 4+ newlines alone (1 in 10 read was foreign text, b0_merge_check.txt), and, outside Ibn
   Ḥibbān, a blank line followed by «عن» (221 of 231 such cuts followed a «.» that ends a chain line,
   «عن مجاهد.», and the chain went on after it: Nasāʾī 4944, Tirmidhī 3725).
2. More matn cuts (findings 3-4), matched on the normalized matn as in b0_sigs.py:
   - Muslim's unnumbered «باب …» after sentence punctuation;
   - the Musnad editor's «ستأتي إحصائية …» note; «علق الألباني / الأعظمي»;
   - Ibn Ḥibbān «ذكر» headings: the stems with or without «ال», plus «إيجاب / تفضل / جواز / تحريم / الآي»;
   - Bukhārī's riwāya apparatus and edition introduction: «اليونيني / الكشميهني / المستملي / الحموي /
     الفربري / أبو ذر الهروي / رواية أبي ذر» (bare «أبو ذر» is a Companion and is not cut).
3. The unit's Companion (review 128, Q11 part 1). `companion_of` returns the last bound link of the first
   chain that has one. When that chain's terminal link is unbound, the last bound link is a narrator below
   the Companion (Anas b. Abī Anas «عن أبيه» bound as Anas 574: sample pairs 113 and 124). `companion_of2`
   then gives no Companion, unless the terminal surface is the Prophet. The surface chains are
   `extract_all_chains` of the body (Six Books, Musnad) and the parser's `chains` (Item-6 books). A chain
   whose surface does not align with its bound links counts as not the Prophet.
A cut body gets a « .» sentinel before `matn_of_v2` (see `add`). Everything else is b0_sigs.py unchanged:
its cuts and the ihala rule run on the cut matn.

Inputs (cwd): as b0_sigs.py, plus b0_sigs.py itself. Outputs: b0_units_v2.jsonl (same fields as v1, `cut`
now also lists the body cuts), b0_sigs2_stats.json, b0_precut_ctx.txt (8 body cuts per kind, seed 1291:
the 140 characters kept before the cut and the 220 removed). Stdlib only. Deterministic.
"""
import json, random, re, sys
from collections import Counter, defaultdict
import importlib.util
sys.argv = ['x']
_spec = importlib.util.spec_from_file_location('b0_sigs', 'b0_sigs.py')
v1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(v1)
cs = v1.cs

DIG = '[0-9٠-٩]'
VOLUME = re.compile(r'#{6,}[^#\n]{0,40}#{6,}|#{6,}')
NUM_AHMAD = re.compile(r'(?:(?<=\s)|^)(?:[*•°]\s*' + DIG + r'{2,6}\s*-|' + DIG + r'{2,6}/\s*' + DIG + r'+\s*-)')
NUM_OTHER = re.compile(r'(?:(?<=\s)|^)(?:[*•°]\s*' + DIG + r'{1,6}\s*-|' + DIG + r'{2,6}/\s*' + DIG + r'+\s*-'
                       r'|،\s*-?' + DIG + r'{2,5}\s*-\s*حدثنا|-' + DIG + r'{2,5}\s*-\s*حدثنا|' + DIG + r'{2,5}\s*م\s*-\s*حدثنا)')
BLOCK_END = re.compile(r'\n[ \t]*\n[ \t]*\n[ \t]*\n')
CHAPTER = re.compile(DIG + r'+\s*-\s*باب\s')
REF = re.compile(r'\[' + DIG + r'+\s*:\s*' + DIG + r'+\]')
GAP4 = re.compile(r'(?:\n[ \t]*){4,}')
G8 = re.compile(r'(?:\n[ \t]*){8,}')
IH_PARA = re.compile(r'\n\s*\n\s*(?:عَنْ|عن)\s')
HARAKAT = re.compile('[ً-ْٰ]')
PROPHET = re.compile(r'النبي|رسول الله|نبي الله|ﷺ')
DOTS = re.compile(r'\.(?:\s*\.){2,}\s*$')


def ends_with_period(pre):
    """The text ends a sentence with «.»; a dotted page-break line («. . . .») does not (Ibn Ḥibbān 2349:
    «عن ضمضم بن جوس، / . . . .» and then the chain's own «عن أبي هريرة»)."""
    t = pre.rstrip()
    return t.endswith('.') and not DOTS.search(t)
MIDSENT = re.compile(r'[\u0621-\u064a\u064b-\u0652،]\s*$')


def companion_of2(chains, surf):
    """cluster_stem11.companion_of, except that a chain whose terminal link is unbound gives no Companion
    unless its terminal surface is the Prophet (review 128, Q11 part 1)."""
    for i, b in enumerate(chains):
        bb = [x for x in b if x is not None]
        if not bb:
            continue
        if b[-1] is None:
            s = surf[i] if surf and i < len(surf) and len(surf[i]) == len(b) else None
            if not s or not PROPHET.search(cs.fus.norm(s[-1] or '')):
                return None
        return bb[-1]
    return None


def ih_para_at(body):
    """Offset of the first blank line + «عن» after text that already holds the Prophet's mention or ends
    with «.» (Ibn Ḥibbān), or None."""
    for m in IH_PARA.finditer(body):
        pre = body[:m.start()]
        if not pre.strip():
            continue
        flat = HARAKAT.sub('', pre)
        if 'ﷺ' in pre or 'صلى الله عليه وسلم' in flat or ends_with_period(pre):
            return m.start()
    return None


def precut(book, body):
    """Return (body with foreign text removed, [cut names], [(name, kept_before, removed)])."""
    cuts, ctx = [], []
    vols = list(VOLUME.finditer(body))
    if vols:
        keep, last = [], 0
        for a, b in zip(vols[0::2], vols[1::2]):
            ctx.append(('volume', body[max(0, a.start() - 140):a.start()], body[a.start():min(b.end(), a.start() + 220)]))
            keep.append(body[last:a.start()]); last = b.end()
            cuts.append('volume')
        if len(vols) % 2:
            a = vols[-1]
            ctx.append(('volume_end', body[max(0, a.start() - 140):a.start()], body[a.start():a.start() + 220]))
            keep.append(body[last:a.start()]); last = len(body)
            cuts.append('volume_end')
        keep.append(body[last:])
        body = '\n'.join(keep)
    if book == 'ibn_hibban':
        pos = 0
        while True:
            g = GAP4.search(body, pos)
            if not g:
                break
            h = GAP4.search(body, g.end())
            if h and MIDSENT.search(body[max(0, g.start() - 8):g.start()]) and REF.search(body, g.end(), h.start()):
                ctx.append(('ih_block', body[max(0, g.start() - 140):g.start()], body[g.end():min(h.start(), g.end() + 220)]))
                body = body[:g.start()] + ' ' + body[h.end():]
                cuts.append('ih_block')
                pos = g.start() + 1
            else:
                pos = g.end()
    if book == 'ahmad':
        pos = 0
        while True:
            m = NUM_AHMAD.search(body, pos)
            if not m:
                break
            prev = None
            for g in G8.finditer(body, 0, m.start()):
                prev = g
            bstart = prev.start() if prev else m.start()
            if bstart == 0:
                pos = m.end()
                continue
            nxt = G8.search(body, m.end())
            if nxt and not ends_with_period(body[:bstart]):
                ctx.append(('numbered_block', body[max(0, bstart - 140):bstart], body[bstart:min(nxt.start(), bstart + 220)]))
                body = body[:bstart] + body[nxt.start():]
                cuts.append('numbered_block')
                pos = bstart + 1
            else:
                ctx.append(('numbered', body[max(0, bstart - 140):bstart], body[bstart:bstart + 220]))
                body = body[:bstart]
                cuts.append('numbered')
                break
    end, which = len(body), None
    for name, rx, books in (('numbered', NUM_OTHER, 'not_ahmad'),
                            ('chapter', CHAPTER, None), ('ref_end', REF, ('ibn_hibban',))):
        if books == 'not_ahmad' and book == 'ahmad':
            continue
        if isinstance(books, tuple) and book not in books:
            continue
        for m in rx.finditer(body):
            at = m.start()
            if at == 0:
                continue   # a marker at the very start is not a tail
            if at < end:
                end, which = at, name
            break
    if book == 'ibn_hibban':
        at = ih_para_at(body)
        if at is not None and at < end:
            end, which = at, 'ih_para'
    if which:
        ctx.append((which, body[max(0, end - 140):end], body[end:end + 220]))
        cuts.append(which)
        body = body[:end]
    return body, cuts, ctx


EXTRA = [
    ('muslim_bab', ('muslim',), re.compile(r'(?<=[.:»"\n])\s*باب\s')),
    ('editor', None, re.compile(r'ستاتي احصائيه|احصائيه الاحاديث|علق الالباني|علق الاعظمي')),
    ('heading_dhikr', ('ibn_hibban',), re.compile(
        r'(?<=[\s.\]»"])ذكر (?:(?:ال)?(?:اباحه|استحباب|امر)\b|ايجاب|تفضل|جواز|تحريم|الاي)')),
    ('bukhari_apparatus', ('bukhari',), re.compile(
        r'اليونيني|كشميهني|المستملي|الحموي|الفربري|ابو ذر الهروي|روايه ابي ذر')),
]


def clean2(book, m):
    """b0_sigs.clean with the «[n: n]» fix (finding 1) and the EXTRA cuts."""
    if book == 'ibn_hibban':
        m = REF.sub(' ', m)
    m, cuts = v1.clean(book, m)
    end, which = len(m), None
    for name, books, rx in EXTRA:
        if books is not None and book not in books:
            continue
        for x in rx.finditer(m):
            if x.start() == 0 and name == 'heading_dhikr':
                continue
            if x.start() < end:
                end, which = x.start(), name
            break
    if which:
        cuts.append(which)
        m = m[:end].strip(' ،.')
    return m, cuts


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
    units, allctx = [], defaultdict(list)

    def add(book, num, pos, u, body, surf):
        chains = u.get('bound_chains') or []
        b2, pcuts, ctx = precut(book, body) if body else ('', [], [])
        for name, kept, removed in ctx:
            allctx[name].append((book, num, kept, removed))
        m_orig = cs.matn_of_v2(body) if body else ''
        # a cut body ends where the cut fell: « .» stops CHAIN_RE's `$` lookahead from reading the last
        # «يحدث / سمعت …» of the kept text as a chain link that runs to the end (Bukhārī 1969, Ibn Ḥibbān 2242)
        m0 = (cs.matn_of_v2(b2 + ' .') if pcuts else m_orig) if b2 else ''
        m, cuts = clean2(book, m0)
        sig = cs._sig_for(body, chains, m) if body else set()
        sig0 = cs._sig_for(body, chains, m_orig) if body else set()
        units.append({'book': book, 'num': num, 'pos': pos, 'companion': companion_of2(chains, surf),
                      'companion_v1': cs.companion_of(chains), 'sig': sig,
                      'matn': m, 'chains': chains, 'cut': pcuts + cuts, 'removed': len(sig0 - sig),
                      'jumped': bool(pcuts) and m0[:60] != m_orig[:60]})   # the matn now starts elsewhere
    for book in cs.fus.BOOKS:
        fu = fused6['units'][book]
        for pos, (u, body) in enumerate(zip(fu, cs.six_bodies(book, fu))):
            add(book, u['num'], pos, u, body, cs.fus12.extract_all_chains(body) if body else [])
    for pos, u in enumerate(fusedA['units']['ahmad']):
        if u.get('continuation'): continue
        bodyA = rawA.get(u['num'], '')
        add('ahmad', u['num'], pos, u, bodyA, cs.fus12.extract_all_chains(bodyA) if bodyA else [])
    for book in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
        raw = {}
        for l in open(f'item6_units_{book}_prod.jsonl', encoding='utf-8'):
            u0 = json.loads(l); raw[u0['seq']] = u0
        for pos, u in enumerate(fusedN['units'][book]):
            r = raw.get(u['seq']) or {}
            add(book, str(u['seq']), pos, u, '' if u.get('sludge') else r.get('body', ''), r.get('chains') or [])
    # ihala inheritance, as b0_sigs.py (cluster_stem11's rule on the cut matn)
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
        stats[u['book']]['matn_start_moved'] += u['jumped']
        stats[u['book']]['eligible_sig6'] += len(u['sig']) >= 6
        if u['companion'] is None and u['companion_v1'] is not None:
            stats[u['book']]['companion_dropped'] += 1
            v = u['companion_v1']
            stats[u['book']]['companion_dropped_flagged_sig6'] += (
                v < len(rows) and bool(rows[v].get('is_sahabi')) and len(u['sig']) >= 6)
    print('units', len(units), '| ihala inherited', inh, '| unresolved', unres)
    for b, c in stats.items():
        print(b, dict(c))
    with open('b0_units_v2.jsonl', 'w', encoding='utf-8', newline='\n') as f:
        for u in units:
            f.write(json.dumps({'book': u['book'], 'num': u['num'], 'pos': u['pos'], 'companion': u['companion'],
                                'sig': sorted(u['sig']), 'matn': u['matn'], 'inherited_from': u.get('inherited_from'),
                                'stub_unresolved': bool(u.get('stub_unresolved')), 'cut': u['cut']},
                               ensure_ascii=False) + '\n')
    json.dump({b: dict(c) for b, c in stats.items()}, open('b0_sigs2_stats.json', 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, indent=1)
    rng = random.Random(1291)
    with open('b0_precut_ctx.txt', 'w', encoding='utf-8', newline='\n') as f:
        f.write('Body cuts made before matn_of_v2 (b0_sigs2.py): 8 per kind, seed 1291. "kept" is the 140 characters\n'
                'before the cut, "cut" the first 220 removed. Newlines are shown as " / ".\n')
        for name in ('volume', 'volume_end', 'numbered_block', 'numbered', 'ih_block', 'chapter', 'ref_end', 'ih_para'):
            xs = allctx[name]
            f.write(f'\n== {name}: {len(xs)} cuts\n')
            for book, num, kept, removed in sorted(rng.sample(xs, min(8, len(xs)))):
                f.write(f'\n[{name}] {book} {num}\n  kept ...{kept.replace(chr(10), " / ")}\n'
                        f'  cut  >>> {removed.replace(chr(10), " / ")}\n')


if __name__ == '__main__':
    main()
