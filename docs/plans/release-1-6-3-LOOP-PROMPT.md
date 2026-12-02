You own the 1.6.3 release of AEC Model Bridge in C:/wt/dev (repo Sam-AEC/aec-model-bridge, branch dev; sprint worktrees C:/wt/s195,
s196, s197, s203, s206, s210; PRs #453-#458 target dev). Read in order: docs/plans/2026-11-27-release-1-6-3.md,
docs/plans/release-1-6-3-LEDGER.md, docs/plans/sprint-1-6-3-LEDGER.md, AGENTS.md, changes/README.md. Never read whole:
THIRD_PARTY_NOTICES.md, uv.lock, docs/tools-generated.md. Trust files and command output, not summaries.

Done = no ledger row is TODO or DOING; rows 1-7 DONE with PR numbers, commit shas and test counts; row 5 DONE only when
`gh pr view 452 --json state` shows MERGED; row 8 DONE with the release PR link (owner merges and tags); row 9 AUDIT DONE with
its report path and 0 high / 0 medium.

Verify (from packages/mcp-server-revit): `uv run ruff check src tests` (expect All checks passed);
`uv run pytest -q -p no:cacheprovider -n 4 | tail -3` (expect 0 failed); `python ../../scripts/version.py check` (expect OK 1.6.3
after row 7); `python ../../scripts/sync_counts.py --check` (expect 327 after row 6); `gh pr checks PRNUM` shows ci-success pass.

THE LOOP. Repeat until Done:
1. Launch independent TODO rows with agents (model sonnet, max 3 at once, <=300 words back); verify each result against the
   diff and the commands yourself, push, set the row DONE with evidence.
2. STOP gate row 5: while #459 is open, merge nothing into dev; keep fixing and auditing branches.
3. Row 6: squash-merge one PR at a time; after each tool PR rebase the next, run sync_counts, make_llms_full and
   generate_tool_docs, fix the "Tool count is now N" fragment, wait for ci-success. No force push: push a new branch if needed.
4. Row 7: `changelog.py build --version 1.6.3` before `version.py set 1.6.3`.
5. A row needing the owner becomes BLOCKED with the exact question; continue with other rows.
6. End each pass with one line: LEDGER n DONE / n BLOCKED / n TODO. Do not write "next steps" instead of doing the step.
7. Every high or medium audit finding becomes a row, fix, re-audit (max 3 rounds).

RULES. R4, R5, R6, R7 from ~/.agents/prompts/RULES_BLOCKS.md. Never merge into main, never tag, never approve or execute plans,
never touch Revit; Revit-only behaviour stays UNVERIFIED; no Co-Authored-By or Generated-with lines; subagents never push.

Autonomy: ask nothing; decide with defaults, put owner decisions in BLOCKED rows, list every assumption in the final report.

FINAL REPORT (five lines): PRs merged and the release PR link, what is MEASURED (commands and counts), BLOCKED items with
the exact owner question, assumptions, recommended next action.
