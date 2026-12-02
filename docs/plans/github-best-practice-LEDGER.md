# GitHub best-practice ledger

Plan: docs/plans/2026-11-27-github-best-practice.md

| # | Row | Status | Evidence |
|---|---|---|---|
| 1 | Tag ruleset refs/tags/v* (API + JSON) | DONE | PR (hardening) f922f12 |
| 2 | pypi environment: v* tags only, owner reviewer (API) | DONE | gh api: required_reviewers,branch_policy; policy v* tag |
| 3 | Ruleset drift: export + opt-in live test | DONE | PR (hardening) f922f12 |
| 4 | Release race: release.yml concurrency + release-freeze check | DONE | PR (hardening) f922f12 |
| 5 | zizmor in CI | DONE | PR (hardening) f922f12 |
| 6 | Changelog fragments #443 landed | TODO | |
| 7 | auto-merge + allow_update_branch on (API) | DONE | gh api: auto=true upd=true |
| 8 | Secret scanning non-provider + validity on (API) | BLOCKED-OWNER | API left both disabled (likely needs Advanced Security); enable in Settings if offered? |
| 9 | harden-runner audit on release + publish-pypi | DONE | PR (hardening) f922f12 |
| 10 | /claim workflow + CONTRIBUTING | DONE | PR (hardening) f922f12 |
| 11 | CODEOWNERS for .github/ security/ scripts/ | DONE | PR (hardening) f922f12 |
| 12 | Scorecard repo_token SCORECARD_TOKEN | DONE | PR (hardening) f922f12 |
| 13 | AUDIT security-reviewer + zizmor/actionlint + live ruleset test | DONE | security review 0 high, 2 medium fixed (pin+sha, environments), lows fixed; zizmor+actionlint clean; live ruleset test 2 passed |
| O1 | bestpractices.dev registration (#44) | BLOCKED-OWNER | Register at bestpractices.dev and send the project id? |
| O2 | Tags v1.6.1 and v1.6.2 | BLOCKED-OWNER | Tag v1.6.1 on main 48df961 now? |
