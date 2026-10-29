# PA-FU-03 Project Catalog Context and Available-Content Comparison

Record ID: PA-FU-03-CATALOG-COMPARE-2026-10-24-01
Version: 1.4 (supersedes v1.3 for the current comparison; prior records retained)
Date: 2026-10-24
Status: COMPLETE FOR CONTEXT-ONLY AVAILABLE-CONTENT COMPARISON
Change record: DCR-PA-FU-009
Authority: User instruction agrees with Catalog context only; no Catalog version or approval status is accepted.

## Intended context source

Existing PA-FU records identify Document 03, Project Catalog — Version 2 (Reconciled Merge), v1.0, at release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx in the v2.2 Corrected Review source package as the intended context. This is supported by prior PA-FU comparison records v1.0-v1.2, DCR-PA-FU-002/-003/-005, and the owner decision record v1.1. The current user decision is context-only; it does not select or approve a Catalog version or status.

| Role | Exact file identity | Size | SHA-256 |
|---|---|---:|---|
| Identified context package | 01_SOURCE_BASELINE/source_packages/Master_Project_Documentation_Package_v2.2_CORRECTED_REVIEW.zip | 507,602 bytes | cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46 |
| Catalog member in context package | release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx | 78,508 bytes | 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b |
| Newest applicable Catalog package selected in existing PA-00A controls | 08_ARCHIVE/derived_releases/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED.zip | 509,997 bytes | 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72 |
| Catalog member in newest applicable package | release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx | 78,508 bytes | 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b |
| Alternate derived package recorded non-controlling by PA-00A | 08_ARCHIVE/derived_releases/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1).zip | 508,950 bytes | 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8 |

The alternate derived package also contains the same 78,508-byte Catalog member and SHA-256. Existing PA-00A CON-01 and PA-00A-DEC-01 select the 584dc7... package for the newest applicable comparison and mark 090b09... non-controlling because its exact-output sidecar binding was not located. This comparison follows that existing package disposition and makes no new selection.

## Actual Catalog content comparison

The source member and newest applicable member were extracted and compared. Their bytes and SHA-256 are identical. Both DOCX files contain the same 17 OOXML parts with matching part names and hashes. The word/document.xml body contains 909 paragraphs.

| Difference class | Finding between the identified source and newest applicable Catalog |
|---|---|
| Additions | None |
| Removals | None |
| Rewrites | None |
| Structural changes | None; same 17 OOXML parts, byte-identical |
| Catalog identity/version | Both are Document 03, Project Catalog — Version 2 (Reconciled Merge), v1.0; no version transition |

The actual document text identifies itself as “Document 03 | V2 Catalog v1.0 — content-identical reissue of approved v0.9.” It states that v1.0 is an “OWNER-APPROVED CANONICAL BASELINE” under package v2.0, effective 2026-10-22, and describes v0.9 as a historical approved predecessor superseded for current use. The same DOCX also retains a passage describing v0.9 as the current/main source under the latest-version rule. Those are conflicting statements inside the unchanged Catalog. They are reported as document content, not adopted or adjudicated here.

## Package-level status and structural metadata

The ZIP packages differ in package-control records, not in the Catalog DOCX.

| Control | Corrected Review source package | Newest applicable derived package |
|---|---|---|
| README_AND_PACKAGE_STATUS.txt | 1,694 bytes; SHA-256 0dc5cfe1e8e74215b98cfc2ed0143d0fdba9d8c0904caa48b5d3f4ecef1c612c; says “PROPOSED FOR OWNER REVIEW — NOT OWNER-APPROVED” | 1,655 bytes; SHA-256 ab2e491ee3418b53f5e12bd073b0d7fd26805e579565838293b3513ed5b54a9d; says “OWNER-APPROVED” and cites APR-2026-10-23-MASTER-PACKAGE-V2.2 |
| document_version_register.csv | 1,923 bytes; SHA-256 8a970ffdb6d54daf2d803527fbaa232db7a3ceaea8ea4d7f01da515a2832743b; Document 03 row says v1.0, Owner-Approved under predecessor v2.0, package status PROPOSED FOR OWNER REVIEW | 2,370 bytes; SHA-256 15bd8d988b4d7e7b47228c05976caba8a4a78200be060d979af4486ff2be5d82; Document 03 remains v1.0 and Owner-Approved under predecessor v2.0; package status is OWNER-APPROVED |
| source_authority_register.csv | 2,332 bytes; SHA-256 806163d2f12af44dc4317f147337c5c2103cb06c03806e2ad7dd44f592b6519f | 2,890 bytes; SHA-256 b92255ceecc1255d984453a5b6367768a7094f48f4bda65e7769f880faec0453 |
| SA-04 row | “Approved Catalog in predecessor baseline”; semantic equivalence not independently machine-proven in this revision | Same SA-04 wording and qualification; no SA-04 approval-basis change |
| Additional approval controls | No v2.2 approval-record member identified in the inspected package | Adds SA-12 and OWNER_APPROVAL_RECORD_APR-2026-10-23-MASTER-PACKAGE-V2.2.txt; the approval record is 1,703 bytes, SHA-256 781e2696bf46a9a4639426b23dc079653d783f9db3b0efe586e30657b219fb20, and states approval scope is the supplied v2.2 archive |

The package README and Document 03 package-status field change from proposed to owner-approved. The Document 03 version and predecessor-v2.0 document-status wording remain the same. SA-04 remains the predecessor-baseline statement in both packages; the derived source-authority register adds SA-12 for the package-level approval record. The approval/status statements are recorded exactly as written and are not adopted as a Catalog version/status decision under the user's context-only instruction.

Correction to the superseded v1.3 report: its claim that the derived package changed SA-04 to say “Approved Catalog in owner-approved v2.2 package” is not supported by the inspected source-authority register. SA-04 wording is the same in the two inspected packages. This v1.4 report corrects that statement and separates SA-12/package-level approval controls from the Catalog status.

## Historical uncertainty and disposition

Earlier PA-FU records report that the bounded workspace/library search found no v0.8 or v0.9 Catalog bytes. The v1.0 document's claim of content identity to v0.9 therefore cannot be independently checked from the available historical bytes. No v0.9-to-v1.0 additions, removals, rewrites, structural changes, approval transition, semantic-equivalence result, or downstream-traceability conclusion is made.

PA-FU-03 is complete for the requested comparison of the PA-FU-identified context source with the newest applicable accessible Catalog. No blocker prevents that available-content comparison. The missing v0.9 artifact is a precise limitation on historical comparison only. No Catalog version, approval status, or approval condition is inferred or approved.