import re, json
import fusion_v49e20 as A
def units(b):
    if b != 'ahmad':
        yield from A.load_units(b); return
    src = open('musnad_fusion15.py', encoding='utf-8').read(); M = {}; i = src.index('RE_QATII'); exec('import re\n' + src[i:src.index('KIN = ')], M)
    for u in map(json.loads, open('musnad_units.jsonl', encoding='utf-8')):
        if not u.get('continuation'): yield u['num'], M['normalize_unit'](u['body'][:3000])[0]
