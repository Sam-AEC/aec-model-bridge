# Sprint 1.6.3 ledger

Plan: docs/plans/2026-11-27-sprint-1-6-3.md. Release PR #452 (dev -> main) is open: dev is frozen, PRs wait.

| # | Row | Worktree / branch | Status | Evidence |
|---|-----|-------------------|--------|----------|
| 1 | #195 LOIN completeness report | C:/wt/s195 fix/195 | DONE | PR #454, 4256d6a; narrow 40 passed, full 5790 passed / 0 failed; tool 325 |
| 2 | #197 IFC vs snapshot by GUID | C:/wt/s197 fix/197 | DONE | PR #453, 39fb4ad; narrow 70 passed, full 5782 passed / 1 known flake; tool 325 |
| 3 | #203 two-person approval rule | C:/wt/s203 fix/203 | DONE | PR #455, a5fee3e; approval tests 250 passed, full 5784 passed / 0 failed |
| 4 | #196 quantity take-off CSV/BC3 | C:/wt/s196 fix/196 | DONE | PR #456, 988a1fa; narrow 20 passed, full 5787 passed / 0 failed; tool 325; IFC input not done, BC3 import UNVERIFIED |
| 5 | #206 argument completions from snapshot | C:/wt/s206 fix/206 | DONE | PR #457, 09103a3; narrow 13 passed, full 5780 passed / 0 failed |
| 6 | #210 read-only reviewer role (stacked on fix/203) | C:/wt/s210 fix/210 | DONE | PR #458 (base fix/203), 8cc1158; panel tests 154 passed, full 5822 passed / 0 failed |
| 7 | Land rows 1-6 into dev after the owner merges #452 (tool rows one at a time, recount) | C:/wt/dev | TODO | |
| 8 | AUDIT: code-review on the sprint diff; security-reviewer on #203, #210 | - | DOING | |
| 9 | AUDIT fix (security, round 1): M approver name not authenticated (docs + name normalisation); L verify_approved re-check; L wrong panel token counted with reviewer header; L reviewer instance list / paths / write test | C:/wt/s203, C:/wt/s210 | DONE | fixed ba73b65 5990dc5; security-reviewer: 0 high, 1 medium, 3 low |
| 10 | AUDIT fix (code, round 1): M BC3 ~M extra subfield; L ~V header, cp1252 note, CSV negatives, null elements (195/196), ifcopenshell-missing note and duplicate-GUID split (197) | C:/wt/s195, s196, s197 | DONE | fixed b4640f0 645699d c400a9a; code review: 0 high, 1 medium, 7 low (LOIN empty-vs-not-captured accepted: depends on capture storing nulls) |
