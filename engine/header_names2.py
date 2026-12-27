"""header_names2 (review 134, finding 1): header_names1 with stops that keep other people's words out.

What it is for: extract13.py stores sec['header'][:120], so a long name loses its end (al-Ḥumaydī 2863 stops before
«الحميدي»). This script reads the entry text again and writes the nisba, laqab and kunya that follow the cut. No narrator
row is edited; fusion_v49e17.py adds the words to the full-header match only.

Review 134 found that 105 of the 262 rows of header_names_v1.jsonl held a word that was not the man's own (a critic, a
student, a husband, the next entry of a list, prose). Changes:
  - a row with a list bullet «•» in its header or its text is skipped (it holds several entries);
  - the text ends at the first full stop after which the name does not go on, and at more openers of kin, office, critic and prose (NAME_END). «مولاهم» does not end it («القرشي مولاهم، أبو محمد»);
  - a kunya or nisba is read only up to there, and a kunya given as a variant («ويقال: أبو X», «وقيل: أبو X») is not taken:
    «ويقال: أبو الطفيل» sent 33 hops of ʿĀmir b. Wāthila to al-Barāʾ b. ʿĀzib;
  - the cut is found by matching the end of the header in the text, not by its length;
  - in a clause with «بن» only a word in «ال...ي» counts (a nisba): «زيد اللات», «ماء السماء», «امرئ القيس» are ancestors.
    In a clause without «بن» any word with the article counts («الفقيه», «الأعور»), except NOT_NAME.

Role: input of the binder. Stdlib only, deterministic.
Inputs (cwd): graph_rebuild_g12.py (its span code, run up to the list extraction) and that script's inputs:
  tahdhib_merged_v49ksc.jsonl, asm_c.txt, spans_c.json and the others in its header.
Output: header_names_v2.jsonl, one record per row: {uid, name, text}. `name` is what the binder appends to the header;
  `text` is the normalized text it was taken from, for reading."""
import json
import os
import re

os.environ['G12_TAG'] = 'names'
os.environ.pop('G12_RULES', None)
_src = open('graph_rebuild_g12.py', encoding='utf-8').read()
exec(compile(_src[:_src.index('raw_lists = {}')], 'g12_head', 'exec'))   # rows, norm, span_of

CUT = 120
PUNCT = '.,؛:()[]«»-'
# words that end the name (with or without «و»): kin, masters, companions, offices, critics, prose
_END = '''مولي مولاه مولاها والد والده والدة اخو اخي اخت اخوه جد جده جدة عم عمه عمة خال خاله خالة خالها ختن زوج زوجه
زوجة امه امها امراه امراة بنت ابنها ابنه ابنته ربيب ربيبه حليف حلفاء جار جليس صاحب صاحبه كاتب وراق حاجب خادم مؤذن امام
قاضي امير احد نزيل سكن نزل قدم اصله وهو وهي هو هي كان كانت قال قاله قالت روي روى روت سمع يروي حديثه حديثها حدثنا اخبرنا
له لها من ان انه انها عن في لان ذكره ذكرها نسبه نسبها راي ادرك ولد ولدت تزوجها شهد شهدت هاجرت سالت مات توفي قتل هكذا
استعمله حكي حكت وثقه ضعفه كناه سماه يعرف المعروف تابعي ارسل يعد غير انما كذا هذا هذه ذكر فيما المهمله المعجمه بسكون بفتح بضم بكسر ثم بعد قبل حين لما الذي التي'''.split()
NAME_END = re.compile(r'(?:^|\s)[(«]?و?(?:' + '|'.join(sorted(set(_END), key=len, reverse=True))
                      + r'|ابن اخي|ابن اخت|ابن عم|ابن بنت|ابو امه|ابن خال)(?=[\s:،.)]|$)')
