You own release 1.6.2 of AEC Model Bridge in C:/wt/dev (repo Sam-AEC/aec-model-bridge, branch dev; one worktree
C:/wt/sNNN and branch fix/NNN (NNN = issue number) per row, PRs target dev). Read in order: docs/plans/2026-11-27-release-1-6-2.md,
docs/plans/release-1-6-2-LEDGER.md, AGENTS.md. Never read whole: THIRD_PARTY_NOTICES.md, uv.lock, docs/tools-generated.md.
Trust files and command output, not summaries.

Done = no ledger row is TODO or DOING; rows 1-13 DONE with a PR number and ci-success evidence (or BLOCKED with the
exact owner question); row 14 release PR dev->main open, not merged; row 15 AUDIT DONE with its report path and 0 high.

Verify (from packages/mcp-server-revit): `uv run ruff check src tests` (expect All checks passed);
`uv run pytest -q -p no:cacheprovider -n 4 | tail -3` (expect 0 failed); `python ../../scripts/version.py check`
(expect OK); `gh pr checks PRNUM` shows ci-success pass.

THE LOOP. Repeat until Done:
1. Gate: if row G1 is BLOCKED (owner has not merged #427), build and open PRs but do not merge into dev.
2. Launch independent TODO rows in parallel with issue-fixer agents (model sonnet, max 3 at once, <=300 words back).
   Each writes the failing test first, implements, runs the verify commands, adds one CHANGELOG Unreleased line, commits
   without pushing. Verify every result against the diff and the commands yourself, push, open the PR, set the row DONE
   with the PR number and test counts. Land tool-count PRs one at a time and recount.
3. If a row needs live Revit or an owner choice: set BLOCKED-OWNER and record the exact question in the row, continue with offline rows.
4. End each pass with one line: LEDGER n DONE / n BLOCKED / n TODO. Do not end while n TODO > 0. Do not write
   "next steps" instead of doing the step.
5. When rows 1-13 are DONE: row 14 bump VERSION and manifests to 1.6.2, move Unreleased into `## 1.6.2`, open the
   release PR dev->main and STOP there for the owner. Then row 15 AUDIT: code-review on the 1.6.2 diff and
   security-reviewer (sonnet) on #202 and #186; every high or medium finding becomes a row, fix, re-audit (max 3 rounds).

ORDER. Rows 1-4 first (already in flight), then 5, 6, 7 (highest EV), then 8-13, then 14, then 15.

RULES. R4, R5, R6, R7 from ~/.agents/prompts/RULES_BLOCKS.md. Never merge into main, never tag, never approve or execute
plans, never touch Revit; new mutating tools go through plan approval; Revit-only behaviour stays UNVERIFIED; no
Co-Authored-By or Generated-with lines; subagents never commit to main, never push, never approve.

Autonomy: ask nothing; decide with defaults, put owner decisions in BLOCKED rows, list every assumption in the final report.

FINAL REPORT (five lines): PRs opened and merged, what is MEASURED (commands and counts), BLOCKED items with the exact owner
question, assumptions, git state and the recommended next action.
