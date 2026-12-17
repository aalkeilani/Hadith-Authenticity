"""mk_rescore.py SRC_DIR ILAL_DIR DST_DIR TITLE FILE...: copy a build's outputs (and the ʿIlal bindings) into
data/artifacts/<DST_DIR> and write its MANIFEST.md (bytes, sha256 first 16). Replaces the files listed;
leaves no stale file of an earlier build (DST_DIR is emptied of the listed kinds first)."""
import hashlib, os, shutil, sys
src, ilal, dst, title = sys.argv[1:5]
files = sys.argv[5:]
os.makedirs(dst, exist_ok=True)
for f in os.listdir(dst):
    os.remove(os.path.join(dst, f))
rows = []
for f in files + ['ilal_bound_ent4.jsonl']:
    p = os.path.join(ilal if f == 'ilal_bound_ent4.jsonl' else src, f)
    shutil.copyfile(p, os.path.join(dst, f))
    b = open(p, 'rb').read()
    rows.append((f, len(b), hashlib.sha256(b).hexdigest()[:16].upper()))
rows.sort()
with open(os.path.join(dst, 'MANIFEST.md'), 'w', encoding='utf-8', newline='\n') as o:
    o.write(title.replace('\\n', '\n') + '\n\n| file | bytes | sha256 (first 16) |\n|---|---|---|\n')
    for f, n, h in rows:
        o.write('| %s | %d | %s |\n' % (f, n, h))
print(dst, len(rows), 'files')
