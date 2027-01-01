# Delegated Governance and Readiness Requirements

Record ID: GOVERNANCE-REQ-PA-FU-2026-10-24-01  
Version: 1.1 (supersedes v1.0 for current requirements; v1.0 preserved)  
Status: APPROVED REQUIREMENT BASELINE UNDER EXPLICIT OWNER DELEGATION; GATE EVIDENCE OPEN  
Authority: PA-FU delegated approval record v1.0  
Change record: DCR-PA-FU-003

## 1. Gate sequence and non-automatic progression

Preserve the canonical order exactly: **S0-G0 → G0 → G1 → G2 → G3 → G4 → G5 → G6 → G7 → G8 → G9 → G10.** S0-G0 is system governance/readiness before project G0. G0-G10 retain definitions and ordering in GDODR-2026-10-23-01 and the controlling Roadmap v1.7. Checklist-local C0-C7 do not replace these gates. No work completion, document approval, test result, or planned evidence implicitly passes or exits a gate.

## 2. Evidence-bound entry and exit

For each gate decision, the package must bind: gate ID and scope; exact applicable source/artifact versions and repository/archive snapshot or revision; hashes where available; applicable requirement/criterion IDs and counts; candidate, configuration, dependency, fixture/data identities; authorization, change/deviation records; evidence manifest and location; and prior gate dispositions. A changed source, candidate, criterion, fixture, or material environment invalidates or limits affected evidence; record impact and reassess from the earliest affected gate.

Before entry, the gate authority records that predecessor exits exist in canonical order, applicable entry conditions are met, named roles/authority are valid for scope, and required evidence is accessible and integrity-bound. Record a hold when an entry condition or permission is absent. At exit, the named gate authority records PASS/EXIT, HOLD, REWORK, NO-GO, or authorized N/A with rationale, exact evidence reviewed, findings/limitations/deviations, assessor identity, acceptor identity, decision timestamp, conditions, and next-action authorization. Gate-specific required evidence and exit conditions remain those in the existing GDODR and Roadmap; this record adds control discipline without changing their technical definitions.

## 3. Role separation and independent assessment

Name the accountable owner/delegate, preparer/executor, assessor/reviewer, specialist reviewers as needed, gate authority/acceptor, resource/data owner, and custodian. Record each person's delegated scope and access. The author/executor cannot be the sole independent assessor of their own consequential work. For high-impact, protected, irreversible, security/privacy-sensitive, or externally consequential decisions, require qualified independent assessment and a separate authorized acceptor. Resource-owner permission is separate from project delegation. No project record confers legal, regulatory, clinical, institutional, or third-party authority.

## 4. Decision and evidence record

Keep document-control status, work progress, assessment finding, acceptance, authorization, and gate disposition as separate fields. Preserve plan, raw evidence, hashes, reviewer findings, decisions, approvals, and superseded records. A planned or executed activity is not verified; verification is not validation; acceptance is not authorization; none alone is a gate pass. Gate decisions must be attributable, dated, source-bound, and linked to the controlling change record.

## 5. Exceptions, failures, and rework

Record every failed, blocked, inconclusive, or invalid item; preserve original evidence. A failure or missing entry/exit evidence results in HOLD/REWORK/NO-GO as appropriate, never implicit pass. Rework returns to the earliest affected gate and links prior findings to corrective change and retest evidence. N/A requires criterion-level rationale, scope impact, evidence, and authorized disposition; it cannot waive a protected rule or missing legal/data permission. A deviation/waiver requires reason, impact/risk analysis, competent risk acceptance, limits, compensating controls where appropriate, expiry/review trigger, and independent review when risk requires. Unresolved critical or authority/access issues hold the affected gate.

## 6. Current disposition

These requirements are approved under delegated owner authority. They do not appoint actual people, grant access, implement controls, supply evidence, authorize execution, or record a gate decision. S0-G0 and G0-G10 remain **NOT PASSED** unless and until their own exact source-bound evidence and explicit gate authority dispositions are recorded. This task passed no gate.
