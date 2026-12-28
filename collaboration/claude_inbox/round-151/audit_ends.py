"""Third auditor of decision 136: ends that stand before a remark.
audit_chains.py and audit_routes.py flag an end only when a word of transmission stands right behind it. They were blind to
«عن ابن زيد وهو حبيب بن زيد، عن عباد», «وكان ثقة، حدثنا», «قال واقد: أخبرني عن أبيه». This one looks at the next ten words.
python audit_ends.py UNITS_DIR [list]      prints per book how many chains end so; with «list» the places."""
import sys, re, json

D, LIST = sys.argv[1], 'list' in sys.argv[2:]
MARKS = re.compile('[\u064B-\u0652\u0670\u0640\u200f]')
FRAME = {'حدثنا', 'حدثني', 'أخبرنا', 'أخبرني', 'أنبأنا', 'ثنا', 'نا', 'عن'}
STOP = {'ﷺ', 'النبي', 'رسول', 'أن', 'أنه', 'أنها', 'ح', '«', '"', 'قالت', 'سألت', 'رأيت', 'سئل', 'كنا', 'كنت'}
WORD = re.compile(r'[^\W\d_]+|[«"ﷺ:]')


def rest(text, chain):
    """the words behind the last man, found by walking the chain through the text; None when a name is not found"""
    pos = 0
    for name in chain:
        p = text.find(name.split()[-1], pos)
        if p < 0:
            return None
        pos = p + len(name.split()[-1])
    return WORD.findall(text[pos:pos + 160])[:10]


for book in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
    n, hits = 0, []
    for line in open(f'{D}/item6_units_{book}_prod.jsonl', encoding='utf-8'):
        u = json.loads(line)
        if not u['chains']:
            continue
        n += 1
        w = rest(re.sub(r'\s+', ' ', MARKS.sub('', u['body'])), u['chains'][-1])
        if not w or w[0] in FRAME:            # «عن» right behind: the other two auditors
            continue
        for k, x in enumerate(w):
            if x in STOP:
                break
            if x in FRAME:
                if x != 'عن' or w[0] in ('وهو', 'هو', 'يعني', 'وكان', 'قال', 'وقال'):
                    hits.append((u['num'], ' '.join(w)))
                break
    print(book, 'chains', n, 'end before a remark', len(hits))
    if LIST:
        for h in hits:
            print('   ', *h)
