"""ʿIlal Mode A (frozen + grid) and Mode B on the e15 ent4 bindings, as the rescore stack ran them (g12)."""
import os, subprocess, sys
env = dict(os.environ, ILAL_BOUND='ilal_bound_ent4.jsonl')
with open('g15.log', 'w', encoding='utf-8') as o:
    for s in ('ilal_score_ent28.py', '_modeA_frozen.py', 'ilal_score_b_ent26.py'):
        o.write('### %s\n' % s); o.flush()
        r = subprocess.run([sys.executable, '-X', 'utf8', s], stdout=o, stderr=subprocess.STDOUT, env=env)
        if r.returncode:
            o.write('EXIT %d\n' % r.returncode)
