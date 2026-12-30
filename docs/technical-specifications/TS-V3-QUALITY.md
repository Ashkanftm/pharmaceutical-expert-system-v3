# TS-V3-QUALITY — Build, CI, Test, and Quality Toolchain

**Specification ID:** TS-V3-QUALITY
**Version:** 1.0
**Status:** COMPLETE — VERIFICATION PENDING
**Related work:** WP-2.1, WP-2.2, WP-2.3; Plan Phase 3

## Purpose and scope

Define reproducible dependency installation, formatting, lint, type checking, unit/integration/frontend tests, dependency auditing, and CI execution. This specification does not alter application runtime architecture.

## Interface and processing

Backend dependencies are locked by `backend/uv.lock`; frontend by `frontend/package-lock.json`. CI uses locked clean install. Shared validator returns nonzero on any required check failure. CI covers main, work branches, and pull requests per current workflow. Test commands and tool versions are defined in project manifests and work-package records.

## Failure, security, evidence

Dependency download/audit service failures are reported distinctly and do not silently pass. Secrets are never emitted. CI artifacts retain logs and test result summaries but no sensitive payloads. Exact lockfile/build hash and environment bind evidence.

## Acceptance and verification

Run format/lint/type/unit/integration/frontend/audit checks in clean locked environments and verify a deliberately failing check propagates nonzero. Existing evidence is in `docs/work-packages/WP-2.2-technology-stack.md` and `docs/work-packages/WP-2.3-basic-quality-checks.md`; no fresh run is claimed.
