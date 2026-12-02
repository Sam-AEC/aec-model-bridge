# Release 1.6.3 ledger

Plan: docs/plans/2026-11-27-release-1-6-3.md. Sprint detail: docs/plans/sprint-1-6-3-LEDGER.md.

| # | Row | Status | Evidence |
|---|-----|--------|----------|
| 1 | Security fixes #203/#210 (sprint row 9): verify, test, push | DONE | pushed ba73b65 (fix/203) and 5990dc5 (fix/210, merge of fix/203, no force push); s210 full suite 5837 passed / 0 failed; approval tests 259 passed |
| 2 | Code fixes #195/#196/#197 (sprint row 10): verify, test, push | DONE | pushed b4640f0 (24 passed), 645699d (26 passed, BC3 ~M 3 trailing separators checked), c400a9a (18 passed); full suites 5791/5793/5785 passed, 0 failed |
| 3 | Re-audit round 2 (security-reviewer + code review on fix commits), 0 high / 0 medium | DONE | docs/plans/release-1-6-3-AUDIT.md: round 1 closed; round 2 0 high / 0 medium / 4 low accepted |
| 4 | Fix parallel flake test_usage_counts (root cause), own PR + fragment | DONE | PR #460, c20902c: Windows O_EXCL PermissionError not waited; repro 1/300 -> 0/600; full suite x2 5769 passed / 0 failed |
| 5 | GATE: owner merges #459 and tags v1.6.2 | DONE | #459 merged 2026-11-27T09:04Z as 2dcdbb4. Tags v1.6.1 (48df961) and v1.6.2 (2dcdbb4) NOT pushed yet: owner. Back-merge main into dev via sync PR (fast-forward). |
| 6 | Land #455, #458, #457, #454, #453, #456, #460 into dev serially; recount tools to 327 | DONE | sync #464 2a0884b; #455 baa18c0, #458 b0b3cf7, #457 dd7307d, #454 24c0205, #453 6c10567 (recount 326), #456 293871c (recount 327, full suite 5918 passed), #460 ec20b39; each ci-success pass |
| 7 | chore/release-1.6.3: changelog build, version set, checks, full suite, PR into dev | DONE | #468 ad92aed; full suite 5919 passed + count test fixed (37 passed); ci-success pass | |
| 8 | Release PR dev -> main; STOP for owner merge + tag v1.6.3 | BLOCKED | #469 open. Owner: merge #469 with a merge commit and tag v1.6.3? | |
| 9 | AUDIT: final code-review on the 1.6.3 diff dev..main; report path + counts | DONE | docs/plans/release-1-6-3-AUDIT.md final section: 0 high / 0 medium / 2 low | |
