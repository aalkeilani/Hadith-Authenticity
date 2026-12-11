#!/usr/bin/env python3
# collect_books.py — Hadith Authenticity Engine
# Role: Phase-1 library collector: downloads hadith + rijal books from the Shamela v4 corpus, converts pages to clean .txt, uploads to the 'Hadith books' Drive folders.
# Inputs: Shamela v4 dataset (Hugging Face: AuthenticIlm/Shamela4_Full_DB); Drive connector CLI.
# Outputs: Per-book .txt files in Drive category subfolders; state.json + catalog_rows.jsonl (resumable).
# Prototype origin: ~/workspace/hadith-library/pipeline.py
#
"""Hadith library collector.

Downloads hadith + rijal books (as searchable text) from the Shamela v4
text corpus on Hugging Face (AuthenticIlm/Shamela4_Full_DB), converts each
book's pages.jsonl to a clean .txt, and uploads it to the matching
subfolder of the user's 'Hadith books' Google Drive folder.

Resumable: progress is kept in state.json; re-running skips finished books.
Stops immediately if the Drive connector reports a terminal rate limit.
"""
import json, os, re, subprocess, sys, time, html, urllib.request, urllib.parse

BASE = os.path.expanduser("~/workspace/hadith-library")
DATA = os.path.join(BASE, "data")
BOOKS = os.path.join(BASE, "books")
LOGS = os.path.join(BASE, "logs")
STATE_PATH = os.path.join(BASE, "state.json")
ROWS_PATH = os.path.join(BASE, "catalog_rows.jsonl")
LOG_PATH = os.path.join(LOGS, "run.log")
CLI = "/opt/hatch/bin/hatch_gws_cli"
HF = "https://huggingface.co/datasets/AuthenticIlm/Shamela4_Full_DB/resolve/main/"
ROOT_FOLDER = "1KSLRcbvZyoMTE2ywLKMEOj_mVfrNHvzF"

# dataset category folder -> Drive subfolder id (processing order)
CATEGORIES = [
    ("08__التخريج-والأطراف", "1PSWRBH-xFddp-rI4s7vwJ_xSYNNfvOtP"),
    ("09__العلل-والسؤلات-الحديثية", "1Adm52n4eJCkWKyYWOVkxcmeSjFlovhds"),
    ("10__علوم-الحديث", "1Q9o4DBUOGYb18JCo5flHdt6DG6vgPppT"),
    ("07__شروح-الحديث", "1XjZ8hp533jqx0PhtBlXRz6SS9R1mDGAN"),
    ("26__التراجم-والطبقات", "1UiiFzxvLQ7ztJbC56oGr8ThdY0GbWJGY"),
    ("06__كتب-السنة", "1wE4dqVICAUtcc3MA0noh1MYaPYzn2uiD"),
    ("30__الغريب-والمعاجم", "1uyO9QWLWDAV7vd62Z-VUsC4Z3q48Miyo"),
]

os.makedirs(BOOKS, exist_ok=True)
os.makedirs(LOGS, exist_ok=True)
logf = open(LOG_PATH, "a", encoding="utf-8")

def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    logf.write(line + "\n"); logf.flush()

def load_state():
    if os.path.exists(STATE_PATH):
        return json.load(open(STATE_PATH, encoding="utf-8"))
    return {"done": {}, "failed": {}}

def save_state(st):
    tmp = STATE_PATH + ".tmp"
    json.dump(st, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
    os.replace(tmp, STATE_PATH)

def fetch(url, dest=None, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "hadith-library-collector/1.0"})
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read()
            if dest:
                with open(dest, "wb") as f:
                    f.write(data)
                return dest
            return data
        except Exception as e:
            log(f"  fetch retry {attempt+1} ({e})")
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"fetch failed: {url}")

def strip_html(text):
    text = re.sub(r"<hr\s*/?>", "\n---\n", text or "")
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    return text.strip()

