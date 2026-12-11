#!/usr/bin/env python3
"""Census b2: rejected death candidates for three sanitizer reasons
(taqrib_conflict, superseded_by_zone, taqrib_unconfirmed). Diagnostic; proposal table only.

Usage: python3 census_b2.py census_rejected.jsonl census_candidates.jsonl census_chunks.jsonl \
          census_rows.csv conflict_classes.csv census_adjudication.json OUTDIR
Reuses the b1 tests from census.py (same folder).

Verdict per discarded candidate:
  DISCARD_RIGHT_FOREIGN      not the subject's (bleed / named other / kin / neighbour-entry match)
  DISCARD_RIGHT_SPAN_ERROR   taqrib_conflict row where round 3 found the Tahdhib side in error
  OWN_MISPARSED              subject's clause, stored value is a parse artifact (corrected reading given)
  NOT_LOST_STILL_KEPT        discarded copy of a value (or of the corrected reading) that is still in the kept set
  CORRECT_LOST_VIA_MISPARSE  subject's clause, misparsed; its correct reading matches Taqrib or the clean median and is not kept
  CORRECT_LOST               subject's clause, parsed right, consistent with the row's surviving clean
                             evidence (b1 clean median), or the Taqrib side is the proven/probable parse error
  ALTERNATIVE_LOST           subject's clause, parsed right, a genuine competing report (not wrong, not confirmed)
  UNDECIDABLE                no basis (identity-uncertain row, no context and no evidence, or round-3 undetermined)
"""
import json, sys, os, csv, re, collections, importlib.util as ilu
here = os.path.dirname(os.path.abspath(__file__))
sp = ilu.spec_from_file_location('census', os.path.join(here, 'census.py')); cz = ilu.module_from_spec(sp); sp.loader.exec_module(cz)
W = {1:(1,115),2:(50,125),3:(75,145),4:(95,165),5:(115,185),6:(135,205),7:(155,225),8:(175,245),9:(195,265),10:(215,285),11:(235,305),12:(255,330)}
TARGET = ('taqrib_conflict', 'superseded_by_zone', 'taqrib_unconfirmed')

def p0(v): return v[0] if isinstance(v, list) else v
def pt(v): return (v[0] + v[-1]) / 2 if isinstance(v, list) else v
def nk(t): return re.sub(r'\s+', ' ', cz.n(t)).strip()

