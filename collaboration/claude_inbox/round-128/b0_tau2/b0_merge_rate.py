"""b0_merge_rate.py: how many units carry another hadith's text inside their body, by book, counted by
surface markers only (no labels). Run from a folder staged like round 128's e16 build (cluster_stem11.py and
the fusion it imports, musnad_units.jsonl, item6_units_<book>_prod.jsonl).

A unit is counted under the first marker that fires:
- volume: «##########» (a volume/juzʾ splice in the six-book texts);
- numbered: another hadith number with its own isnād inside the body (Musnad «* 16760 -», «• 15567»,
  «16346/ 1 -», «° 14322 -»; Ibn Māja «،٤١٤٢ -», «٧٠٠ م-»);
- gap: a run of 4+ newlines right after an Arabic letter or comma, i.e. inside a sentence (the page interleave:
  Ahmad 1820 breaks «وأردف» off this way and resumes its own text after the interleaved block);
- paragraph: a later paragraph, after a blank line, that opens «عن» / «عَنْ» with no number (Ibn Ḥibbān's and
  the other item-6 books' abridged entries).
The markers are surface rules, not a measurement of merged units: b0_merge_check.txt reads a seeded sample
of flagged units per kind to estimate how often a marker means another hadith's text.
"""
import json, random, re, sys
from collections import Counter, defaultdict
import cluster_stem11 as c

DIG = '[0-9٠-٩]'
NUMBERED = re.compile(r'(?:[*•°]\s*' + DIG + r'{2,6}\s*-|' + DIG + r'{2,6}/\s*' + DIG + r'+\s*-|،\s*' + DIG + r'{2,5}\s*-\s*حدثنا|'
                      + DIG + r'{2,5}\s*م\s*-\s*حدثنا)')
VOLUME = re.compile(r'#{6,}')
GAP = re.compile(r'[\u0621-\u064a،][ \t]*\n{4,}')
PARA = re.compile(r'\n\s*\n\s*(?:عَنْ|عن)\s')


def kind(body):
    """(kind, offset of the marker) for the first marker that fires, else (None, -1)."""
    for k, rx, b in (('volume', VOLUME, body), ('numbered', NUMBERED, body),
                     ('gap', GAP, body.strip()),  # strip: a trailing run is not a splice
                     ('paragraph', PARA, body)):
        m = rx.search(b)
        if m:
            return k, m.start()
    return None, -1


FLAGGED = defaultdict(list)


def tally(out, book, num, body):
    out[book]['units'] += 1
    k, at = kind(body)
    if k:
        out[book][k] += 1
        b = body.strip() if k == 'gap' else body
        FLAGGED[k].append((book, num, b[max(0, at - 160):at].replace('\n', ' / '), b[at:at + 260].replace('\n', ' / ')))


def main():
    out = defaultdict(Counter)
    six = ['bukhari', 'muslim', 'abudawud', 'nasai', 'ibnmajah', 'tirmidhi']
    for b in six:
        for num, body in c.fus12.load_units(b):
            tally(out, b, num, body)
    for l in open('musnad_units.jsonl', encoding='utf-8'):
        u = json.loads(l)
        tally(out, 'ahmad', u['num'], u['body'])
    for b in ['darimi', 'ibn_khuzayma', 'ibn_hibban', 'muwatta']:
        for l in open(f'item6_units_{b}_prod.jsonl', encoding='utf-8'):
            u = json.loads(l)
            tally(out, b, u['seq'], u['body'])
    print('book          units  volume numbered    gap paragraph   any  share')
    tot = Counter()
    for b, ct in out.items():
        anyk = sum(ct[k] for k in ('volume', 'numbered', 'gap', 'paragraph'))
        tot.update(ct); tot['any'] += anyk
        print(f"{b:12s} {ct['units']:6d} {ct['volume']:7d} {ct['numbered']:8d} {ct['gap']:6d} {ct['paragraph']:9d} {anyk:5d}  {anyk / ct['units']:.3f}")
    print(f"{'all':12s} {tot['units']:6d} {tot['volume']:7d} {tot['numbered']:8d} {tot['gap']:6d} {tot['paragraph']:9d} {tot['any']:5d}  {tot['any'] / tot['units']:.3f}")
    rng = random.Random(1282)
    with open('b0_merge_check.txt', 'w', encoding='utf-8') as fh:
        fh.write('Seeded sample (1282) of flagged units, 10 per marker kind: 160 characters before the marker, 260 from it.\n'
                 'Newlines are shown as " / ".\n')
        for k in ('volume', 'numbered', 'gap', 'paragraph'):
            for book, num, pre, post in sorted(rng.sample(FLAGGED[k], min(10, len(FLAGGED[k])))):
                fh.write(f'\n[{k}] {book} {num}\n  ...{pre}\n  >>> {post}\n')


if __name__ == '__main__':
    main()
