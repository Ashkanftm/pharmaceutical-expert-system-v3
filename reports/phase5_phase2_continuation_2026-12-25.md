# Phase 5 / Phase 2 Continuation Integrated Report — 2026-12-25

## 1. Changed files

- reports/domain_registry_92_semantic_review_2026-12-25.md (new full 92-row review table).
- Existing WP-A06 implementation and registry files remain as previously recorded in reports/latest_task_report.md; no Applied Therapeutics checkpoint was modified.
- No unrelated worktree changes were reverted.

## 2. Parser compatibility matrix and evidence

Prior controlled comparison installed pypdf 6.21.4 in an isolated target and compared it with runtime pypdf 7.4.2 on a synthetic three-page fixture. Both returned three pages in order with identical normalized text, empty-page classification, UTF-8 byte lengths, and input digest. This remains narrow fixture evidence; the requested expanded matrix is not yet complete. No whole-corpus compatibility inference is made. Next task is an isolated expanded fixture matrix recording exact per-case diffs, offsets, chunk reconstruction, determinism and exceptions.

## 3. Applied Therapeutics checkpoint assessment

Read-only evidence: checkpoint size 363,094,016 bytes; SHA-256 7D8B2A7E3B5EF8E887FABB44245E68C3AFD798F766D974B4EBBB1C4CA9F9BB19; stored parser label pypdf-6.21.4-layout-v1; current runtime pypdf 7.4.2. Checkpoint was not rewritten. Full equivalence cannot be established because parser decision metadata is incomplete; safe method is isolated read-only re-extraction against original PDF with separate diff output.

## 4. Full 92-domain semantic review

reports/domain_registry_92_semantic_review_2026-12-25.md contains one row for every D-001..D-092. CSV has 92 unique IDs and names. Labels are plausible, but lifecycle, dependencies, component separation and Catalog traceability are generic/unresolved. A semantically enriched successor is required before treating the registry as adequate. O29/O30 remain OPEN / REVIEW_REQUIRED.

## 5. Component responsibility adjudication

evidence/p2_01/P2-30_COMPONENT_ASSIGNMENT_ADJUDICATIONS.csv contains 595 rows. Every row has Decision=DELEGATED_TECHNICAL_DISPOSITION, Work=COMPLETED, Check=VALIDATOR_PENDING, Acceptance=NOT_ACCEPTED. Existing state is 595 screened, 207 D02 REVIEW and 388 directional candidates, zero new accepted decisions. O29/O30 remain unresolved.

## 6. Backend test-count reconciliation

Independent rerun backend/.venv/Scripts/python.exe -m unittest discover -s backend/tests -q: 251 tests, 8 skips, all passing. Current tree has 251 test methods, two fewer than previous 253-pass report. No failure observed; exact removed/renamed/merged identities cannot be determined without historical manifest. Critical behavior continuity still needs explicit manifest mapping.

## 7. Status

Phase 5 / WP-A06 OPEN: expanded parser compatibility, checkpoint equivalence, corpus evidence and original exit criteria remain open. Phase 2 OPEN: semantic source coverage, component acceptance, O29/O30 and independent design criteria unresolved.

## 8. Blockers

Expanded parser matrix; checkpoint metadata and original-PDF comparison; template-level 92-domain semantics; 595 validator-pending rows; unavailable historical 253-test manifest.

## 9. Next executable task

Run the expanded isolated pypdf matrix and machine-readable diff report, then perform read-only checkpoint comparison without modifying the checkpoint. In parallel begin semantic successor design for the registry and row-level component adjudication while continuing dependency-eligible plan work.

