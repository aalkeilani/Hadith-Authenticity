#!/usr/bin/env python3
"""Join the Taqrib al-Tahdhib backbone onto the Tahdhib stage-1 output.

Taqrib supplies ONLY backbone fields (tabaqa, reference death, tadlis flag,
raw grade string). The grade is stored verbatim as a HELD-OUT BENCHMARK —
it is never used as model input (round-1/3 rule).

Join: both books are alphabetical, so a monotonic walk with name-token
Jaccard matching is robust. Death candidates from Tahdhib are then filtered
by tabaqa feasibility windows; rejected candidates are kept, with reasons.
"""
import json, re, sys
sys.path.insert(0, '.')
from extract9 import norm, parse_year

ORDINALS = {'الأولى': 1, 'الاولى': 1, 'الثانية': 2, 'الثالثة': 3, 'الرابعة': 4,
            'الخامسة': 5, 'السادسة': 6, 'السابعة': 7, 'الثامنة': 8, 'التاسعة': 9,
            'العاشرة': 10, 'الحادية عشرة': 11, 'الحادية عشر': 11,
            'الثانية عشرة': 12, 'الثانية عشر': 12,
            'الثانيه': 2, 'الثالثه': 3, 'الرابعه': 4, 'الخامسه': 5, 'السادسه': 6,
            'السابعه': 7, 'الثامنه': 8, 'التاسعه': 9, 'العاشره': 10,
            'الحادية عشره': 11, 'الثانية عشره': 12}
TABAQA_RE = re.compile(r'من\s+(?:رؤوس\s+|كبار\s+|صغار\s+|أواسط\s+)?(?:الطبقة\s+)?(' + '|'.join(sorted(ORDINALS, key=len, reverse=True)) + r')')
DEATH_T_RE = re.compile(r'(مات|توفي|قتل|استشهد)\s+(?:\S+\s+){0,2}?سنة\s+([^،.؛]{3,44})')
GRADE_ONSET = re.compile(r'\s+(ثقة|صدوق|ضعيف|متروك|مقبول|مستور|مجهول'
                         r'|لين الحديث|واهي|منكر الحديث|كذاب|صحابي|لا بأس به'
                         r'|سيئ الحفظ|متهم|وضاع|فاحش الغلط|لا يحتج به|لا يعرف'
                         r'|أحد الأئمة|إمام|حافظ|عابد|زاهد|فقيه)\b')
HDR = re.compile(r'(?:^|\n|\s)\[?([٠-٩0-9]{1,4})\s*-\s*')
AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
CODESET = {'خ': {'خ'}, 'م': {'م'}, 'د': {'د'}, 'ت': {'ت'}, 'س': {'س'},
           'ق': {'ق'}, 'خت': {'خ', 'ت'}, 'مق': {'م', 'ق'}, 'تم': {'ت', 'م'},
           'سي': {'س'}, 'قد': {'ق', 'د'}, 'ل': {'ل'}, 'عس': {'عس'},
           'ص': {'ص'}, 'فق': {'فق'}, 'ر': {'ر'}, 'ز': {'ز'}, 'مد': {'د'},
           'بخ': {'خ'}, 'كد': {'د'}, 'كن': {'س'}, 'ف': {'ف'},
           '٤': {'د', 'ت', 'س', 'ق'}, 'ع': {'خ', 'م', 'د', 'ت', 'س', 'ق'}}
WINDOWS = {1: (1, 115), 2: (50, 125), 3: (75, 145), 4: (95, 165), 5: (115, 185),
           6: (135, 205), 7: (155, 225), 8: (175, 245), 9: (195, 265),
           10: (215, 285), 11: (235, 305), 12: (255, 330)}

