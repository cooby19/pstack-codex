# Validation / 驗收結果
2026-12-29，隔離 Linux fixture；Python 3.12.16、Node 24.24.0、Git 2.56.1、Codex CLI 0.172.0-alpha.2。

## Pass
- Python integration unit suite: 15/15 tests; preview zero writes, idempotence, unrelated config preserve, conflicts, drift, invalid override, hook direct command denials, no-contract Stop, evidence invalidation, bounded retry, DAG/leases, event dedup/lock, human contract no noninteractive self-approval, worktree audit, plan validation/negative cycle, index deletion and count, optional Benny manual intake.
- Four upstream statechart isolated TLA+ value grammar/label/equality unit tests: 4/4.
- Python source compilation successful.
- Isolated installed artifact verified; no existing user configuration touched.
- check-plan example accepted, dependency cycle rejected.

## Not fully verified / release gates
- Live Codex hook discovery, trust, agent invocation, real 4-concurrent/no-recursive enforcement, model entitlement, and real PR shipping: native debug attempt failed because environment's bwrap network namespace could not initialize. --strict-config is unsupported on debug command in available CLI. Static TOML and JSON validation plus direct hook protocol tests are not a substitute.
- Bun absent. watch-pr source + original lock/tests included, but neither dependency installation nor Bun/gh external tests were run. Node check-plan migrated; original checker and tests preserved.
- Complete upstream statechart corpus (376 test subtree blobs) not included; core scripts and selected original tests included. Java available, TLC version/runtime and full corpus not verified. Optional statechart requires its dependencies, user approval, and upstream fixtures for full suite. To obtain fixtures, use the original fixed commit with GitHub and copy the original statechart test corpus under the statechart scripts/test directory; do not use an unpinned source. No automatic downloads.
- Native Scheduled, GitHub Issues events, Slack/Linear service integration, videos, and long-running multiagent delivery were not exercised. Optional adapters are documentation/prompt contracts, not a turnkey external integration.
- Hooks are defense-in-depth, only tested known direct commands; cannot replace native permissions or prohibit every arbitrary shell/MCP path. Contract is a cooperative local policy and not protection against hostile local code. A project-level installation is supplied; global installation and Windows not tested.
- All runtime tests use temporary fixture projects, no user worktree or GitHub writes.
