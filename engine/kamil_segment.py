"""Segment al-Kamil fi Du'afa' al-Rijal (book 4609) into entries.
Numbered headers at line starts, both '130 - name' and '130- name'.
Output: kamil_entries.jsonl (bodies de-vocalized for extraction).
"""
import re, json, unicodedata

AR = '٠١٢٣٤٥٦٧٨٩'
def ar2int(s):
    return int(''.join(str(AR.index(c)) for c in s))

def devoc(s):
    s = unicodedata.normalize('NFKC', s)
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return s

CUES = ['سمعت', 'حدثنا', 'قال', 'قال الشيخ']

def main():
    txt = open('kamil.txt', encoding='utf-8').read()
    txt = re.sub(r'--- \[صفحة \d+\] ---', '\n', txt)
    txt = devoc(txt)
    pat = re.compile(r'^([٠-٩]{1,5})\s*-\s+', re.M)
    ms = list(pat.finditer(txt))
    out = []
    for i, m in enumerate(ms):
        start = m.end()
        end = ms[i + 1].start() if i + 1 < len(ms) else len(txt)
        body = txt[start:end].strip()
        if len(body) < 20:
            continue
        cut = len(body)
        for cue in CUES:
            j = body.find(cue)
            if 0 <= j < cut:
                cut = j
        header = body[:min(cut, 100)].strip()
        out.append({'idx': len(out), 'num': ar2int(m.group(1)), 'header_raw': header, 'body': body})
    with open('kamil_entries.jsonl', 'w', encoding='utf-8') as f:
        for e in out:
            f.write(json.dumps(e, ensure_ascii=False) + '\n')
    print('kamil entries:', len(out))
    for e in out[100:102]:
        print(e['num'], '|', e['header_raw'][:56], '| body', len(e['body']))

if __name__ == '__main__':
    main()
