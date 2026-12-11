#!/usr/bin/env python3
"""Death-candidate contamination census over v49e4s kept sets (diagnostic; proposal table only).

Usage: python3 census.py census_candidates.jsonl census_chunks.jsonl OUTDIR
Writes OUTDIR/census_candidates_classified.csv and OUTDIR/census_rows.csv.
Candidate classes (primary):
  BLEED            zone clause lies after another entry's numbered header in the member chunk
  NAMED_OTHER      clause names a person other than the subject between verb and year
                   sub: EVENT (قتل/استشهد X), COMPARISON (مات/توفي X)
  KIN              kinship word governs the clause (أبوه/ابنه/أخوه/جده...), speaker not the subject's child
  TS_NOTICE        clause sits inside the student list (after روى عنه, before any قال/ذكره)
  DUPLICATE        same clause text kept twice in the row (second and later copies)
  OWN              no foreign signal (zone: context checked; old: snippet only -> OWN_NOCTX)
  TAQRIB           sanitizer's synthetic Taqrib record
Artifact flag (orthogonal): AGE_SUM, ALT_SUM, REL_SUM, WORDFORM, OTHER_PARSE when the stored value
differs from a reference reading of the clause's first year phrase.
"""
import json, re, sys, os, csv, statistics, collections

A2E = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
DIAC = re.compile(r'[ً-ٰٟـ]')
def n(t):
    t = DIAC.sub('', t or '')
    return t.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ة', 'ه').replace('ى', 'ي')

# ---- reference year reader (first phrase only), same as round 1 ----
U = {'احدي': 1, 'واحده': 1, 'اثنتين': 2, 'ثنتين': 2, 'اثنين': 2, 'اثنتي': 2, 'ثنتي': 2, 'اثني': 2, 'اثنتا': 2,
     'ثلاث': 3, 'اربع': 4, 'خمس': 5, 'ست': 6, 'سبع': 7, 'ثمان': 8, 'ثماني': 8, 'تسع': 9}
T = {'عشرين': 20, 'ثلاثين': 30, 'اربعين': 40, 'خمسين': 50, 'ستين': 60, 'سبعين': 70, 'ثمانين': 80, 'تسعين': 90}
H = {'مئه': 100, 'مائه': 100, 'مايه': 100, 'مئتين': 200, 'مائتين': 200, 'ثلاثمئه': 300, 'ثلاثمائه': 300}
def strip(w):
    return w[1:] if len(w) > 2 and w[0] == 'و' and (w[1:] in U or w[1:] in T or w[1:] in H or w[1:] in ('عشر', 'عشره')) else w
def ref_year(span):
    toks = re.split(r'\s+', n(span).strip()); total = 0; seen = False; i = 0
    while i < len(toks):
        raw = toks[i]; w = strip(raw); conj = raw != w
        if seen and not conj and raw not in ('عشر', 'عشره', 'مئه', 'مائه'): break
        if w in U:
            if i + 1 < len(toks) and toks[i + 1] in ('عشر', 'عشره'): total += U[w] + 10; i += 2; seen = True; continue
            if i + 1 < len(toks) and toks[i + 1] in ('مئه', 'مائه'): total += U[w] * 100; i += 2; seen = True; continue
            total += U[w]; seen = True
        elif w in ('عشر', 'عشره') and not seen: total += 10; seen = True
        elif w in T: total += T[w]; seen = True
        elif w in H: total += H[w]; seen = True
        elif seen: break
        i += 1
    return total if seen else None

