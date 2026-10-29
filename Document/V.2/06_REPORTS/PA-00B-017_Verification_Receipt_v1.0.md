# PA-00B-017 Verification Receipt v1.0

Date: 2026-10-26  
Scope: 20 explicitly listed current and predecessor reconciliation artifacts in `PA-00B-017_Manifest_v1.0.csv`; the manifest self-excludes; this receipt also self-excludes. Identities establish byte integrity only, not approval.

## Verification results

| Check | Result | Exit |
|---|---|---:|
| Roadmap v1.7 exact approved artifact | 68,789 bytes; SHA-256 `3f971687fe93e06a59fce76e0694b3820144c27ee4702701074b1f8428c29a75`; matches APR-DOC05-2026-10-23-02 | 0 |
| GDODR v1.0 | SHA-256 `264e284160a7ac4d5149a17752af9393b51bbe2f2e154d051d413bf11bd180b8`; matches recorded baseline | 0 |
| Scoped reconciliation manifest | 20 entries; all paths exist; zero size/hash mismatches; CSV import and recomputation succeeded. Manifest: '+$mb+' bytes, SHA-256 `'+$mh+'` | 0 |
| CSV parsing | 9 target CSVs imported via PowerShell `Import-Csv` (including PA-00C manifest, PA-00B-016 comparison/snapshot/inventory/conflict-gap and risk/dependency maps) | 0 |
| PA-00C legacy manifest read-back | 5 actual data rows; listed-item hashes/sizes match; manifest SHA-256 `9ba4689c262f0e1b342a1f87ab9fa38e9ae20238fc81af378173993f1d86cdd8`; accompanying report/receipt count claims of six do not match CSV contents | 0 |
| Previous failed checks | Git probes at workspace and parent report “not a git repository” (128); this is a recorded absence, not a successful repository check | 128 (expected) |

## Limits

No full 45-entry historical snapshot recomputation was repeated here; PA-00B-016 v3.0 receipt reports that check. Its row comparison's nine repeated-ID candidate cases remain unresolved. No dataset rights assessment, source authority adjudication, independent review, S0-G0 reacceptance, G0 decision, PA-00C authorization, application scan beyond root/project indicators, application build/test, or scientific validation occurred. No application file changed.
