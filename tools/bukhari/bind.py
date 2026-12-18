"""Bind Bukhari isnad mentions to Tahdhib rows (proposal, read-only).

Rules (ONBOARDING doctrines 1-2: identity over metrics, precision over
recall):
  * names match as whole name forms (nasab prefix, kunya, ibn-X, nisba,
    laqab), never as substrings of a longer header (no «مولى عمر» → ʿUmar);
  * the book sigla in the Tahdhib header count: a row coded خ or ع is a
    Bukhari narrator; a row coded only for other books, or «تمييز», is not;
  * consecutive narrators are scored for a teacher-student edge in
    graph_v49g2 (the strongest single cue for common names);
  * synthesis rows (uid > 9830) lose to a backbone row of the same name;
  * kinship tokens (عن أبيه) resolve to the father named in the previous
    narrator's nasab;
  * a mention with no acceptable candidate stays unbound (None).

    python tools/bukhari/bind.py            # writes docs/proposals/bukhari/bukhari_v2_chains.json
"""
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CANON, ROOT, load_rows, norm, parse_header  # noqa: E402
import extract  # noqa: E402

OUT = ROOT / "docs" / "proposals" / "bukhari" / "bukhari_v2_chains.json"
NAMES = ROOT / "docs" / "proposals" / "bukhari" / "bukhari_v2_names.json"   # extracted name per link
AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
SYNTH_FROM = 9831
CONNECT = {"بن", "ابن", "بنت"}
STOPWORDS = {"مولاهم", "مولي", "ويقال", "وقيل", "يقال", "قيل", "واسمه", "اسمه", "نزيل", "المعروف", "صاحب"}

# Short forms that, in Bukhari's isnads, conventionally name one famous narrator
# (the "muhmal" resolutions of the commentaries).  A strong prior, not a hard
# rule: the graph edge and the position prior can still overrule it.
FAMOUS = {
    "الزهري": 9437, "ابن شهاب": 9437, "ابن عمر": 3482, "ابن عباس": 9106,
    "ابن مسعود": 9114, "ابن ابي مليكه": 2970, "ابن جريج": 9775,
    "ابن عيينه": 8883, "الثوري": 8880, "ابن وهب": 3164, "ابن ابي ذيب": 5040,
    "ابن المنكدر": 9439, "ابن سيرين": 9380, "ابن عون": 9719,
    "ابن اسحاق": 9338, "ابن مهدي": 3426, "الاوزاعي": 9760, "وكيع": 6123,
    "هشيم": 6033, "ابو عوانه": 9608, "عبد الرزاق": 3463, "وهيب": 6192,
    "ابو اسحاق": 9225, "غندر": 4807, "الليث": 4727, "ليث": 4727,
    "ابو اليمان": 1342, "شعبه": 2432, "مالك": 9459, "شعيب": 2438,
    "ابو موسي": 9722, "ابو هريره": 7302, "الاعمش": 2282, "منصور": 9541,
    "قتاده": 2398, "عروه": 9148, "عايشه": 8417, "سالم": 8803,
    "ابو سلمه": 6869, "هشام بن عروه": 9596, "عقيل": 3879, "يونس": 6533,
    "معمر": 5613, "ابراهيم": 8601, "الاسود": 504,
    "عمرو بن دينار": 9214, "يزيد بن هارون": 6423, "جرير": 8652,
    "حماد بن زيد": 1375, "حماد بن سلمه": 1376, "زيد بن اسلم": 8788,
    "سعيد بن المسيب": 8870, "ابن المسيب": 8870, "حميد": 1419,
    "ام سلمه": 8477,
    # K8: conventional Bukhari resolutions found by K7 (rows lacking the short form)
    "ابو الزناد": 2847, "ابو قلابه": 2871, "الحميدي": 2863, "ايوب": 9823,
    "ابو بكره": 5914, "انس بن مالك": 574, "انس": 574,
}
FAMOUS_W = 11
NAME_AREA_STOP = {"روي", "روى", "يروي", "عن", "له", "وعنه", "حدث", "قال", "وقال", "في", "فيما"}
BOOK_SIGLA = {"خ", "م", "د", "ت", "س", "ق", "ع", "٤", "4", "خت", "بخ", "تمييز"}


