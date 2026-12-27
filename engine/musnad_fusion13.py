"""musnad_fusion13 (decision 129): musnad_fusion12 on fusion_v49e17, i.e. with the names of decision 129 (a man headed «ليث» is also read as «الليث», and names cut at 120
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
import importlib.util
import numpy as np
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e17.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)
norm = fus.norm

# ---------- section -> Companion resolution ----------
# The section names the Companion himself: match the section's token
# sequence as a PREFIX of the entity's header core (descendants and
# mawlas merely MENTION the Companion mid-header and are excluded);
# ties (a Companion and a later namesake sharing the nasab prefix)
# break by graph degree. Abu Bakr al-Siddiq has no backbone row at
# all (his Tahdhib entry sits in the kunya volume and never entered
# the dataset) — his section resolves to None and no clamp applies,
# exactly the Six-Books treatment of Abu Bakr chains.
STOPW_S = {'رضي', 'الله', 'عنه', 'عنها', 'مسند', 'الامام', 'تعالي'}
def section_tokens_seq(s):
    if not s: return []
    s = norm(s).replace('ابي', 'ابو')
    out = []
    for t in s.split():
        t = t.strip('.,؛:﵁ ')
        if t and t not in STOPW_S: out.append(t)
    return out
core_seqs = []
for _c in fus.cores:
    _seq = [t.strip('.,؛:') for t in norm(_c).replace('ابي', 'ابو').split()]
    core_seqs.append([t for t in _seq if t])
def resolve_section(s):
    toks = section_tokens_seq(s)
    if len(toks) < 2: return None
    hits = [i for i, cs in enumerate(core_seqs)
            if cs[:len(toks)] == toks]
    if not hits: return None
    hits = [i for i in hits
            if (fus.med_death(fus.rows[i]) or 0) <= 110]
    if not hits: return None
    hits.sort(key=lambda i: -((fus.rows[i].get('students_n') or 0)
                              + (fus.rows[i].get('teachers_n') or 0)))
    return hits[0]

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

def _is_companion(i):
    r = fus.rows[i]
    if r.get('is_sahabi'): return True
    d = fus.med_death(r)
    return d is not None and d <= 110

def clamp_chain(bound, section_comp):
    """bound is collector-first. Returns (bound, clamped?)."""
    if section_comp is None or not bound: return bound, False
    bb = [x for x in bound if x is not None]
    if bb and _is_companion(bb[-1]): return bound, False
    if bound[-1] is None:
        out = list(bound); out[-1] = section_comp; return out, True
    return bound, False

def main():
    units = [json.loads(l) for l in open('musnad_units.jsonl', encoding='utf-8')]
    sect_cache = {}
    out, fused_scores = [], []
    strata = {'ziyadat_abd_allah': 0, 'musnad_via_abdullah': 0}
    n_clamp, multi, seen_num = 0, 0, {}
    t0 = time.time()
    for u in units:
        num = u['num']
        seen_num[num] = seen_num.get(num, 0) + 1
        numkey = str(num) if seen_num[num] == 1 else f'{num}#{seen_num[num]}'
        if u.get('continuation'):
            out.append({'num': numkey, 'continuation': True, 'fused': None,
                        'bound_chains': []})
            continue
        body, stratum = normalize_unit(u['body'][:3000])
        strata[stratum] += 1
        sec = u.get('section')
        if sec not in sect_cache: sect_cache[sec] = resolve_section(sec)
        scomp = sect_cache[sec]
        chains = fus.extract_all_chains(body)
        if not chains:
            out.append({'num': numkey, 'stratum': stratum, 'fused': None,
                        'bound_chains': []})
            continue
        bound_chains = []
        for m_mentions in chains:
            b = fus.bind_chain(m_mentions)
            b, cl = clamp_chain(b, scomp)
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
              open('musnad_ahmad_scored_v10.json', 'w', encoding='utf-8'),
              ensure_ascii=False)

if __name__ == '__main__':
    main()