def parse_taqrib(path):
    pages = []
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if line:
            pages.append(json.loads(line))
    pages.sort(key=lambda p: p['sequence_num'])
    full = '\n'.join(norm(p.get('body', '')) for p in pages)
    marks = [(m.start(1), m.group(1).translate(AR2EN)) for m in HDR.finditer(full)]
    entries = []
    for i, (pos, no) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(full)
        text = full[pos:end]
        head = re.sub(r'\s+', ' ', text)[:500]
        body = re.sub(r'^[٠-٩0-9]+\s*-\s*', '', head).strip()
        # Taqrib prose uses spaces, not commas: the name runs until the
        # grade onset, the tabaqa clause, the death clause, or entry end.
        cuts = [len(body)]
        for rx in (GRADE_ONSET, TABAQA_RE, DEATH_T_RE):
            m = rx.search(body)
            if m:
                cuts.append(m.start())
        name = body[:min(cuts)].strip(' ،')
        name = re.sub(r'^[٠-٩0-9]+\s*[-–]\s*', '', name).strip()
        gm = GRADE_ONSET.search(body)
        grade = None
        if gm:
            gend = len(body)
            for rx in (TABAQA_RE, DEATH_T_RE):
                m2 = rx.search(body, gm.start())
                if m2:
                    gend = min(gend, m2.start())
            grade = body[gm.start():gend].strip(' ،')
        tab = None
        m = TABAQA_RE.search(text)
        if m:
            tab = ORDINALS[m.group(1)]
        elif 'صحابي' in head or 'له صحبة' in head:
            tab = 1
        death = None
        m = DEATH_T_RE.search(text)
        if m:
            death = parse_year(m.group(2))
            if isinstance(death, list):
                death = death[0]
            # Elliptical year: choose the century C in {0,100,200,300}
            # minimizing distance to the tabaqa death WINDOW. A fixed
            # tabaqa->century map fails on straddling tabaqat (3, 6, 9):
            # a tabaqa-3 'خمس وتسعين' is 95 AH, not 195.
            if death is not None and death < 100 and tab and 'دون المائة' not in m.group(0) and 'قبل المائة' not in m.group(0):
                # Ibn Hajar's stated rule (Taqrib introduction; Gemini round
                # 99 part 2a): tabaqa 1-2 before 100, 3-8 after 100,
                # 9-12 after 200. Replaces the window-nearest heuristic.
                if tab <= 2:
                    pass
                elif tab <= 8:
                    death += 100
                else:
                    death += 200
        tail = re.sub(r'\s+', ' ', text)[-70:]
        codes = set()
        for w in re.split(r'\s+', tail):
            w = w.strip(' ،.')
            if w in CODESET:
                codes |= CODESET[w]
        entries.append({'no': no, 'name': name, 'tabaqa': tab, 'death': death,
                        'tadlis': 'مدلس' in text, 'grade_raw': grade,
                        'codes': sorted(codes)})
    return entries

def name_tokens(name):
    toks = [w.strip(' ،:') for w in re.split(r'\s+', name or '')]
    out = set()
    for w in toks:
        if len(w) <= 1 or any(c.isdigit() for c in w):
            continue
        w = 'بن' if w == 'ابن' else w  # Taqrib writes ابن, Tahdhib بن
        w = {'أبي': 'أبو', 'أبا': 'أبو'}.get(w, w)  # kunya case inflections
        out.add(w)
    return out

def core_tokens(name, n=6):
    toks = [w.strip(' ،:') for w in re.split(r'\s+', name or '')]
    toks = [('بن' if w == 'ابن' else w) for w in toks
            if len(w) > 1 and not any(c.isdigit() for c in w)]
    return set(toks[:n])

def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)

def containment(taq_tokens, tah_tokens):
    if not taq_tokens or not tah_tokens:
        return 0.0
    inter = len(taq_tokens & tah_tokens)
    if inter < 3:
        return 0.0
    return inter / len(taq_tokens)

def name_score(taq_tokens, tah_tokens):
    # accept-scale score: whichever metric clears its own bar wins
    j = jaccard(taq_tokens, tah_tokens)
    c = containment(taq_tokens, tah_tokens)
    return max(j / 0.45, c / 0.7)  # >= 1.0 means accepted

CODES = {'خ', 'م', 'د', 'ت', 'س', 'ق', 'ع', 'خت', 'مق', 'تم', 'سي', 'قد', 'ل',
         'عس', 'ص', 'فق', 'ر', 'ز', 'مد', 'بخ', 'كد', 'كن', 'ف', 'ي'}
def title_name(title):
    toks = [w.strip(' :') for w in re.split(r'\s+', title or '')]
    while toks and (toks[0] in CODES or len(toks[0]) <= 1
                    or all(c.isdigit() or c in '٠١٢٣٤٥٦٧٨٩-' for c in toks[0])):
        toks.pop(0)
    return ' '.join(toks)

