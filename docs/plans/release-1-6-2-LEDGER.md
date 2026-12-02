# Release 1.6.2 ledger

Plan: docs/plans/2026-11-27-release-1-6-2.md

| # | Row | Status | Evidence |
|---|---|---|---|
| 1 | #398 wheel test race | SKIPPED | claimed by contributor; PR #428 closed unmerged |
| 2 | #186 CSV to draft plan | DONE | PR (gh); 15 new tests; full 5459 passed |
| 3 | #175 classification rule packs | DONE | PR #429; 11 new tests; full suite 5454 passed |
| 4 | #242 sleeps to events | DONE | PR (see gh); 75 passed x3; full 5443 passed |
| 5 | #193 URL elicitation to panel | TODO |  |
| 6 | #176 IFC GlobalId diff | TODO |  |
| 7 | #202 sandbox to client roots | TODO |  |
| 8 | #189 Power BI template | TODO |  |
| 9 | #205 localized tool descriptions | TODO |  |
| 10 | #142 server-side guard for missing view records | BLOCKED-OWNER | assigned to owner: build the server-side guard now, or leave #142 to you? |
| 11 | #187 QA findings to fix plan | TODO |  |
| 12 | #184 agent eval set | TODO |  |
| 13 | #235 subprocess coverage | TODO |  |
| 14 | Release 1.6.2 PR dev->main (no merge, no tag) | TODO |  |
| 15 | AUDIT code-review + security-reviewer | TODO |  |
| G1 | Gate: owner merges #427 before any dev merge | BLOCKED-OWNER | Merge #427 (dev->main 1.6.1 follow-up) and tag v1.6.1? |
| O1 | #178 runtime profile switch | BLOCKED-OWNER | Allow only narrowing at runtime, an opt-in env flag, or wait for #369 tiers? |
| O2 | #363 / PR #369 review | BLOCKED-OWNER | Review and merge PR #369 (has conflicts with dev)? |
| O3 | Live-Revit checks #142 add-in, #218, #147-#150, #293, #281, #280, #371, #372, #367, #397, #211, #190 | BLOCKED-OWNER | Run the live checks in Revit 2026 when available? |
| O4 | PyPI publish | BLOCKED-OWNER | Add the PyPI pending publisher, then re-run publish-pypi.yml? |
| A1 | Audit lows: refuse UNC roots, roots fetch generation counter, reject non-finite CSV floats | DOING | security review 0 high / 0 medium / 6 low |
| A2 | Audit low deferred: route qaqc_checker, bcf_exchange, ifc_diff, recipe_runner, naming_checker paths through assert_in_workspace so roots narrowing applies | DOING | agent running |
| A3 | Code review fixes: roots fetch failure cache, panel-link elicitation non-blocking, ifc_diff entity hashing, strict Boolean cast, csv.Error + blocked cap | DONE | PR #446; full 5683 passed |
