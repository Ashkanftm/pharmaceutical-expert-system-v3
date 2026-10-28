# Subplan A source authority and gate assessment

Assessment date: 2026-10-27
Scope: read-only recovery from D:\Molecule to Market\V.2 and evidence generation in V.3. No application behavior was implemented.

**Owner-directed superseding clarification (2026-10-28):** The four V3 working CSV rows named in the exact comparison are owner-approved and resolved for the V3 working extraction. The historical comparison and its source records remain preserved; references below to resolving those four mismatches describe the historical comparison only and do not reopen the approved V3 CSV correction.

## Gate disposition

**SOURCE-COVERAGE EXIT GATE: HOLD / NOT PASSED.** This is an evidence assessment, not a new competent gate decision. Identifier inventories are complete for the available Catalog/D02/D04 bytes, but the requested controlling revisions are not all present and four of 174 matrix exact-text values do not occur as exact paragraph sequences in the available Catalog member.

## Authority and lineage findings

| Requested source | Recovered evidence | Authority/status finding | Subplan A disposition |
|---|---|---|---|
| Document 02 rev15.8 | Highest recovered file is rev15.7, SHA-256 b495cd1e8eda991a6c7259977c2fb5d0640ebe7a2450ac93b20fe2be458a831f | rev15.7 is recorded in the owner package; no rev15.8 bytes or approval record found | **UNVERIFIED / BLOCKED: rev15.8 absent** |
| Document 03 Catalog v1.0 / approved source v0.9 | v1.0 content reissue, SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b | File self-identifies as v1.0 reissue of approved v0.9. Records state semantic equivalence was not independently re-proven. | Bytes verified; authority claim recorded; exact-text comparison 170 match / 4 mismatch |
| Document 04 Architecture v1.2 | Highest recovered file is v1.1, SHA-256 482a0c7c9cdd5edc4f024aa1a5b4b3964caecf3d7ba26cb6d1fc54daad2fea56 | v1.1 is owner-package baseline; no v1.2 bytes or approval record found | **UNVERIFIED / BLOCKED: v1.2 absent** |
| Roadmap v1.6 | File SHA-256 267af6a15b78f5c4a258cb7405bb373ce91a5ef54227a020f7ef245909e1cf0f; approval record APR-DOC05-2026-10-23-01 recovered | Formally approved for exact-document scope; historical predecessor superseded for current use by owner-approved v1.7 SHA-256 3f971687fe93e06a59fce76e0694b3820144c27ee4702701074b1f8428c29a75 | Verified historical approval; v1.7 is current controlling Roadmap per recovered successor record |
| Pharmaceutical Professor System Execution Plan Two Subplans v2.1 | No matching filename, archive member, DOCX title, or searchable project record found | Generic New Microsoft Word Document.docx, SHA-256 925959f58ced148c0b1046bf1eba147e2ece087eba164a6b9ac381a78950a580, identifies only as Complete Execution Plan: Zero to 100% and provides no v2.1/two-subplan identity | **UNVERIFIED / BLOCKED: named v2.1 bytes absent; generic plan not relabeled** |
| Documents 07/08 | D07 v1.1 SHA-256 b094aaaf05417ffc8f217d7423d3b02b7489f76e683afc312db2522105de0cc9; D08 v1.1 SHA-256 461a36c78260655ae224d0b60d47ddd1a1a0446da6ba3c24d5f2ce3c487a01fc | Both exist in the recovered owner package and are recorded owner-approved there | Present in V.2; absent only from V.3. Global absence is disproved. |
| Active archive | Archive 584 SHA-256 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72 | Explicit 2026-10-27 owner disposition selects 584 for active V.2 documentation; archive 090 retained as superseded historical evidence | Use 584 selection for current lineage; do not transfer 090 sidecar approval to 584 |

## Exact clause comparison

The matrix has 174 rows and 174 unique canonical IDs. The validator compares every populated Exact_Source_Wording value to consecutive non-empty word/document.xml body paragraphs from the byte-bound Catalog using Unicode NFC and exact punctuation, case, and whitespace within each paragraph.

