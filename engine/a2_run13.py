"""a2_run13 (decision 139): a2_run12 on fusion_v49e22, where every man has his own rating. Method unchanged.
Writes a2_labels_v13.jsonl and a2_stats_v13.json. a2_run12 header:

a2_run12 (decision 138): a2_run11 on fusion_v49e21, whose reader knows more second routes and more ways of introducing a man. Method unchanged.
Writes a2_labels_v12.jsonl and a2_stats_v12.json. a2_run11 header:
a2_run11 (decision 137): a2_run10 on the Item-6 chains of decision 137. Method unchanged.
Reads item6_books_fused_v11.json. Writes a2_labels_v11.jsonl and a2_stats_v11.json. a2_run10 header:

a2_run10 (decision 136): a2_run9 on the Item-6 chains of decision 136. Method unchanged. Reads item6_books_fused_v10.json. Writes a2_labels_v10.jsonl and a2_stats_v10.json. a2_run9 header:

a2_run9 (decision 135): a2_run8 on fusion_v49e20, which skips fewer narrators and keeps the last one of «أن عائشة قالت». The texts of the Muwatta, Darimi and
Ibn Khuzayma are those without chapter headings (decision 134). Method unchanged. Writes a2_labels_v9.jsonl and a2_stats_v9.json. a2_run8 header:

a2_run8 (decision 133): a2_run7 on fusion_v49e19, which reads Muslim's records one by one and attaches those without a number of
their own to the unit with their serial. Method unchanged; the text of a Muslim unit is its own record, its chains
include the attached ones. Writes a2_labels_v8.jsonl and a2_stats_v8.json.
a2_run7 header:

a2_run7 (decision 132): a2_run6 with Ibn Hibban's units from his text in page order (engine/page_order_hibban.py). Method unchanged.
Reads item6_books_fused_v9.json. Writes a2_labels_v7.jsonl and a2_stats_v7.json.
a2_run6 header:

a2_run6 (decisions 130, 131): a2_run5 on fusion_v49e18, which reads «زيد، هو: ابن أسلم» as one man, and on the source texts in page
order. Method unchanged. Reads the outputs of fusion_v49e18, musnad_fusion14 and item6_fusion8. Writes a2_labels_v6.jsonl and a2_stats_v6.json.
a2_run5 header:

a2_run5 (decision 129): a2_run4 on fusion_v49e17, i.e. with the names of decision 129 (a man headed «ليث» is also read as «الليث», and names cut at 120
characters get their nisba and kunya back from header_names_v2.jsonl, a new input).
Method unchanged. Classifier unchanged (a2_classify3). Reads six_books_fused_v67, musnad_ahmad_scored_v10,
item6_books_fused_v7. Writes a2_labels_v5.jsonl and a2_stats_v5.json.
a2_run4 header:

a2_run4 (decision 127): a2_run3 on the e16 outputs (six_books_fused_v66.json, musnad_ahmad_scored_v9.json,
item6_books_fused_v6.json) through fusion_v49e16 and musnad_fusion12 (the tie rescue of decision 127 (a candidate cut by the ten-best prune re-enters the DP when the graph
links it to a kept candidate of a neighbouring mention and its name score equals the best kept one, so
the prune cut it on the degree term alone: «عن أبي وائل، عن عبد الله» binds Ibn Masʿūd, no longer Ibn
ʿUmar)). Classifier unchanged
(a2_classify3). Env A2_CLASSIFIER, A2_OUT, A2_STATS (defaults a2_classify3.py, a2_labels_v4.jsonl,
a2_stats_v4.json). Writes a2_labels_v4.jsonl and a2_stats_v4.json. a2_run3 header:

a2_run3 (decision 126): a2_run2 with a2_classify3, reading the e15 outputs
(six_books_fused_v65.json, musnad_ahmad_scored_v8.json, item6_books_fused_v5.json; their own names, review
124b nit 1) through fusion_v49e15 and musnad_fusion11 (decision 126: the binder's Companion-identity rules
change bindings, so terminals and labels move with them), with a2_classify3 (the ḥukman guard of patches 21 / 21b on
«على عهد النبي» also covers «من السنة» and «أمرنا / نهينا»). Classifier and outputs can be set by environment:
A2_CLASSIFIER, A2_OUT, A2_STATS (defaults a2_classify3.py, a2_labels_v3.jsonl, a2_stats_v3.json). Writes
a2_labels_v3.jsonl and a2_stats_v3.json. a2_run2 header:

a2_run2 (ruling 123): a2_run on the e13 chains (fusion_v49e13, musnad_fusion9, item6_fusion3 outputs:
six_books_fused_v63.json, musnad_ahmad_scored_v6.json, item6_books_fused_v3.json). Writes a2_labels_v2.jsonl
and a2_stats_v2.json; nothing else changes. The e13 load_units strips «⦗…⦘» (finding 9a), so the
Six-Book text the classifier reads is the text e13 scored. a2_run header:

a2_run (decision 122 run-order step 6): A2 terminal stratification over the 11 books, on the
e12 chains of the rescore outputs. The label is a column written beside the score, never into it.

For every unit with a bound chain it builds the classifier record of a2_classify2 and writes
{corpus, book, pos, num, seq, scored, label, evidence}:
- bound_chains: the fused output's bound chains (collector-first).
- terminals: per chain, the last uid with its row's taqrib tabaqa, med_death, Companion flag and
  header name (for the father check of «عن أبيه»), and the tabaqa of the narrator before it
  (student_tabaqa, student_death: the chronology checks of a MURSAL). A last link that is the
  Prophet himself («أبا القاسم ﷺ») is dropped.
  The flag is passed only when true (ksc is_sahabi); otherwise tabaqa / death decide.
  Taqrib grades are never read.
- text and surface_chains: Six Books, the unit body that run_book scored (text order replayed with
  fusion_v49e12's load_units + extract_all_chains, num and n_chains asserted) and its extracted
  mentions; Musnad, musnad_fusion8's normalised body and mentions; Item-6, the parser body and
  chains. The fused bound chains are deduplicated, so the surface chains align with them only when
  n_chains equals the number of bound chains (99 % of Six-Book units). Otherwise only the first
  chain is classified, because the first bound chain always belongs to the first extracted one.
- balagha and an_subject: Item-6 parser fields; none for the Six Books and the Musnad.
- Companion name forms for the classifier's conflict checks come from the data only
  (companion_names): ksc is_sahabi headers and the binder's own majority binding per surface.
Inputs (cwd): six_books_fused_v62.json, musnad_ahmad_scored_v5.json, musnad_units.jsonl,
item6_books_fused_v2.json, item6_units_<book>_prod.jsonl, tahdhib_merged_v49ks.jsonl (ksc),
fusion_v49e12.py with its stack and book texts, musnad_fusion8.py, a2_classify2.py.
Outputs: a2_labels_v1.jsonl, a2_stats_v1.json. Usage: a2_run.py [--dev a2_dev_truth.json]
(--dev classifies only the dev units and scores them against the truth file).
"""
import json, sys, os, importlib.util
from collections import Counter, defaultdict
ARGS = sys.argv[1:]
sys.argv = ['x']
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m
fus = _load('fus', 'fusion_v49e22.py')
mf8 = _load('mf8', 'musnad_fusion17.py')
a2 = _load('a2', os.environ.get('A2_CLASSIFIER', 'a2_classify3.py'))