class Index:
    def __init__(self):
        self.rows = load_rows()
        self.forms = defaultdict(dict)   # key -> {uid: weight}
        self.sig = {}
        self.core = {}
        for uid, r in enumerate(self.rows):
            sig, core = parse_header(r["header"])
            c = norm(core).lstrip("- ")
            # entries like «ليث بن سعد» appear without the article
            self.sig[uid] = sig
            self.core[uid] = c
            self._add_forms(uid, c)
        for k, uid in FAMOUS.items():
            self._put(k, uid, FAMOUS_W)
            self._put(_drop_al(k), uid, FAMOUS_W - 1)
        self.lists = load_raw_lists()
        # first words of name forms of real entries (rows with a book siglum);
        # siglum-less rows include fragments such as «كان ثقه ...» (uid 116)
        self.first_words = {k.split()[0] for k, us in self.forms.items()
                            if any(BOOK_SIGLA & set(self.sig[u]) for u in us)}
        self.first_words |= {k.split()[0] for k in FAMOUS}
        self.edges = set()
        self.deg = defaultdict(int)
        with open(CANON / "graph_v49g2_edges.jsonl", encoding="utf-8") as fh:
            for line in fh:
                e = json.loads(line)
                self.edges.add((e["student"], e["teacher"]))
                self.deg[e["student"]] += 1
                self.deg[e["teacher"]] += 1

    def _put(self, key, uid, w):
        if key and self.forms[key].get(uid, 0) < w:
            self.forms[key][uid] = w

    def _add_forms(self, uid, c):
        words = c.split()[:60]
        if not words:
            return
        words = [("بن" if (w == "ابن" and i > 0) else w) for i, w in enumerate(words)]
        # nasab: X بن Y بن Z ... (stop at the first word that is not part of it)
        nas = [words[0]]
        i = 1
        if words[0] in ("ابو", "ام", "عبد") and len(words) > 1:
            nas.append(words[1]); i = 2
        while i + 1 < len(words) and words[i] in CONNECT:
            nas += [words[i], words[i + 1]]
            i += 2
            if words[i - 1] in ("ابي", "ابو", "عبد", "ام") and i < len(words):
                nas.append(words[i]); i += 1
        for k in range(1, len(nas) + 1):
            if k > 1 and nas[k - 1] in CONNECT | {"ابي", "ابو", "عبد", "ام"}:
                continue
            key = " ".join(nas[:k])
            self._put(key, uid, 2 + min(k, 7))
            self._put(_drop_al(key), uid, 1 + min(k, 7))
        # ibn-X / ibn abi X for each ancestor: father 5, grandfather 4.5, others 4
        anc = []
        for j in range(1, len(nas)):
            if nas[j - 1] in ("بن", "ابن"):
                tail = nas[j:j + 2] if nas[j] in ("ابي", "عبد", "ام") else nas[j:j + 1]
                anc.append(" ".join(tail))
        for k, a in enumerate(anc):
            self._put("ابن " + a, uid, 5 if k == 0 else (4.5 if k == 1 else 4))
        # ism named after the grandfather: «يحيي بن بكير» = يحيي بن عبد الله بن بكير
        ism = " ".join(nas[: 2 if nas[0] in ("ابو", "ام", "عبد") else 1])
        for a in anc[1:3]:
            self._put(ism + " بن " + a, uid, 4)
        # K8: kunya / laqab / nisba scans stay inside the row's own name area,
        # cut at the first «روى / عن / له ...» (not «روى حديثه أبو الزناد» in uid 5949,
        # not «... الحميدي» inside front-matter row 25)
        area = []
        for w in words[:30]:
            if w in NAME_AREA_STOP:
                break
            area.append(w)
        head = " ".join(area)
        # kunyas anywhere near the head: «ابو محمد», «ابو اليمان»
        for m in re.finditer(r"\b(ابو|ام) (عبد \S+|\S+)", head):
            self._put(m.group(1) + " " + m.group(2), uid, 3)
        for m in re.finditer(r"\bابو(ال\S+)", head):     # glued «ابوالتياح»
            self._put("ابو " + m.group(1), uid, 3)
        for m in re.finditer(r"(?:المعروف|يعرف|لقبه|الملقب)\s+(?:ب)?(ابن \S+|\S+)", head):
            v = m.group(1)
            v = v[1:] if v.startswith("ب") and v[1:].startswith("ابن") else v
            self._put(v, uid, 5)
        for w in area:
            if w.startswith("ال") and len(w) >= 5 and w not in STOPWORDS:
                self._put(w, uid, 2)

    def candidates(self, mention):
        keys = mention_keys(mention)
        best = {}
        for key, bonus in keys:
            for uid, w in self.forms.get(key, {}).items():
                s = w + bonus
                if s > best.get(uid, -1):
                    best[uid] = s
        # nisba words in the mention that also occur in the row's head
        mw = mention.split()
        nis = [w for w in mw if w.startswith("ال") and len(w) >= 4] if len(mw) > 1 else []
        for uid in list(best):
            head = self.core[uid][:220]
            best[uid] += sum(1.5 for w in nis if w in head)
        return best

    def prior(self, uid):
        sig = self.sig[uid]
        r = self.rows[uid]
        p = 0.0
        if r.get("is_sahabi"):
            p += 1.0
        if "تمييز" in sig:
            p -= 5
        if any(s in ("خ", "ع") for s in sig):
            p += 3
        elif sig and not r.get("is_sahabi"):
            p -= 3
        if uid >= SYNTH_FROM:
            p -= 2.5
        if re.search(r"(تقدم|ياتي) في", self.core[uid][:200]):
            p -= 2
        p += 0.6 * math.log1p(self.deg[uid])
        return p


