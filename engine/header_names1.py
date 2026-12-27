"""header_names1 (decision 129, rule A): the part of a man's own name that the 120-character header cut off.

extract13.py stores sec['header'][:120], so a long name loses its end: al-Ḥumaydī's row 2863 stops before
«الحميدي». This script reads the entry text again and writes the words of the name that follow the cut. It changes no
row of the narrator table; the binder (fusion_v49e17.py) adds the words to the full-header match only.

A row qualifies when its header has exactly 120 characters, the graph builder places its entry in the assembly text,
and the header has not left the name before the cut (no word of NAME_END in it). The text after the cut is read up to
the first word of NAME_END. Kept: the words with the article (nisba, laqab), and the kunya «أبو X» when it is not after
«بن» / «ابن» (then it names an ancestor). Everything else in the text (ancestors, prose) is dropped.

Role: input of the binder. Stdlib only, deterministic.
Inputs (cwd): graph_rebuild_g12.py (its span code, run up to the list extraction) and that script's inputs:
  tahdhib_merged_v49ksc.jsonl, asm_c.txt, spans_c.json and the others in its header.
Output: header_names_v1.jsonl, one record per row: {uid, name, text}. `name` is what the binder appends to the header
  («القرشي الاسدي ابو بكر الحميدي المكي»); `text` is the normalized span text it was taken from, for reading."""
import json
import os
import re

os.environ['G12_TAG'] = 'names'
os.environ.pop('G12_RULES', None)
_src = open('graph_rebuild_g12.py', encoding='utf-8').read()
exec(compile(_src[:_src.index('raw_lists = {}')], 'g12_head', 'exec'))   # rows, norm, span_of

CUT = 120
# words that end the name: kin, masters, companions, offices, prose
NAME_END = re.compile(
    r'(?:^|\s)[(«]?(?:و?مولي|و?والد|و?اخو|و?اخي|و?ابن اخي|و?ابن اخت|و?ابن عم|و?ابو امه|و?جد|و?عم|و?خال|و?ختن|و?زوج|كاتب'
    r'|وراق|صاحب|جليس|وهو|و?كان|و?قال|و?روي|روت|و?سمع|و?يروي|و?حديثه|له|من|ان|انه|عن|في|لان|ذكره|سكن|نزل|قدم|امير'
    r'|قاضي|مات|قتل|شهد)(?=[\s:،.]|$)')
NOT_NAME = {'الي', 'الله', 'الاول', 'الثاني', 'الذي', 'التي'}


def restored(uid):
    raw = rows[uid].get('header') or ''
    if len(raw) != CUT:
        return None
    span = span_of(uid)
    head = norm(raw)
    if not span or NAME_END.search(head, 14):
        return None
    span = span[:1500]
    text = span[max(0, len(head) - 12):]           # a few characters back: the word at the cut is read whole
    m = NAME_END.search(text)
    if m:
        text = text[:m.start()]
    text = text[text.find(' ') + 1:].strip() if ' ' in text else ''
    text = text[:300]
    have = {w.strip('.,،؛:()[]«»-') for w in head.split()[:-1]}
    toks = [x for x in (x.strip('.,،؛:()[]«»-') for x in text.split()) if x]
    name = []
    for k, w in enumerate(toks):
        prev = toks[k - 1] if k else ''
        if prev in ('بن', 'ابن', 'بنت'):
            continue
        if w in ('ابو', 'ابا') and k + 1 < len(toks):
            name += ['ابو'] + toks[k + 1:k + (3 if toks[k + 1] in ('عبد', 'عبيد') else 2)]
        elif w.startswith('ال') and len(w) > 4 and w not in NOT_NAME and prev not in ('ابو', 'ابا', 'ابي', 'عبد', 'عبيد', 'بيت') \
                and w not in have and w not in name:
            name.append(w)
    return {'uid': uid, 'name': ' '.join(name), 'text': text} if name else None


if __name__ == '__main__':
    out = [r for r in (restored(i) for i in range(min(9831, len(rows)))) if r]
    with open('header_names_v1.jsonl', 'w', encoding='utf-8', newline='\n') as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(f'rows with a restored name: {len(out)}; words: {sum(len(r["name"].split()) for r in out)}')
