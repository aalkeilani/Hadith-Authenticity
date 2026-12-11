"""Segment al-Jarh wa-al-Ta'dil (book 1615) into numbered entries.

Entries begin at line starts: '<arabic-indic number> - <name>...'.
Output: jarh_entries.jsonl {idx, num, header_raw, body}
"""
import re, json

AR = '٠١٢٣٤٥٦٧٨٩'
def ar2int(s):
    return int(''.join(str(AR.index(c)) for c in s))

CUES = ['روى عن', 'روى عنه', 'سمعت أبي', 'حدثنا', 'سألت', 'أخبرنا', 'ذكره أبي', 'قال أبو محمد']

def main():
    txt = open('jarh_wa_tadil.txt', encoding='utf-8').read()
    txt = re.sub(r'--- \[صفحة \d+\] ---', '\n', txt)
    pat = re.compile(r'^([٠-٩]{1,5})\s*-\s+', re.M)
    ms = list(pat.finditer(txt))
    out = []
    for i, m in enumerate(ms):
        start = m.end()
        end = ms[i + 1].start() if i + 1 < len(ms) else len(txt)
        body = txt[start:end].strip()
        if len(body) < 8:
            continue
        cut = len(body)
        for cue in CUES:
            j = body.find(cue)
            if 0 <= j < cut:
                cut = j
        header = body[:min(cut, 110)].strip()
        out.append({'idx': len(out), 'num': ar2int(m.group(1)), 'header_raw': header, 'body': body})
    with open('jarh_entries.jsonl', 'w', encoding='utf-8') as f:
        for e in out:
            f.write(json.dumps(e, ensure_ascii=False) + '\n')
    print('entries:', len(out))
    for e in out[1000:1003]:
        print(e['num'], '|', e['header_raw'][:60], '| body', len(e['body']))

if __name__ == '__main__':
    main()