RAW_LISTS = ROOT / "data" / "artifacts" / "graph_g8_raw_lists.json"


def load_raw_lists():
    """Tahdhib «روى عن / روى عنه» name lists per row (graph_rebuild_g output).
    Sparse checkout: `git show HEAD:data/artifacts/graph_g8_raw_lists.json > FILE`
    and set RAW_LISTS. Missing file -> the list cue is simply off."""
    import os
    path = RAW_LISTS if RAW_LISTS.exists() else Path(os.environ.get("RAW_LISTS", "/tmp/graph_g8_raw_lists.json"))
    if not path.exists():
        print(f"warning: {path} not found; teacher/student list cue disabled", file=sys.stderr)
        return {}
    d = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for k, v in d.items():
        out[int(k)] = {r: [" " + _list_norm(x) + " " for x in v.get(r, [])] for r in ("t", "s")}
    return out


def _list_norm(x):
    x = norm(re.sub(r"^\s*[^:]{0,6}:", "", x))
    return " ".join("ابو" if w == "ابي" else ("بن" if w == "ابن" and i > 0 else w) for i, w in enumerate(x.split()))


def list_hit(items, mention):
    """True when the mention names someone in a Tahdhib list, as whole words:
    «عمرو بن دينار» in «عمرو بن دينار المكي»; «ابن عباس» in «عبد الله بن عباس»."""
    if not items or not mention or mention.startswith("KIN"):
        return False
    m = _list_norm(mention)
    if m.startswith("ابن "):
        m = "بن " + m[4:]
    needle = " " + m + " "
    if m.startswith("بن "):
        return any(needle in it for it in items)
    return any(it.startswith(needle) or (len(m.split()) > 1 and needle in it) for it in items)


def _drop_al(key):
    return key[2:] if key.startswith("ال") and " " not in key else key


def mention_keys(m):
    w = m.split()
    keys = [(m, 1.0)]
    if w and len(w[0]) > 3 and w[0].endswith("ا"):   # accusative «سمعت انسا», «عديا»
        keys.append((" ".join([w[0][:-1]] + w[1:]), 0.5))
    if len(w) == 1 and w[0].startswith("ال"):
        keys.append((w[0][2:], 0.0))         # الليث -> ليث
    # drop trailing nisba words: «يحيي بن سعيد الانصاري» -> «يحيي بن سعيد»
    core = list(w)
    while len(core) > 1 and core[-1].startswith("ال") and core[-2] not in CONNECT | {"عبد", "ابو", "ابي"}:
        core.pop()
    if core != w:
        keys.append((" ".join(core), 0.5))
    # «ابو اليمان الحكم بن نافع»: kunya + name
    if w[0] == "ابو" and len(w) > 2:
        kun = " ".join(w[:2]) if w[1] != "عبد" else " ".join(w[:3])
        keys.append((kun, 0.5))
        rest = w[len(kun.split()):]
        if rest:
            keys.append((" ".join(rest), 1.0))
    # trailing matn words glued to a name: try shorter prefixes, small penalty
    for k in range(len(w) - 1, 0, -1):
        if w[k - 1] not in CONNECT | {"عبد", "ابو", "ابي", "ام"}:
            # cutting a nasab («علي بن حفص» -> «علي») is not dropping matn words
            cut_nasab = -4.0 if w[k] in CONNECT else 0.0
            keys.append((" ".join(w[:k]), -1.0 * (len(w) - k) + cut_nasab))
    # «الحميدي عبد الله بن الزبير»: nisba + name
    if w[0].startswith("ال") and len(w) > 1:
        keys.append((" ".join(w[1:]), 1.5))
    return keys


