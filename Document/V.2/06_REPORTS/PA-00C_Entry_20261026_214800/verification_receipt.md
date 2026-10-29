# Verification Receipt

Package ID: PA-00C-ENTRY-2026-10-26-01  
Receipt status: COMPLETE for package structural and byte-integrity checks; semantic authority/acceptance is outside this receipt.  
Scope: package CSV syntax/schema/unique IDs, status and path consistency, archive member comparison integrity, package-local references, immutable file byte/hash manifest. This is not semantic or gate acceptance.

## Successful checks

| Check | Result | Exit |
|---|---|---:|
| Get-Item / Get-FileHash -Algorithm SHA256 for controlling Roadmap, approval record, GDODR, DCR/addendum, work package, v1.6 matrix and disputed archives | Sizes and hashes recomputed; controlling Roadmap/GDODR match recorded identities | 0 |
| .NET ZipFile enumeration and stream SHA-256 of 090 and 584 members | 22 members each; 5 normalized matches and 17 normalized content differences | 0 |
| tar -tf independent member count | 22 entries per archive | 0 |
| Roadmap DOCX XML extraction | Relevant sequence and boundary passages read from exact document | 0 |

## Failures retained

The full attempt sequence, including parser failure, per-process .NET assembly load issue, unavailable Convert.ToHexString, and pwsh command absence, is recorded in execution_log.md. Failed attempts were retried successfully with explicit assembly loading and BitConverter where applicable. A failed exploratory attempt left an empty sibling directory; it is disclosed and not counted as evidence or removed.

## Final package checks

PowerShell Import-Csv parsed all nine CSV files; row counts: 18 source register, 12 acceptance criteria, 11 conflicts, 8 dependencies, 8 risks, 6 work packages, and 22 rows in each member inventory/comparison file. Explicit stable-ID uniqueness checks passed: 18/18, 12/12, 11/11, 8/8, 8/8 and 6/6. Member counts reconcile: 22 per archive; diff status rows are 5 MATCH and 17 CONTENT_DIFF. Source-register path/size/hash recheck passed for all readable entries except SRC-012, whose matrix file was locked by another process and could not be opened at final recheck; its earlier observed hash remains recorded. sha256_manifest.csv has 12 immutable entries; manifest hash is `a630fef890d107dcd4458952293779813f82e26ea8c497c2c5c90fdcf902c139`.

Manifest SHA-256: a630fef890d107dcd4458952293779813f82e26ea8c497c2c5c90fdcf902c139. Scope excludes sha256_manifest.csv to avoid circular hashing and excludes this receipt because the receipt records the manifest hash and verification result. All other package artifacts, including archive member CSVs, are covered.

## Limits

No application code, builds, application tests, dataset processing, scientific validation, performance/security evaluation, independent review or gate decision was performed. A successful package integrity check establishes only artifact identity and internal structural checks, not semantic correctness, authority, readiness or implementation acceptance.











