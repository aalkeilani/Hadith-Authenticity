"""gates_f.py TAG: the binder gates for one staged build, in order: ilal<TAG> (ilal_bind_ent4.py -> bind.log),
then dq<TAG> (the new ilal_bound_ent4.jsonl; run_ilal.py -> g15.log; daraqutni_eval_item5d.py ->
dq_daraqutni.log), and gate<TAG> (itemA_gate.py -> gate.log). The dirs are staged beforehand."""
import os, shutil, subprocess, sys
S = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1]
il, dq, gt = (os.path.join(S, p + tag) for p in ('ilal', 'dq', 'gate'))
def run(cwd, args, log, env=None):
    with open(os.path.join(cwd, log), 'w', encoding='utf-8') as o:
        r = subprocess.run([sys.executable, '-X', 'utf8'] + args, cwd=cwd, stdout=o, stderr=subprocess.STDOUT, env=env)
    return r.returncode
gate = subprocess.Popen([sys.executable, '-X', 'utf8', 'itemA_gate.py'], cwd=gt,
                        stdout=open(os.path.join(gt, 'gate.log'), 'w', encoding='utf-8'), stderr=subprocess.STDOUT)
assert run(il, ['ilal_bind_ent4.py'], 'bind.log') == 0, 'bind failed'
shutil.copyfile(os.path.join(il, 'ilal_bound_ent4.jsonl'), os.path.join(dq, 'ilal_bound_ent4.jsonl'))
run(dq, ['run_ilal.py'], 'run_ilal.out')
run(dq, ['daraqutni_eval_item5d.py'], 'dq_daraqutni.log')
gate.wait()
print('done', tag)
