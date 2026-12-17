"""Downstream of the e15 binder outputs, in order, each with its own log: A2 v3 labels, clusters
(stem10, fuse18), Item D v5, Item G v5 (mc, calibrate). Stops at the first failure."""
import subprocess, sys
STEPS = [('a2_run3.py', 'a2v3'), ('cluster_stem10.py', 'stem10'), ('cluster_fuse18.py', 'fuse18'),
         ('itemD_build5.py', 'itemD5'), ('itemG_mc5.py', 'itemG5'), ('itemG_calibrate5.py', 'itemGcal5')]
only = set(sys.argv[1:])
for s, log in STEPS:
    if only and log not in only:
        continue
    with open(log + '.log', 'w', encoding='utf-8') as o, open(log + '.err', 'w', encoding='utf-8') as e:
        r = subprocess.run([sys.executable, '-X', 'utf8', s], stdout=o, stderr=e)
    if r.returncode:
        sys.exit('%s failed: %d' % (s, r.returncode))
