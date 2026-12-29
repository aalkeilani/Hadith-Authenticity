"""musnad_fusion17 (decision 139): musnad_fusion16 on fusion_v49e22, where every man has his own rating. Method unchanged.
Writes musnad_ahmad_scored_v14.json. musnad_fusion16 header:

musnad_fusion16 (decision 138): musnad_fusion15 on fusion_v49e21, whose reader knows more second routes and more ways of introducing a man. Method unchanged.
Writes musnad_ahmad_scored_v13.json. musnad_fusion15 header:
musnad_fusion15 (decision 135): musnad_fusion14 on fusion_v49e20, which skips fewer narrators and keeps the last one of «أن عائشة قالت». e19 changed
only the reading of Muslim, so nothing else is new here. Writes musnad_ahmad_scored_v12.json. musnad_fusion14 header:

musnad_fusion14 (decision 131): musnad_fusion13 on fusion_v49e18, with two changes to the section clamp.
The clamp gives an unbound last name the Companion of the hadith's section. It did so whatever the name was: «معبد بن سيرين»
in Abu Said's section became Abu Said. Now the name must fit the Companion (clamp_fits): his own name with the ancestry the text
gives, or «his father» after his child, and he must not stand in the chain already. The section's Companion is
found anew (section_candidates, resolve_section): Companions only, and between namesakes the section's own hadiths decide. musnad_units.jsonl is cut by page_order.py (ahmad) and musnad_segment2.py, whose
sections also know the headings «حديث X»; with musnad_segment.py's sections the clamp rarely had a Companion.
Writes musnad_ahmad_scored_v11.json. musnad_fusion13 header:

musnad_fusion13 (decision 129): musnad_fusion12 on fusion_v49e17, i.e. with the names of decision 129 (a man headed «ليث» is also read as «الليث», and names cut at 120
characters get their nisba and kunya back from header_names_v1.jsonl, a new input).
Method unchanged. Writes musnad_ahmad_scored_v10.json.
musnad_fusion12 header:

musnad_fusion12 (decision 127): musnad_fusion11 on fusion_v49e16, i.e. with the tie rescue of decision 127 (a candidate cut by the ten-best prune re-enters the DP when the graph
links it to a kept candidate of a neighbouring mention and its name score equals the best kept one, so
the prune cut it on the degree term alone: «عن أبي وائل، عن عبد الله» binds Ibn Masʿūd, no longer Ibn
ʿUmar).
Same staging. Writes musnad_ahmad_scored_v9.json. musnad_fusion11 header:

musnad_fusion11 (decision 126): musnad_fusion10 on fusion_v49e15, i.e. with the Companion-identity rules of decision 126: kunya gender («أم سلمة» no longer binds Abū Salama),
own kunya, list-fragment and kunya-pointer rows read for the man they name («أبي سعيد الخدري» no
longer binds the fragment 7286), a kunya matches only a kunya («أبي صالح» binds Dhakwān, not
Abū Ṣāliḥ al-Ashʿarī or Ṣāliḥ b. Abī Ṣāliḥ), and, after review 126, «فصل» headings and bare
relational words («عن عمه») never bind).
Same staging. Writes musnad_ahmad_scored_v8.json. musnad_fusion10 header:

musnad_fusion10 (decision 124 Q6): musnad_fusion9 on fusion_v49e14, i.e. with the sink rule of decision 124 Q6 (every used chain's collector-side end is a sink; through e13 a
chain extended by one front link took the sink away from the shorter chain).
Same staging. Writes musnad_ahmad_scored_v7.json. musnad_fusion9 header:

musnad_fusion9 (ruling 123): musnad_fusion8 on fusion_v49e13 (review 122s2-123 findings 1-7 and 9a,
Q6 variant B: a non-Companion source enters with its own F * TH) instead of fusion_v49e12. Same
staging, under the names fusion_v49e13 opens. Writes musnad_ahmad_scored_v6.json. musnad_fusion8 header:

musnad_fusion8 (decision 122 run-order step 5): musnad_fusion7 with the binder, chain
extractor and fusion of fusion_v49e12 (D3, D8-D13; decisions 122-123) instead of
fusion_v49e10. Stage it with the rescore stack under the names fusion_v49e12 opens
(tahdhib_merged_v49ks.jsonl = v49ksc, graph_v49g2.jsonl = g4, ent21 posteriors, rank9 deltas,
layer3 ent22). Writes musnad_ahmad_scored_v5.json; nothing else changes. musnad_fusion7 header:

Rank 4: Musnad Ahmad ingestion on the canonical ent14 stack.
Gemini round-86 constraints:
 (i) collector-prefix normalization: standard chains root at Ahmad ibn
     Hanbal — the «عبد الله حدثني أبي» frame is stripped, never scored
     as a hop; Ziyadat Abd Allah (he narrates from his own shaykhs)
     root at Abd Allah and are tagged source_stratum=ziyadat_abd_allah;
     al-Qati'i frames normalized the same way.
 (ii) section-header Companion clamping: a unit whose chain fails to
     bind its terminal Companion gets the section's Companion when the
     section resolves to exactly one backbone Companion.
 (iii) artifact isolation: writes musnad_ahmad_scored_v4.json only; the
     Six-Books v53 artifact is untouched.
Scoring machinery (binder, hop params, exact-reliability fusion) is
fusion_v49e4's, imported — identical stack, identical rules."""
import json, re, sys, time
from collections import Counter
import importlib.util
import numpy as np
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e22.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)
norm = fus.norm