rows = fus.rows


def header_name(r):
    """The name part of a row's header, normalised for matching («بلال بن رباح القرشي …»)."""
    import re
    h = a2.norm(r.get('header') or '')
    h = re.sub(r'^[\s\d\u0660-\u0669]+-\s*', '', h)
    h = re.sub(r'^[^:]{0,30}:\s*-?\s*', '', h)
    return ' '.join(x.strip('.') for x in re.split(r'[،,(]', h)[0].split())


def term_info(uid):
    if uid is None or uid >= len(rows):
        return None
    r = rows[uid]
    tq = r.get('taqrib') or {}
    tab = tq.get('tabaqa')
    try:
        tab = int(tab) if tab is not None else None
    except (TypeError, ValueError):
        tab = None
    md = r.get('med_death')
    return {'uid': uid, 'tabaqa': tab, 'med_death': md, 'companion': True if r.get('is_sahabi') else None,
            'name': header_name(r)}

PROPHET_TAIL = ('ابا القاسم', 'ابو القاسم', 'ابي القاسم', 'رسول الله', 'النبي')


def record(book, u, text, surface, extra=None):
    bc = [c for c in (u.get('bound_chains') or [])]
    if not bc:
        return None
    if surface is None or len(surface) != len(bc):
        bc, surface = bc[:1], (surface or [[]])[:1]
    # a chain whose last «narrator» is the Prophet («… عن أبي هريرة سمع أبا القاسم ﷺ»): drop that link,
    # so the Companion before it is the terminal and the text names the Prophet
    surface = [list(s) for s in surface]; bc = [list(c) for c in bc]
    for s, c in zip(surface, bc):
        if len(s) > 1 and len(c) > 1 and (a2.norm(s[-1]).startswith(PROPHET_TAIL) or (
                a2.norm(s[-1]) == 'محمد' and a2.is_companion_name(a2.norm(s[-2]), kunya=True))):
            s.pop(); c.pop()             # also Hammām's «عن أبي هريرة عن محمد رسول الله ﷺ»
    terms = []
    for c in bc:
        ti = term_info(c[-1] if c else None)
        if ti is not None:
            si = term_info(c[-2]) if len(c) > 1 else None
            ti['student_tabaqa'] = si['tabaqa'] if si else None
            ti['student_death'] = si['med_death'] if si else None
        terms.append(ti)
    rec = {'book': book, 'bound_chains': bc, 'terminals': terms,
           'text': text, 'surface_chains': surface, 'an_subject': None, 'balagha': False}
    if extra:
        rec.update(extra)
    return rec

