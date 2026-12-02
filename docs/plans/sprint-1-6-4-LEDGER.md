# Sprint 1.6.4 ledger

Plan: docs/plans/2026-11-27-sprint-1-6-4.md. Lands after 1.6.3 (docs/plans/release-1-6-3-LEDGER.md row 6).

| # | Row | Worktree / branch | Status | Evidence |
|---|-----|-------------------|--------|----------|
| 1 | Release-freeze gap: count dev and release/* heads | C:/wt/sfrz fix/release-freeze-heads | DONE | PR #462 (draft), 11bebf3; 3 new tests; ruff clean; narrow 11 passed; CI runs full suite |
| 2 | #211 image content for revit_export_image | C:/wt/s211 fix/211 | DONE | PR #463 (draft), 3e85b1d; 12 new tests; full suite 5779 passed / 0 failed; live UNVERIFIED |
| 3 | #199 BCF 3.0 REST topics (plan-gated writes) | C:/wt/s199 fix/199 | DONE | PR #465 (draft), 125f12e; 29 new tests; full suite 5787 passed / 0 failed; rebase + recount to 330 after 1.6.3 |
| 4 | #204 opt-in localhost Streamable HTTP | C:/wt/s204 fix/204 | DONE | PR #466 (draft), f87d89d; 62 new tests; my full run 5829 passed / 0 failed; ruff clean |
| 5 | #239 test setup speed (stacked on fix/210) | C:/wt/s239 fix/239 | DONE | PR #467 (draft), 6165507; -n 4 wall 291 s -> 198-231 s; wheel setup 29-44 s (build itself, >2 s target not met); 2 full runs 5837 passed / 0 failed; browser saving UNVERIFIED |
| 6 | AUDIT: security-reviewer on #204, #199; code review on rows 1, 2, 5 | - | DONE | docs/plans/sprint-1-6-4-AUDIT.md: rows 1-4 0 high / 0 medium (1 medium fixed 439122f); row 5 reviewed by me (12-line test-config diff, no findings) |
| 7 | Land rows 1-5 after 1.6.3, recount tools | C:/wt/dev | DONE | #462 91bfa07, #463 1e528d9, #465 ece95ac (tools 330); #466 and #467 kept open by owner choice as help-wanted PRs (real asks: HTTP-only client + Linux; Chromium timings) |
| 8 | OWNER: merge #459 (merge commit) + tag v1.6.2; tag v1.6.1 on 48df961 | - | BLOCKED | Owner: merge #459 and push tags v1.6.1 (48df961) and v1.6.2? |
| 9 | OWNER: close #201? decide #178 (narrowing / env flag / #369 tiers) and #142 (server guard / leave)? | - | BLOCKED | Owner decisions |
| 10 | OWNER: run docs/live-verification-kit.md in Revit 2026 | - | BLOCKED | Owner runs the kit; I collect evidence with run.py --kit |
| 11 | OWNER: version scheme (docs/plans/2026-11-27-version-scheme.md): next release 1.7.0 or 1.6.4? one release per sprint? CI tagging? | - | BLOCKED | Owner decision |
