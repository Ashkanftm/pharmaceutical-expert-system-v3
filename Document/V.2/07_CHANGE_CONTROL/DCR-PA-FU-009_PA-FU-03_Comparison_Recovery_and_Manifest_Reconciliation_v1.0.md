# Document Change Record — PA-FU-03 Comparison Recovery

Record ID: DCR-PA-FU-009
Version: 1.0
Date: 2026-10-24
Type: Controlled documentary comparison correction and integrity recovery
Status: EXECUTED / VERIFIED / COMPLETE FOR PA-FU-03 CONTEXT-ONLY SCOPE
Predecessor: DCR-PA-FU-008; comparison v1.3 retained; prior records unchanged
Authority: Current user instruction agrees with Catalog context only; prior documentary delegation applies
Scope: PA-FU-03 only

## Objective

Complete and verify the available-content comparison between the Catalog context identified by existing PA-FU records and the newest applicable accessible Catalog. Preserve historical uncertainty, correct inaccurate comparison metadata, and repair the affected hash bindings without changing broader PA-FU decisions or approved baselines.

## Recovery findings

The interrupted task had left PA-FU comparison v1.3 and DCR-PA-FU-008 at byte sizes/hashes different from those recorded in PA-FU release manifest v1.3 and the canonical workspace manifest. Both manifests recorded the same predecessor values below. The files were retained as found; this DCR and comparison v1.4 are controlled successors. No previous manifest or approved baseline was overwritten.

| Retained predecessor file | Bound in predecessor manifest | Bytes/hash found at recovery |
|---|---|---|
| 06_REPORTS/PA-FU-03_catalog_version_comparison_v1.3.md | 8,757 / 4e3af09e91039136945a2efdf2da731351302fff770693846ed9669c01743119 | 9,368 / db01ce6e848e64ea4e72b7bea3df1fa67cbdfdb21893a633a7876b2d50cfeca9 |
| 07_CHANGE_CONTROL/DCR-PA-FU-008_PA-FU-03_Catalog_Content_Comparison_v1.0.md | 5,713 / f37967568b26be69a7f64f939114426da078ee2307070131821e70903a13aa9f | 6,324 / 833c24e40f5d6ab6b00fda63990030a8b637a724a68187cc813aae4436798d25 |
| 07_CHANGE_CONTROL/PA-FU_resolution_and_evidence_record_v1.4.md | 6,383 / fda5805b4e603772ef68e956abcd6a81ee6fb33ead762a177d77e1f8777b4938 | 6,756 / 4a72db4b664d278858f81094a2c2850e24148ef07d822ec474771b0ef1805054 |
| 06_REPORTS/PA-FU_resolution_report_v1.4.md | 4,961 / 7d0f1f36911d295e7e02411e319fec6195bd97534e4842c78c08ac272001bf70 | 5,334 / 0376fdf0b06cc41da3d2506cacfc14053f964ee1f5de767e5646806b327489f8 |
| 05_EVIDENCE/PA-FU_owner_decision_release_v1.5.md | 1,795 / c9e17664a57ebc9b1dda5a6c75b7b30b4f5902443269598bd41f447640d93f3b | 2,085 / 83d4e3a30a2c61fe823f0d6ef011527518eb11a924ab2e828ae009ee516521cb |
| 06_REPORTS/PA-00A_execution_ledger.md | 33,394 / afc705b663409865f7c3ce9c2d739f6848ec0f24c30fe92f15f1aa8a835f84c9 | 33,942 / 347cd48731af41038a2555cf2e1a8dd821e56e7db77ba02be2e54d4e5aa43b0b |
| reports/latest_task_report.md | 8,183 / b21bf8dc4307556930fbd0aed57ff3656c94670ff00146e042d3781960908621 | 8,342 / 34a4d9bf21d20d05c84e5532745e8f5547340f6f545bbf882fb42a1385415767 |

These seven hash/size mismatches were present in both predecessor manifests. The canonical manifest v1.7 and prior task report were copied to 08_ARCHIVE/pre_PA-FU-03_recovery_2026-10-24 before the current task report and manifest were updated. PA-FU release manifest v1.3 remains unchanged. Its v1.4 successor records the recovered-as-found predecessor bytes, the verified successors, and the final current ledger/report. The canonical workspace manifest was refreshed for the same files and new controlled records.