- 170 rows: EXACT_UNIQUE_MATCH.
- 4 rows: `MISMATCH_NO_EXACT_SEQUENCE`: L01-S01-C04, L01-S01-C05, L02-S10-C04, L03-S10-C05, in the separate legacy comparison of historical V2 v1.6 matrix wording against the historical V2 Document 03 source.
- All 174 legacy Original_Matrix_Text fields remain unresolved placeholders in matrix v1.6. This does not invalidate the 170 exact-string matches, but it prevents treating the predecessor matrix as clean closure evidence.
- Matrix v1.6 package authority text points to superseded archive 090. The member hash matches the recovered Catalog member, so byte-level text comparison is valid; the old package approval-scope statement is not propagated.

Full row results and per-row text hashes are in clause_text_comparison.csv. The owner-approved corrections to those four rows in `evidence/subplan_a/v3_working_baseline/clause_matrix_v3_working.csv` are resolved for the V3 working extraction; the legacy result does not reopen them, does not independently validate the V3 CSV, and must remain preserved with the historical source.

## D02 topics and open items

All 25 stable topic keys AT-001 through AT-025 are inventoried verbatim in d02_topic_traceability.csv. Topic presence does not imply approval. All five D02 open items remain **OPEN — UNVERIFIED closure**:

- D02-OPEN-01: partial evidence only; 170/174 exact-text match, four mismatches, and rev15.8 absent.
- D02-OPEN-02: not closed; many topic dispositions expressly remain proposed, unresolved, or mapping-required.
- D02-OPEN-03: not closed; requested D04 v1.2 and execution-plan v2.1 are absent; available D07/D08 exist.
- D02-OPEN-04: not closed; unsupported historical approval claims still require recovery or competent replacement decisions.
- D02-OPEN-05: not closed; implementation, testing, validation, acceptance, and external-permission evidence are not inferred.

## Architecture inventory

architecture_traceability.csv contains every component A-01 through A-17, its verbatim responsibility, linked normative contracts, a task, acceptance criterion, and evidence pointer. d04_contract_traceability.csv inventories nine proposed normative contracts. d04_invariant_traceability.csv inventories ten architecture-wide drivers/invariants. Component-specific invariant allocation and implementation/acceptance are **UNVERIFIED**. These records derive from available D04 v1.1; requested v1.2 remains absent.

## Named blocker/status reconciliation

| Item | Evidence-backed status | Required closure evidence |
|---|---|---|
| GAP-07 | **OPEN** under the 2026-10-27 owner disposition; no dataset used here | Owner-supplied dataset plus identity/version/hash, provenance, rights/license/consent/contracts, purpose, classification/access, retention, representativeness, and competent disposition before use |
| PA-00C | **NOT READY / NOT AUTHORIZED** in recovered records | Resolve source authority, S0-G0 then G0, exact traceability, GAP-07/WP-00, candidate/environment/roles, then obtain explicit entry authority |
| WP-00 | Prior V.2 record says documentary inventory verified but executable baseline incomplete. V.3 has a scaffold and Git metadata but no committed HEAD. | Immutable authorized candidate/revision and accepted runtime/dependency/test baseline after source gate prerequisites |
| S0-G0 | **NOT RECONFIRMED**; recovered records contain contrary limited PASS/EXIT and NOT PASSED/HOLD evidence | Competent criterion-by-criterion current applicability and exit disposition |
| G0 | **HOLD / NOT PASSED** for progression | S0-G0 exit first; exact sources/revision/snapshot; conflicts resolved or explicitly dispositioned; reproducible traceability |
| Document 07/08 absence | Disproved globally; both available in V.2 package. They remain absent from V.3 source holdings. | Current evidence links to read-only V.2 bytes; any import should be an authorized baseline action. |

## Exit criteria and next closure task

The gate cannot pass until exact requested D02 rev15.8, D04 v1.2, and two-subplan plan v2.1 bytes are supplied or a competent owner/source authority explicitly dispositions each absence; the five D02 open items receive evidence-backed closure or authorized dispositions; and current S0-G0 then G0 decisions are recorded in order. The four V3 working extraction rows are already resolved under the owner-directed correction; the legacy exact-text comparison remains historical evidence and is not an independent V3 validation.
