"""Resolution quality check (no labels): for PAIR scopes of form «X بن Y», does the resolved teacher's
own name open with the same ism + father? Plus: share of resolutions onto unanchored (chunk) rows.
Compares rank5b (canonical) and rank8 on the same groups."""
import json, collections
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\ent21'
src = open(S + r'\fit_pass2_rank8.py', encoding='utf-8').read()
src = src[:src.index("par = json.load(open('fit_pass1_ent21_params.json'")]
ns = {'__name__': 'x'}; exec(src, ns)
rows, norm, NT, nasab, ANCH, COMP = ns['rows'], ns['_norm'], ns['_NT'], ns['_nasab'], ns['_ANCH'], ns['_COMP']
def recs(f):
    return [json.loads(l) for l in open(f, encoding='utf-8')]
def scopes(s):
    return sorted({str(g.get('scope_teacher')) for g in rows[s]['groups'] if g.get('scope_kind') == 'PAIR' and g.get('grm_eligible')})
for name, f in (('rank5b', r'C:\Hadith-Authenticity\data\canonical\pass2_delta_pair_rank5b.jsonl'), ('rank8', S + r'\pass2_delta_pair_rank8.jsonl')):
    R = recs(f)
    pairs = {(d['student_uid'], d['teacher_uid']) for d in R}
    n_x, n_ok, n_unanch = 0, 0, 0
    for s, t in pairs:
        if not ANCH[t]: n_unanch += 1
        for sc in scopes(s):
            nt = norm(sc).split()
            while nt and nt[0] in ns['_REL_LEAD']: nt = nt[1:]
            if len(nt) >= 3 and nt[1] in ('بن', 'ابن') or (len(nt) >= 4 and nt[0] in COMP and nt[2] in ('بن', 'ابن')):
                want = nasab(nt)[:2]
                if nasab(NT[t])[:2] == want:
                    n_ok += 1; n_x += 1; break
        else:
            # count a pair as X-bin-Y-checkable if any of its student's scopes is of that form
            if any((lambda nt: len(nt) >= 3 and nt[1] in ('بن', 'ابن'))(norm(sc).split()) for sc in scopes(s)):
                n_x += 1
    print(f'{name}: distinct (student, teacher) pairs {len(pairs)} | onto unanchored rows {n_unanch} | '
          f'«X بن Y» pairs with matching ism+father {n_ok}/{n_x}')
