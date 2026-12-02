You own sprint 1.6.4 of AEC Model Bridge in C:/wt/dev (repo Sam-AEC/aec-model-bridge, branch dev; one worktree and branch per ledger
row, PRs target dev). Read in order: docs/plans/2026-11-27-sprint-1-6-4.md, docs/plans/sprint-1-6-4-LEDGER.md,
docs/plans/release-1-6-3-LEDGER.md, AGENTS.md, changes/README.md. Never read whole: THIRD_PARTY_NOTICES.md, uv.lock,
docs/tools-generated.md, docs/security.md. Trust files and command output, not summaries.

Done = no ledger row is TODO or DOING; rows 1-5 DONE with a PR number, commit sha and test counts; row 6 AUDIT DONE with its report
path and 0 high / 0 medium; row 7 DONE with merge commits or BLOCKED while 1.6.3 is unmerged; rows 8-10 BLOCKED with the owner question.

Verify (from packages/mcp-server-revit): `uv run ruff check src tests` (expect All checks passed);
`uv run pytest -q -p no:cacheprovider -n 4 | tail -3` (expect 0 failed); `python ../../scripts/changelog.py check` (expect OK);
`python ../../scripts/sync_counts.py --check` (expect OK); `gh pr checks PRNUM` shows ci-success pass.

THE LOOP. Repeat until Done:
1. Launch independent TODO rows with issue-fixer agents (model sonnet, max 3 at once, <=300 words back). Each writes the failing
   test first, implements, runs the verify commands, adds one fragment changes/<name>.md, commits without pushing.
2. Verify every result against the diff and the commands yourself, push, open the PR, set the row DONE with evidence.
3. Row 5 branches from fix/210; rows 2 and 4 rebase after #457 lands. No force push: push a new branch if needed.
4. STOP gate: merge nothing into dev until 1.6.2 (#459) and the 1.6.3 PRs have landed.
5. Owner rows stay BLOCKED with the exact question; continue with other rows.
6. End each pass with one line: LEDGER n DONE / n BLOCKED / n TODO. Do not write "next steps" instead of doing the step.
7. Row 6: every high or medium finding becomes a row, fix, re-audit (max 3 rounds).

RULES. R4, R5, R6, R7 from ~/.agents/prompts/RULES_BLOCKS.md. Never merge into main, never tag, never approve or execute plans,
never touch Revit; new write paths (BCF create/update) go through plan approval; the HTTP transport binds loopback only, off by
default; no credential in logs; Revit-only behaviour stays UNVERIFIED; no Co-Authored-By or Generated-with lines; subagents never push.

Autonomy: ask nothing; decide with defaults, put owner decisions in BLOCKED rows, list every assumption in the final report.

FINAL REPORT (five lines): PRs opened and merged, what is MEASURED (commands and counts), BLOCKED items with the exact owner
question, assumptions, recommended next action.
