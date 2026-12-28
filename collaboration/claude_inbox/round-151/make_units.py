"""Unit files of the four Item-6 books (decision 136).
python make_units.py REPO OUTDIR [REV]   reads data/texts/*_raw.txt and the parsers of the working tree (or of git revision REV),
writes OUTDIR/item6_units_BOOK_prod.jsonl. Checks that CR/LF and LF input give the same units."""
import sys, os, json, subprocess, hashlib, types
from concurrent.futures import ProcessPoolExecutor
BOOKS = ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban')


def source(repo, name, rev):
    if rev:
        return subprocess.run(['git', '-C', repo, 'show', f'{rev}:engine/{name}'], capture_output=True, check=True).stdout.decode('utf-8')
    return open(f'{repo}/engine/{name}', encoding='utf-8').read()


def one(a):
    repo, out, rev, b = a
    m = types.ModuleType('p')
    exec(compile(source(repo, f'parse_{b}.py', rev), b, 'exec'), m.__dict__)
    path = f'{repo}/data/texts/{b}_raw.txt'
    if b == 'ibn_hibban':
        path = f'{out}/ibn_hibban_ordered.txt'
        subprocess.run([sys.executable, f'{repo}/engine/page_order_hibban.py', f'{repo}/data/texts/ibn_hibban_raw.txt', path],
                       check=True, capture_output=True, env=dict(os.environ, PYTHONUTF8='1'))
    text = open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    arg = (True,) if b == 'ibn_hibban' else ()
    units = m.parse(text, *arg)
    same = units == m.parse(text.replace('\n', '\r\n'), *arg)
    data = ''.join(json.dumps(u, ensure_ascii=False) + '\n' for u in units).encode('utf-8')
    open(f'{out}/item6_units_{b}_prod.jsonl', 'wb').write(data)
    return b, len(units), sum(1 for u in units if u['chains']), 'CR/LF same' if same else 'CR/LF DIFFERS', hashlib.sha256(data).hexdigest()[:16].upper()


if __name__ == '__main__':
    repo, out = sys.argv[1:3]
    rev = (sys.argv[3:] or [''])[0]
    os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(one, [(repo, out, rev, b) for b in BOOKS]):
            print(*r)
