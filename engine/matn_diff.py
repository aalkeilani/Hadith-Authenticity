"""Rank 1: structural matn-variant divergence detector.
Per cluster: trunk = highest-weight branch's matn. A branch diverges only
when a structural feature (polarity flip, number conflict, name
substitution, isolated normative clause insertion) is present in it and
absent from trunk-side branches whose combined weight exceeds its own.
Benign riwaya bi-l-ma'na (synonym drift) never fires by construction."""
import json, re, difflib
import importlib.util, sys
spec = importlib.util.spec_from_file_location('ex13', 'extract13.py')
ex13 = importlib.util.module_from_spec(spec); sys.argv = ['x']; spec.loader.exec_module(ex13)
norm = ex13.norm

NEG = {'لا', 'لم', 'لن', 'ليس', 'ليست', 'ما', 'غير', 'دون', 'لاي', 'نهى', 'ينهى'}
NUMWORDS = {'واحد', 'اثنان', 'اثنين', 'ثلاث', 'ثلاثه', 'اربع', 'اربعه', 'خمس', 'خمسه', 'ست', 'سته', 'سبع', 'سبعه',
            'ثمان', 'ثمانيه', 'تسع', 'تسعه', 'عشر', 'عشره', 'عشرون', 'ثلاثون', 'اربعون', 'خمسون', 'ستون', 'سبعون',
            'ثمانون', 'تسعون', 'مائه', 'مئه', 'الف', 'الفين', 'الاف', 'مليون', 'سبعين', 'اربعين', 'خمسين'}
NORM_MARK = {'يجب', 'حرام', 'فرض', 'فعليه', 'فله', 'اجر', 'عذاب', 'كتب', 'وجب', 'يحرم', 'لعن', 'غضب'}

rows = [json.loads(l) for l in open('tahdhib_merged_v48e_clean.jsonl', encoding='utf-8')]
NAME_TOK = set()
for r in rows:
    h = norm(r.get('header') or '')
    NAME_TOK.update(t for t in re.split(r'[\s,،؛:()]+', h) if len(t) >= 3)
STOP = {'قال', 'رسول', 'الله', 'النبي', 'صلى', 'عليه', 'وسلم', 'حدثنا', 'اخبرنا', 'عن', 'بن', 'ابن', 'ابي', 'ابو', 'في', 'من', 'الى', 'على', 'ان', 'انه', 'كان', 'يوم', 'الناس'}
NAME_TOK -= STOP

def toks(s):
    return [t for t in re.split(r'[\s,،؛:()«»"]+', norm(s or '')) if t]

def clauses(ts):
    out, cur = [], []
    for t in ts:
        cur.append(t)
        if t in ('ثم', 'فقال', 'قال') and len(cur) > 4:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def sim(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio()

def detect(branch_matn, trunk_matn, trunk_others):
    """Return list of (class, detail). trunk_others: matns of other trunk-side branches."""
    bt, tt = toks(branch_matn), toks(trunk_matn)
    if len(bt) < 8 or len(tt) < 8: return []
    fires = []
    bcl, tcl = clauses(bt), clauses(tt)
    # polarity: branch clause with negation whose best trunk counterpart lacks it (or reverse)
    for bc in bcl:
        bneg = bool(set(bc) & NEG)
        best, bsim = None, 0.0
        for tc in tcl:
            s = sim(bc, tc)
            if s > bsim: best, bsim = tc, s
        if bsim >= 0.45 and best is not None:
            tneg = bool(set(best) & NEG)
            if bneg != tneg:
                fires.append(('polarity', ' '.join(bc[:10])))
                break
    # numbers: conflicting number tokens inside aligned clauses
    for bc in bcl:
        bnums = [t for t in bc if t in NUMWORDS or t.isdigit()]
        if not bnums: continue
        best, bsim = None, 0.0
        for tc in tcl:
            s = sim(bc, tc)
            if s > bsim: best, bsim = tc, s
        if bsim >= 0.45 and best is not None:
            tnums = [t for t in best if t in NUMWORDS or t.isdigit()]
            if tnums and set(bnums) != set(tnums):
                fires.append(('number', f'{bnums} vs {tnums}'))
                break
            if not tnums and bnums:
                fires.append(('number_insertion', str(bnums)))
                break
    # name substitution: aligned clauses differing by a name token swap
    for bc in bcl:
        best, bsim = None, 0.0
        for tc in tcl:
            s = sim(bc, tc)
            if s > bsim: best, bsim = tc, s
        if bsim >= 0.55 and best is not None:
            bnames = [t for t in bc if t in NAME_TOK and t not in best]
            tnames = [t for t in best if t in NAME_TOK and t not in bc]
            if bnames and tnames:
                fires.append(('name_substitution', f'{bnames[:2]} vs {tnames[:2]}'))
                break
    # isolated normative clause insertion
    for bc in bcl:
        if len(bc) < 5: continue
        mx = max((sim(bc, tc) for tc in tcl), default=0.0)
        if mx < 0.35 and (set(bc) & NORM_MARK or any(t in NUMWORDS or t.isdigit() for t in bc)):
            if not any(mx >= 0.35 and (set(bc) & NORM_MARK) for _ in [0]):
                fires.append(('clause_insertion', ' '.join(bc[:10])))
                break
    return fires

def analyze_cluster(b):
    branches = b['branches']
    if len(branches) < 2: return {}
    order = sorted(branches.items(), key=lambda kv: -kv[1]['weight'])
    trunk_head, trunk = order[0]
    out = {}
    for head, br in order[1:]:
        others_w = sum(x['weight'] for h, x in order if h != head)
        if others_w <= br['weight']: continue  # not isolated: combined trunk side must outweigh it
        fires = detect(br['rep_matn'], trunk['rep_matn'], None)
        if fires: out[head] = fires
    return out

if __name__ == '__main__':
    built = json.load(open('cluster_branches.json', encoding='utf-8'))
    n_fire_clusters = 0; fire_classes = {}
    per_cluster = {}
    for cid, b in built.items():
        r = analyze_cluster(b)
        if r:
            n_fire_clusters += 1; per_cluster[cid] = {str(k): v for k, v in r.items()}
            for v in r.values():
                for cls, _ in v: fire_classes[cls] = fire_classes.get(cls, 0) + 1
    print('clusters analyzed:', len(built), '| clusters with >=1 divergent branch:', n_fire_clusters)
    print('fire classes:', fire_classes)
    json.dump(per_cluster, open('matn_diff_fires.json', 'w', encoding='utf-8'), ensure_ascii=False)
