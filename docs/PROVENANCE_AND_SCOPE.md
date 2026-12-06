# Provenance and Scope

## Purpose

This document defines what the Enterprise Agent Safety Lab is, what repository evidence can substantiate, and which claims are outside the demonstrator's scope.

## Project and source boundary

This repository contains a standalone synthetic demonstrator. It is not derived from employer/client source code and contains no employer/client credentials, screenshots, identifiers, records or data. The example workflow is a generic mock change-management process.

The repository contains no SAP, ServiceNow, MuleSoft, GitHub or other external-system connector. The synthetic executor does not perform real external side effects. Names, records, action payloads and adapters are illustrative.

Before publishing descriptions of professional experience, the maintainer must independently review applicable employment agreements, intellectual-property rules, confidentiality obligations and open-source policies. Do not add employer/client artifacts to this repository.

## Repository snapshot and verification context

The supplied V4 repository snapshot identifies:

- Branch: `v4/adversarial-test-suite`
- Commit: `dab7c996feb8163c217f45cfd225befc116a5b9d` (`dab7c99`)
- Test suite: 21 tests (18 workflow tests and 3 adversarial tests)
- Test commands: `python -m pytest -v` and `python -m unittest discover -s tests -v`

The supplied Git snapshot shows `main` at the earlier 18-test baseline, while the V4 branch contains the three additional adversarial tests. These branch references describe the supplied snapshot; check the live remote before making claims about any later commits or merges.

## What the repository can substantiate

Source code and tests can substantiate the following implementation claims:

- Deterministic target and operation allowlist checks.
- JSON-compatible action validation, canonicalisation and detached snapshots.
- Proposal action digest and approved action digest comparison.
- Rechecking approval status, expiry, policy and action integrity at execution time.
- A process-local lock and execution claim in the single-process workflow.
- Terminal failure state without automatic retry after executor exceptions.
- Hash-linked in-memory event records and local chain verification.
- Three V4 adversarial cases: approved-but-expired action, empty target allowlist and empty operation allowlist.

## What the repository does not substantiate

The repository does not demonstrate or prove:

- Production authentication, identity assurance or enterprise authorisation.
- Durable or distributed state, distributed locking, or exactly-once downstream effects.
- Cryptographically signed approval receipts or tamper-proof audit storage.
- Real enterprise integration, deployment, client acceptance or operational outcomes.
- Model-calibrated uncertainty, model deferral behaviour or comparative model performance.
- A logistics dispatch environment, 80+ labelled trajectories, or an annotation dataset.
- Repository visibility enforcement, private-to-public transfer prevention, data classification, or multi-step information-flow enforcement.
- A statistically validated benchmark, independent security certification, formal verification or comprehensive security assurance.

These may be future research or engineering directions, but must not be represented as current capabilities.

## Test evidence boundary

The 21 tests are deterministic software verification checks for specific code paths. They show that the included assertions pass in the tested local environment. They do not establish general safety, coverage of all attack classes, statistical significance, external validity or a measured reduction in real-world risk.

## Safe public description

A suitable concise description is:

> A standalone Python research demonstrator exploring approval-bound action integrity, deterministic allowlists and runtime-gated execution in a synthetic agent workflow. The current V4 suite contains 21 automated tests. It is not a production security system or a model-evaluation benchmark.
