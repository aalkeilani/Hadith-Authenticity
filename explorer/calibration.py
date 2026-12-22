"""A5: calibration & benchmark summary for the Explorer (display only).

Two read-only summaries, precomputed into the index's meta table:
  intervals  Item G Monte-Carlo interval widths (S_95 - S_05) by book;
  taqrib     the engine's memory posterior grouped by Ibn Hajar's Taqrib
             rank. The Taqrib grade is HELD OUT: it was never used to fit the
             model and is shown only as an independent check. Nothing here
             feeds back into any score.
Stdlib only.
"""
from __future__ import annotations

import re

# Ibn Hajar's ranks (Taqrib, muqaddima), grouped; checked most specific first.
RANKS = [
    (12, "كذاب / وضاع", r"كذاب|وضاع|يضع"),
    (11, "متهم", r"متهم"),
    (10, "متروك / ضعيف جدا", r"متروك|ضعيف جدا|واه|ساقط|ذاهب الحديث"),
    (9, "مجهول", r"^مجهول$|^مجهول[\s،.]|لا يعرف"),
    (7, "مستور / مجهول الحال", r"مستور|مجهول الحال"),
    (8, "ضعيف", r"ضعيف"),
    (6, "مقبول / لين", r"مقبول|لين"),
    (5, "صدوق يهم / يخطئ", r"صدوق.*(يهم|يخطئ|اوهام|سيء الحفظ|كثير الخطا|تغير|اختلط)"),
    (4, "صدوق / لا بأس به", r"صدوق|لا باس به|ليس به باس"),
    (2, "ثقة ثبت / حافظ / حجة / إمام", r"ثقة\s*(ثبت|حافظ|حجة|ثقة|متقن)|امام|حافظ حجة|ثبت"),
    (3, "ثقة", r"ثقة|عدل"),
]
HARAKAT = re.compile("[\\u064B-\\u0670\\u0640]")


def _norm(s: str) -> str:
    s = HARAKAT.sub("", s or "")
    return s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").strip()


def taqrib_rank(grade: str):
    """(rank, label) for a Taqrib grade phrase, or None if it fits no rank."""
    g = _norm(grade)
    if not g:
        return None
    if "صحب" in g or "صحابي" in g:
        return (1, "صحابي")
    for r, lbl, pat in RANKS:
        if re.search(pat, g):
            return (r, lbl)
    return None


def _q(xs, p):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(p * (len(xs) - 1) + 0.5))], 3) if xs else None


def _ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = _ranks(x), _ranks(y)
    n = len(x)
    mx, my = sum(rx) / n, sum(ry) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx) ** 0.5
    vy = sum((b - my) ** 2 for b in ry) ** 0.5
    return round(cov / (vx * vy), 3) if vx and vy else None


def summarise(con) -> dict:
    out = {"intervals": [], "taqrib": {"ranks": []}}
    for (book,) in con.execute("SELECT book FROM books"):
        w = [s95 - s05 for s05, s95 in con.execute(
            "SELECT s05, s95 FROM units WHERE book=? AND s05 IS NOT NULL AND s95 IS NOT NULL", (book,))]
        d = [abs(s50 - f) for s50, f in con.execute(
            "SELECT s50, fused FROM units WHERE book=? AND s50 IS NOT NULL AND fused IS NOT NULL", (book,))]
        if w:
            out["intervals"].append({"book": book, "n": len(w), "width_p10": _q(w, .1), "width_p50": _q(w, .5),
                                     "width_p90": _q(w, .9), "median_abs_s50_minus_fused": _q(d, .5)})
    by, unranked, graded = {}, 0, 0
    pairs = []
    for grade, mem in con.execute("SELECT taqrib_grade, mem_mean FROM narrators WHERE taqrib_grade IS NOT NULL"):
        graded += 1
        r = taqrib_rank(grade)
        if r is None:
            unranked += 1
            continue
        e = by.setdefault(r, [0, []])
        e[0] += 1
        if mem is not None:
            e[1].append(mem)
            if r[0] >= 2:
                pairs.append((r[0], mem))
    for (r, lbl), (n, ms) in sorted(by.items()):
        out["taqrib"]["ranks"].append({"rank": r, "label": lbl, "n_graded": n, "n_posterior": len(ms),
                                       "p10": _q(ms, .1), "p25": _q(ms, .25), "p50": _q(ms, .5),
                                       "p75": _q(ms, .75), "p90": _q(ms, .9)})
    out["taqrib"].update({
        "graded": graded, "unranked": unranked, "pairs": len(pairs),
        # rank 2 = strongest ... 12 = weakest, so a good memory scale gives a NEGATIVE rho
        "spearman_rank_vs_memory": spearman([p[0] for p in pairs], [p[1] for p in pairs]) if pairs else None,
    })
    return out
