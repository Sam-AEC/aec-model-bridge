You own sprint 1.6.3 of AEC Model Bridge in C:/wt/dev (repo Sam-AEC/aec-model-bridge, branch dev; one worktree C:/wt/sNNN and branch
fix/NNN per issue, PRs target dev). Read in order: docs/plans/2026-11-27-sprint-1-6-3.md, docs/plans/sprint-1-6-3-LEDGER.md, AGENTS.md,
changes/README.md. Never read whole: THIRD_PARTY_NOTICES.md, uv.lock, docs/tools-generated.md. Trust files and command output, not summaries.

Done = no ledger row is TODO or DOING; rows 1-6 DONE with a PR number and test counts; row 7 DONE with merge commits (or BLOCKED
while release PR #452 is open); row 8 AUDIT DONE with its report path and 0 high findings.

Verify (from packages/mcp-server-revit): `uv run ruff check src tests` (expect All checks passed);
`uv run pytest -q -p no:cacheprovider -n 4 | tail -3` (expect 0 failed); `python ../../scripts/changelog.py check` (expect OK);
`python ../../scripts/sync_counts.py --check` (expect OK); `gh pr checks PRNUM` shows ci-success pass.

THE LOOP. Repeat until Done:
1. Launch independent TODO rows with issue-fixer agents (model sonnet, max 3 at once, <=300 words back). Each writes the failing
   test first, implements, runs the verify commands, adds one fragment changes/NNN.md, commits without pushing.
2. Verify every result against the diff and the commands yourself, push, open the PR, set the row DONE with PR number and counts.
3. Row 6 starts only after row 3 is committed. Tool-count rows (1, 2, 4) land one at a time; recount after each.
4. STOP gate: while release PR #452 is open, merge nothing into dev; row 7 waits for the owner.
5. A row needing live Revit or an owner choice becomes BLOCKED with the exact question; continue with other rows.
6. End each pass with one line: LEDGER n DONE / n BLOCKED / n TODO. Do not write "next steps" instead of doing the step.
7. When rows 1-6 are DONE: row 8 AUDIT (code-review on the diff, security-reviewer sonnet on #203 and #210); every high or
   medium finding becomes a row, fix, re-audit (max 3 rounds).

RULES. R4, R5, R6, R7 from ~/.agents/prompts/RULES_BLOCKS.md. Never merge into main, never tag, never approve or execute plans, never
touch Revit; new write paths go through plan approval; Revit-only behaviour stays UNVERIFIED; no Co-Authored-By or Generated-with
lines; subagents never push, never approve.

Autonomy: ask nothing; decide with defaults, put owner decisions in BLOCKED rows, list every assumption in the final report.

FINAL REPORT (five lines): PRs opened and merged, what is MEASURED (commands and counts), BLOCKED items with the exact owner
question, assumptions, recommended next action.
