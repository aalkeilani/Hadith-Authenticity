"""Rank 1 detector v3: df-filtered name lexicon, stricter polarity.
- matns cleaned of edition apparatus (⦗n⦘ markers, bracketed digits)
- apparatus clauses (حدثنا/اخبرنا/سمعت chains) excluded from comparison
- NAME lexicon from truncated name phrases only, verbs stoplisted
- polarity/number classes require a shared content token in the aligned clause
Output: fires keyed {cid: {hub: {head: [[class, detail], ...]}}}"""
import json, re, difflib
import importlib.util, sys
spec = importlib.util.spec_from_file_location('ex13', 'extract13.py')
ex13 = importlib.util.module_from_spec(spec); sys.argv = ['x']; spec.loader.exec_module(ex13)
norm = ex13.norm
from daraq_bind import NAME_TOKS

NEG = {'لا', 'لم', 'لن', 'ليس', 'ليست', 'ما', 'غير', 'دون', 'نهى', 'ينهى'}
NUMWORDS = {'واحد', 'اثنان', 'اثنين', 'ثلاث', 'ثلاثه', 'اربع', 'اربعه', 'خمس', 'خمسه', 'ست', 'سته', 'سبع', 'سبعه',
            'ثمان', 'ثمانيه', 'تسع', 'تسعه', 'عشر', 'عشره', 'عشرون', 'ثلاثون', 'اربعون', 'خمسون', 'ستون', 'سبعون',
            'ثمانون', 'تسعون', 'مائه', 'مئه', 'الف', 'الفين', 'الاف', 'سبعين', 'اربعين', 'خمسين'}
NORM_MARK = {'يجب', 'حرام', 'فرض', 'فعليه', 'فله', 'اجر', 'عذاب', 'وجب', 'يحرم'}
APPARATUS = {'حدثنا', 'اخبرنا', 'حدثني', 'سمعت', 'انبانا', 'قالا', 'قالوا'}
VERBS = {'قال', 'قالت', 'فقال', 'فقالت', 'كان', 'كانت', 'يكون', 'جاء', 'جاءت', 'ذهب', 'راى', 'رايت', 'سمع', 'اخذ', 'جعل', 'يجعل',
         'نظر', 'ينظر', 'قام', 'قعد', 'دخل', 'خرج', 'اكل', 'شرب', 'صلى', 'يصلي', 'فعل', 'يفعل', 'امر', 'نهى', 'سال', 'اجاب'}
NAME_TOK = set()
for ts in NAME_TOKS:
    NAME_TOK.update(t for t in ts if len(t) >= 3)
NAME_TOK -= VERBS
NAME_TOK -= {'رسول', 'الله', 'النبي', 'حدثنا', 'اخبرنا', 'يوم', 'الناس', 'المسلمين', 'المؤمنين', 'اصحاب', 'اهل', 'بني', 'عبد', 'محمد', 'احمد'}
CONTENT_STOP = NEG | {'في', 'من', 'الى', 'على', 'عن', 'ان', 'انه', 'ما', 'لا', 'ثم', 'قد', 'لقد', 'و', 'او', 'بل', 'لكن', 'حتى', 'اذا', 'لما', 'كل', 'اي', 'هو', 'هي', 'ذاك', 'ذلك', 'هذا', 'هذه'}

def clean(s):
    s = re.sub(r'⦗[^⦘]*⦘', ' ', s or '')
    s = re.sub(r'\[\d+\]|\b\d+\b', ' ', s)
    return s

def toks(s):
    return [t.strip('.') for t in re.split(r'[\s,،؛:()«»"]+', norm(clean(s))) if t.strip('.')]

def clauses(ts):
    out, cur = [], []
    after_qal = False
    for t in ts:
        cur.append(t)
        if t in ('ثم', 'فقال', 'قال') and len(cur) > 4:
            out.append((cur, after_qal)); cur = []
            after_qal = t in ('فقال', 'قال')
    if cur: out.append((cur, after_qal))
    kept = []
    for c, aq in out:
        if set(c) & APPARATUS: continue
        if aq and len(c) >= 2 and c[1] in ('وقد', 'قد'): continue  # narrator comment (قال X: وقد...)
        kept.append(c)
    return kept

