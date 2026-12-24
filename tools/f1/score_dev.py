# -*- coding: utf-8 -*-
"""Score F1 parser output against the DEV goldens (never the held-out acceptance files).

    python tools/f1/score_dev.py <folder with tayalisi.jsonl and humaydi.jsonl>

A row is exact when num, section, chains, balagha and an_subject all agree.  A boundary trap
passes when the parser emits that start with chains=[]."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIELDS = ('num', 'section', 'chains', 'balagha', 'an_subject')


DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def field(row, name):
    value = row.get(name)
    return str(value).translate(DIGITS) if name == 'num' else value      # gold prints ١٢, the parser 12


def rows(path):
    with open(path, encoding='utf-8') as fh:
        return [json.loads(line) for line in fh if line.strip()]


def score(book, folder):
    out = {u['seq']: u for u in rows(os.path.join(folder, book + '.jsonl'))}
    ok, bad = 0, []
    for g in rows(os.path.join(ROOT, 'golden', 'golden_f1_%s_dev.jsonl' % book)):
        if g.get('trap'):
            seq = g['trap_at_splitter_seq']
            diff = [] if out[seq]['chains'] == [] else ['chains']
        else:
            seq = g['seq']
            diff = [f for f in FIELDS if field(out[seq], f) != field(g, f)]
        if diff:
            bad.append((seq, {f: (g.get(f), out[seq].get(f)) for f in diff}))
        else:
            ok += 1
    return ok, bad


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    total = passed = 0
    for book in ('tayalisi', 'humaydi'):
        ok, bad = score(book, sys.argv[1])
        passed += ok
        total += ok + len(bad)
        print('%s: %d/%d exact' % (book, ok, ok + len(bad)))
        for seq, diff in bad:
            for f, (gold, got) in diff.items():
                print('  seq %d %s\n    gold   %s\n    parser %s' % (
                    seq, f, json.dumps(gold, ensure_ascii=False), json.dumps(got, ensure_ascii=False)))
    print('total: %d/%d' % (passed, total))


if __name__ == '__main__':
    main()