def six_records():
    f6 = json.load(open('six_books_fused_v72.json', encoding='utf-8'))
    for book in fus.BOOKS:
        fu = f6['units'][book]
        sel = fus.fused_units(book, fu)
        for pos, ((num, body, ch), u) in enumerate(zip(sel, fu)):
            assert num == u['num'] and len(ch) == u['n_chains'], (book, num)
            yield 'six', book, pos, u, record(book, u, fus.norm(body), ch)

def musnad_records():
    fa = json.load(open('musnad_ahmad_scored_v14.json', encoding='utf-8'))
    raw, seen = {}, {}
    for l in open('musnad_units.jsonl', encoding='utf-8'):
        x = json.loads(l)
        seen[x['num']] = seen.get(x['num'], 0) + 1
        raw[str(x['num']) if seen[x['num']] == 1 else f"{x['num']}#{seen[x['num']]}"] = x
    for pos, u in enumerate(fa['units']['ahmad']):
        if u.get('continuation') or not u.get('bound_chains'):
            continue
        body, _stratum = mf8.normalize_unit(raw[u['num']]['body'][:3000])
        ch = fus.extract_all_chains(body)
        yield 'ahmad', 'ahmad', pos, u, record('ahmad', u, fus.norm(body), ch)

def item6_records(only=None):
    fN = json.load(open('item6_books_fused_v13.json', encoding='utf-8'))
    for book in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
        units = {}
        for l in open(f'item6_units_{book}_prod.jsonl', encoding='utf-8'):
            x = json.loads(l); units[x['seq']] = x
        for pos, u in enumerate(fN['units'][book]):
            if only is not None and (book, u['seq']) not in only:
                continue
            x = units.get(u['seq'])
            if x is None or not u.get('bound_chains'):
                continue
            yield 'item6', book, pos, u, record(book, u, x.get('body') or '', x.get('chains') or [],
                                                {'balagha': bool(x.get('balagha')), 'an_subject': x.get('an_subject'),
                                                 'seq': x['seq'], 'num': x.get('num')})