VERB = re.compile(r'(مات|توفي|قتل|استشهد|هلك)\s+((?:\S+\s+){0,3}?)(سنه|عام|في خلافه|بخلافه)\s+([^،.؛]{3,40})')
SAFE = set('''في بها به قريبا قريب من بعد قبل اول اخر يوم ليله سنه رمضان شوال المحرم صفر رجب رجبب شعبان ذي جمادي ربيع
الاول الاخر الاخره الاولي القعده الحجه العقده وهو وله الي علي عن ايضا فيها فيهما ذكروا اراه فيما بلغه هناك وكان خروجه
حدود ما بين زمن ايام مع سلخ النصف غره شهر عيد الفطر الاضحي عرفه النحر عاشوراء الطاعون الجماجم الجمل الحره الزاويه
المختار السجن فجاه فجاءه فجاءه طاعون الجارف شهيدا البحر بعض الروايات غازيا زاد بعضهم وطنه مشايخه احسبه قال وقيل
منصرفه حاجا مرابطا ثم سنه بالمدينه وتوفي مات'''.split())
KIN = {'ابوه', 'ابنه', 'اخوه', 'جده', 'امه', 'زوجته', 'اباه', 'اخاه', 'جدته', 'والده', 'ابي', 'جدي', 'عمه', 'خاله'}
AGE = re.compile(r'(وهو ابن|وله|وعمره|وقد بلغ|وسنه|ابن \S+ سنه|وقد جاوز|وقد قارب|وهو يومئذ)')
ALT = re.compile(r'(\sاو\s|وقيل|ويقال|وقد قيل)')
REL = re.compile(r'(بعد \S+ ب|قبل \S+ ب|ب(عشر|عشرين|ثلاثين|اربعين|خمسين|ستين|سبعين|ثمانين|تسعين|مئه)\b|ل(اربع|خمس|ست|سبع|ثمان|تسع|عشر)\s+(بقين|خلون|خلت|ليال)|واحد|الي سنه)')

def subject_tokens_ordered(header, title=''):
    h = n(header or '') + ' ' + n(title or '')
    h = re.sub(r'^[^:]{0,40}:', ' ', h)            # drop "١٢٣ - خ م:" prefix
    toks = [w.strip(' ،:.()•') for w in h.split()]
    out = []
    for w in toks:
        if len(w) >= 2 and w not in ('بن', 'ابن', 'بنت', 'ابو', 'ابي', 'ام', 'عبد') and w not in out:
            out.append(w)
    return out
def subject_tokens(header, title):
    return set(subject_tokens_ordered(header, title))

PLACES = set(n(x) for x in '''البصرة الكوفة واسط بغداد الري دمشق الشام مصر المدينة مكة اليمن نيسابور مرو خراسان حمص حلب
الموصل الرقة أصبهان بلخ سمرقند بخارى هرات طوس جرجان قزوين همذان الأنبار الرملة طرسوس المصيصة الإسكندرية عسقلان بيروت صنعاء
الطائف الجزيرة حران العاقول الرود القرى الروم فارس القدوم الاربعين الثلاثين الخمسين الستين السبعين الثمانين التسعين العشرين'''.split())
GOV = {'زمن', 'ايام', 'بلاد', 'دير', 'ببلاد', 'بدير', 'بطريق', 'بارض', 'بعد', 'قبل', 'حدود'}
def bare(w): return w[2:] if w.startswith('ال') and len(w) > 3 else w
def classify_named(mid, subj):
    words = [w.strip('،.:') for w in n(mid).split()]
    named = []
    for i, w in enumerate(words):
        if not w or w in SAFE or w.startswith('ب') or w in ('ابن', 'بن', 'ابو', 'ابي') or w in PLACES: continue
        if i > 0 and words[i - 1] in GOV: continue
        if w in KIN: continue
        named.append(w)
    kin = [w for w in words if w in KIN and w not in ('ابي', 'جدي')]
    return named, kin

def own_header(h, entry, subj):
    m = re.match(r'\s*([0-9٠-٩]+)', h['text'])
    num = m.group(1).translate(A2E) if m else None
    if entry and num == str(entry): return True
    core = subject_tokens_ordered(h['text'])[:4]
    return bool(core) and sum(1 for w in core if w in subj) >= 2

