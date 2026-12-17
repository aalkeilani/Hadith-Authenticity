"""Item E, round E2, decision 120: cross-reference (pointer) rows — Claude Code, for review
by Antigravity.

Role: analysis only, NO mutation (itemE2_apply.py step 'pointers' acts on RESOLVED rows).

Why: the backbone keeps al-Mizzi's cross-reference lines as rows of their own: «أبو بكرة
الثقفي صاحب النبي ﷺ، اسمه: نفيع ابن الحارث.» (row 6650), «أحمد بن أبي الحواري، هو: أحمد
بن عبد الله بن ميمون، يأتي فيما بعد.» (row 68). They are not entries — the man's entry is
elsewhere — but the graph builder and the binder treat them as narrators: 271 of the 422
pointer-like rows hold graph edges. A kin hop then lands on the pointer instead of the man
(«عبد الرحمن بن أبي بكرة، عن أبيه» resolves to 6650, not Abu Bakra's entry 5914), and the
man's evidence is split across two rows.

Rule (Tahdhib header text only; Taqrib is not an input):
 1. a pointer row: backbone (uid <= 9830), live, no printed entry number at its head, whose
    header gives an identity pointer «هو: X», «وهو: X», «اسمه/اسمها/واسمه: X» followed by a
    pointer verb («يأتي، سيأتي، تقدم، تقدمت») or by the end of the header; «في ترجمة X» (where a
    man is MENTIONED) is not an identity pointer;
 2. the header must hold no second entry after the pointer (an entry number «٣٠-», a sigla
    block «- د س:», a «•» item): such a row may be the FOLLOWING entry (row 596) — XREF_ENTRY,
    never tombstoned;
 3. X is read as a nasab (an «ابن …» pointer keeps the row's own ism) and matched to live
    backbone rows that are not pointer rows: AGREE on >= 2 positions (itemE2_taqrib_audit.compare)
    and confirmed by >= 3 agreeing positions, a shared true nisba, or a distinctive word of the
    pointer row's own name (its kunya / nisba / laqab, e.g. «الحواري», «بكره») in the target's
    header or its entry's own opening (before «روى عن»; itemE2_sahabi_audit.load_entry_text) —
    the kunya as a pair («أبو بكرة») or an «ال…» nisba/laqab word; laqab/nisba glossary lines
    («الأعرج: جماعة، منهم …») are not pointer rows;
    a pointer after a «•» counts only when the text before the bullet is the previous entry's
    tail («وقد تقدم في الأسماء», a «باب» heading) — else BULLET_HOLD (row 117: its own name comes
    first and the pointer is the next item's);
    the pointer's lead must be ONE name item (after the last «•» and its sigla; no list «منهم»,
    no «جماعة», no «عن:» mubham line, no sentence break);
 4. exactly one confirmed target -> RESOLVED; else AMBIG / NONE.

Inputs (cwd): tahdhib_merged_v49ksb.jsonl, itemE2_taqrib_audit.py, itemE2_sahabi_audit.py (+ its
extract13.py, tahdhib_pages.jsonl, tahdhib_toc.jsonl, asm_c.txt), graph edges for degree
(graph_v49g4_edges.jsonl, else graph_v49g3_edges.jsonl).
Output: itemE2_pointer_audit.jsonl (row, verdict, pointer text, target, degree). stdlib only.
"""
import json, re, os, collections, importlib.util

spec = importlib.util.spec_from_file_location('ta', 'itemE2_taqrib_audit.py')
ta = importlib.util.module_from_spec(spec); spec.loader.exec_module(ta)

HARAKAT = re.compile(r'[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]')
def light(s):
    """Matching form that KEEPS punctuation (ta.norm drops it)."""
    s = HARAKAT.sub('', s or '')
    s = re.sub('[أإآٱ]', 'ا', s).replace('ة', 'ه').replace('ى', 'ي')
    return re.sub(r'\s+', ' ', s).strip()

PTR = re.compile(r'(?:^|[،,.]\s*|\s)(?:و?هو|و?اسمه|و?اسمها)\s*:?\s*(?P<x>[^،,.(:]{3,80})')
VERB = re.compile(r'^[\s،,]*(?:و?(?:يأتي|ياتي|سيأتي|سياتي|تقدم|تقدمت|تأتي|تاتي))')
ENTRY_AFTER = re.compile(r'[0-9٠-٩]{1,5}\s*[-–]|[0-9٠-٩]{2,5}\s+(?:\(?[^\s:()]{1,5}\)?\s+){0,6}\(?[^\s:()]{1,5}\)?\s*:|•|(?:^|\s)[-–]\s*(?:\(?[^\s:()]{1,5}\)?\s+){0,6}\(?[^\s:()]{1,5}\)?\s*:')
STOPW = {'بن', 'ابن', 'ابو', 'ابي', 'ام', 'الله', 'عبد', 'بنت', 'هو', 'وهو', 'اسمه', 'اسمها', 'صاحب', 'النبي', 'رسول'}

