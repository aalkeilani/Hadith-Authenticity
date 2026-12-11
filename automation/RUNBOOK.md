# Runbook for each scheduled run

A scheduled task starts a fresh Claude session every hour with a short
prompt that points here. Follow these steps in order.

## 1. Get the code

- Work in a checkout of `aalkeilani/Hadith-Authenticity` on branch
  `claude/eloquent-fermi-z300ek`.
- If no checkout exists, attach the repo with push access, then clone
  lightly. Do not pull the 2.3 GB `data/artifacts` unless the task needs
  it:

  ```bash
  git clone --filter=blob:none --sparse -b claude/eloquent-fermi-z300ek https://github.com/aalkeilani/Hadith-Authenticity.git
  ```

  Then run
  `git sparse-checkout set explorer tests automation docs tools data/canonical data/units golden collaboration`,
  and add more paths only when a task needs them.
- Run `git pull --rebase` first.

## 2. Pick one task

- Open `automation/TASKS.md`. Take the first `open` task whose dependencies
  are done.
- A task `in-progress` for more than 3 hours is abandoned. Take it over.
- Mark it `in-progress <UTC time>`, then commit and push at once. The push
  claims the task. If the push is rejected, pull, re-read the queue, and
  pick again.
- Size the work to finish in about 40 minutes. Split bigger tasks as
  TASKS.md describes.

## 3. Ground rules (binding)

These come from `docs/IMPROVEMENT_PLAN.md` §2 and `docs/CLAUDE_ROLE.md`.

- Never modify `data/`, `engine/`, `golden/`, `library/`, `results/` or
  `archive/`.
- Data defects go to a report in `docs/proposals/`. Reports carry counts,
  examples and a repro command. Repro scripts go in `tools/`.
- Never use `*_acceptance.jsonl`, Taqrib grades or Tirmidhi grades to tune
  anything. Display is fine when it is labelled "held out".
- No ṣaḥīḥ/ḍaʿīf labels anywhere.
- The explorer stays stdlib-only Python with vanilla JS and no CDN. It must
  run offline.
- Say plainly what you did not check.

## 4. Finish

1. Run `python3 explorer/build_index.py`. Then run
   `python3 -m unittest discover -s tests`. Both must pass. If they fail
   and you cannot fix them, revert your explorer changes. The demo must
   always work.
2. If the UI changed, start `explorer/serve.py`, take Playwright
   screenshots of the changed views and check them. Do not commit the
   screenshots.
3. Write `automation/demos/<YYYY-MM-DD-HHMM>-<task-id>.md` with these
   sections:
   - **What changed**, for the end user.
   - **How to see it**, with exact URLs such as
     `http://127.0.0.1:8765/#/hadith/bukhari/1` and what to look at.
   - **Numbers**, with each count traced to an artifact.
   - **Not checked**.
4. Update the "Latest demo" line and add one bullet to "What's new" in
   `DEMO.md`. Update the walkthrough if a step changed.
5. Keep the hosted copy in step. `explorer/web/` is the browser-only build
   of the same app: `index.html`, `app.js` and `style.css`. Port every UI
   feature you add to `explorer/static/` into `explorer/web/app.js` as
   well. Then run `python3 explorer/export_static.py`. If an artifact
   publishing tool is available, republish artifact
   `d3cd76ce-419c-459f-bdf1-d6f31d8b4670` (title "Hadith Explorer") with
   `index.html`, `style.css`, `app.js` and every file in `data/`. Keep the
   total under 64 MiB. If no publishing tool is available, say so in the
   demo note.
6. Mark the task `done <date> — <one-line result>` in TASKS.md.
7. Commit with a clear message, then `git pull --rebase` and
   `git push -u origin claude/eloquent-fermi-z300ek`. Never push to
   `main`. Never open a PR.
8. If the queue has no open tasks, add the next most valuable tasks from
   the plan's tracks. Prefer the end-user demo and audits.
