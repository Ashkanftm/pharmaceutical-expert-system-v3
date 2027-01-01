# PA-00A baseline reconciliation report

Purpose: bounded source authority, version, integrity, and conflict reconciliation.
Provenance: current owner task; evidence preserved in 01_SOURCE_BASELINE, 00_GOVERNANCE/source_controls, and 08_ARCHIVE.
Version: PA-00A v1.0.
SHA-256: see artifact manifest.
Verification status: pending final read-back.

## Disposition

PARTIAL / HOLD. PA-00A is not complete and implementation readiness is not established.

The owner-designated source archive was found at the expected SHA-256 cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46. Its duplicate copy is byte-identical. ZIP integrity passed; 20 manifest entries and 19 source-inventory entries matched sizes and hashes. The current owner task designates this exact archive as the approved baseline. Internal README, release note, and validation report still label it proposed; this conflict is retained and source bytes were not changed.

## Authority and versions

The package contains DOC-01 v1.1, DOC-02 rev15.7, DOC-03 v1.0, DOC-04 v1.1, DOC-05 v1.5 and DOC-06–09 v1.1. Internal registers say DOC-01–05 were carried under predecessor v2.0 and DOC-06–09 remain proposed. Owner's current whole-archive designation controls this source baseline; it does not authorize implementation.

The 2026-10-21 control package approves the technical decision manifest v0.9 as an artifact, the acceptance/evidence framework v1.0, and measurable criteria v1.0. The manifest has 14 decision rows; individual defaults remain proposed unless separately approved. Both criteria registers have 20 rows; approval is not a test result.

Roadmap v1.5 is labeled owner-approved canonical, effective 2026-10-22. Its gate table lists G0–G8. The package README/V&V framework and current owner instruction refer to G0–G10 and S0-G0. Preserve those identifiers; C0–C7 are checklist-local and are not substitutes. G9, G10 and S0-G0 definitions/order are absent from the inspected Roadmap gate table; confirmation is required.

## Derived-release conflict

The file Master_Project_Documentation_Package_v2.2_OWNER_APPROVED.zip is 509,997 bytes, SHA-256 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72. Its internal approval record binds to source hash cb639...; the receipt and prior PA-00A reconciliation record cite this output hash. ZIP integrity passed.

The alternate Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1).zip is 508,950 bytes, SHA-256 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8. Its approval record and verification JSON claim approval and say the final ZIP hash is in an external sidecar. No matching sidecar was found in bounded search roots. ZIP integrity passed.

The 584dc7... candidate has stronger receipt/reconciliation corroboration, but the 090b09... archive also claims approval. Neither is silently selected as controlled successor. The source package identity is confirmed; derived lineage remains unresolved.

## Verification and limits

Source SHA matched; embedded manifest 20/20 and source inventory 19/19 matched. ZIP integrity passed for source, both derived candidates, and supporting controls. Searches covered Ashkan Downloads/Documents/Desktop, known D:\Molecule to Market project tree, OneDrive Documents/Desktop, and F:\Personal standard folders if present; no enumeration errors and no sidecar match. This was not a whole-drive search.

No application feature work, application tests, runtime checks, scientific validation, or implementation authorization occurred.

## Owner disposition required

1. Identify the controlled derived archive and provide/confirm an external approval sidecar binding its exact hash.
2. Confirm G9, G10 and S0-G0 definitions/order against the controlling Roadmap record without substituting C0–C7.
3. Issue a closure disposition after those records are controlled. Until then, PA-00A remains PARTIAL / HOLD.