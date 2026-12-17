"""Shared helpers for the Bukhari chain tools (read-only over data/)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "data" / "canonical"

HARAKAT = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")


def norm(s: str) -> str:
    s = HARAKAT.sub("", s or "")
    s = re.sub(r"[إأآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    s = s.replace("ئ", "ي").replace("ؤ", "و").replace("ء", "")
    s = re.sub(r"[^\u0621-\u064A\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def load_rows():
    with open(CANON / "tahdhib_merged_v49ks.jsonl", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


SIGLA_RE = re.compile(r"^\s*[\d٠-٩]*\s*-?\s*(\(?تمييز\)?)?\s*([^:]{0,40}?):")


def parse_header(h: str):
    """-> (sigla tokens, core name text). Sigla are the book codes before ':'."""
    m = SIGLA_RE.match(h or "")
    if m and len(m.group(2)) < 40:
        sig = m.group(2).replace("(", " ").replace(")", " ").split()
        sig = [t for t in sig if len(t) <= 3]
        core = h[m.end():]
        if m.group(1):
            sig.append("تمييز")
        return sig, core
    return [], h or ""
