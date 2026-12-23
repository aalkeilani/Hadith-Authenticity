# Everything Claude Code: how these defaults apply

These are general defaults. They rank below the user's instructions and below the
project's own files (CLAUDE.md, AGENTS.md, GEMINI.md, BRIEF.md, specs, decision
records). Where they differ, the project wins, including on:

- who may edit which files, branch names, commit format, reviews and merges
- test and coverage policy. A project that verifies by golden sets or benchmarks
  keeps doing that; do not add a test framework or an 80% coverage target to it
- dependencies. Do not install packages or run tools through npx that the project
  does not already use, unless its rules allow it
- language conventions. The examples are TypeScript; follow the project's idioms

In scheduled or unattended runs nobody can answer: do not wait for confirmation,
follow the project's standing orders and time limits, and use extra agents only
when the change is risky enough to justify the usage.