NOT_NAME = set('''الي الله الاول الثاني الثالث الاخر النبي المؤمنين الصحيح الاصل المسجد القضاء الفتح الجاهليه السبعه الائمه
الاعلام الحفاظ الاسلام الدين الاكبر الاصغر العشره المشهود المشهور المشهوره الكتاب العلم الشام العراق الكوفه البصره المدينه
الجزيره اليمن الحديث القران الرجال السنه الحب الاسم الكنيه الاسد'''.split())
# a full stop ends the name unless the name goes on after it («... بن عمرو . ويقال: عيذ الله بن ...», «... الزهري . أبو محمد»)
STOP_AT = re.compile(r'\.(?=\s|$|[^\s\d])(?!\s*(?:و?يقال|و?قيل|بن|ابن|ابو|ال[^\s،.]+ي(?=[\s،.])))')
ALT = {'يقال', 'ويقال', 'قيل', 'وقيل'}
SON = {'بن', 'ابن', 'بنت'}


def own_words(before, text):
    """The nisba, laqab and kunya words of `text`; `before` is the header up to the cut word."""
    toks = re.sub(r'\s*،\s*', ' ، ', text).split()
    ctx = re.sub(r'\s*،\s*', ' ، ', before).split()
    last = ctx[len(ctx) - ctx[::-1].index('،'):] if '،' in ctx else ctx
    chain = bool(SON & set(last))
    alt = any(w.strip(PUNCT) in ALT for w in last)
    prev = (ctx[-1].strip(PUNCT) if ctx else '')
    prev2 = (ctx[-2].strip(PUNCT) if len(ctx) > 1 else '')
    out, k = [], 0
    while k < len(toks):
        w = toks[k].strip(PUNCT)
        if toks[k] == '،':
            chain = alt = False
        elif w in ALT:
            alt = True
        elif w in SON:
            chain = True
        elif prev in ('ابو', 'وابو'):                          # «أبو X»: X is read with its kunya word
            if prev2 not in SON and not alt and (not w.startswith('ال') or len(w) > 3):
                full = [w]
                if w in ('عبد', 'عبيد') and k + 1 < len(toks) and toks[k + 1] != '،':
                    k += 1
                    full.append(toks[k].strip(PUNCT))
                out += [('ابو', *full)]
                w = full[-1]
        elif w.startswith('ال') and len(w) > 4 and w not in NOT_NAME and prev not in SON | {'ابي', 'ابا', 'عبد', 'عبيد', 'بيت'}:
            if not chain or w.endswith('ي'):
                out.append((w,))
        prev2, prev = prev, w
        k += 1
    have = {w.strip(PUNCT) for w in ctx}
    seen, name = set(), []
    for item in out:
        if item in seen or (len(item) == 1 and item[0] in have):
            continue
        seen.add(item)
        name += item
    return name


def restored(uid):
    """(record or None, reason)"""
    raw = rows[uid].get('header') or ''
    if len(raw) != CUT:
        return None, 'not cut'
    span = span_of(uid)
    if not span:
        return None, 'entry not placed'
    head = norm(raw)
    if '•' in raw or '•' in span[:len(head) + 200]:
        return None, 'list of entries'
    # the header without its last word, which the cut may have split; its end is looked up in the text
    before = head[:head.rstrip().rfind(' ')]
    body = re.sub(r'^.{0,30}?:\s', '', before) if ':' in before[:30] else before
    if NAME_END.search(body, 2) or STOP_AT.search(body):
        return None, 'name ends before the cut'
    p = span[:1500].find(before[-24:])
    if p < 0:
        return None, 'cut not found in the text'
    text = span[p + len(before[-24:]):p + 400]
    for stop in (STOP_AT, re.compile(r'[\n(•]')):
        m = stop.search(text)
        text = text[:m.start()] if m else text
    m = NAME_END.search(text)
    text = (text[:m.start()] if m else text).strip()
    name = own_words(before, text)
    return ({'uid': uid, 'name': ' '.join(name), 'text': text}, 'restored') if name else (None, 'nothing to add')


if __name__ == '__main__':
    out, why = [], {}
    for i in range(min(9831, len(rows))):
        rec, reason = restored(i)
        why[reason] = why.get(reason, 0) + 1
        if rec:
            out.append(rec)
    with open('header_names_v2.jsonl', 'w', encoding='utf-8', newline='\n') as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(why, '| words', sum(len(r['name'].split()) for r in out))
