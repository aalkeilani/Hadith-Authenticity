"""F1 golden gate: score an F1 parser (Tayalisi / Humaydi) against a golden set.

Role: development gate for the F1 parsers (round F1b). The author runs it on
the *_dev goldens only; the reviewing agent runs it on the *_acceptance sets.

Usage:
    python engine/f1_gate.py PARSER.py RAW_TEXT GOLDEN.jsonl [--show-pass]

Inputs:  a parser file exposing parse(text) -> list[unit]; the book's raw text;
         a golden JSONL (unit records keyed by seq; trap records keyed by
         trap_at_splitter_seq).
Outputs: per-unit PASS/FAIL lines on stdout, then a summary line.

Scoring (exact match, as in the Item-6 / F1 gates):
  - unit record: chains, section and balagha must equal the golden; an_subject
    must equal the golden when the golden carries one, and be absent when the
    golden carries none.
  - trap record: the parser's unit at that splitter seq must carry no chain
    (a continuation fragment or gloss is never a scored unit).
Stdlib only.
"""
import importlib.util
import json
import sys


def load_parser(path):
    spec = importlib.util.spec_from_file_location('f1_parser_under_test', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(gold, unit):
    """Return a list of mismatch descriptions (empty = pass)."""
    if unit is None:
        return ['no unit at this seq']
    diffs = []
    if gold.get('trap'):
        if unit.get('chains'):
            diffs.append(f"trap emits chains {unit['chains']}")
        return diffs
    for key in ('chains', 'section', 'balagha'):
        if unit.get(key) != gold.get(key):
            diffs.append(f"{key}: got {unit.get(key)!r} want {gold.get(key)!r}")
    if unit.get('an_subject') != gold.get('an_subject'):
        diffs.append(f"an_subject: got {unit.get('an_subject')!r} want {gold.get('an_subject')!r}")
    return diffs


def main(argv):
    show_pass = '--show-pass' in argv
    args = [a for a in argv if not a.startswith('--')]
    parser_path, text_path, golden_path = args[:3]
    mod = load_parser(parser_path)
    with open(text_path, encoding='utf-8', newline='') as f:
        units = mod.parse(f.read())
    by_seq = {u['seq']: u for u in units}
    golds = [json.loads(l) for l in open(golden_path, encoding='utf-8') if l.strip()]
    n_pass = 0
    for g in golds:
        seq = g.get('trap_at_splitter_seq', g.get('seq'))
        diffs = check(g, by_seq.get(seq))
        tag = ('TRAP ' if g.get('trap') else '') + f"seq {seq} num {g.get('num')}"
        if diffs:
            print(f"FAIL {tag}")
            for d in diffs:
                print(f"     {d}")
        else:
            n_pass += 1
            if show_pass:
                print(f"PASS {tag}")
    print(f"{golden_path}: {n_pass}/{len(golds)} pass; parser emitted {len(units)} units")
    return 0 if n_pass == len(golds) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
