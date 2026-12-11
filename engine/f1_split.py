import re, sys
HAR = re.compile(r'[ً-ٰٟ]')
def devoc(s): return HAR.sub('', s)
def split_book(path):
    t = open(path, encoding="utf-8").read()
    parts = re.split(r'\n(?=[٠-٩]+ - )', t)
    units = []
    for p in parts:
        m = re.match(r'([٠-٩]+) - ', p)
        if m: units.append((m.group(1), p))
    return units
if __name__ == "__main__":
    book, path = sys.argv[1], sys.argv[2]
    units = split_book(path)
    print(f"{book}: {len(units)} units", file=sys.stderr)
    want = [int(x) for x in sys.argv[3].split(",")]
    for i in want:
        num, body = units[i - 1]
        head = devoc(body).replace("\r", " ").replace("\n", " ")
        print(f"### seq {i} num {num}: {head[:420]}")
