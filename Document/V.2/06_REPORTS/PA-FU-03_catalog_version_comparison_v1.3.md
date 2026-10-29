# PA-FU-03 Project Catalog Context and Available-Content Comparison

Record ID: PA-FU-03-CATALOG-COMPARE-2026-10-24-01  
Version: 1.3 (supersedes v1.2; prior versions retained)  
Date: 2026-10-24  
Status: EXECUTED AND VERIFIED FOR CONTEXT-ONLY AVAILABLE-CONTENT COMPARISON  
Change record: DCR-PA-FU-008

## Scope and context-source identification

The current owner instruction agrees with the Project Catalog as context only. It does not select or approve a Catalog version and does not accept its approval/status metadata.

The governing PA-FU decision and comparison records identify the intended context as Document 03, **Project Catalog — Version 2 (Reconciled Merge), v1.0**, file release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx in the v2.2 Corrected Review source package. This identification is supported by PA-FU comparison reports v1.0-v1.2, DCR-PA-FU-002/-003/-005, and the owner decision record v1.1. The actual DOCX title and body were inspected. No distinct Catalog content/version candidate was found. A second derived package contains the same v1.0 DOCX and is explicitly non-controlling under the existing PA-00A disposition.

## Exact source identities

| Role | Source identity | Catalog file identity |
|---|---|---|
| Intended context source | 01_SOURCE_BASELINE/source_packages/Master_Project_Documentation_Package_v2.2_CORRECTED_REVIEW.zip; 507,602 bytes; SHA-256 cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46 | Member release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx; 78,508 bytes; SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b |
| Newest accessible Catalog content | 08_ARCHIVE/derived_releases/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED.zip; 509,997 bytes; SHA-256 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72 | Member release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx; 78,508 bytes; SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b |
| Non-controlling alternate derived package | 08_ARCHIVE/derived_releases/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1).zip; 508,950 bytes; SHA-256 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8 | Member 03_Project_Catalog_v1.0_CONTENT_REISSUE.docx; 78,508 bytes; SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b |
| Standalone owner-source copy | owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx | 78,508 bytes; SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b |

There are six copies: two corrected-review ZIPs, two copies of selected archive 584dc7, one alternate archive 090b09, and one standalone DOCX. All Catalog members have identical bytes. PA-00A-DEC-01 selects 584dc7 as controlling and marks 090b09 non-controlling due to missing exact-output sidecar binding. The DOCX content was read from word/document.xml: it has 909 paragraphs and 17 OOXML package parts. Its title is “Project Catalog — Version 2 (Reconciled Merge)”; the body identifies Document 03 and v1.0.

## Content and structure findings

The intended context source and newest accessible Catalog content are the same v1.0 DOCX bytes. Consequently, the observed differences between those Catalog files are:

| Category | Verified finding |
|---|---|
| Additions | None. |
| Removals | None. |
| Rewrites | None. |
| Structural differences | None; the DOCX bytes, including all 17 OOXML parts, are identical. |
| Version identifier in the Catalog file | Both identify Document 03 / Version 2 Catalog v1.0; no Catalog-version transition is present. |
| Status text inside the Catalog DOCX | Identical in both copies. The unchanged DOCX states that v1.0 is an owner-approved canonical baseline under package v2.0 and describes v0.9 as its approved predecessor. It also contains a retained passage calling v0.9 the current/main source. These are document statements, not status determinations made by this comparison. |

The package ZIPs differ because later package-control metadata was propagated. This is not a Catalog DOCX content change.

## Approval and status metadata comparison