def main(rpath, cpath, kpath, rowspath, conflpath, adjpath, outdir):
    REJ = [json.loads(l) for l in open(rpath, encoding='utf-8')]
    KEPT = [json.loads(l) for l in open(cpath, encoding='utf-8')]
    K = {(k['row'], k['chunk']): k for k in (json.loads(l) for l in open(kpath, encoding='utf-8'))}
    ROWS = {int(r['row']): r for r in csv.DictReader(open(rowspath, encoding='utf-8-sig'))}
    CONF = {int(r['row']): r for r in csv.DictReader(open(conflpath, encoding='utf-8-sig'))}
    ADJ = json.load(open(adjpath, encoding='utf-8'))
    by_entry = collections.defaultdict(set)
    for c in KEPT + REJ:
        if c.get('origin') != 'taqrib' and str(c.get('entry') or '').isdigit():
            by_entry[int(c['entry'])].add((nk(c.get('clause')), json.dumps(c['value'])))
    T = [r for r in REJ if r['reason'] in TARGET]
    # first pass: foreign / artifact per record
    recs = []
    for r in T:
        subj = cz.subject_tokens(r.get('header'), r.get('chunk_title'))
        cl = cz.n((r.get('clause') or '').replace('\n', ' '))
        m = cz.VERB.search(cl); mid = m.group(2) if m else ''; span = m.group(4) if m else cl
        foreign, how = False, ''
        if r['origin'] == 'zone':
            k = K.get((r['row'], r.get('chunk')))
            fh = sorted([h for h in (k['foreign_headers'] if k else []) if h['off'] < r['off_in_chunk']], key=lambda h: h['off'])
            if fh and not cz.own_header(fh[-1], r.get('entry'), subj):
                foreign, how = True, 'SLICER_BLEED: nearest header ' + fh[-1]['text'][:40]
        if not foreign and m:
            named, kin = cz.classify_named(mid, subj)
            sb = {cz.bare(w) for w in subj}
            akey = f"{r['row']}|{r['value']}"
            if kin and not named:
                foreign, how = True, 'KIN: ' + kin[0]
            elif named and not any(cz.bare(w) in sb for w in named) and akey not in ADJ['OWN']:
                foreign, how = True, ('EVENT_ABOUT_OTHER' if m.group(1) in ('قتل', 'استشهد') else 'COMPARISON') + ': named ' + ' '.join(named)
        if not foreign and r['origin'] != 'zone' and str(r.get('entry') or '').isdigit() and len(nk(r.get('clause'))) >= 18:
            e = int(r['entry']); kk = (nk(r.get('clause')), json.dumps(r['value']))
            for d in (1, 2, 3):
                if kk in by_entry.get(e + d, ()):
                    foreign, how = True, f'SLICER_BLEED: identical clause+value in entry {e+d}'; break
        ref = cz.ref_year(span); v = p0(r['value'])
        art = ''
        if ref is not None and isinstance(v, (int, float)) and v != ref:
            s2 = cz.n(span)
            art = ('AGE_SUM' if cz.AGE.search(s2) else 'ALT_SUM' if cz.ALT.search(s2) else 'REL_SUM' if cz.REL.search(s2)
                   else 'WORDFORM' if re.search(r'(ثنتين|اثنتي|ثماني|ثنتي|اثني|عشره\s)', s2) else 'OTHER_PARSE')
        recs.append({'r': r, 'foreign': foreign, 'how': how, 'art': art, 'ref': ref, 'v': v})
    # own, parse-ok values per row (for corroboration among discarded candidates)
    own_ok = collections.defaultdict(list)
    for x in recs:
        if not x['foreign'] and not x['art'] and isinstance(x['v'], (int, float)):
            own_ok[x['r']['row']].append(x['v'])
    out = []
    for x in recs:
        r = x['r']; row = r['row']; v = x['v']; tab = r.get('tabaqa'); td = r.get('taqrib_death')
        B1 = ROWS.get(row, {}); ident = B1.get('identity', 'OK')
        inwin = None if not isinstance(tab, int) or tab not in W else (W[tab][0] - 20 <= v <= W[tab][1] + 20)
        clean = B1.get('med_without_foreign_or_artifacts') or ''
        clean = float(clean) if clean not in ('', None) else None
        corro = sum(1 for y in own_ok[row] if abs(y - v) <= 3) - 1  # other discarded own values agreeing
        verdict, why = '', ''
        if x['foreign']:
            verdict, why = 'DISCARD_RIGHT_FOREIGN', x['how']
        elif x['art']:
            verdict = 'OWN_MISPARSED'
            ok = []
            if x['ref'] is not None:
                if isinstance(td, (int, float)) and abs(x['ref'] - td) <= 2: ok.append('matches Taqrib')
                if clean is not None and abs(x['ref'] - clean) <= 3: ok.append('matches clean median')
            why = f"{x['art']}: clause reads {x['ref']}" + (f" ({', '.join(ok)}: correct date lost to the parser)" if ok else '')
        elif ident != 'OK':
            verdict, why = 'UNDECIDABLE', 'identity-uncertain row'
        elif r['reason'] == 'taqrib_conflict':
            cc = CONF.get(row, {}).get('class', '')
            if cc.startswith('TAQRIB_ERROR'):
                if inwin is False:
                    verdict, why = 'UNDECIDABLE', f'Taqrib side in error ({cc}) but this value is outside the tabaqa window'
                else:
                    verdict, why = 'CORRECT_LOST', f'round 3: {cc}; replaced by Taqrib {td}'
            elif cc.startswith('SPAN_ERROR'):
                verdict, why = 'DISCARD_RIGHT_SPAN_ERROR', f'round 3: {cc}'
            elif cc.startswith('REPORT_DISAGREEMENT'):
                verdict, why = 'ALTERNATIVE_LOST', f'round 3: genuine disagreement with Taqrib {td}'
            else:
                verdict, why = 'UNDECIDABLE', f'round 3: {cc or "no class"}'
        elif r['reason'] == 'superseded_by_zone':
            st = B1.get('status', '')
            if st == 'FOREIGN_ONLY' and inwin is not False:
                verdict, why = 'CORRECT_LOST', 'row kept only foreign clauses; this own date was evicted by them'
            elif clean is not None and abs(v - clean) <= 3:
                verdict, why = 'CORRECT_LOST', f'agrees with the row clean median {clean}; zone median was polluted'
            elif isinstance(td, (int, float)) and abs(v - td) <= 3:
                verdict, why = 'CORRECT_LOST', f'agrees with Taqrib {td}'
            elif corro > 0 and inwin is not False:
                verdict, why = 'ALTERNATIVE_LOST', f'corroborated by {corro} other discarded own report(s)'
            elif inwin:
                verdict, why = 'ALTERNATIVE_LOST', 'own, parsed right, inside tabaqa window, uncorroborated'
            else:
                verdict, why = 'UNDECIDABLE', 'no window or outside it, and no corroboration'
        else:  # taqrib_unconfirmed: Taqrib confirmed by another candidate
            if corro > 0:
                verdict, why = 'ALTERNATIVE_LOST', f'competing report, corroborated by {corro} other discarded own report(s)'
            elif inwin is False:
                verdict, why = 'UNDECIDABLE', 'outside tabaqa window, uncorroborated'
            else:
                verdict, why = 'ALTERNATIVE_LOST', 'competing report, single attestation'
        kept = [pt(k) for k in (r.get('kept_points') or []) if isinstance(pt(k), (int, float))]
        chk = x['ref'] if verdict == 'OWN_MISPARSED' else v
        tol = 2 if verdict == 'OWN_MISPARSED' else 0.5
        if verdict in ('CORRECT_LOST', 'ALTERNATIVE_LOST', 'OWN_MISPARSED') and isinstance(chk, (int, float)) and any(abs(chk - k) <= tol for k in kept):
            why = f'{verdict} -> but the value {chk} is still in the kept set (a duplicate copy was discarded); ' + why
            verdict = 'NOT_LOST_STILL_KEPT'
        elif verdict == 'OWN_MISPARSED' and 'correct date lost' in why:
            verdict = 'CORRECT_LOST_VIA_MISPARSE'
        out.append({'row': row, 'entry': r.get('entry'), 'header': (r.get('header') or '').strip()[:60], 'reason': r['reason'],
                    'origin': r['origin'], 'value': r['value'], 'source': r.get('source'), 'clause': (r.get('clause') or '').replace('\n', ' ').strip(),
                    'tabaqa': tab, 'taqrib_death': td, 'med_death': r.get('med_death'), 'kept_points': r.get('kept_points'),
                    'b1_status': B1.get('status', ''), 'b1_clean_median': B1.get('med_without_foreign_or_artifacts', ''),
                    'verdict': verdict, 'evidence': why})
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, 'census_b2_rejected_classified.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    summ = {}
    for reason in TARGET:
        L = [o for o in out if o['reason'] == reason]
        summ[reason] = {'records': len(L), 'rows': len({o['row'] for o in L}),
                        'verdicts': dict(collections.Counter(o['verdict'] for o in L)),
                        'rows_with_correct_lost': len({o['row'] for o in L if o['verdict'] in ('CORRECT_LOST', 'CORRECT_LOST_VIA_MISPARSE')})}
    json.dump(summ, open(os.path.join(outdir, 'census_b2_summary.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(summ, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main(*sys.argv[1:8])
