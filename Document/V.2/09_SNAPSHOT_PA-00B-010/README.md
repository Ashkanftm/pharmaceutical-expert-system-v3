# PA-00B-010 Documentary Snapshot

Snapshot ID: PA-00B-SNAPSHOT-010  
Task ID: PA-00B-CLEAN-REBUILD-SNAPSHOT-2026-10-26-01

This is a filtered documentary snapshot for Pharmaceutical Expert System V2 — Clean Rebuild. It is not a source-code/runtime reproduction and does not establish implementation, clinical suitability, regulatory compliance, scientific validity, or gate passage.

## Baseline

Package-level source identity: Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1).zip, 508950 bytes, SHA-256 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8. The archive is intentionally not copied into this snapshot; approval evidence and candidate hashes are preserved in source_baseline and prior_records. Package identity does not infer requirement acceptance.

## Verify

From this directory, run PowerShell:

```powershell
$manifest = Import-Csv .\snapshot_manifest.csv
foreach ($row in $manifest) {
  $item = Get-Item -LiteralPath (Join-Path $PWD $row.Path)
  $hash = (Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
  if ($item.Length -ne [long]$row.Size_Bytes -or $hash -ne $row.SHA256) { throw "Mismatch: $($row.Path)" }
}
"Verified $($manifest.Count) files"
```

snapshot_manifest.csv uses stable relative paths sorted ordinally, SHA-256 and byte sizes. It excludes itself to avoid circular hashing. The Git commit binds the README, manifest, environment record, and verification receipt as well as copied evidence. Check the commit with git rev-parse HEAD, then run git status --short.

## Reproduction limits and exclusions

ZIP source candidates are excluded, including the selected archive and 584/cb639 candidates; their hashes and roles are recorded in source_baseline. Also excluded: .env values, credentials, tokens, caches, transient logs, generated runtime state, parent .git metadata, and unrelated archives/working attempts. These exclusions avoid secret exposure, machine-specific noise, and duplicate/non-controlling package payloads.

PowerShell 5.1 and Git 2.55.0 were available. Python launcher invocation failed because the resolved executable could not be accessed. No application dependency manifest or lockfile was found in the inspected target root. This snapshot supports documentary file identity verification only; no application build or behavior can be reproduced from it.

## Gate status

Canonical sequence remains S0-G0 then G0-G10. G0 PASS for documentary baseline readiness only, within the personal/local/non-clinical testing/presentation scope. Matrix v1.6 contains 174 exact-source wording/body rows and 1-based paragraph locators for 174 unique IDs (174/174 intersection). See PA-00B-013 decision, ECR, conflict/gap register, and final disposition. DOC-06–09 remain proposed/non-normative; no application acceptance, implementation, clinical/scientific validation, production readiness, or G1 authorization is claimed.

## Canonical incorporation (PA-00B-G0-CLOSEOUT-2026-10-26-03)

All nine requested successor records were absent from their canonical V.2 destinations and have been copied byte-for-byte from this snapshot. No pre-existing destination was overwritten. Per-file source/destination sizes, SHA-256 values, and outcomes are recorded in incorporation_receipt.csv. The receipt covers documentary incorporation only; G0 remains PASS for documentary baseline readiness only. No G1 or application, clinical, or production claim is made.
