# GitHub best-practice plan (2026-11-27)

## Goal
Close the highest-risk gaps in the repo's GitHub setup with changes that are tested or verified by a command,
without adding steps that block a single maintainer or agent PRs. Gap analysis: opus-advisor, ranked by risk removed.

## Files
.github/rulesets/*.json (new protect-tags.json), .github/workflows/{release,publish-pypi,scorecard,ci,claim}.yml,
.github/CODEOWNERS, CONTRIBUTING.md, AGENTS.md, docs/release-checklist.md,
packages/mcp-server-revit/tests/test_rulesets_live.py (new, opt-in), changes/*.md fragments.

## Steps (ledger rows)
1. Tag ruleset for refs/tags/v*: only admins create, update or delete release tags. API + committed JSON.
2. pypi environment: deployment refs limited to v* tags; owner as required reviewer. API.
3. Ruleset drift: export live rulesets to .github/rulesets/*.json; opt-in pytest (skips without GH_TOKEN) compares
   live vs files; run it from the nightly/scorecard workflow, not PR CI.
4. Release race: `concurrency` on release.yml; `release-freeze` check that fails PRs into dev while a dev->main PR is
   open (required check on dev). Replaces the local-only helper guard.
5. zizmor workflow linter in CI next to actionlint, pinned; fix what it reports.
6. Land changelog fragments and count sync (#443).
7. Settings: auto-merge on, allow_update_branch on. API.
8. Secret scanning: non-provider patterns and validity checks on. API.
9. harden-runner (audit mode) on release.yml and publish-pypi.yml, SHA-pinned.
10. /claim comment workflow: assigns the commenter and adds `claimed` (issues: write only); CONTRIBUTING line.
11. CODEOWNERS: explicit entries for .github/, security/, scripts/ (main keeps 1 approval and admin bypass).
12. Scorecard workflow reads rulesets with SCORECARD_TOKEN (missed #442).
13. AUDIT: security-reviewer on the workflow diffs; zizmor and actionlint clean; ruleset test passes live.

## Not adopted (would block a single maintainer)
Required signed commits (breaks API and agent commits), required approvals on dev, removing the main bypass.

## Verify
actionlint and zizmor pass in CI; `gh api` reads back each setting; ruleset test passes with GH_TOKEN;
a PR into dev while a release PR is open shows release-freeze failing; full pytest suite passes.

## Owner only (BLOCKED rows)
bestpractices.dev registration (#44), approving the pypi environment reviewer step at release time, tags v1.6.1/v1.6.2.

## Risks
A wrong tag or environment rule can block a real release: test with a throwaway tag `v0.0.0-rulecheck` and delete it.
release-freeze must not block the release PR itself or Dependabot security PRs into main.
