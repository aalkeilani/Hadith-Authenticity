"""modes.py DIR...: the ʿIlal summary lines of each dir's g15.log (Mode A frozen, λ = 0, grid best, Mode B)
and its Dāraquṭnī log."""
import os, re, sys
for d in sys.argv[1:]:
    g = open(os.path.join(d, 'g15.log'), encoding='utf-8').read()
    fro = re.search(r'### _modeA_frozen\.py.*?tau=-0\.5 lam=1\.00 ->\s+(\d+)\s+(\d+)\s+(\d+)/(\d+)', g, re.S)
    lam0 = re.search(r'tau=-0\.5 lam=0\.00 ->\s+(\d+)\s+(\d+)\s+(\d+)/(\d+)', g)
    best = re.search(r"BEST: (\S+) (\S+) \{'scored': (\d+), 'top1': (\d+), 'top2': (\d+), 'cat_ok': (\d+)", g)
    mb = re.search(r'Mode B branch-side accuracy: (\d+)/(\d+)', g)
    dq = ''
    for f in ('dq_daraqutni.log', 'dq15_daraqutni.log'):
        p = os.path.join(d, f)
        if os.path.exists(p):
            dq = '/'.join(re.findall(r': (\d+)/92', open(p, encoding='utf-8').read()))
            break
    print(f"{os.path.basename(d):8s} frozen {'/'.join(fro.groups()[:3])} (n={fro.group(4)}) | lambda0 {'/'.join(lam0.groups()[:3])} | "
          f"grid best {best.group(4)}/{best.group(5)}/{best.group(6)} at tau {best.group(1)} lam {best.group(2)} | "
          f"Mode B {mb.group(1)}/{mb.group(2)} | Daraqutni {dq}")
