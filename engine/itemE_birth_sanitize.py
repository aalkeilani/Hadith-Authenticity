"""Item E (residue sweep): birth-year sanitization — Claude Code, for review by Antigravity.

Role: rule-based repair of the `birth` field of the narrator dataset (never a hand edit).
The Step-1A sanitization (round 94ff.) cleaned death dates only; births still carry two
extraction defects, found while auditing era-gate failures of the Item-E unresolved pairs:

 R1 «U عشرة ومئة» parsed as U + 10x100. stage1_extract.parse_year applies its
    «UNIT مئة» = UNIT*100 rule to عشرة too, so «ولد سنة سبع عشرة ومئة» (117) became 1007.
    The mapping is exact for this century: 1000+U -> 110+U (U = 1..9).  [parse_year is fixed
    in engine/extraction/stage1_extract.py in the same round, so a re-extraction agrees.]
 R2 a birth at or after the row's median death (or > 400) after R1 is unusable: set to None
    (neutral — era_strict then falls back to death gaps / tabaqa eras, as for any undated
    birth). Births are never invented or moved.

Effect on the pipeline: `birth` is read only by graph_rebuild_g8.era_strict (and
descendants); a defective birth after the teacher's death makes every older teacher fail
the strict era gate.

Usage: python engine/itemE_birth_sanitize.py IN.jsonl OUT.jsonl [--report changes.jsonl]
Input/stack: tahdhib_merged_v49ks.jsonl (canonical). Output keeps every other field and the
row order byte-for-byte; each changed row gets `birth_sanitized: {"from": old, "rule": "R1"|"R2"}`.
stdlib only.
"""
import json, sys


def fix_birth(r):
    b = r.get('birth')
    if not isinstance(b, (int, float)) or not b:
        return None
    d = r.get('med_death')
    if 1001 <= b <= 1009 and b == int(b):
        nb = int(b) - 890
        if d is None or nb < d:
            return nb, 'R1'
        return None, 'R2'
    if b > 400 or (isinstance(d, (int, float)) and b >= d):
        return None, 'R2'
    return None


def main(argv):
    src, dst = argv[0], argv[1]
    rep = argv[argv.index('--report') + 1] if '--report' in argv else None
    out, changes = [], []
    with open(src, encoding='utf-8') as f:
        for i, line in enumerate(f):
            r = json.loads(line)
            fx = fix_birth(r)
            if fx is not None:
                old = r['birth']
                r['birth'] = fx[0]
                r['birth_sanitized'] = {'from': old, 'rule': fx[1]}
                changes.append({'row': i, 'header': (r.get('header') or '').strip()[:70], 'from': old,
                                'to': fx[0], 'rule': fx[1], 'med_death': r.get('med_death')})
                line = json.dumps(r, ensure_ascii=False) + '\n'
            out.append(line if line.endswith('\n') else line + '\n')
    with open(dst, 'w', encoding='utf-8', newline='\n') as f:
        f.writelines(out)
    if rep:
        with open(rep, 'w', encoding='utf-8', newline='\n') as f:
            for c in changes:
                f.write(json.dumps(c, ensure_ascii=False) + '\n')
    by = {}
    for c in changes:
        by[c['rule']] = by.get(c['rule'], 0) + 1
    print(f'rows {len(out)} | births changed {len(changes)} {by}')


if __name__ == '__main__':
    main(sys.argv[1:])