def main():
    taq = parse_taqrib('taqrib_pages.jsonl')
    print(f'taqrib entries parsed: {len(taq)}; with tabaqa: '
          f'{sum(1 for t in taq if t["tabaqa"])}; with death: '
          f'{sum(1 for t in taq if t["death"])}')
    rows = [json.loads(l) for l in open('tahdhib_stage1_v11_raw.jsonl', encoding='utf-8')]
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location('e11', 'extract11.py')
    _e11 = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_e11)
    openings = {}
    for _no, _t, _text, _fn, _xr in _e11.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl'):
        openings[str(_no)] = _text.split('روى عن')[0][:700]
    toc_titles = {}
    for l in open('tahdhib_toc.jsonl', encoding='utf-8'):
        d = json.loads(l)
        mm = re.match(r'^\s*([0-9٠-٩]+)\s*-', d['title_text'])
        if mm:
            toc_titles[mm.group(1).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))] = d['title_text']
    from collections import defaultdict
    taq_cores = [core_tokens(t['name']) for t in taq]
    by_ism = defaultdict(list)
    for idx, t in enumerate(taq):
        toks = [w for w in re.split(r'\s+', t['name'] or '') if len(w) > 1]
        if toks:
            by_ism[toks[0].strip(' ،:')].append(idx)
    # blocked index: (ism first letter, usage-code set) -> taqrib indices
    blocks = defaultdict(list)
    for idx, t in enumerate(taq):
        ism = (t['name'].split() or [''])[0]
        blocks[(ism[:1], frozenset(t['codes']))].append(idx)
    def header_codes(header):
        m = re.match(r'^[٠-٩0-9]+\s*-\s*([^:]{0,24}):', header or '')
        codes = set()
        if m:
            for w in re.split(r'\s+', m.group(1)):
                if w in CODESET:
                    codes |= CODESET[w]
        return codes
    j = 0
    matched = filtered = 0
    out = open('tahdhib_stage1_v13j.jsonl', 'w', encoding='utf-8')
    join_log = open('taqrib_join.jsonl', 'w', encoding='utf-8')
    used = set()
    results = []
    method_counts = defaultdict(int)
    for row in rows:
        tname = title_name(toc_titles.get(str(row['entry'])) or row.get('header', ''))
        ttoks = name_tokens(tname) | name_tokens(openings.get(str(row['entry']), ''))
        tq, best, method = None, 0.0, None
        hcodes = header_codes(row.get('header', ''))
        ism = (tname.split() or [''])[0]
        # primary: blocked by (first letter, usage-code set)
        cand = list(blocks.get((ism[:1], frozenset(hcodes)), []))
        if not cand:
            cand = [k for key, v in blocks.items()
                    if key[0] == ism[:1] and key[1] & hcodes for k in v]
        for k in cand:
            if k in used:
                continue
            sc = name_score(name_tokens(taq[k]['name']), ttoks)
            if sc > best:
                best, tq, method = sc, taq[k], 'blocked'
        if best < 1.0:
            tq, method = None, None
            # monotonic window fallback
            mk = None
            for k in range(j, min(j + 60, len(taq))):
                if k in used:
                    continue
                sc = name_score(name_tokens(taq[k]['name']), ttoks)
                if sc > best:
                    best, tq, method, mk = sc, taq[k], 'monotonic', k
            if best >= 1.0 and mk is not None:
                j = mk
            else:
                tq, method = None, None
                fb, fb_tq = 0.0, None
                for k in by_ism.get(ism, []):
                    if k in used:
                        continue
                    sc = name_score(taq_cores[k], core_tokens(tname))
                    if sc > fb:
                        fb, fb_tq = sc, taq[k]
                if fb >= 1.0:
                    best, tq, method = fb, fb_tq, 'global'
        if tq is not None:
            used.add(taq.index(tq))
            method_counts[method] += 1
            matched += 1
            join_log.write(json.dumps({'entry': row['entry'], 'title': tname,
                                       'taqrib_no': tq['no'], 'taqrib_name': tq['name'],
                                       'method': method,
                                       'score': round(best, 2)}, ensure_ascii=False) + '\n')
        row['taqrib'] = tq
        if tq and tq.get('tabaqa') == 1:
            row['is_sahabi'] = True
        # tabaqa feasibility filter on death candidates
        if tq and tq['tabaqa'] and row.get('death_candidates'):
            lo, hi = WINDOWS[tq['tabaqa']]
            lo, hi = lo - 20, hi + 20
            kept, rejected = [], []
            for c in row['death_candidates']:
                v = c['value']
                vlo, vhi = (v if isinstance(v, list) else [v, v])
                if vhi < lo or vlo > hi:
                    rejected.append({**c, 'reason': f'outside tabaqa {tq["tabaqa"]} window'})
                    filtered += 1
                else:
                    kept.append(c)
            row['death_candidates'] = kept
            row['death_rejected'] = rejected
            if kept:
                pts = []
                for c in kept:
                    pts.extend(c['value'] if isinstance(c['value'], list) else [c['value']])
                row['death'] = [min(pts), max(pts)] if min(pts) != max(pts) else pts[0]
            else:
                row['death'] = None
        results.append({'row': row, 'ttoks': ttoks, 'hcodes': hcodes, 'tname': tname})
    # ---- anchor sandwich pass: unjoined rows between monotonic pins search
    # only the taqrib entries strictly between their neighbours' anchors.
    anchors = [(i, taq.index(r['row']['taqrib'])) for i, r in enumerate(results)
               if r['row'].get('taqrib')]
    for i, r in enumerate(results):
        if r['row'].get('taqrib'):
            continue
        prev_a = max([a for a in anchors if a[0] < i], default=None)
        next_a = min([a for a in anchors if a[0] > i], default=None)
        if prev_a is None or next_a is None:
            continue
        lo_t, hi_t = prev_a[1] + 1, next_a[1] - 1
        if hi_t - lo_t > 8:
            continue
        best_k, best_sc = None, 0.0
        for k in range(lo_t, hi_t + 1):
            if k in used:
                continue
            sc = name_score(name_tokens(taq[k]['name']), r['ttoks'])
            codematch = len(r['hcodes'] & set(taq[k]['codes'])) >= 1 if r['hcodes'] else False
            first_eq = (r['tname'].split()[:1] == taq[k]['name'].split()[:1])
            if (sc >= 0.75) or (codematch and (sc >= 0.45 or first_eq)):
                if sc > best_sc:
                    best_k, best_sc = k, sc
        if best_k is not None:
            tq = taq[best_k]
            used.add(best_k); method_counts['sandwich'] += 1; matched += 1
            r['row']['taqrib'] = tq
            if tq.get('tabaqa') == 1:
                r['row']['is_sahabi'] = True
            if tq['tabaqa'] and r['row'].get('death_candidates'):
                lo, hi = WINDOWS[tq['tabaqa']]
                lo, hi = lo - 20, hi + 20
                kept, rejected = [], []
                for c in r['row']['death_candidates']:
                    v = c['value']
                    vlo, vhi = (v if isinstance(v, list) else [v, v])
                    if vhi < lo or vlo > hi:
                        rejected.append({**c, 'reason': f'outside tabaqa {tq["tabaqa"]} window'})
                        filtered += 1
                    else:
                        kept.append(c)
                r['row']['death_candidates'] = kept
                r['row']['death_rejected'] = rejected
                if kept:
                    pts = []
                    for c in kept:
                        pts.extend(c['value'] if isinstance(c['value'], list) else [c['value']])
                    r['row']['death'] = [min(pts), max(pts)] if min(pts) != max(pts) else pts[0]
                else:
                    r['row']['death'] = None
            join_log.write(json.dumps({'entry': r['row']['entry'], 'title': r['tname'],
                                       'taqrib_no': tq['no'], 'taqrib_name': tq['name'],
                                       'method': 'sandwich',
                                       'score': round(best_sc, 2)}, ensure_ascii=False) + '\n')
    for r in results:
        out.write(json.dumps(r['row'], ensure_ascii=False) + '\n')
    out.close(); join_log.close()
    print(f'joined: {matched}/{len(rows)} tahdhib rows; death candidates filtered out: {filtered}')
    print('join methods:', dict(method_counts))

if __name__ == '__main__':
    main()