## Context source and comparison

The existing PA-FU records identify Document 03, Project Catalog — Version 2 (Reconciled Merge), v1.0, member release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx in 01_SOURCE_BASELINE/source_packages/Master_Project_Documentation_Package_v2.2_CORRECTED_REVIEW.zip as the intended context. The package is 507,602 bytes, SHA-256 cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46. The Catalog member is 78,508 bytes, SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b.

The newest applicable Catalog is the same v1.0 member in 08_ARCHIVE/derived_releases/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED.zip (509,997 bytes; SHA-256 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72). Existing PA-00A CON-01 / PA-00A-DEC-01 select this package and mark the 090b09... alternate non-controlling. The standalone owner-source copy and alternate package member also have the same Catalog size/hash.

The actual source and newest DOCX files have identical bytes and matching SHA-256. Their 17 OOXML part names and hashes match; word/document.xml contains 909 paragraphs. Additions, removals, rewrites, structural changes, and Catalog-version transition: none.

Package-level records differ. The source README says PROPOSED FOR OWNER REVIEW — NOT OWNER-APPROVED; the derived README says OWNER-APPROVED and cites APR-2026-10-23-MASTER-PACKAGE-V2.2. The Document 03 row retains v1.0 and Owner-Approved under predecessor v2.0 in both version registers, while package status changes from PROPOSED FOR OWNER REVIEW to OWNER-APPROVED. Source-authority row SA-04 says Approved Catalog in predecessor baseline in both packages and retains its semantic-equivalence qualification. The derived register adds SA-12 and the package approval-record member. The previous comparison v1.3 claim that SA-04 changed to an owner-approved v2.2 basis was not supported by the actual register row; comparison v1.4 corrects it. This records package statements without approving or inferring a Catalog version/status.

The Catalog itself says v1.0 is an owner-approved canonical baseline under package v2.0, but also retains a passage calling v0.9 the current/main source. No v0.9 bytes were located by the prior bounded workspace/library search, so its claimed content identity and historical status transition cannot be independently verified. No historical diff, semantic-equivalence, or downstream-traceability conclusion is made.

## Controlled changes

1. Issued 06_REPORTS/PA-FU-03_catalog_version_comparison_v1.4.md as the current PA-FU-03 comparison. Its byte size is 7083 and SHA-256 is 828f0f1cc4e627107a9db06f0db88027b37ad947918c320ff1c615659d1d2f0c.
2. Issued this DCR as the recovery/control record for the comparison and manifest correction.
3. Issued 05_EVIDENCE/PA-FU_owner_decision_release_v1.6.md as a PA-FU-03-only release index. It leaves broader PA-FU status and prior decisions unchanged.
4. Appended this DCR to 06_REPORTS/PA-00A_execution_ledger.md.
5. Issued PA-FU release manifest v1.4 and refreshed the canonical workspace artifact manifest. Both bind the final report/ledger and current comparison/DCR/index; the prior versioned PA-FU manifest is retained.
6. Archived exact pre-recovery copies of the canonical manifest v1.7 and prior latest task report.

## Decision and boundaries

PA-FU-03 is complete for the requested context-only comparison of the PA-FU-identified source and newest applicable available Catalog. Historical v0.9 bytes remain unavailable; this is a limitation only on historical comparison, not a blocker for the requested available-content comparison. No Catalog version, approval status, or approval condition is accepted or inferred.

This DCR does not perform PA-FU-04, version-control, or PA-FU closeout work. No application implementation, tests, scientific validation, repository migration, gate action, or external action occurred. Existing broader PA-FU resolution records were not edited under this task.

## Verification

Recomputed package and member sizes/hashes; extracted both DOCX files; compared exact Catalog bytes and all 17 OOXML part names/hashes; parsed the actual document XML and counted 909 paragraphs; inspected package README, Document 03 version-register row, source-authority SA-04/SA-12, and approval-record member. Final PA-FU and canonical manifest entries were rechecked for path existence, byte size, and SHA-256. Application tests were not run, as excluded by the user.