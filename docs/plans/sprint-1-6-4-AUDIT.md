# Sprint 1.6.4 audit (2026-11-27)

Scope: #466 (#204 HTTP transport), #465 (#199 BCF REST). Code review of #462, #463 and #239 follows.

## Round 1: security-reviewer (sonnet)
#204: 0 high, 0 medium, 4 low.
- L: session manager limits not explicit (`mcp>=1.30` range). FIXED: `max_sessions=32`, idle 1800 s, body 4 MB, test.
- L: request body has no cap before the SDK. FIXED with the explicit `max_request_body_size`; only authenticated callers reach it.
- L: `agent_bridge` passes the whole environment to agent CLIs. FIXED: `MCP_REVIT_HTTP*` is dropped, so the child MCP server uses stdio and never sees the token (the reviewer rated this low; it would also have made the child try to open the same port).
- L: duplicate Host headers resolve differently in guard and SDK; both must pass. Accepted (fails closed).

#199: 0 high, 1 medium, 5 low.
- M: `http.client.HTTPException` and `RecursionError` from a hostile server were not caught. FIXED in 439122f with tests (malformed status line, 200k nested brackets).
- L: env proxies could receive the bearer token. FIXED: `ProxyHandler({})`.
- L: `topic_guid` accepted a trailing newline. FIXED: `fullmatch`, test.
- L: socket timeout is per read, not total. Accepted (15 s per read, 5 MB cap).
- L: server-supplied topic text goes to the model as-is. Accepted: it is data from the server the owner configured, same as any import.
- L: BCF token inherited by agent CLIs. Accepted: the child MCP server needs it for BCF tools.

Result: 0 high, 0 medium open.

## Round 1: code review (sonnet) on #462 and #463
0 high, 0 medium, 5 low.
- L (#462): no `pipefail`, so a jq error let the freeze pass. FIXED in 3fca495 (`set -o pipefail`, test).
- L (#462): `--limit 100` could miss a release PR. FIXED in 3fca495 (limit 500, fail if the list is full).
- L (#463): `workspace_monitor` None gives an "outside the workspace" note. Accepted (fails closed; not reachable after startup).
- L (#463): a string "true" for `return_image` is ignored. Accepted (schema says boolean).
- L (#463): a relative `file_path` resolves against cwd. Accepted (the add-in returns absolute paths).

Fix commits: 439122f (#465), 4afdea5 (#466), 3fca495 (#462). Code review of #239 follows when it lands.
- #467 (#239): reviewed directly (xdist groups, CI --dist loadgroup, marker registration). 0 findings.
