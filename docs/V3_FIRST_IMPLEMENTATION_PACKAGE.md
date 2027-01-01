# WP-V3-01 — local evidence-linked assessment flow

**Status:** PASS — all mandatory WP-V3-01 criteria V3-R01 through V3-R06 are recorded as satisfied in reports/latest_task_report.md, based on the prior automated/API/configuration evidence and owner-reported manual browser observations. This document defines scope and criteria, not scientific or clinical validation.

## Objective

Make the existing evidence, claim, and assessment workflow usable end to end for local non-clinical demonstration while preserving explicit provenance, uncertainty, conflicts, and the distinction between a recorded assessment and validated scientific truth.

## Scope

1. Keep domain records and workflow rules as the source of assessment semantics. Add a local transport boundary for the existing API adapter with schema validation and consistent error responses. Bind to local loopback only by default; no public endpoint or external actions.
2. Connect a small frontend flow to register evidence, create a claim, and record/view an assessment. Display source links, uncertainty and conflict rationale. Label all outputs as non-clinical and unvalidated for real-world decisions.
3. Use temporary per-request memory with prominent UI and API labeling. No persistence is claimed.
4. Add the minimum security/data controls for the chosen local boundary: reject malformed payloads, prevent unintended remote exposure, document data storage location and deletion behavior, and exclude identifiable patient data.

## Acceptance criteria

- V3-R01: Evidence input requires valid source URI, retrieval time and source title; records expose the provenance and reject malformed fields.
- V3-R02: Claims can link only registered evidence; assessments can assess only claim-linked evidence; uncertainty and contradictory evidence remain visible. Existing negative tests continue to pass.
- V3-R03: UI presents the complete local flow and labels recorded conclusions as non-clinical/unvalidated, with evidence and uncertainty visible. No automatic clinical recommendation is presented.
- V3-R04: Transport tests cover valid request/response, malformed payloads and error status; the service listens only on loopback in default configuration.
- V3-R05: The chosen storage behavior is demonstrated by a restart test or explicit temporary-state UI/API label. The user can tell whether records persist.
- V3-R06: Backend tests, frontend typecheck/build, and a local workflow integration check pass with commands and exit codes recorded. A failed check blocks package acceptance.

## Out of scope

General autonomous orchestration; external model/tool calls; real patient data; diagnosis, treatment or drug recommendations; regulated or production operation; public deployment; project-wide D02/D03/D04 implementation; formal V.2 gate closure.

## Dependencies and risks

Use the six V.3 requirements in `evidence/subplan_a/v3_working_baseline/requirements_architecture_v3_working.csv` and the working baseline in `docs/V3_WORKING_BASELINE.md`. The present frontend is disconnected and the repository adapter is in memory, so both integration and data persistence/labeling require explicit implementation choices. Use synthetic demonstration material; any external legal or permitted-use decisions remain the owner's responsibility and are not system checks or workflows.
