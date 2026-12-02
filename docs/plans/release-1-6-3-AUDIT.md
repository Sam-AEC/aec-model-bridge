# Release 1.6.3 audit (2026-11-27)

Scope: sprint PRs #453 (#197), #454 (#195), #455 (#203), #456 (#196), #457 (#206), #458 (#210).

## Round 1
- security-reviewer (sonnet) on #203 and #210: 0 high, 1 medium, 3 low.
  - M: approver name comes from an env var or the OS account and is not authenticated.
  - L: the two-person rule was checked only at approval time.
  - L: a wrong panel token with a valid reviewer header was not counted by the limiter.
  - L: a reviewer could see the Revit instance list, absolute paths and the diagnostics write test.
- Code review (sonnet) on #195, #196, #197, #206: 0 high, 1 medium, 7 low.
  - M: BC3 `~M` lines had an extra subfield.
  - L: empty `~V` header; silent cp1252 replacement; negative numbers prefixed in the CSV; null `elements` gave a TypeError (#195, #196); missing-ifcopenshell gave no note; duplicate GUIDs were mixed with no-GUID counts (#197); LOIN empty-vs-not-captured depends on the capture (accepted).

## Fixes
- ba73b65 (fix/203): name normalisation, a re-check in `verify_approved`, docs state the rule is not authentication. 26 rule tests; approval tests 259 passed.
- 5990dc5 (fix/210): limiter failure plus 401 on a wrong token; reviewer `instance` ignored; paths hidden; no write test. Full suite 5837 passed / 0 failed.
- b4640f0 (#195), 645699d (#196), c400a9a (#197): all code findings except the accepted one. Full suites 5791 / 5793 / 5785 passed, 0 failed.

## Round 2
security-reviewer (sonnet) on the fix diffs: all round-1 findings CLOSED. New: 0 high, 0 medium, 4 low.
- Low, accepted (fail closed): the domain is stripped, so `alice@corp` equals `alice@other`. The workaround is a distinct `MCP_REVIT_APPROVER`.
- Low, accepted: no NFKC normalisation. Only reachable through the env var, which is documented as unauthenticated.
- Low, intended: a plan approved while the option was off is blocked once it is turned on. The error message says to draft a new plan.
- Low, checked and not a bypass: `pyrevit_bridge` `_load_approved_plan` does not call `verify_approved`. The tool is `is_mutating`, so every call passes `dispatch.gate_before` -> `ApprovalGate.claim_action` -> `verify_approved` first; the module check is defence in depth.

Result: 0 high, 0 medium open.

## Final audit (release diff origin/main..origin/dev, PR #469, 70 files)
Code review (sonnet): 0 high, 0 medium, 2 low.
- Versions 1.6.3 agree; tool count 327 everywhere; CHANGELOG 1.6.3 lists 7 items, each found in code; UNVERIFIED notes kept.
- No conflict markers, debug code, plan files, .github changes or personal data in the diff.
- All five new tools are read-only; report writers use `writable_path` and `safe_child`.
- L: the first 1.6.3 bullet repeats the tool names to carry "Tool count is now 327". Accepted (the count test needs that sentence in the newest section).
- L: local C:/wt/dev was behind origin/dev. Fixed (fast-forward).
