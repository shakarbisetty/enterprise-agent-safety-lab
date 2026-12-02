# Changelog

## Version 2.0.0 — Runtime enforcement increment

- Added deterministic target and operation allowlist policy.
- Added strict JSON canonicalisation and detached action snapshots.
- Bound the recorded human approval to the exact action digest.
- Rechecked policy and action integrity at the execution boundary.
- Centralised execution through a single runtime gate.
- Added atomic single-process execution claim before executor invocation.
- Added terminal failure state and conservative no-auto-retry behaviour.
- Expanded automated safety tests from 9 to 18.
- Added Version 2 implementation plan and updated control mapping, threat model and research protocol.

## Version 1.0.0

- Initial synthetic approval-gated workflow, browser interface and baseline test suite.
