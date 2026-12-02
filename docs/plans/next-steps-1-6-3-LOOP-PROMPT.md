You own the post-1.6.2 next steps (release PR, live kit, 1.6.3) of AEC Model Bridge in C:/wt/dev (repo Sam-AEC/aec-model-bridge, branch dev; one worktree
C:/wt/sNNN and branch fix/NNN (NNN = issue number) per row, PRs target dev). Read in order: docs/plans/2026-11-27-next-steps-1-6-3.md,
docs/plans/next-steps-1-6-3-LEDGER.md, AGENTS.md. Never read whole: THIRD_PARTY_NOTICES.md, uv.lock, docs/tools-generated.md.
Trust files and command output, not summaries.

Done = no ledger row is TODO or DOING; rows 1-11 DONE with a PR number, label read-back or release PR link as evidence
(or BLOCKED with the exact owner question); row 12 AUDIT DONE with its report path and 0 high.

Verify (from packages/mcp-server-revit): `uv run ruff check src tests` (expect All checks passed);
`uv run pytest -q -p no:cacheprovider -n 4 | tail -3` (expect 0 failed); `python ../../scripts/version.py check`
(expect OK); `gh pr checks PRNUM` shows ci-success pass.

THE LOOP. Repeat until Done:
1. Gate: while a release PR (dev into main) is open, build and open PRs but merge nothing into dev.
2. Launch independent TODO rows in parallel with issue-fixer agents (model sonnet, max 3 at once, <=300 words back).
   Each writes the failing test first, implements, runs the verify commands, adds one CHANGELOG Unreleased line, commits
   without pushing. Verify every result against the diff and the commands yourself, push, open the PR, set the row DONE
   with the PR number and test counts. Land tool-count PRs one at a time and recount.
3. If a row needs live Revit or an owner choice: set BLOCKED-OWNER and record the exact question in the row, continue with offline rows.
4. End each pass with one line: LEDGER n DONE / n BLOCKED / n TODO. Do not end while n TODO > 0. Do not write
   "next steps" instead of doing the step.
5. When rows 1-11 are DONE: row 12 AUDIT: code-review on the 1.6.3 diff and security-reviewer (sonnet) on #203, #210 and the
   kit; STOP there for the owner if a finding needs a decision; every high or medium finding becomes a row, fix, re-audit (max 3 rounds).

ORDER. Row 1, then row 3 and rows 4-5 in parallel; row 2 once #445/#446 are merged (STOP for the owner); rows 6-11 as
agent slots free up; PRs open while dev is frozen and merge after the owner merges the release PR; then row 12.

RULES. R4, R5, R6, R7 from ~/.agents/prompts/RULES_BLOCKS.md. Never merge into main, never tag, never approve or execute
plans, never touch Revit; new mutating tools go through plan approval; Revit-only behaviour stays UNVERIFIED; no
Co-Authored-By or Generated-with lines; subagents never commit to main, never push, never approve.

Autonomy: ask nothing; decide with defaults, put owner decisions in BLOCKED rows, list every assumption in the final report.

FINAL REPORT (five lines): PRs opened and merged, what is MEASURED (commands and counts), BLOCKED items with the exact owner
question, assumptions, git state and the recommended next action.
