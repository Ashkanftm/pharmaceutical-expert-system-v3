# PA-FU-03 Catalog Version Comparison

Report ID: PA-FU-03-CATALOG-COMPARE-2026-10-23-01
Version: 1.0
Status: AVAILABLE-VERSION IDENTITY COMPARISON COMPLETE; HISTORICAL/SEMANTIC COMPARISON LIMITED
Authority: Owner instruction identifying Catalog as context only and requesting newest-version comparison
Comparison date: 2026-10-23
Change record: DCR-PA-FU-002

## Scope and identity

The existing PA-FU records refer to the v2.2 package's Document 03 Catalog. The source package records identify it as release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx, version 1.0, 78,508 bytes, SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b.

The same member was found in the workspace source archive Master_Project_Documentation_Package_v2.2_CORRECTED_REVIEW.zip (507,602 bytes; SHA-256 cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46) and in the selected derived package Master_Project_Documentation_Package_v2.2_OWNER_APPROVED.zip (509,997 bytes; SHA-256 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72). Each package member has the same 78,508-byte size and Catalog SHA-256 above. The standalone workspace file owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx has that same size and hash.

The newest Catalog version available in the inspected workspace and source-package contents is v1.0. No standalone or embedded bytes for the suggested Project Catalog V2 v0.8 or 03_Project_Catalog_V2_v0.9_APPROVED_CONTROLLED_REV15.5.docx were found. This is a bounded workspace/library search, not proof those files do not exist elsewhere.

## Comparison findings

The exact Catalog referred to by prior PA-FU records and the newest available v1.0 Catalog are the same bytes. Therefore, for this identity comparison:

| Change class | Finding |
|---|---|
| Additions | None between the compared files; SHA-256 identity is exact. |
| Removals | None between the compared files; SHA-256 identity is exact. |
| Rewrites | None between the compared files; SHA-256 identity is exact. |
| Structural changes | None between the compared files; they are byte-identical. |
| Version/status changes | No change between the compared files because they are the same artifact. Source-register status wording is inconsistent as described below. |

This does not provide a historical change log from v0.8 or v0.9 to v1.0. The earlier-version bytes were unavailable, so additions, removals, rewrites, structural changes, and status transitions across those historical versions cannot be established and are not fabricated.

## Status and approval wording found in current source records

- The v2.2 document-version register labels Document 03 as v1.0, says “Owner-Approved under predecessor v2.0,” and separately records status “PROPOSED FOR OWNER REVIEW.” It also says the 174 clauses/mappings were carried forward and semantic equivalence was not independently re-proven in this revision.
- The v2.2 source-authority register describes the predecessor as an “Approved Catalog in predecessor baseline,” records 174 clauses and previously approved mappings, and says semantic equivalence was not independently machine-proven in this revision.
- The source inventory binds the v1.0 DOCX to 78,508 bytes and SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b.

The first two status descriptions are not identical and the prior record already identifies the semantic-equivalence limitation. This comparison does not resolve that source-record conflict. Under the owner's current instruction, the Catalog is context only: no version or status is accepted, and no approval condition is imposed.

## Limits and next evidence

Hash identity establishes that the compared files have identical bytes. It does not independently validate clause meaning, scientific correctness, approval lineage, or downstream traceability. The prior PA-FU record found no downstream traceability artifacts. Those semantic and mapping questions remain open unless separately scoped and authorized. Historical version comparison requires the exact v0.8/v0.9 source bytes and their version/status records.
