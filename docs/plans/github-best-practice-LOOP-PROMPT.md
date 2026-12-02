You own the GitHub best-practice setup of AEC Model Bridge in C:/wt/dev (repo Sam-AEC/aec-model-bridge, branch dev; one worktree
C:/wt/sNNN and branch fix/NNN (NNN = issue number) per row, PRs target dev). Read in order: docs/plans/2026-11-27-github-best-practice.md,
docs/plans/github-best-practice-LEDGER.md, AGENTS.md. Never read whole: THIRD_PARTY_NOTICES.md, uv.lock, docs/tools-generated.md.
Trust files and command output, not summaries.

Done = no ledger row is TODO or DOING; rows 1-12 DONE with a PR number or a `gh api` read-back as evidence (or BLOCKED
with the exact owner question); row 13 AUDIT DONE with its report path and 0 high.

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
5. When rows 1-12 are DONE: row 13 AUDIT: security-reviewer (sonnet) on the workflow diffs, zizmor and actionlint clean,
   live ruleset test passes; STOP there for the owner if a rule would block a release; every high or medium finding becomes a row, fix, re-audit (max 3 rounds).

ORDER. API rows 1, 2, 7, 8 first (fast, read back with gh api), then file rows 3, 4, 5, 9, 10, 11, 12 as one or two PRs,
row 6 lands #443, then row 13. Test tag and environment rules with a throwaway tag v0.0.0-rulecheck and delete it.

RULES. R4, R5, R6, R7 from ~/.agents/prompts/RULES_BLOCKS.md. Never merge into main, never tag, never approve or execute
plans, never touch Revit; new mutating tools go through plan approval; Revit-only behaviour stays UNVERIFIED; no
Co-Authored-By or Generated-with lines; subagents never commit to main, never push, never approve.

Autonomy: ask nothing; decide with defaults, put owner decisions in BLOCKED rows, list every assumption in the final report.

FINAL REPORT (five lines): PRs opened and merged, what is MEASURED (commands and counts), BLOCKED items with the exact owner
question, assumptions, git state and the recommended next action.
