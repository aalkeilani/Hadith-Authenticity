#!/usr/bin/env bash
# Hadith Explorer — one-command launch (macOS / Linux / Git Bash).
#
#   ./run_demo.sh                 build the index if needed, start the server, open the browser
#   ./run_demo.sh --rebuild       rebuild the index first (after `git pull`)
#   ./run_demo.sh --port 9000     use another port (default 8765; the next free one is taken if busy)
#   ./run_demo.sh --no-browser    do not open a browser window
#   ./run_demo.sh --check         prepare everything, run the tests, do not start the server
#
# A light checkout is enough (about 300 MB instead of 3 GB):
#   git clone --filter=blob:none --sparse -b claude/eloquent-fermi-z300ek \
#       https://github.com/aalkeilani/Hadith-Authenticity.git hadith-demo
#   cd hadith-demo && ./run_demo.sh
# The script adds the folders the demo needs to the sparse checkout by itself.
# Read-only: it never writes under data/.
set -euo pipefail
cd "$(dirname "$0")"

PORT=8765; REBUILD=0; BROWSER=1; CHECK=0
while [ $# -gt 0 ]; do
  case "$1" in
    --port) PORT="${2:?--port needs a number}"; shift 2 ;;
    --rebuild) REBUILD=1; shift ;;
    --no-browser) BROWSER=0; shift ;;
    --check) CHECK=1; shift ;;
    -h|--help) sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Unknown option: $1 (try --help)" >&2; exit 2 ;;
  esac
done

# 1. Python 3.9 or newer
PY=""
for c in python3 python py; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo "Python 3.9 or newer is required and was not found." >&2
  echo "Install it from https://www.python.org/downloads/ and run this script again." >&2
  exit 1
fi
echo "Python: $("$PY" -c 'import sys; print(sys.version.split()[0])') ($PY)"

# 2. The folders the demo reads. In a sparse checkout, add any that are missing.
NEED="explorer tests tools data/canonical data/units docs/proposals/bukhari docs/proposals/muslim docs/proposals/abudawud docs/proposals/tirmidhi docs/proposals/nasai docs/proposals/ibnmajah docs/proposals/ibn_hibban docs/proposals/ahmad docs/proposals/darimi docs/proposals/ibn_khuzayma docs/proposals/muwatta docs/proposals/unit_texts docs/proposals/clusters"
MISSING=""
for d in $NEED; do [ -d "$d" ] || MISSING="$MISSING $d"; done
if [ -n "$MISSING" ]; then
  if [ "$(git config --get core.sparseCheckout 2>/dev/null || echo false)" = "true" ]; then
    echo "Adding to the sparse checkout:$MISSING (downloads about 300 MB the first time)"
    # shellcheck disable=SC2086
    git sparse-checkout add $MISSING
  fi
  for d in explorer data/canonical data/units; do
    if [ ! -d "$d" ]; then
      echo "Missing folder: $d" >&2
      echo "Run: git sparse-checkout add $NEED" >&2
      exit 1
    fi
  done
fi

# 3. Index: build when missing, when asked, or when its inputs are newer.
DB=explorer/explorer.db
if [ ! -f "$DB" ]; then REBUILD=1; fi
if [ "$REBUILD" = 0 ]; then
  for f in explorer/build_index.py explorer/calibration.py explorer/recut_panel.py explorer/chapter_panel.py explorer/cluster_panel.py explorer/companion_panel.py data/canonical/six_books_fused_v61.json docs/proposals/bukhari/bukhari_v2_chains.json docs/proposals/unit_texts/unit_texts.jsonl docs/proposals/clusters/clusters_candidate.jsonl docs/proposals/companion_flag_rows.jsonl explorer/wrong_panel.py docs/proposals/wrong_bindings_units.jsonl docs/proposals/namesake_bindings_units.jsonl docs/proposals/kin_words_units.jsonl docs/proposals/no_name_units.jsonl docs/proposals/grandfather_links_units.jsonl docs/proposals/phrase_links_units.jsonl docs/proposals/by_name_links_units.jsonl docs/proposals/unnamed_rows_units.jsonl docs/proposals/given_names_units.jsonl docs/proposals/famous_links_units.jsonl docs/proposals/two_man_links_units.jsonl docs/proposals/skipped_father_units.jsonl docs/proposals/namesakes_main.json docs/proposals/namesakes_main_marks.jsonl explorer/unnamed_panel.py docs/proposals/unnamed_rows_notes.jsonl explorer/short_panel.py docs/proposals/short_chains_units.jsonl explorer/middle_panel.py docs/proposals/middle_names_units.jsonl explorer/misread_panel.py docs/proposals/negated_readings_rows.jsonl docs/proposals/negated_readings_about.tsv docs/proposals/negated_books_rows.jsonl docs/proposals/wrong_critic_rows.jsonl explorer/merged_panel.py docs/proposals/merged_biographies_rows.jsonl docs/proposals/merged_biographies_companions.jsonl docs/proposals/merged_biographies_no_verdict.tsv explorer/no_verdict_panel.py docs/proposals/no_verdict_words_rows.jsonl explorer/critic_panel.py docs/proposals/critic_names_rows.jsonl docs/proposals/*/*_recut_units.jsonl; do
    if [ -f "$f" ] && [ "$f" -nt "$DB" ]; then REBUILD=1; echo "Index is older than $f"; break; fi
  done
fi
if [ "$REBUILD" = 1 ]; then
  echo "Building the index (about 10 seconds) ..."
  "$PY" explorer/build_index.py | tail -n 1
fi

if [ "$CHECK" = 1 ]; then
  echo "Running the tests ..."
  "$PY" -m unittest discover -s tests
  echo "Ready. Start the demo with ./run_demo.sh"
  exit 0
fi

# 4. A free port, then the server; open the browser once it answers.
PORT="$("$PY" - "$PORT" <<'PYEOF'
import socket, sys
p = int(sys.argv[1])
for port in range(p, p + 20):
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            continue
    print(port)
    break
else:
    sys.exit("no free port near %d" % p)
PYEOF
)"
URL="http://127.0.0.1:$PORT"
"$PY" explorer/serve.py --port "$PORT" &
SERVER=$!
trap 'kill "$SERVER" 2>/dev/null || true' EXIT INT TERM
"$PY" - "$URL" <<'PYEOF'
import sys, time, urllib.request
for _ in range(100):
    try:
        urllib.request.urlopen(sys.argv[1] + "/api/overview", timeout=2).read()
        break
    except OSError:
        time.sleep(0.2)
else:
    sys.exit("the server did not start")
PYEOF
echo "Hadith Explorer is running at $URL  (Ctrl+C to stop)"
if [ "$BROWSER" = 1 ]; then "$PY" -m webbrowser "$URL" >/dev/null 2>&1 || echo "Open $URL in your browser."; fi
wait "$SERVER"
