# Document Change Record — PA-FU-03 Catalog Content Comparison

Record ID: DCR-PA-FU-008  
Version: 1.0  
Date: 2026-10-24  
Type: Controlled documentary comparison and evidence update  
Status: EXECUTED / DOCUMENTARILY VERIFIED / COMPLETE FOR REQUESTED SCOPE  
Predecessor: DCR-PA-FU-007; prior PA-FU-03 comparison v1.2 and related records are preserved  
Authority: Current owner instruction limiting agreement to Catalog context only, with prior explicit delegation for PA-FU documentary records  
Scope: PA-FU-03 only

## Objective

Identify the Catalog context source established by governing PA-FU records, compare its actual contents with the newest accessible Catalog content, record concrete content and structure findings, and distinguish those findings from package approval/status metadata. Do not treat context agreement as version or approval acceptance.

## Source identity and findings

Governing PA-FU records identify Document 03, Project Catalog — Version 2 (Reconciled Merge), v1.0, in the v2.2 Corrected Review source package as the intended context. The exact source package is 507,602 bytes, SHA-256 cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46. Its Catalog member is 78,508 bytes, SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b.

The newest accessible Catalog content is the same v1.0 member in the selected derived owner-approved v2.2 package, 509,997 bytes, SHA-256 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72. The Catalog member remains 78,508 bytes with SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b. Six workspace copies were found across package members and the standalone owner-source file. All have the same Catalog hash. A second derived v2.2 archive (508,950 bytes; SHA-256 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8) also contains this same Catalog member; current PA-00A CON-01 / PA-00A-DEC-01 selects 584dc7... and marks 090b09... non-controlling because its exact-output sidecar binding was not located. Actual DOCX XML was read; the file contains 909 paragraphs and 17 OOXML parts.

Verified content differences between the identified and newest Catalog: no additions, removals, rewrites, structural changes, or Catalog version change. The later package's README and version/source-authority registers change package-level approval/status wording from proposed to owner-approved; those register entries and exact hashes are recorded in PA-FU-03 comparison v1.3. The Catalog DOCX's own status text did not change.

The Catalog DOCX states that v1.0 is an owner-approved canonical baseline under v2.0 and describes v0.9 as an approved predecessor; another retained passage calls v0.9 the current/main source. The corrected-review package labels v2.2 proposed, and its Document 03 version row says owner-approved under predecessor v2.0. The derived package labels v2.2 owner-approved, retains the v2.0 predecessor basis in the Document 03 row, and its source-authority register calls the Catalog approved in the owner-approved v2.2 package. These are recorded metadata differences/statements, not adjudicated Catalog approval conclusions.

No v0.8/v0.9 Catalog file or package member was located in the bounded workspace/library scan. The v1.0 DOCX claim of content identity to v0.9 cannot be independently verified without those bytes. No historical content diff, semantic-equivalence conclusion, or downstream-traceability claim is made.

Current 00_GOVERNANCE/PA-00A_authority_version_register.csv (through AUTH-80; SHA-256 f4563b0b930f394ced8f3eb71c1a971e0ba37081c9e3649113ed83af2e8c8743) AUTH-01 and current 03_RISK_AND_DEPENDENCIES/PA-00A_conflict_gap_register.csv (SHA-256 6183c70a946c3946d51f6d5b08c8db3b47e03e84855e28c3bc3a1b217cecf5ea) CON-02 record a scoped owner designation of the exact cb639... source package as authoritative/approved while preserving its embedded proposed labels. The current instruction limits agreement to Catalog context and does not extend that package-identity disposition into Catalog version/status approval.

## Controlled changes

1. Issued PA-FU-03_catalog_version_comparison_v1.3.md, superseding v1.2 and retaining prior reports.
2. Issued current PA-FU resolution/evidence record v1.4 and resolution report v1.4 with the PA-FU-03 findings and scope disposition. Other workstream decisions are unchanged.
3. Issued PA-FU owner-decision release index v1.5 and release manifest v1.3, binding current PA-FU records by path, version, size, and SHA-256.
4. Appended this DCR to the execution ledger and updated the PA-FU-03 evidence row in the conflict/gap register.
5. Archived the pre-change current task report, canonical workspace manifest v1.6, authority/version register, and conflict/gap register under 08_ARCHIVE/pre_PA-FU-03_comparison_2026-10-24/ before updating mutable controls.
6. Updated the authority/version register and canonical workspace artifact manifest. The prior manifest self-row remains excluded from its own hash calculation.

## Decision and boundaries

PA-FU-03 is complete for the requested context-only available-content comparison. The source Catalog and newest available content are identical v1.0 bytes. Package-level approval/status metadata differs and is disclosed. The user's context-only agreement does not select or approve a Catalog version/status; no such acceptance is made here. Historical v0.9 comparison remains unavailable and is not a blocker for the bounded context-only task.

No PA-FU-04 or version-control requirement content was changed. No application implementation, test, scientific validation, repository migration, gate action, or external action was performed. ECR is not applicable: no code, executable configuration, schema, deployment, or operational control changed.

## Verification

Documentary checks re-read the governing PA-FU records; enumerated workspace DOCX files and DOCX package members; extracted the actual Catalog word/document.xml; recomputed Catalog member and package hashes; compared all identified Catalog copies; inspected source and derived package README/version/source-authority/approval records; and verified the PA-FU release and canonical workspace manifest entries after final regeneration. Application tests: none, as expressly excluded.