def convert(meta_path, pages_path, out_path):
    meta = json.load(open(meta_path, encoding="utf-8"))
    pages = []
    with open(pages_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                pages.append(json.loads(line))
    pages.sort(key=lambda p: p.get("sequence_num", 0))
    title = meta.get("title_ar", "")
    author = meta.get("main_author_name_ar", "")
    death = meta.get("main_author_death_hijri_text", "")
    cat = meta.get("category_name_ar", "")
    betaka = (meta.get("betaka_text") or "").replace("\r", "")
    with open(out_path, "w", encoding="utf-8") as out:
        out.write(f"الكتاب: {title}\n")
        out.write(f"المؤلف: {author}" + (f" (ت {death} هـ)" if death else "") + "\n")
        out.write(f"التصنيف: {cat}\n")
        if betaka:
            out.write("\nبطاقة الكتاب:\n" + betaka + "\n")
        out.write("\nالمصدر: المكتبة الشاملة — النص الرقمي (Shamela v4)\n")
        out.write("=" * 60 + "\n\n")
        cur_part = None
        for p in pages:
            part = str(p.get("part", ""))
            if part != cur_part:
                cur_part = part
                out.write(f"\n\n########## الجزء {part} ##########\n")
            body = strip_html(p.get("body", ""))
            out.write(f"\n--- [صفحة {p.get('page_num','')}] ---\n")
            out.write(body + "\n")
    return meta, len(pages)

def find_existing(name, parent):
    """Return the Drive id of a same-named file already in the folder, else None."""
    q = json.dumps({"q": f"name = '{name}' and '{parent}' in parents and trashed = false",
                    "fields": "files(id,name)", "pageSize": 5})
    r = subprocess.run([CLI, "drive", "files", "list", "--params", q],
                       capture_output=True, text=True, timeout=60)
    try:
        files = json.loads(r.stdout).get("files", [])
        if files:
            return files[0]["id"]
    except Exception:
        pass
    return None

def upload(path, parent):
    """Returns (drive_id, raw_output). Raises RateLimited on terminal limit."""
    r = subprocess.run([CLI, "drive", "+upload", path, "--parent", parent],
                       capture_output=True, text=True, timeout=180)
    raw = (r.stdout or "") + (r.stderr or "")
    if "connector_rate_limited" in raw or "provider_rate_limit_stop" in raw:
        raise RateLimited(raw[:300])
    try:
        d = json.loads(r.stdout)
        if d.get("id"):
            return d["id"], raw
    except Exception:
        pass
    existing = find_existing(os.path.basename(path), parent)
    if existing:
        return existing, "adopted-after-upload"
    return None, raw

class RateLimited(Exception):
    pass

def main():
    api = json.load(open(os.path.join(DATA, "api.json"), encoding="utf-8"))
    siblings = [s["rfilename"] for s in api["siblings"]]
    work = []  # (cat_folder, drive_folder, book_dir)
    for cat_folder, drive_folder in CATEGORIES:
        dirs = sorted({p.rsplit("/", 1)[0] for p in siblings
                       if p.startswith(cat_folder + "/") and p.endswith("/pages.jsonl")})
        for d in dirs:
            work.append((cat_folder, drive_folder, d))
    st = load_state()
    total = len(work)
    log(f"WORK LIST: {total} books across {len(CATEGORIES)} categories; already done: {len(st['done'])}")
    done_count = len(st["done"])
    for idx, (cat_folder, drive_folder, book_dir) in enumerate(work, 1):
        if book_dir in st["done"]:
            continue
        slug = book_dir.split("/", 1)[1]
        local_dir = os.path.join(BOOKS, slug)
        os.makedirs(local_dir, exist_ok=True)
        meta_p = os.path.join(local_dir, "book_metadata.json")
        pages_p = os.path.join(local_dir, "pages.jsonl")
        txt_p = os.path.join(local_dir, slug + ".txt")
        try:
            fetch(HF + urllib.parse.quote(book_dir + "/book_metadata.json", safe="/"), meta_p)
            fetch(HF + urllib.parse.quote(book_dir + "/pages.jsonl", safe="/"), pages_p)
            meta, npages = convert(meta_p, pages_p, txt_p)
            drive_id, raw = None, ""
            for attempt in range(3):
                drive_id, raw = upload(txt_p, drive_folder)
                if drive_id:
                    break
                log(f"  upload retry {attempt+1} for {slug}: {raw[:160]}")
                time.sleep(15 * (attempt + 1))
            if not drive_id:
                st["failed"][book_dir] = raw[:300]
                save_state(st)
                log(f"[{idx}/{total}] FAILED upload {slug}")
                continue
            with open(os.path.join(LOGS, "heartbeat.log"), "a", encoding="utf-8") as hf:
                hf.write(f"{time.strftime('%H:%M:%S')} done={done_count + 1} {slug}\n")
            st["done"][book_dir] = drive_id
            st["failed"].pop(book_dir, None)
            save_state(st)
            with open(ROWS_PATH, "a", encoding="utf-8") as rf:
                rf.write(json.dumps({
                    "book_id": meta.get("book_id"), "title": meta.get("title_ar", ""),
                    "author": meta.get("main_author_name_ar", ""),
                    "death_hijri": meta.get("main_author_death_hijri_text", ""),
                    "category": meta.get("category_name_ar", ""),
                    "pages": npages, "drive_id": drive_id,
                    "drive_folder": drive_folder,
                }, ensure_ascii=False) + "\n")
            done_count += 1
            if done_count % 25 == 0 or idx == total:
                log(f"PROGRESS {done_count}/{total} uploaded (at {slug})")
        except RateLimited as e:
            log(f"RATE LIMITED — stopping cleanly. {e}")
            save_state(st)
            print("STOPPED_RATE_LIMIT", flush=True)
            return 2
        except Exception as e:
            st["failed"][book_dir] = str(e)[:300]
            save_state(st)
            log(f"[{idx}/{total}] ERROR {slug}: {e}")
        finally:
            for p in (meta_p, pages_p, txt_p):
                try:
                    if os.path.exists(p):
                        os.remove(p)
                except OSError:
                    pass
            try:
                os.rmdir(local_dir)
            except OSError:
                pass
    log(f"ALL DONE. uploaded={len(st['done'])} failed={len(st['failed'])}")
    build_catalog(st)
    print("PIPELINE_COMPLETE", flush=True)
    return 0

def build_catalog(st):
    import csv
    rows = []
    if os.path.exists(ROWS_PATH):
        seen = set()
        for line in open(ROWS_PATH, encoding="utf-8"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r["drive_id"] in seen:
                continue
            seen.add(r["drive_id"])
            rows.append(r)
    rows.sort(key=lambda r: (r["category"], r["book_id"] or 0))
    cat_names = {df: cf for cf, df in CATEGORIES}
    csv_path = os.path.join(BASE, "Hadith_Library_Catalog.csv")
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Book ID", "Title", "Author", "Author death (Hijri)", "Category", "Pages", "Drive link"])
        for r in rows:
            w.writerow([r["book_id"], r["title"], r["author"], r["death_hijri"], r["category"],
                        r["pages"], f"https://drive.google.com/file/d/{r['drive_id']}/view"])
    readme_path = os.path.join(BASE, "README_Hadith_Library.txt")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("Hadith Books Library — collected for Abdulwahab's hadith authentication research project\n")
        f.write("Source: al-Maktaba al-Shamela (Shamela v4) digital text corpus — searchable text, not scans.\n\n")
        f.write("Folders:\n")
        for cf, df in CATEGORIES:
            n = sum(1 for r in rows if r["drive_folder"] == df)
            f.write(f"  - {cf.split('__',1)[1]}: {n} books\n")
        f.write(f"\nTotal books uploaded: {len(rows)}\n")
        f.write("Each .txt is one book: header with title/author/edition, then the full text with printed-page markers.\n")
        f.write("Hadith_Library_Catalog.csv lists every book with a direct Drive link.\n")
    for p in (csv_path, readme_path):
        try:
            upload(p, ROOT_FOLDER)
            log(f"catalog artifact uploaded: {os.path.basename(p)}")
        except Exception as e:
            log(f"catalog upload failed for {p}: {e}")

if __name__ == "__main__":
    sys.exit(main())