# ---------- section -> Companion resolution ----------
# The section names the Companion himself. Who may be meant: a Companion's entry whose name, or one of whose
# kunyas, begins with the section's words; a fragment or kunya-pointer row stands for the man it names (ALIAS, decision 126).
# Between several, the section's own hadiths decide: the one the binder already finds there as last name, at least twice and
# twice as often as the next. Otherwise the section names nobody and no clamp applies.
HONOR = re.compile(r'\s(?:رضي|رضوان)\s+الله(?:\s+تعالي)?(?:\s+عن\S*)?|[\ufd40-\ufd4f\ufdfa\ufdfb]')

def _tokens(s):
    """Name tokens: no marks, «ابي» as «ابو», «ابن» inside a name as «بن», no article."""
    s = re.sub(r'[^\u0621-\u064a ]', ' ', HONOR.sub(' ', norm(s or '')))
    out = []
    for k, x in enumerate(s.split()):
        x = 'ابو' if x in ('ابي', 'ابا') else 'بن' if x == 'ابن' and k else 'بنت' if x == 'ابنه' and k else x
        out.append(x[2:] if x.startswith('ال') and len(x) > 4 and x != 'الله' else x)
    return out

SAYS_SO = re.compile(r'\[صحابي|(?<!ابوه )(?<!ابن )صحابيه?\s+(?:مشهور|جليل)|^(?:(?!جده|جدها|ابوه|ابيه|والد|مول|مكاتب|ربيب|اخو|اخي|اخت|عم[هت]|رو[يت]|يروي|\sعن|هو:|جماعه|تقدم|•).){0,90}?'
                     r'(?:(?:زوج|صاحب)\s+(?:النبي|رسول الله)|(?:له|لها)\s+صحبه)', re.S)

def _companion(i):
    """Flagged, or called a Companion in the entry's own heading (8511 «أم سلمة زوج النبي» has no flag).
    The flag alone does not count when his own Taqrib record gives generation 5 or later, men who
    met one or two Companions at most (981: 6). Generations 2-4 are not used: the field is wrong for some Companions (4274: 3). The grade is not read."""
    later = ((fus.rows[i].get('taqrib') or {}).get('tabaqa') or 1) > 4
    return bool(fus.rows[i].get('is_sahabi') and not later or SAYS_SO.search(norm(fus._name_part(fus.rows[i].get('header')))))

ABOUT = re.compile(r'\s(?:روي|روت|عن|له|لها|هاجر\S*|وكان\S*|وامه|امه|وهي|ذكر\S*)[\s:]')     # where a header stops naming its man
KIN_OF = {p + w for p in ('', 'و') for w in ('بن', 'بنت', 'مولي', 'مولاه', 'اخي', 'اخو', 'اخت', 'زوج', 'امراه', 'والد', 'والده', 'عم', 'عمه', 'خال', 'خاله', 'جد', 'جده')}     # a kunya after these is a relative's
NAMES = []      # (tokens, row): the names a section can match
for _i, _c in enumerate(fus.cores):
    _j = fus.ALIAS.get(_i, _i)
    if (_i in fus.FRAGMENT and _i not in fus.ALIAS) or not _companion(_j): continue
    NAMES.append((_tokens(fus._strip_sigla(_c)), _j))
    if _i == _j:
        _h = _tokens(ABOUT.split(norm(fus._name_part(fus.rows[_i].get('header'))))[0])
        NAMES += [(_h[k:], _j) for k in range(1, len(_h) - 1) if _h[k] in ('ابو', 'ام') and _h[k - 1] not in KIN_OF]

def section_candidates(s):
    q = _tokens(s)
    if len(q) < 2: return []
    n = len(q)
    return sorted({j for t, j in NAMES if t[:n] == q and not (q[-1] in ('عبد', 'عبيد') and t[n:n + 1] == ['الله'])})

