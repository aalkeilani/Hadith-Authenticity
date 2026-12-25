"""Hawala-head orphans: chains extracted from a non-final ح segment whose last mention never appears in
a chain of a later segment of the same unit. In the fused DAG such a last mention has no teacher, so
it becomes a source (faithful = 1) and the short head path alone can carry the unit's score.
Usage: orphans.py <fusion.py> [<fusion.py> ...] -- <dir with book txts>"""
import sys, os, re, collections
args = sys.argv[1:]
k = args.index('--')
srcs, d = args[:k], args[k + 1]
SPLIT = re.compile(r'\sح\s+(?=و?(?:قال[:\s]*)?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حثنا))')
def load(path):
    src = open(path, encoding='utf-8').read()
    i = src.index('def extract_all_chains')
    m = re.compile(r'\n(?=[^\s#])').search(src, src.index('\n', i))
    ns = {}
    exec(src[:m.start()], ns)
    return ns
mods = [(os.path.basename(p), load(p)) for p in srcs]
os.chdir(d)
for name, ns in mods:
    c = collections.Counter()
    for b in ns['BOOKS']:
        for num, body in ns['load_units'](b):
            segs = SPLIT.split(ns['norm'](body))
            per = [ns['extract_all_chains'](s) for s in segs]
            if len(segs) > 1:
                c[b + ' hawala units'] += 1
            unit_orphan = False
            for i, chs in enumerate(per):
                later = {x for cs in per[i + 1:] for ch in cs for x in ch}
                for ch in chs:
                    if i < len(per) - 1:
                        c[b + ' head chains'] += 1
                        if ch[-1] not in later:
                            c[b + ' orphan heads'] += 1; unit_orphan = True
            c[b + ' units with orphan'] += unit_orphan
    print('==', name)
    for b in ns['BOOKS']:
        print(f"  {b:9s} hawala units {c[b + ' hawala units']:5d} | head chains {c[b + ' head chains']:5d} | "
              f"orphan heads {c[b + ' orphan heads']:5d} | units with an orphan {c[b + ' units with orphan']:5d}")