def main(cpath, kpath, outdir, adjpath=None):
    ADJ = json.load(open(adjpath, encoding='utf-8')) if adjpath else {'OWN': {}, 'FOREIGN_MECH': {}}
    C = [json.loads(l) for l in open(cpath, encoding='utf-8')]
    K = {(k['row'], k['chunk']): k for k in (json.loads(l) for l in open(kpath, encoding='utf-8'))}
    # old-set bleed index: normalized clause + value per entry number
    def nk(t): return re.sub(r'\s+', ' ', n(t)).strip()
    by_entry = collections.defaultdict(set)
    for c in C:
        if c['origin'] != 'taqrib' and str(c.get('entry') or '').isdigit():
            by_entry[int(c['entry'])].add((nk(c.get('clause')), json.dumps(c['value'])))
    out = []
    seen_clause = collections.defaultdict(set)
    for c in C:
        rec = {k: c.get(k) for k in ('row', 'entry', 'origin', 'value', 'point', 'source', 'med_death', 'taqrib_death', 'tabaqa')}
        rec['header'] = (c.get('header') or '').strip()[:60]
        rec['clause'] = (c.get('clause') or '').replace('\n', ' ').strip()
        cls, sub, ev = 'OWN', '', ''
        if c['origin'] == 'taqrib':
            out.append({**rec, 'class': 'TAQRIB', 'sub': '', 'mechanism': '', 'artifact': '', 'evidence': ''}); continue
        subj = subject_tokens(c.get('header'), c.get('chunk_title'))
        clause_n = n(rec['clause'])
        m = VERB.search(clause_n)
        mid = m.group(2) if m else ''
        span = m.group(4) if m else clause_n
        # 1. bleed
        if c['origin'] == 'zone':
            k = K.get((c['row'], c['chunk']))
            fh = [h for h in (k['foreign_headers'] if k else []) if h['off'] < c['off_in_chunk']]
            fh.sort(key=lambda h: h['off'])
            if fh and not own_header(fh[-1], c.get('entry'), subj):
                cls, ev = 'BLEED', 'nearest preceding header is another entry: ' + fh[-1]['text'][:50]
        # 2. named other / kin
        if cls == 'OWN' and m:
            named, kin = classify_named(mid, subj)
            sb = {bare(w) for w in subj}
            if kin and not named:
                cls, ev = 'KIN', 'kin word is the subject of the verb: ' + kin[0]
            elif named:
                if any(bare(w) in sb for w in named):
                    pass
                else:
                    cls = 'NAMED_OTHER'
                    sub = 'EVENT' if m.group(1) in ('قتل', 'استشهد') else 'COMPARISON'
                    ev = 'named: ' + ' '.join(named)
        # 3. context cues (zone only)
        if cls == 'OWN' and c['origin'] == 'zone':
            before = n(c.get('ctx_before') or '')
            zi = before.rfind('روي عنه:')
            if zi < 0: zi = before.rfind('روي عنه :')
            seg = before[zi:] if zi >= 0 else ''
            if zi >= 0 and seg.count('،') >= 2 and not re.search(r'(\.|قال|ذكره|وثقه|ضعفه|كان|يقال)', seg[8:]):
                cls, ev = 'TS_NOTICE', 'inside student list (comma-separated names since روى عنه:)'
        # 4. duplicates
        key = (re.sub(r'\s+', ' ', clause_n).strip(), n(c.get('source') or ''), c.get('off_in_chunk'))
        if cls == 'OWN' and key in seen_clause[c['row']] and key[0]:
            cls, ev = 'DUPLICATE', 'same clause, same source, same position already kept'
        seen_clause[c['row']].add(key)
        if cls == 'OWN' and c['origin'] == 'old' and str(c.get('entry') or '').isdigit() and len(nk(c.get('clause'))) >= 18:
            e = int(c['entry']); kk = (nk(c.get('clause')), json.dumps(c['value']))
            td = c.get('taqrib_death'); v0 = c['value'][0] if isinstance(c['value'], list) else c['value']
            for d in (1, 2, 3):
                if kk in by_entry.get(e + d, ()):
                    if isinstance(td, (int, float)) and abs(v0 - td) <= 2:
                        ev = f'same clause also in entry {e+d}, but matches own Taqrib death: kept as own'
                    else:
                        cls, ev = 'BLEED', f'old-set: identical clause+value in entry {e+d} (probable bleed)'
                    break
        if cls == 'OWN' and c['origin'] == 'old':
            cls = 'OWN_NOCTX'
        # artifact flag
        art = ''
        r = ref_year(span)
        v = c['value'][0] if isinstance(c['value'], list) else c['value']
        if r is not None and isinstance(v, (int, float)) and v != r:
            sp = n(span)
            if AGE.search(sp): art = 'AGE_SUM'
            elif ALT.search(sp): art = 'ALT_SUM'
            elif REL.search(sp): art = 'REL_SUM'
            elif re.search(r'(ثنتين|اثنتي|ثماني|ثنتي|اثني|عشره\s)', sp) or 'عشره ومئتين' in sp: art = 'WORDFORM'
            else: art = 'OTHER_PARSE'
            art += f' (clause reads {r})'
        akey = f"{c['row']}|{c['value']}"
        mech = ''
        if cls in ('NAMED_OTHER', 'KIN') and akey in ADJ['OWN']:
            cls, sub, ev = 'OWN', '', 'adjudicated own: ' + ADJ['OWN'][akey]
        if cls == 'OWN_NOCTX' and str(c['row']) in ADJ['FOREIGN_MECH'] and ADJ['FOREIGN_MECH'][str(c['row'])].startswith('SLICER_BLEED, old-set'):
            pass
        if str(c['row']) in ADJ.get('FOREIGN_ROW', {}):
            cls, sub, ev = 'BLEED', '', 'adjudicated: ' + ADJ['FOREIGN_ROW'][str(c['row'])]
        if akey in ADJ.get('FOREIGN_CAND', {}):
            cls, ev = 'BLEED', 'adjudicated: ' + ADJ['FOREIGN_CAND'][akey]
        if cls == 'BLEED': mech = 'SLICER_BLEED'
        if cls == 'BLEED' and str(c['row']) in ADJ['FOREIGN_MECH']: mech = ADJ['FOREIGN_MECH'][str(c['row'])]
        elif cls == 'NAMED_OTHER': mech = ADJ['FOREIGN_MECH'].get(str(c['row']), 'COMPARISON' if sub == 'COMPARISON' else 'EVENT_ABOUT_OTHER')
        elif cls == 'KIN': mech = ADJ['FOREIGN_MECH'].get(str(c['row']), 'KIN')
        elif cls == 'TS_NOTICE': mech = 'TEACHER_STUDENT'
        elif cls == 'DUPLICATE': mech = 'DUPLICATE_HARVEST'
        out.append({**rec, 'class': cls, 'sub': sub, 'mechanism': mech, 'artifact': art, 'evidence': ev})
    # second pass: century omitted inside a quoted clause (value < 100 where the row is plainly later)
    def p0(v): return v[0] if isinstance(v, list) else v
    grp = collections.defaultdict(list)
    for o in out: grp[o['row']].append(o)
    for L in grp.values():
        for o in L:
            if o['class'] == 'TAQRIB' or o['artifact']: continue
            if re.search(r'خلافه\s+(سليمان|هشام|يزيد بن عبد الملك|الوليد بن عبد الملك|يزيد بن معاويه|الوليد بن يزيد|علي)', n(o['clause'])):
                o['artifact'] = 'CALIPH_MAP (reign mapped by substring order, F9)'; continue
            if isinstance(o['value'], list) or not isinstance(p0(o['value']), (int, float)): continue
            v = p0(o['value'])
            if v >= 100 or re.search(r'(مئ|مائ|ماي)', n(o['clause'])): continue
            W = {1:(1,115),2:(50,125),3:(75,145),4:(95,165),5:(115,185),6:(135,205),7:(155,225),8:(175,245),9:(195,265),10:(215,285),11:(235,305),12:(255,330)}
            t = o['tabaqa']
            if isinstance(t, int) and t in W:
                lo, hi = W[t]
                later = not (lo - 20 <= v <= hi + 20) and (lo - 20 <= v + 100 <= hi + 20)
            else:
                later = any(isinstance(p0(x['value']), (int, float)) and not isinstance(x['value'], list) and abs(p0(x['value']) - (v + 100)) <= 5
                            and x['class'] in ('OWN', 'OWN_NOCTX', 'TAQRIB') and not x['artifact'] for x in L if x is not o)
            if later: o['artifact'] = f'ELLIPTICAL (probable: century omitted; reads {v}, likely {v + 100}; check tabaqa link)'
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, 'census_candidates_classified.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    # ---- row level ----
    byrow = collections.defaultdict(list)
    for o in out: byrow[o['row']].append(o)
    def pt(v): return (v[0] + v[-1]) / 2 if isinstance(v, list) else v
    def med(pts):
        if not pts: return None
        m0 = statistics.median(pts)
        if len(pts) >= 3:
            p2 = [p for p in pts if abs(p - m0) <= 25] or pts
            m0 = statistics.median(p2)
        return int(m0) if float(m0).is_integer() else m0
    FOREIGN = {'BLEED', 'NAMED_OTHER', 'KIN', 'TS_NOTICE'}
    rows = []
    for r, L in sorted(byrow.items()):
        stored = L[0]['med_death']
        clean = [pt(o['value']) for o in L if o['class'] not in FOREIGN and o['class'] != 'DUPLICATE']
        noart = [pt(o['value']) for o in L if o['class'] not in FOREIGN and o['class'] != 'DUPLICATE' and not o['artifact']]
        fc = collections.Counter(o['class'] for o in L if o['class'] in FOREIGN | {'DUPLICATE'})
        ac = collections.Counter(o['artifact'].split()[0] for o in L if o['artifact'])
        m_clean, m_noart = med(clean), med(noart)
        if fc and not clean: status = 'FOREIGN_ONLY'
        elif fc and m_clean is not None and stored is not None and abs(m_clean - stored) > 2: status = 'FOREIGN_SHIFTS_MED'
        elif fc: status = 'FOREIGN_PRESENT_NO_EFFECT'
        elif ac and m_noart is not None and stored is not None and abs(m_noart - stored) > 2: status = 'ARTIFACT_SHIFTS_MED'
        elif ac and not noart: status = 'ARTIFACT_ONLY'
        elif ac: status = 'ARTIFACT_PRESENT_NO_EFFECT'
        elif all(o['class'] in ('OWN_NOCTX', 'TAQRIB') for o in L) and any(o['class'] == 'OWN_NOCTX' for o in L) and not any(o['class'] == 'TAQRIB' for o in L): status = 'UNVERIFIABLE_OLD_ONLY'
        else: status = 'CLEAN'
        hdr = L[0]['header']
        ident = 'OK' if (L[0]['entry'] or re.match(r'\s*[0-9٠-٩]', hdr or '')) else 'UNCERTAIN (no entry number in header)'
        rows.append({'row': r, 'header': hdr, 'identity': ident, 'status': status, 'med_death': stored,
                     'med_without_foreign': m_clean, 'med_without_foreign_or_artifacts': m_noart,
                     'foreign': dict(fc), 'mechanisms': '; '.join(sorted({o['mechanism'] for o in L if o['mechanism']})), 'artifacts': dict(ac),
                     'origins': dict(collections.Counter(o['origin'] for o in L)),
                     'evidence': ' || '.join(f"{o['class']}{'/'+o['sub'] if o['sub'] else ''}:{o['value']}:{o['clause'][:45]}"
                                             for o in L if o['class'] in FOREIGN | {'DUPLICATE'} or o['artifact'])})
    with open(os.path.join(outdir, 'census_rows.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print('candidates by class:', dict(collections.Counter(o['class'] for o in out)))
    print('named sub:', dict(collections.Counter(o['sub'] for o in out if o['sub'])))
    print('artifact flags:', dict(collections.Counter(o['artifact'].split()[0] for o in out if o['artifact'])))
    print('rows by status:', dict(collections.Counter(r['status'] for r in rows)))
    print('rows by status (identity OK only):', dict(collections.Counter(r['status'] for r in rows if r['identity']=='OK')))
    print('identity uncertain rows:', sum(1 for r in rows if r['identity']!='OK'))

if __name__ == '__main__':
    main(*sys.argv[1:5])