| Metadata source | Corrected Review source package | Newest derived owner-approved package |
|---|---|---|
| Package README/status | PROPOSED FOR OWNER REVIEW — NOT OWNER-APPROVED; README member SHA-256 0dc5cfe1e8e74215b98cfc2ed0143d0fdba9d8c0904caa48b5d3f4ecef1c612c | PACKAGE STATUS: OWNER-APPROVED, citing APR-2026-10-23-MASTER-PACKAGE-V2.2; README member SHA-256 ab2e491ee3418b53f5e12bd073b0d7fd26805e579565838293b3513ed5b54a9d |
| Document 03 version-register row | Document status Owner-Approved under predecessor v2.0; package status PROPOSED FOR OWNER REVIEW; register SHA-256 8a970ffdb6d54daf2d803527fbaa232db7a3ceaea8ea4d7f01da515a2832743b | Document status remains Owner-Approved under predecessor v2.0; package status is OWNER-APPROVED; register SHA-256 15bd8d988b4d7e7b47228c05976caba8a4a78200be060d979af4486ff2be5d82 |
| Source-authority row SA-04 | Approved Catalog in predecessor baseline; semantic equivalence not independently machine-proven; register SHA-256 806163d2f12af44dc4317f147337c5c2103cb06c03806e2ad7dd44f592b6519f | Approved Catalog in owner-approved v2.2 package; semantic equivalence not independently machine-proven; register SHA-256 b92255ceecc1255d984453a5b6367768a7094f48f4bda65e7769f880faec0453 |
| Package approval record | No v2.2 approval is stated in the corrected-review package; it labels itself proposed. | APR-2026-10-23-MASTER-PACKAGE-V2.2 records package approval; member SHA-256 781e2696bf46a9a4639426b23dc079653d783f9db3b0efe586e30657b219fb20. Its stated scope is the supplied v2.2 archive and it says Documents 01-05 retain their predecessor approval history and bytes. |

Thus the package-level status metadata changes from proposed to owner-approved in the later derived package, while the Catalog file and its embedded status wording stay identical. The predecessor v2.0 approval basis for Document 03 remains stated in both version-register rows. This comparison records the metadata as written; it does not use the user's context-only agreement to approve, select, or ratify a Catalog version or status, and it does not adjudicate the different approval descriptions.

Current 00_GOVERNANCE/PA-00A_authority_version_register.csv (through AUTH-80; SHA-256 f4563b0b930f394ced8f3eb71c1a971e0ba37081c9e3649113ed83af2e8c8743) AUTH-01 and current 03_RISK_AND_DEPENDENCIES/PA-00A_conflict_gap_register.csv (SHA-256 6183c70a946c3946d51f6d5b08c8db3b47e03e84855e28c3bc3a1b217cecf5ea) CON-02 record a scoped owner designation of the exact cb639... source package as authoritative/approved while preserving its embedded proposed labels. The current instruction limits agreement to Catalog context and does not extend that package-identity disposition into Catalog version/status approval.

## Alternate derived package and source-selection evidence

A second derived v2.2 archive exists: 08_ARCHIVE/derived_releases/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1).zip, 508,950 bytes, SHA-256 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8. Its Catalog member is also v1.0 and has the same 78,508-byte / SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b identity.

The current PA-00A conflict disposition CON-01 and PA-00A-DEC-01 explicitly select the 584dc7... archive as the controlling/latest applicable derivative and mark 090b09... superseded/non-controlling because its exact-output sidecar binding was not located. The alternate README claims OWNER-APPROVED (member SHA-256 0af0c1fb83d8f4be75a9db2103a2681231b1495eada993f530ee74d1a22ea93b). Its Document 03 version-register row says Owner-Approved (carried forward from v2.0), package status OWNER-APPROVED (register SHA-256 fd8f27cd1318e3fd4ec006d8eadef9ca40595b53f6c83a41072506f1f6d52acc). Its SA-04 row says Approved Catalog in owner-approved v2.2 package (source-authority register SHA-256 b9dce585bed09ef113ae2b112b7541fcf1d94a889c7ed3943ed93f46b26ac516). The embedded approval-record member SHA-256 is 459b8062ff7e0841cd8bdbab7660b848ac4e823cd5c3a762cba2eb3fd334f5fc. The prior controlling disposition resolves which derived package to use; the alternate does not create an unresolved context-source choice and does not contain different Catalog content.
## Historical limits and completion decision

The bounded search inspected workspace DOCX files and DOCX members in all workspace ZIP packages. It found v1.0 Catalog content only. No standalone or archived Catalog v0.8/v0.9 bytes were present. The v1.0 DOCX statement that it is content-identical to v0.9 therefore cannot be independently checked here. No historical additions/removals/rewrites, v0.9-to-v1.0 structural comparison, semantic-equivalence conclusion, or downstream-traceability claim is made.

**PA-FU-03 decision:** Complete for the requested context-only comparison of the PA-FU-identified source with the newest accessible Catalog content. The file-content comparison is identical; package approval/status metadata differs as documented above. Historical v0.9 evidence remains unavailable and is not a blocker for this context-only scope. No Catalog version or approval status is approved or inferred by this completion decision.