# Version scheme review (2026-11-27)

## Measured
From `CHANGELOG.md` headings on origin/dev and `git tag`:

| Release | Date | Entries | New-tool lines |
|---|---|---|---|
| 1.6.3 | 2026-11-27 | 8 | 4 (3 tools, count 327) |
| 1.6.2 | 2026-11-27 | 22 | 3 |
| 1.6.1 | 2026-11-27 | 20 | 3 |
| 1.6.0 | 2026-11-26 | 116 | 4 |
| 1.5.1 | 2026-11-24 | 43 | 2 |
| 1.5.0 | 2026-11-16 | 48 | 0 |
| 1.3.0-1.4.0 | 2026-10-09 | 5 releases in one day | |

- 4 releases in the last 4 days; 3 on 2026-11-27.
- Every recent patch release (1.5.1, 1.6.1, 1.6.2, 1.6.3) added tools or features. SemVer reserves patch for fixes.
- Tags lag releases: v1.6.1, v1.6.2 and v1.6.3 are not tagged (only v1.6.0). Each release costs one release PR, one owner merge and one manual tag.
- The next release (sprint 1.6.4) adds 3 BCF tools (count 330), an HTTP transport and `return_image`: a minor change by SemVer.

## Problem
The patch digit no longer means "fixes only", so users and MCP registries cannot tell a risky upgrade from a safe one. Releasing several times a day multiplies owner steps (merge, tag) and the tags fall behind.

## Recommendation
1. Follow SemVer as written: new tools, new options or new transports bump the minor version; patch is for fixes only. The next release is 1.7.0, not 1.6.4.
2. One release per sprint (release train): merge PRs into dev continuously, cut one release PR dev -> main at the end of a sprint. Hotfix patch releases only for a security or broken-install fix.
3. Tag from CI: a workflow on a merged release PR into main creates the `vX.Y.Z` tag from `VERSION` (signed by the GitHub token, protected by `protect-tags.json`). The owner still approves by merging; the tag no longer lags.
4. Keep `scripts/changelog.py` fragments; add an optional `type:` (feature/fix) line so `changelog.py build` can refuse a patch version when a fragment is a feature.

Items 1-3 are owner decisions. Item 4 is a small script change once item 1 is agreed.
