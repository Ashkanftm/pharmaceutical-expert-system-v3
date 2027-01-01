# Document Change Record - PA-FU-04 Canonical Sequence Encoding Correction

Record ID: DCR-PA-FU-015  
Version: 1.0  
Date: 2026-10-24  
Type: Controlled documentary correction  
Status: EXECUTED / VERIFIED; NO GATE EXECUTED OR PASSED  
Authority: Owner's explicit PA-FU-04 task instruction and delegated requirement-setting authority in DCR-PA-FU-002/003  
Predecessor: DCR-PA-FU-014 and requirements v1.2, preserved unchanged

## Finding and bounded correction

A character-level check of the current requirements v1.2 found that the separators in its canonical gate-order sequence were stored as the mojibake characters `â†’`. This obscured the exact order despite the identifiers themselves being present. A versioned successor, requirements v1.3, replaces only those separators with the intended U+2192 right-arrow character.

The canonical sequence remains exactly S0-G0 followed by G0-G10. No gate name, definition, criterion, order, authority, or disposition changed. Roadmap v1.7 and GDODR-2026-10-23-01 v1.0 remain controlling. Requirements v1.2 and DCR-PA-FU-014 remain unchanged as history.

## Propagation

Issued requirements v1.3, plan v1.8, resolution/evidence record v1.7, owner decision/delegation record v1.4, PA-FU-04 report v1.1, and release index v2.2. Updated README, GAP-07, authority/version register, execution ledger, current task report, and successor manifests. Preserved pre-edit mutable controls under `08_ARCHIVE/pre_PA-FU-04_sequence_encoding_2026-10-24/`.

## Verification and limits

Verified that the v1.3 sequence contains the exact U+2192-delimited identifiers in canonical order; v1.2 retains the original bytes; Roadmap v1.7 and GDODR v1.0 hashes remain unchanged; and current references and populated successor manifests resolve and match final file size/SHA-256 values. Final counts are recorded in the current task report.

This is a controlled text-encoding correction only. It does not provide gate evidence, appoint roles, authorize execution, or pass a gate. No independent review, application implementation/test, scientific validation, regulatory assessment, or repository operation occurred. ECR is not applicable because no executable or operational artifact changed.
