#!/usr/bin/env python3
"""'Ilal chain binding, ent4 (decision 122, ruling D4).

ent3 (ilal_bind_ent3.py, round 37) bound the 'Ilal chains with its own Viterbi binder on
tahdhib_merged_v38e + graph_e3, and every Mode A movement since E1 rode on its misbindings
(الزهري -> Talha ibn 'Abd Allah ibn 'Awf, أنس -> al-Nadr ibn Anas, ...). ent4 binds the SAME
case set with the Six Books binder, fusion_v49e12.bind_chain, on whatever stack is staged
under fusion_v49e12's input names (the rescore stage: ksc / g4 / ent21 / rank9 / ent22).

- Case set and fields come from ilal_bound_ent3.jsonl (usable cases that passed ent3's quote
  guard); only bound_rows / fully_bound are recomputed.
- Label-blind: the binder sees chain_names only. Mode, category, critic, quote and
  blamed_student_index are copied through and never read.
- Chain orientation is the same in both sources: position 0 is the latest narrator (the
  informant), the last position the Companion side.
- A chain is fully bound when every position binds; bound_rows is then the uid list, else None
  (as ent3). bound_rows_partial keeps the binder's positions (None where unbound).
Inputs (cwd): fusion_v49e12.py + its staged stack, ilal_bound_ent3.jsonl.
Output (cwd): ilal_bound_ent4.jsonl.
"""
import json, os, importlib.util

spec = importlib.util.spec_from_file_location('fusion_v49e12', os.path.join(os.getcwd(), 'fusion_v49e12.py'))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)

cases = [json.loads(l) for l in open('ilal_bound_ent3.jsonl', encoding='utf-8')]
out = []
st = {'cases': 0, 'fully_bound': 0, 'positions': 0, 'bound_positions': 0, 'hops': 0, 'hops_attested': 0}
for c in cases:
    mentions = [F.norm(n).rstrip(' ح') for n in c['chain_names']]
    bound = F.bind_chain(mentions)
    full = all(u is not None for u in bound)
    st['cases'] += 1
    st['fully_bound'] += full
    st['positions'] += len(bound)
    st['bound_positions'] += sum(u is not None for u in bound)
    for a, b in zip(bound, bound[1:]):
        if a is not None and b is not None:
            st['hops'] += 1
            st['hops_attested'] += b in F.teachers_of.get(a, ())
    o = dict(c)
    o['bound_rows'] = list(bound) if full else None
    o['fully_bound'] = full
    o['bound_rows_partial'] = list(bound)
    out.append(o)
print(st)
with open('ilal_bound_ent4.jsonl', 'w', encoding='utf-8') as f:
    for o in out:
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
print('ilal_bound_ent4.jsonl:', len(out))