def companion_names(recs):
    """Companion name forms for a2_classify2.set_companion_names, from the data only (no labels):
    «ism b. father» (and five-token forms) of ksc rows with is_sahabi; terminal surfaces bound to a
    Companion in more than half of >= 3 occurrences across the 11 books; and, separately, the
    «Abu / Umm X» kunyas that open an is_sahabi header."""
    import re
    names, kunyas = set(), set()
    for r in rows:
        if not r.get('is_sahabi'):
            continue
        w = header_name(r).split()
        if len(w) >= 3 and w[1] in ('بن', 'بنت'):
            names.add(' '.join(w[:3]))
            if len(w) >= 5 and w[3] in ('بن', 'بنت'):
                names.add(' '.join(w[:5]))
        if len(w) >= 2 and w[0] in ('ابو', 'ام'):
            kunyas.add(' '.join(w[:2]))
    cnt = defaultdict(lambda: [0, 0])
    for rec in recs:
        for sc, t in zip(rec['surface_chains'], rec['terminals']):
            if sc and t is not None:
                s = a2.comp_key(a2.norm(sc[-1]))
                cnt[s][0] += 1; cnt[s][1] += bool(t.get('companion'))
    stop = a2.ZONE_KIN | a2.KIN_TERMS | a2.MUBHAM_HEADS
    stop = stop | {x + 'ا' for x in stop}   # accusatives: «رجلا», «نفرا»
    for s, (n, c) in cnt.items():
        if n >= 3 and c * 2 > n and s not in stop and len(s) >= 3 and 'النبي' not in s and 'رسول' not in s:
            names.add(s)
    return names, kunyas - names


def all_records():
    out = []
    for gen in (six_records(), musnad_records(), item6_records()):
        for corpus, book, pos, u, rec in gen:
            if rec is not None:
                out.append((corpus, book, pos, u, rec))
    return out


def main():
    recs = all_records()
    names, kunyas = companion_names([r[4] for r in recs])
    a2.set_companion_names(names, kunyas)
    print('companion names (data):', len(names), '| kunyas:', len(kunyas), flush=True)
    if ARGS[:1] == ['--dev']:
        truth = json.load(open(ARGS[1], encoding='utf-8'))
        want = {(k.split('|')[0], int(k.split('|')[1])) for k in truth}
        hit = Counter(); rows_out = []
        for corpus, book, pos, u, rec in [r for r in recs if r[0] == 'item6' and (r[1], r[3].get('seq')) in want]:
            r = a2.classify(rec)
            t = truth[f"{book}|{u['seq']}"]
            ok = r['label'] == t
            hit['exact'] += ok; hit['n'] += 1
            if r['label'] != 'UNRESOLVED':
                hit['decided'] += 1; hit['decided_ok'] += ok
            rows_out.append(f"{book}|{u['seq']}\t{t}\t{r['label']}\t{'OK' if ok else 'XX'}\t{'; '.join(r['evidence'].get('reasons') or [])[:160]}")
        print('\n'.join(sorted(rows_out)))
        print(dict(hit))
        return
    out = open(os.environ.get('A2_OUT', 'a2_labels_v13.jsonl'), 'w', encoding='utf-8')
    stats = defaultdict(Counter)
    raf = Counter(); huk = Counter()
    if True:
        for corpus, book, pos, u, rec in recs:
            r = a2.classify(rec)
            scored = u.get('fused') is not None
            stats[book][r['label']] += 1
            if scored:
                stats[book]['scored:' + r['label']] += 1
            ev = r['evidence']
            if ev.get('raf_formula'): raf[(book, r['label'])] += 1
            if ev.get('hukman_formula'): huk[(book, ev['hukman_formula'], r['label'])] += 1
            out.write(json.dumps({'corpus': corpus, 'book': book, 'pos': pos, 'num': u.get('num'),
                                  'seq': u.get('seq'), 'scored': scored, 'label': r['label'],
                                  'evidence': ev}, ensure_ascii=False) + '\n')
    out.close()
    st = {'companion_names_data': len(names), 'kunyas_data': len(kunyas),
          'labels': {b: dict(c) for b, c in stats.items()},
          'raf_formula': {f'{b}|{l}': n for (b, l), n in sorted(raf.items())},
          'hukman_formula': {f'{b}|{f}|{l}': n for (b, f, l), n in sorted(huk.items())}}
    json.dump(st, open(os.environ.get('A2_STATS', 'a2_stats_v13.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for b, c in stats.items():
        tot = sum(v for k, v in c.items() if not k.startswith('scored:'))
        print(b, tot, {k: v for k, v in sorted(c.items()) if not k.startswith('scored:')}, flush=True)
    print('raf formulas (explicit attribution):', sum(raf.values()), '| hukman formulas:', sum(huk.values()))
    print('DONE')

if __name__ == '__main__':
    main()
