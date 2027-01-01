# Molecule to Market V2 project records

Purpose: index the PA-00A baseline workspace and current governance disposition.
Version: index updated 2026-10-23. Current integrity values are in `05_EVIDENCE/PA-00A_artifact_manifest.csv`; the manifest self-hash is recorded in the execution ledger.

## Current disposition

PA-00A is **CLOSED / ACCEPTED for source identity, archive disposition, and controlled documentation-baseline reconciliation only**. This does not establish implementation readiness or that any gate passed. Implementation readiness is **NOT ESTABLISHED**: system/project S0-G0/G0 execution evidence, technical defaults, and downstream traceability remain open.

Roadmap v1.6 is owner-approved for the exact document-baseline scope only (SHA-256 `267af6a15b78f5c4a258cb7405bb373ce91a5ef54227a020f7ef245909e1cf0f`), as recorded in `00_GOVERNANCE/source_controls/Roadmap_v1.6_Exact_Baseline_Approval_Record_v1.0.md`. Approval does not imply implementation, verification, validation, regulatory compliance, feature acceptance, or release authorization. The effective delegated gate decision is `00_GOVERNANCE/roadmap/Gate_Definition_and_Ordering_Decision_Record_GDODR-2026-10-23_v1.0.md`. Canonical order: **S0-G0 → G0 → G1 → G2 → G3 → G4 → G5 → G6 → G7 → G8 → G9 → G10**. S0-G0 is a system-level readiness gate before project G0; G8 expansion and G9 final operational release are distinct.

Roadmap v1.7 at `00_GOVERNANCE/roadmap/DOC-05_Project_Roadmap_v1.7_PROPOSED.docx` is **PROPOSED**, pending separate exact-version approval. v1.6 remains the approved document baseline until that occurs. DCR-PA-00A-002 records the document-only change; no engineering ECR or application tests apply because no code changed.

## Records

- Approval: `00_GOVERNANCE/source_controls/Roadmap_v1.6_Exact_Baseline_Approval_Record_v1.0.md`
- Gate decision: `00_GOVERNANCE/roadmap/Gate_Definition_and_Ordering_Decision_Record_GDODR-2026-10-23_v1.0.md`
- PA-00A closure: `00_GOVERNANCE/PA-00A_Closure_and_Acceptance_Record_v1.0.md`
- Current reconciliation report: `06_REPORTS/PA-00A_baseline_reconciliation_report_v1.1.md`; prior v1.0 preserved
- Change records: `07_CHANGE_CONTROL/DCR-PA-00A-001_Roadmap_v1.6_Proposal_v1.0.md` (historical) and `07_CHANGE_CONTROL/DCR-PA-00A-002_Roadmap_v1.7_Gate_Governance_Consolidation_v1.0.md`
- Execution ledger: `06_REPORTS/PA-00A_execution_ledger.md`
- Manifest: `05_EVIDENCE/PA-00A_artifact_manifest.csv`
- Current AI report: `reports/latest_task_report.md`

Folders: 00_GOVERNANCE (controls); 01_SOURCE_BASELINE (source archives); 02_TRACEABILITY; 03_RISK_AND_DEPENDENCIES; 04_WORK_PACKAGES; 05_EVIDENCE; 06_REPORTS; 07_CHANGE_CONTROL; 08_ARCHIVE; reports (required AI report).

The selected v2.2 derived archive remains SHA-256 `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72`; alternate SHA-256 `090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8` remains preserved as superseded/non-controlling. Source archive bytes and prior approval records were preserved.