def resolve_section(s, found=None):
    """found: Counter of the rows the binder gives as last name in this section."""
    c = section_candidates(s)
    if len(c) > 1:
        votes = sorted(((found or {}).get(i, 0) for i in c), reverse=True)
        c = [i for i in c if (found or {}).get(i, 0) == votes[0] >= max(2, 2 * votes[1])]
    return c[0] if len(c) == 1 else None

# ---------- collector frame normalization ----------
RE_QATII = re.compile(r'^\s*(?:قال\s+)?ابو بكر(?:\s+القطيعي)?[\s،:]*(?:اخبرنا|حدثنا)\s+عبد الله(?:\s+بن احمد)?[\s،:]*')
RE_FRAME_ABI = re.compile(r'^\s*(?:قال\s+)?عبد الله(?:\s+بن احمد)?[\s،:]*(?:قال[\s،:]*)?(?:حدثني|حدثنا|اخبرني)\s+ابي(?:\s+احمد بن محمد بن حنبل)?[\s،:]*')
RE_ZIYADAT = re.compile(r'^\s*(?:قال\s+)?عبد الله(?:\s+بن احمد)?[\s،:]*(?:قال[\s،:]*)?(?=(?:و?(?:حدثنا|حدثني|اخبرنا|اخبرني))\s+(?!ابي))')
RE_ABI_ANY = re.compile(r'(?:حدثني|حدثنا)\s+ابي')

def normalize_unit(body):
    """Returns (clean_body, stratum)."""
    b = body.strip()
    m = RE_QATII.match(b)
    if m: b = b[m.end():]
    m = RE_FRAME_ABI.match(b)
    if m: return b[m.end():], 'musnad_via_abdullah'
    m = RE_ZIYADAT.match(b)
    if m: return b[m.end():], 'ziyadat_abd_allah'
    if RE_ABI_ANY.search(b[:200]):
        return b, 'musnad_via_abdullah'
    return b, 'musnad_via_abdullah'  # default transmission of the book

KIN = {w: g for g, ws in (('m', 'ابيه ابي ابوه اباه جده جدي عمه عمي خاله خالي اخيه اخي'), ('f', 'امه امي جدته جدتي عمته عمتي خالته خالتي اخته اختي'))
       for w in ws.split()}
CLIENT = re.compile(r'\s(?:مولي|مولاه|صاحب|كاتب|زوج|امراه|اخي|اخت|عم)\s.*$')
FILL = {'بن', 'ابن', 'بنت', 'ابو', 'ام', 'عبد', 'عبيد', 'الله', 'رحمن', 'الرحمن'}
NISBA = re.compile(r'(?:^|\s)ال([\u0621-\u064a]{2,}ي)(?=\s|$)')

_names = _tokens

def _unit(t):
    """(own name, names of the ancestry given after it, the words after that) of a list of name tokens; a kunya and «عبد X» take two tokens."""
    n = 2 if t and t[0] in ('ابو', 'ام', 'عبد', 'عبيد', 'ابن') else 1
    own, k, line = t[:n], n, []
    while t[k:k + 1] and t[k] in ('بن', 'ابن', 'بنت', 'ابنه'):
        two = 2 if t[k + 1:k + 2] in (['عبد'], ['عبيد'], ['ابو'], ['ام']) else 1
        line.append(t[k + 1:k + 1 + two])
        k += 1 + two
    return own, line, t[k:]

def clamp_fits(mentions, section, row):
    """May the unbound last mention be the section's Companion?

    Named mention: its own name must be his, by the section's heading or his entry, and so must the ancestry and the nisba it gives.
    Kinsman without a name («ابيه»): the narrator before must be his child («ابيه») or have him in his line, and the sex must fit."""
    sec = _tokens(section)
    head = _names(re.sub(r'^.{0,14}?-\s*[^:]{0,24}:', '', fus.rows[row].get('header') or ''))
    known = set(head) | set(sec)
    his = [_unit(sec)[0]] + [head[k:k + (2 if head[k] in ('ابو', 'ام', 'عبد') else 1)] for k in range(min(1, len(head)))]
    woman = 'بنت' in sec or sec[0] == 'ام' or 'بنت' in head[:4]
    for part in [mentions[-1]] + re.split(r'\sو(?=\S)', mentions[-1])[1:]:
        t = _names(CLIENT.sub('', ' ' + part))
        kin = KIN.get(re.sub('^و', '', t[0])) if t else None
        if kin and len(t) > 1 and not (t[0] == 'ابي' or t[0] == 'ابو'):
            t = t[1:]
        elif kin and len(t) == 1 or t[:1] == ['ابو'] and len(t) == 1:
            before, line, _ = _unit(_names(mentions[-2])) if len(mentions) > 1 else ([], [], [])
            if before[:1] == ['ابن']:
                line = [_unit(_names(mentions[-2])[1:])[0]]
            word = re.sub('^و', '', mentions[-1].split()[0])
            if (kin or 'm') == ('f' if woman else 'm') and (
                    any(x in his for x in line[:1]) if word in ('ابيه', 'ابي', 'اباه', 'ابوه')
                    else any((set(x) - FILL) & known for x in line)):
                return True
            continue
        own, line, rest = _unit(t)
        fits = own in his or [re.sub('ا$', '', x) for x in own] in his        # «عليا»
        nisba = set(NISBA.findall(norm(part))) & set(rest)
        if own and fits and all(set(x) - FILL <= known for x in line) and nisba <= known:
            return True
    return False

