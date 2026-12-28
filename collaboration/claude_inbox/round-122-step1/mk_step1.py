"""Round-122 step 1 bundle: guard-on Item-6 prod units (candidates), per-unit before/after rows, hashes."""
import json, hashlib, os, shutil
R = r'C:\Hadith-Authenticity'
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\ih_split'
B = R + r'\collaboration\claude_inbox\round-122-step1'
os.makedirs(B, exist_ok=True)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest().upper()
summ, rows = {}, []
for book in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
    old_p = R + rf'\data\units\item6_units_{book}_prod.jsonl'
    new_p = S + rf'\prod13b\item6_units_{book}_prod.jsonl'
    old = [json.loads(l) for l in open(old_p, encoding='utf-8')]
    new = [json.loads(l) for l in open(new_p, encoding='utf-8')]
    assert len(old) == len(new) and all(a['seq'] == b['seq'] for a, b in zip(old, new))
    ch = [(a, b) for a, b in zip(old, new) if a['chains'] != b['chains'] or a.get('an_subject') != b.get('an_subject')]
    for a, b in ch:
        rows.append({'book': book, 'seq': a['seq'], 'num': a['num'], 'chains_guard_off': a['chains'],
                     'chains_guard_on': b['chains'], 'an_off': a.get('an_subject'), 'an_on': b.get('an_subject')})
    summ[book] = {'units': len(old), 'changed_units': len(ch),
                  'chain_changes': sum(a['chains'] != b['chains'] for a, b in ch),
                  'links_before': sum(len(c) for u in old for c in u['chains']),
                  'links_after': sum(len(c) for u in new for c in u['chains']),
                  'stored_sha256': sha(old_p), 'guard_on_sha256': sha(new_p)}
with open(B + r'\item6_prod_guard_changes.jsonl', 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump(summ, open(B + r'\item6_prod_guard_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for f in ('guard_diff.py', 'prod_state.py', 'mk_step1.py', 'split_only_changes.jsonl'):
    shutil.copy(os.path.join(S, f), B)
print(json.dumps(summ, indent=1))
