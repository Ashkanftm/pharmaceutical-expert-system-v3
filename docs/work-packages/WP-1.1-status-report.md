# WP-1.1 — Define Intended Use: status report

> **Current scope correction — 2026-12-30:** The non-clinical / no-patient-data / no-clinical-recommendation boundary described in the historical evidence below is superseded in part by owner decision `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` (2026-12-21). V3's authorized intended scope now includes real pharmaceutical and clinical decision-support workflows, patient-specific analysis, and advisory recommendations for qualified healthcare professionals. This is an intended-scope decision, not a readiness or release claim: real patient-data processing and clinical recommendation execution remain disabled until applicable security, privacy, authorization, storage, audit, retention, provenance, uncertainty, professional-review, and recovery safeguards are implemented and verified. Synthetic data remains mandatory for development, demonstrations, tests, benchmarks, and other non-production evaluation. Legal, licensing, regulatory, ethical, and professional-governance determinations remain external to the software. The historical repository-evidence status below is not promoted by this correction.

**Status: OWNER-REPORTED COMPLETE; repository-evidence completion is partial.** The task owner reports WP-1.1 finished. No dedicated WP-1.1 approved output, signed decision, or acceptance record was found in the V3 repository during this review. The available repository evidence supports the working boundary below, but does not by itself prove formal approval or that all intended-use decisions/deliverables required by an authoritative WP-1.1 specification were completed.

## Evidence-supported working boundary

`docs/V3_WORKING_BASELINE.md` (2026-10-27) records V3 as greenfield, local, non-clinical educational/presentation use; excludes clinical claims, drug recommendations, and consequential pharmaceutical outputs represented as validated; directs use of synthetic or rights-cleared data and excludes identifiable patient data; and requires a separate decision before changing intended use, data sensitivity, network exposure, or security boundary. `docs/EXECUTION_PLAN.md` and `docs/V3_FIRST_IMPLEMENTATION_PACKAGE.md` repeat the local/non-clinical boundary and related exclusions. These are current V3 working-scope statements, not evidence of a separate WP-1.1 approval.

## Deliverables and review evidence

- Working scope and limits: [`../V3_WORKING_BASELINE.md`](../V3_WORKING_BASELINE.md).
- Execution boundary and phase plan: [`../EXECUTION_PLAN.md`](../EXECUTION_PLAN.md).
- First-package scope/exclusions: [`../V3_FIRST_IMPLEMENTATION_PACKAGE.md`](../V3_FIRST_IMPLEMENTATION_PACKAGE.md).
- Source/gate limitations: [`../V3_READINESS.md`](../V3_READINESS.md) and [`../../evidence/subplan_a/source_authority_and_gate_assessment.md`](../../evidence/subplan_a/source_authority_and_gate_assessment.md).
- These records were inspected for this report. No new scientific, regulatory, clinical, or user-acceptance review was performed. Existing software checks reported elsewhere do not validate intended use.

## Open issues and limits

- No authoritative WP-1.1 specification, acceptance criteria, discipline list, or dedicated intended-use approval artifact is present in the located V3 documentation/report inventory.
- Clinical/scientific validity, regulatory suitability, and external authorization are not established. GAP-07 remains open for real dataset use; no dataset-specific rights decision is evidenced here.
- Phase 1 status is unchanged; this report does not change it or infer an overall phase pass.

**Evidence basis:** repository files named above, inspected in V3 on 2026-10-27; scope wording is attributed to the files, while completion is attributed only to the owner's task report.