def kin_resolve(ix, prev_uid, kind):
    if prev_uid is None or kind != "KIN:father":
        return {}
    words = [("بن" if (w == "ابن" and i > 0) else w) for i, w in enumerate(ix.core[prev_uid].split())]
    # compound ism «عبد الله بن ابي قتاده»: drop it so words[1] is the first «بن»
    if len(words) > 3 and words[0] in ("عبد", "ابو", "ام") and words[2] == "بن":
        words = [words[0] + "_" + words[1]] + words[2:]
    if len(words) >= 3 and words[1] == "بن":
        father = words[2:14]
        for n in range(len(father), 0, -1):          # longest nasab prefix that names a row
            key = " ".join(father[:n])
            if father[n - 1] in CONNECT | {"ابي", "عبد"}:
                continue
            c = ix.forms.get(key) or (ix.forms.get("ابو " + key[4:]) if key.startswith("ابي ") else None)
            if c and n >= 2:
                return {u: w + n for u, w in c.items()}
    if len(words) >= 3 and words[1] == "بن":
        father = words[2:]
        # «عبد الرحمن بن عبد الله بن عبد الرحمن» -> «عبد الله بن عبد الرحمن»
        take = 2 if father[0] in ("عبد", "ابي") else 1
        key = " ".join(father[:take])
        if len(father) > take + 1 and father[take] == "بن":
            nxt = father[take + 1: take + 3] if father[take + 1] in ("عبد", "ابي") else father[take + 1: take + 2]
            key2 = key + " بن " + " ".join(nxt)
            c = {u: w + 3 for u, w in ix.forms.get(key2, {}).items()}
            if c:
                return c
        return dict(ix.forms.get(key, {}))
    return {}


def pos_prior(ix, uid, i, n):
    """Al-Bukhari (b. 194) heard from no one who died before ~200 AH; the
    last link of a connected chain is usually a Companion."""
    r = ix.rows[uid]
    p = 0.0
    d = r.get("med_death") or r.get("death")
    try:
        d = int(d)
    except (TypeError, ValueError):
        d = None
    if i == 0:
        if d is not None and d < 200:
            p -= 5
        if not any(s in ("خ", "ع") for s in ix.sig[uid]) and uid < SYNTH_FROM:
            p -= 2
    if i == n - 1 and r.get("is_sahabi"):
        p += 2
    return p


LIST_W = float(__import__('os').environ.get('LIST_W', 2.5))
BUKHARI_SELF = {"البخاري", "خ"}


def list_bonus(ix, uid, prv, nxt, i):
    """Namesake cue: the row's own Tahdhib lists name the neighbours in this
    isnad (its teacher list names the next mention, its student list the
    previous one; for the first link, al-Bukhari himself)."""
    L = ix.lists.get(uid)
    if not L:
        return 0.0
    b = 0.0
    if nxt and list_hit(L["t"], nxt):
        b += LIST_W
    if i == 0:
        if any(it.strip() in BUKHARI_SELF or it.strip().startswith("البخاري ") for it in L["s"]):
            b += LIST_W
    elif prv and list_hit(L["s"], prv):
        b += LIST_W
    return b


COMPANIONS = {3482, 9106, 9114, 7302, 8417, 9722, 574}   # Ibn ʿUmar, Ibn ʿAbbās, Ibn Masʿūd, Abū Hurayra, ʿĀʾisha, Abū Mūsā, Anas


def is_companion(ix, uid):
    """Weak flag: is_sahabi is unreliable both ways (see README), so add the
    Taqrib ṭabaqa 1 (a generation label, not a grade) and a short list."""
    if uid is None:
        return False
    r = ix.rows[uid]
    t = r.get("taqrib")
    return bool(r.get("is_sahabi")) or uid in COMPANIONS or (isinstance(t, dict) and t.get("tabaqa") == 1)


def is_full_name(ix, m):
    """The whole mention (or it minus trailing nisbas) is a known name form."""
    w = m.split()
    core = list(w)
    while len(core) > 1 and core[-1].startswith("ال") and core[-2] not in CONNECT | {"عبد", "ابو", "ابي"}:
        core.pop()
    keys = {m, " ".join(core)}
    if w and len(w[0]) > 3 and w[0].endswith("ا"):
        keys.add(" ".join([w[0][:-1]] + w[1:]))
    # «ابو بكر كتب له ...» is a kunya plus story words, not a full name
    return any(ix.forms.get(k) for k in keys)