def pointer_of(h):
    """(lead, X, rest) when the header is a single identity-pointer line, else None / 'XREF_ENTRY'."""
    hl = light(h)
    if re.match(r'\s*[0-9٠-٩]', hl) or re.match(r'\s*\S+\s*:', hl) or 'جماعه' in hl:
        return None                           # an entry, or a laqab / nisba glossary line («الأعرج: جماعة، منهم …»)
    m = PTR.search(hl)
    if not m or 'في ترجمه' in hl[:m.start()]:
        return None
    lead, x, rest = hl[:m.start()], m.group('x').strip(), hl[m.end():]
    if '•' in lead:                           # «… وقد تقدم في الأسماء . • د س ق: أبو عامر الهوزني، اسمه: …»
        pre = lead.split('•', 1)[0]
        if not re.search(r'تقدم في الاسماء|^\s*باب ', pre):
            return 'BULLET_HOLD'              # the row's own name precedes the bullet (row 117): the pointer is the next item's
        lead = ta.SIGLA_BLOCK.sub('', lead.rsplit('•', 1)[1], count=1)
    lead = lead.strip(' ،,')
    if (not lead or len(lead) > 70 or '.' in lead or re.search(r'(?<!\w)عن\s*:|منهم|جماعه|روي|روى', lead)):
        return None                           # the lead must be ONE name, not a list, a gloss or a mubham line
    if not (VERB.match(rest) or len(rest.strip(' .،')) <= 3):
        return None
    if ENTRY_AFTER.search(rest):
        return 'XREF_ENTRY'
    return lead, x, rest

if __name__ == '__main__':
    rows = [json.loads(l) for l in open('tahdhib_merged_v49ksb.jsonl', encoding='utf-8')]
    sp = importlib.util.spec_from_file_location('sa', 'itemE2_sahabi_audit.py')
    sa = importlib.util.module_from_spec(sp); sp.loader.exec_module(sa)
    text = sa.load_entry_text(rows)        # entry openings: stored headers are truncated (Abu Bakra 5914)
    ef = 'graph_v49g4_edges.jsonl' if os.path.exists('graph_v49g4_edges.jsonl') else 'graph_v49g3_edges.jsonl'
    deg = collections.Counter()
    for l in open(ef, encoding='utf-8'):
        o = json.loads(l); deg[o['student']] += 1; deg[o['teacher']] += 1
    B = 9830
    live = [i for i in range(B + 1) if rows[i].get('merged_into') is None]
    ptr = {i: pointer_of(rows[i].get('header')) for i in live}
    ptr = {i: p for i, p in ptr.items() if p}
    htoks = {i: ta.header_toks(rows[i].get('header')) for i in live}
    hnas = {i: ta.nasab(t) for i, t in htoks.items()}
    idx = collections.defaultdict(list)
    for i in live:
        if i not in ptr and len(hnas[i]) >= 2:
            idx[tuple(hnas[i][:2])].append(i)
    out, cnt = [], collections.Counter()
    for p, v in sorted(ptr.items()):
        rec = {'row': p, 'degree': deg[p], 'header': (rows[p].get('header') or '')[:160]}
        if v in ('XREF_ENTRY', 'BULLET_HOLD'):
            rec['verdict'] = v
        else:
            lead, x, rest = v
            xt = ta.norm(x).split()
            lt = ta.header_toks(lead) or ta.norm(lead).split()
            if xt and xt[0] in ('ابن', 'بن') and lt:
                xt = [ta.nasab(lt)[0].split()[-1] if ta.nasab(lt) else lt[0]] + xt
            X = ta.nasab(xt)
            ln = ta.norm(lead).split()
            # confirming words: the lead's kunya as a pair («ابو بكره») and its «ال…» nisba/laqab words
            distinct = {f'{ln[k]} {ln[k + 1]}' for k in range(len(ln) - 1) if ln[k] in ('ابو', 'ابي', 'ام')}
            distinct |= {t for t in ln if t.startswith('ال') and len(t) > 3 and t not in ('الله', 'الرحمن')} - set(xt)
            conf = []
            if len(X) >= 2:
                for j in idx.get(tuple(X[:2]), []):
                    vj, nj = ta.compare(hnas[j], X)
                    if vj != 'AGREE':
                        continue
                    own = ta.norm(rows[j].get('header') or '')[:400] + ' ' + sa.opening(text.get(j, ''))[:600]
                    own = ' ' + ta.norm(re.split(r'روي عن|روى عن|روت عن', own)[0]) + ' '   # the target's OWN opening, never its teacher list
                    hit = any(f' {d} ' in own for d in distinct)
                    why = ('nasab3' if nj >= 3 else
                           'nisba' if ta.nisbas(htoks[j]) & ta.nisbas(xt + ta.norm(lead).split()) else
                           'lead_word' if hit else None)
                    if why:
                        conf.append({'row': j, 'shared': nj, 'why': why, 'degree': deg[j]})
            rec.update(pointer_text=x, pointer_nasab=X, candidates=conf)
            rec['verdict'] = 'RESOLVED' if len(conf) == 1 else 'AMBIG' if conf else 'NONE'
            if len(conf) == 1:
                rec['target'] = conf[0]['row']
        cnt[rec['verdict']] += 1
        out.append(rec)
    with open('itemE2_pointer_audit.jsonl', 'w', encoding='utf-8', newline='\n') as f:
        for rec in out:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    withdeg = collections.Counter(r['verdict'] for r in out if r['degree'] > 0)
    print('pointer rows', len(out), dict(cnt), '| with edges', dict(withdeg),
          '| edges on RESOLVED rows', sum(r['degree'] for r in out if r['verdict'] == 'RESOLVED'))