def clamp_chain(bound, section_comp, mentions=None, section=None):
    """bound is collector-first. Returns (bound, clamped?)."""
    if section_comp is None or not bound or bound[-1] is not None: return bound, False
    if section_comp in bound: return bound, False      # a man does not hear from himself
    if mentions is not None and not clamp_fits(mentions, section, section_comp): return bound, False
    return bound[:-1] + [section_comp], True

def main():
    units = [json.loads(l) for l in open('musnad_units.jsonl', encoding='utf-8')]
    sect_cache = {}
    out, fused_scores = [], []
    strata = {'ziyadat_abd_allah': 0, 'musnad_via_abdullah': 0}
    n_clamp, multi, seen_num = 0, 0, {}
    t0 = time.time()
    ready, found = [], {}      # first pass: bind every unit, and count each section's last names
    for u in units:
        if u.get('continuation'):
            ready.append(None)
            continue
        body, stratum = normalize_unit(u['body'][:3000])
        chains = fus.extract_all_chains(body)
        bound = [fus.bind_chain(m) for m in chains]
        ready.append((stratum, chains, bound))
        for i in {b[-1] for b in bound if b and b[-1] is not None}:
            found.setdefault(u.get('section'), Counter())[i] += 1
    for u, done in zip(units, ready):
        num = u['num']
        seen_num[num] = seen_num.get(num, 0) + 1
        numkey = str(num) if seen_num[num] == 1 else f'{num}#{seen_num[num]}'
        if u.get('continuation'):
            out.append({'num': numkey, 'continuation': True, 'fused': None,
                        'bound_chains': []})
            continue
        stratum, chains, bound = done
        strata[stratum] += 1
        sec = u.get('section')
        if sec not in sect_cache: sect_cache[sec] = resolve_section(sec, found.get(sec))
        scomp = sect_cache[sec]
        if not chains:
            out.append({'num': numkey, 'stratum': stratum, 'fused': None,
                        'bound_chains': []})
            continue
        bound_chains = []
        for m_mentions, b in zip(chains, bound):
            b, cl = clamp_chain(b, scomp, m_mentions, sec)
            n_clamp += 1 if cl else 0
            bound_chains.append(b)
        uniq, seen = [], set()
        for b in bound_chains:
            key = tuple(-1 if x is None else x for x in b)
            if key not in seen: seen.add(key); uniq.append(b)
        fused, single, bn, n_used = fus.fuse_unit(uniq)
        if fused is None:
            out.append({'num': numkey, 'stratum': stratum, 'n_chains': len(chains),
                        'fused': None, 'bound_chains': uniq})
            continue
        if len(chains) > 1: multi += 1
        fused_scores.append(fused)
        out.append({'num': numkey, 'stratum': stratum, 'n_chains': len(chains),
                    'n_used': n_used, 'fused': fused, 'best_single': single,
                    'bottleneck': bn, 'bound_chains': uniq})
    summ = {'book': 'ahmad', 'units': len(units), 'multi_chain_units': multi,
            'scored_units': len(fused_scores),
            'fused_p10': float(np.percentile(fused_scores, 10)) if fused_scores else None,
            'fused_p50': float(np.percentile(fused_scores, 50)) if fused_scores else None,
            'fused_p90': float(np.percentile(fused_scores, 90)) if fused_scores else None,
            'strata': strata, 'section_clamps': n_clamp,
            'seconds': round(time.time() - t0, 1)}
    print(json.dumps(summ, ensure_ascii=False))
    json.dump({'summaries': [summ], 'units': {'ahmad': out}},
              open('musnad_ahmad_scored_v14.json', 'w', encoding='utf-8'),
              ensure_ascii=False)

if __name__ == '__main__':
    main()
