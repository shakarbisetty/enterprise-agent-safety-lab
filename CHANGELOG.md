# Changelog

## V4 — Adversarial approval and allowlist verification

- Added an adversarial test proving that an action which was approved but has since expired cannot execute.
- Added adversarial tests proving that explicitly empty target and operation allowlists deny all proposals.
- Expanded the automated suite from 18 workflow tests to 21 tests (18 workflow + 3 adversarial).
- Recorded the V4 branch evidence and distinguished the V4 branch from the earlier 18-test `main` baseline in the supplied repository snapshot.
- Updated repository documentation to distinguish implemented controls, test evidence, residual limitations and proposed research work.

## Version 2.0.0 — Runtime enforcement increment

- Added deterministic target and operation allowlist policy.
- Added strict JSON validation, canonicalisation and detached action snapshots.
- Bound recorded human approval to the exact action digest.
- Rechecked approval state, expiry, policy and action integrity at the execution boundary.
- Centralised execution through a single runtime gate.
- Added an atomic process-local execution claim before executor invocation.
- Added terminal failure state and conservative no-auto-retry behaviour.
- Added hash-linked in-memory audit events and associated verification tests.
- Expanded automated tests from the original 9-test baseline to 18 workflow tests.
- Added the Version 2 implementation plan and updated control mapping, threat model and research protocol.

## Version 1.0.0

- Initial synthetic approval-gated workflow, browser demonstration interface and baseline test suite.

## Changelog conventions

- Record implemented changes separately from planned work.
- Do not describe passing unit tests as benchmark results, security certification or proof of real-world safety.
- Add a dated or versioned entry when a future implementation increment is merged.