def content(ts):
    return {t for t in ts if t not in CONTENT_STOP and len(t) >= 3}

def best_match(bc, tcl):
    best, bsim = None, 0.0
    for tc in tcl:
        s = difflib.SequenceMatcher(None, bc, tc).ratio()
        if s > bsim: best, bsim = tc, s
    return best, bsim

# keep only tokens that are rare in the matn corpus (names are; verbs are not)
_df = {}
for _l in open('matn_units.jsonl', encoding='utf-8'):
    _u = json.loads(_l)
    for _t in set(toks(_u['matn'])):
        _df[_t] = _df.get(_t, 0) + 1
NAME_TOK = {t for t in NAME_TOK if _df.get(t, 0) <= 300}

def detect(branch_matn, trunk_matn):
    bt, tt = toks(branch_matn), toks(trunk_matn)
    if len(bt) < 8 or len(tt) < 8: return []
    fires = []
    bcl, tcl = clauses(bt), clauses(tt)
    for bc in bcl:
        best, bsim = best_match(bc, tcl)
        if best is None: continue
        shared = content(bc) & content(best)
        if bsim >= 0.5 and len(shared) >= 2:
            if bool(set(bc) & NEG) != bool(set(best) & NEG):
                fires.append(('polarity', ' '.join(bc[:10]))); break
    for bc in bcl:
        bnums = [t for t in bc if t in NUMWORDS]
        if not bnums: continue
        best, bsim = best_match(bc, tcl)
        if best is None or bsim < 0.5 or not (content(bc) & content(best)): continue
        tnums = [t for t in best if t in NUMWORDS]
        if tnums and set(bnums) != set(tnums):
            fires.append(('number', f'{bnums} vs {tnums}')); break
        if not tnums:
            fires.append(('number_insertion', str(bnums))); break
    for bc in bcl:
        best, bsim = best_match(bc, tcl)
        if best is None or bsim < 0.6 or not (content(bc) & content(best)): continue
        bnames = [t for t in bc if t in NAME_TOK and t not in best]
        tnames = [t for t in best if t in NAME_TOK and t not in bc]
        if bnames and tnames:
            fires.append(('name_substitution', f'{bnames[:2]} vs {tnames[:2]}')); break
    for bc in bcl:
        if len(bc) < 5: continue
        mx = max((difflib.SequenceMatcher(None, bc, tc).ratio() for tc in tcl), default=0.0)
        if mx < 0.35 and (set(bc) & NORM_MARK or any(t in NUMWORDS for t in bc)):
            fires.append(('clause_insertion', ' '.join(bc[:10]))); break
    return fires

def analyze_level(branches):
    order = sorted(branches.items(), key=lambda kv: -kv[1]['weight'])
    if len(order) < 2: return {}
    trunk = order[0][1]
    out = {}
    for head, br in order[1:]:
        others_w = sum(x['weight'] for h, x in order if h != head)
        if others_w <= br['weight']: continue
        fires = detect(br['rep_matn'], trunk['rep_matn'])
        if fires: out[head] = fires
    return out

if __name__ == '__main__':
    built = json.load(open('cluster_branches2.json', encoding='utf-8'))
    per = {}; nlv = 0
    classes = {}
    for cid, levels in built.items():
        for hub, branches in levels.items():
            r = analyze_level({int(h): b for h, b in branches.items()})
            if r:
                per.setdefault(cid, {})[hub] = {str(k): v for k, v in r.items()}
                for v in r.values():
                    for cls, _ in v: classes[cls] = classes.get(cls, 0) + 1
            nlv += 1
    print('levels analyzed:', nlv, '| (cluster,hub,head) fires:', sum(len(x) for lv in per.values() for x in lv.values()))
    print('fire classes:', classes)
    json.dump(per, open('matn_diff_fires3.json', 'w', encoding='utf-8'), ensure_ascii=False)