def cut_matn(ix, mentions, out):
    """Matn-junk cut (K3). Drop trailing links that are story words, not
    narrators: a last mention whose first word starts no name form («كان»,
    «قالوا يا», «اصحاب»), or one that only binds after cutting words
    («الحارث بن هشام سال») and follows a Companion."""
    while out and len(out) == len(mentions) and len(out) > 1:
        m = mentions[len(out) - 1]
        if m.startswith("KIN"):
            break
        junk = not starts_name(ix, m)
        if not junk and not is_full_name(ix, m) and is_companion(ix, out[-2]):
            junk = True
        if not junk:
            break
        out.pop()
        mentions = mentions[:-1]
    return out


def starts_name(ix, m):
    w0 = m.split()[0]
    return m.startswith("KIN") or w0 in ix.first_words or (w0.endswith("ا") and w0[:-1] in ix.first_words)


def bind_route(ix, mentions):
    """Viterbi over candidate rows; edge (student=chain[i], teacher=chain[i+1])."""
    # K3b: the isnad ends at the first story word («كنا», «لقد انزل ...»), not
    # only when story words trail the chain
    for i in range(2, len(mentions)):
        if not starts_name(ix, mentions[i]):
            mentions = mentions[:i + 1]     # keep it: cut_matn drops it and may drop more
            break
    lattice = []
    for i, m in enumerate(mentions):
        if m.startswith("KIN:"):
            lattice.append(("KIN", m))
            continue
        c = ix.candidates(m)
        nxt = mentions[i + 1] if i + 1 < len(mentions) else None
        prv = mentions[i - 1] if i > 0 else None
        top = max(c.values(), default=0)
        # the list cue only separates true namesakes: rows whose name match is
        # as good as the best one (not «محمد بن الصلت» for «محمد بن مقاتل»)
        scored = sorted(((s + ix.prior(u) + pos_prior(ix, u, i, len(mentions))
                          + (list_bonus(ix, u, prv, nxt, i) if s >= top - 2.0 else 0.0), u)
                         for u, s in c.items()),
                        reverse=True)[:30]
        lattice.append(scored)
    # resolve KIN after a provisional best path
    best_prev = {}
    states = []
    for i, cell in enumerate(lattice):
        if cell and cell[0] == "KIN":
            prev = states[-1] if states else {}
            pu = max(prev, key=lambda u: prev[u][0]) if prev else None
            c = kin_resolve(ix, pu if pu != -1 else None, cell[1])
            cell = sorted(((s + ix.prior(u), u) for u, s in c.items()), reverse=True)[:10]
        cell = cell or []
        cur = {}
        options = cell + [(-1.0, -1)]          # -1 = unbound
        for s, u in options:
            if not states:
                cur[u] = (s, None)
                continue
            bp, bs = None, -1e9
            for pu, (ps, _) in states[-1].items():
                t = ps + s
                if u != -1 and pu != -1:
                    t += 4.0 if (pu, u) in ix.edges else (-1.5 if pu == u else 0.0)
                if t > bs:
                    bs, bp = t, pu
            cur[u] = (bs, bp)
        states.append(cur)
    # backtrack
    path = []
    u = max(states[-1], key=lambda k: states[-1][k][0])
    for st in reversed(states):
        path.append(u)
        u = st[u][1]
    path.reverse()
    out = [None if u == -1 else u for u in path]
    # drop trailing unbound mentions (matn fragments after the Companion)
    while out and out[-1] is None:
        out.pop()
    return cut_matn(ix, mentions, out)


def main():
    ix = Index()
    units = extract.load_units()
    res, names, n_routes = {}, {}, 0
    for num, body in units:
        k = num.translate(AR)
        if k in res:
            continue
        routes = extract.routes_of(body)
        res[k] = [bind_route(ix, r) for r in routes]
        # the extracted name behind each bound link (the cuts only trim the tail,
        # so the first len(chain) mentions are aligned with the chain)
        names[k] = [r[:len(c)] for r, c in zip(routes, res[k])]
        n_routes += len(routes)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    NAMES.write_text(json.dumps(names, ensure_ascii=False), encoding="utf-8")
    print(f"units {len(res)}, routes {n_routes}, wrote {OUT}")


if __name__ == "__main__":
    main()
