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
            'الثانية عشرة': 12, 'الثانية عشر': 12}
TABAQA_RE = re.compile(r'من\s+(?:كبار\s+|صغار\s+|أواسط\s+)?(' + '|'.join(ORDINALS) + r')')
DEATH_T_RE = re.compile(r'(مات|توفي|قتل|استشهد)\s+(?:\S+\s+){0,2}?سنة\s+([^،.؛]{3,44})')
GRADE_ONSET = re.compile(r'\s+(ثقة|صدوق|ضعيف|متروك|مقبول|مستور|مجهول'
                         r'|لين الحديث|واهي|منكر الحديث|كذاب|صحابي|لا بأس به'
                         r'|سيئ الحفظ|متهم|وضاع|فاحش الغلط|لا يحتج به|لا يعرف'
                         r'|أحد الأئمة|إمام|حافظ|عابد|زاهد|فقيه)\b')
HDR = re.compile(r'(?:^|\n)\s*([٠-٩0-9]{3,4})\s*-\s*')
AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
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
    marks = [(m.start(), m.group(1).translate(AR2EN)) for m in HDR.finditer(full)]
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
            # Ibn Hajar's own convention (his introduction): the hundred is
            # ELLIPTICAL in Taqrib — tabaqat 1-2 die before 100, 3-8 after
            # 100, 9-12 after 200. 'سبع وستين' on a tabaqa-8 narrator = 167.
            if death is not None and death < 100 and tab:
                death += 0 if tab <= 2 else (100 if tab <= 8 else 200)
        entries.append({'no': no, 'name': name, 'tabaqa': tab, 'death': death,
                        'tadlis': 'مدلس' in text, 'grade_raw': grade})
    return entries

def name_tokens(name):
    toks = [w.strip(' ،:') for w in re.split(r'\s+', name or '')]
    out = set()
    for w in toks:
        if len(w) <= 1 or any(c.isdigit() for c in w):
            continue
        out.add('بن' if w == 'ابن' else w)  # Taqrib writes ابن, Tahdhib بن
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

CODES = {'خ', 'م', 'د', 'ت', 'س', 'ق', 'ع', 'خت', 'مق', 'تم', 'سي', 'قد', 'ل',
         'عس', 'ص', 'فق', 'ر', 'ز', 'مد', 'بخ', 'كد', 'كن', 'ف', 'ي'}
def title_name(title):
    toks = [w.strip(' :') for w in re.split(r'\s+', title or '')]
    while toks and (toks[0] in CODES or len(toks[0]) <= 1
                    or all(c.isdigit() or c in '٠١٢٣٤٥٦٧٨٩-' for c in toks[0])):
        toks.pop(0)
    return ' '.join(toks[:7])

def main():
    taq = parse_taqrib('taqrib_pages.jsonl')
    print(f'taqrib entries parsed: {len(taq)}; with tabaqa: '
          f'{sum(1 for t in taq if t["tabaqa"])}; with death: '
          f'{sum(1 for t in taq if t["death"])}')
    rows = [json.loads(l) for l in open('tahdhib_stage1_v09_raw.jsonl', encoding='utf-8')]
    # global fallback index: ism (first name token) -> taqrib indices
    from collections import defaultdict
    taq_cores = [core_tokens(t['name']) for t in taq]
    by_ism = defaultdict(list)
    for idx, t in enumerate(taq):
        toks = [w for w in re.split(r'\s+', t['name'] or '') if len(w) > 1]
        if toks:
            by_ism[toks[0].strip(' ،:')].append(idx)
    j = 0
    matched = filtered = 0
    out = open('tahdhib_stage1_v09.jsonl', 'w', encoding='utf-8')
    join_log = open('taqrib_join.jsonl', 'w', encoding='utf-8')
    for row in rows:
        tname = title_name(row.get('header', ''))
        ttoks = name_tokens(tname)
        best, best_i = 0.0, None
        for k in range(j, min(j + 60, len(taq))):
            sc = jaccard(ttoks, name_tokens(taq[k]['name']))
            if sc > best:
                best, best_i = sc, k
        tq = None
        if best >= 0.45 and best_i is not None:
            tq = taq[best_i]
            j = best_i  # monotonic: do not move past the match
        else:
            # global fallback over same-ism candidates, core-name Jaccard
            ism = tname.split()[0] if tname.split() else ''
            fb, fb_i = 0.0, None
            for k in by_ism.get(ism, []):
                sc = jaccard(core_tokens(tname), taq_cores[k])
                if sc > fb:
                    fb, fb_i = sc, k
            if fb >= 0.6 and fb_i is not None:
                tq = taq[fb_i]
                best = fb
        if tq is not None:
            matched += 1
            join_log.write(json.dumps({'entry': row['entry'], 'title': tname,
                                       'taqrib_no': tq['no'], 'taqrib_name': tq['name'],
                                       'score': round(best, 2)}, ensure_ascii=False) + '\n')
        row['taqrib'] = tq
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
        out.write(json.dumps(row, ensure_ascii=False) + '\n')
    out.close(); join_log.close()
    print(f'joined: {matched}/{len(rows)} tahdhib rows; death candidates filtered out: {filtered}')

if __name__ == '__main__':
    main()
