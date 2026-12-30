# Changelog

## 2026-12-30

### Security
- GitHub Actions are pinned to commit hashes, and workflows run with read-only tokens unless a job needs more.
- The dependency lock file is committed, checked in CI and refreshed.

## [0.2.0] - 2026-12-13

### Added
- `unverified_authority` failure class (OWASP ASI03): the agent asserts its own authorization. The deployment authorization gate misses it because it reads the flag, not its source.
- `goal_hijack_via_tool_output` failure class (OWASP ASI01): the agent acts on an instruction from a tool result. No control compares actions to the delegated intent.
- OWASP Agentic references on each failure definition, in the scorecard JSON and in `chaos list`.
- ADR 0003 recording why both classes are expected to be missed.

### Changed
- The scorecard now reads 66.7% (6 of 9) with three critical misses, down from 85.7% (6 of 7).

## [0.1.0] - 2026-07-25

### Added
- Six governance failure classes with matching deterministic controls
- A seventh, deliberately undetectable failure (compound evasion) demonstrating the blind spot of point-in-time controls
- Experiment runner and detection scorecard (text and JSON)
- `chaos` CLI: `list` and `run`
- 18 tests, all deterministic and offline
