# Source Baseline Reconciliation — ECR-PA-00B-007

The three archive identities were recomputed from file bytes with SHA-256 and `Get-Item.Length`: cb639 source inputs: 507,602 bytes / `cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46`; 584 derivative: 509,997 bytes / `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72`; 090 sidecar-bound archive: 508,950 bytes / `090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8`. These are distinct identities.

The 090 archive was found in `08_ARCHIVE/derived_releases/`. Its hash matches the external verification JSON and approval sidecar. Its embedded `MANIFEST_AND_CHECKSUMS.json` states OWNER-APPROVED and binds the same hash. However, the extracted `v2.2_document_version_register.csv` at `00_GOVERNANCE/source_controls/` states package approval pending and lists Documents 06–09 as proposed. This task does not resolve that conflict by preference. The exact archive is identifiable, but no claim is made that each member has uncontested normative approval for the prototype.

The cb639 inputs and 584 derivative retain their separate authority and history. No path/name normalization makes their identities interchangeable.

Current DOC-05 v1.7, GDODR v1.0, and Requirements v1.3 are the actual governing definitions for this bounded scope. The explicit current owner instruction supplies the personal-hobby boundary. The archive issue is not an S0-G0 prerequisite for this use; source identity remains recorded for audit.

Historical workspace manifest v2.5 and release manifest v1.13 were read but not edited. Known issues persist: v2.5 has five reported discrepant/self rows; v1.13 has a duplicate README row and a report-hash discrepancy/self row. No successor manifests were justified because the changes are not a controlled release of those manifests. No historical snapshot overwritten.
