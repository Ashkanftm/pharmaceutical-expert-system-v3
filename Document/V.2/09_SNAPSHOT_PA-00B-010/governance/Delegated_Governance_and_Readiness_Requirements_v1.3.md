# Delegated Governance and Readiness Requirements

Record ID: GOVERNANCE-REQ-PA-FU-2026-10-24-01  
Version: 1.3 (supersedes v1.2 for canonical sequence character encoding only; prior versions preserved)  
Status: APPROVED DOCUMENTARY REQUIREMENT BASELINE UNDER EXPLICIT OWNER DELEGATION; GATE EVIDENCE AND DISPOSITIONS OPEN  
Authority: PA-FU delegated approval record v1.0 and owner delegation recorded for PA-FU-04  
Change record: DCR-PA-FU-015

## 1. Purpose, scope, and controlling definitions

These requirements control how a project gate is scoped, entered, assessed, decided, recorded, changed, and audited. They apply to gate-governance records and future decisions for S0-G0 and G0-G10. They add evidence and decision discipline; they do not revise gate purpose, technical criteria, sequencing, or authority defined by Roadmap v1.7 and GDODR-2026-10-23-01. If a conflict is found, hold the affected decision and resolve it through the controlling source/change process; do not silently reinterpret a gate.

The canonical sequence is exactly **S0-G0 → G0 → G1 → G2 → G3 → G4 → G5 → G6 → G7 → G8 → G9 → G10**. S0-G0 is system governance/readiness before project G0. G0-G10 retain their existing identifiers and definitions. C0-C7, work-package completion, document approval, and readiness labels are not substitute gates and cannot change this order.

## 2. Source and version binding

Every proposed gate entry, assessment, or disposition must identify its purpose and bounded project/work-package scope, exclusions, gate ID, and exact controlling source set. Record document identifier, version/revision, status, applicable clause/criterion IDs and counts, and immutable repository/archive snapshot or revision. Record SHA-256 or equivalent integrity values where available. The current documentary definition baseline is DOC-05 Roadmap v1.7 (SHA-256 3f971687fe93e06a59fce76e0694b3820144c27ee4702701074b1f8428c29a75) and GDODR-2026-10-23-01 v1.0 (SHA-256 264e284160a7ac4d5149a17752af9393b51bbe2f2e154d051d413bf11bd180b8). Each later execution package must bind its own candidate, configuration, dependency, environment, fixture/data identity, permissions, change/deviation records, evidence manifest, and predecessor dispositions; citing this baseline alone does not establish an execution baseline.

A material change to scope, source, candidate, criteria, permission, fixture/data, dependency, or environment requires documented impact analysis. Identify invalidated or limited evidence and reassess from the earliest affected gate under change control.

## 3. Entry, exit, and evidence criteria

Use the gate-specific entry, required evidence, exit, and stop criteria in the controlling Roadmap and GDODR. Before entry, the gate authority records that scope and sources are bound; prerequisite gate exits exist in canonical order; applicable entry criteria and permissions are met; named roles are competent and authorized for this scope; and required evidence is accessible and integrity-bound. Missing criteria, authority, permission, or evidence means HOLD/BLOCKED; activity must not be represented as gate entry or authorization.

At exit, record criterion-by-criterion outcomes and evidence references, findings, limitations, unresolved risks, deviations, corrective actions, assessor findings, decision rationale, decision maker, timestamp, conditions, and any separately authorized next action. A criterion can be accepted only against identified evidence and the applicable source version. Planned work or expected evidence is not exit evidence.

## 4. Accountabilities, independent assessment, and approval

For each scope, name and record delegated authority for: accountable project owner/delegate; preparer/executor; independent assessor/reviewer; gate approver/authority; required specialists; resource/data owner; and evidence custodian. State each person's scope, qualification basis where material, access, conflicts, and decision responsibility. The accountable owner is responsible for scope and resourcing; the assessor evaluates evidence and reports findings; the approver/gate authority makes the gate disposition. Do not collapse these responsibilities by assumption.

The preparer/executor cannot be the sole independent assessor of consequential work. Where Roadmap/GDODR, policy, or risk requires independent assessment, identify a qualified assessor who did not execute the assessed work and record their assessment separately. Approval does not erase assessor findings. Permission from a resource/data owner is separate from project delegation. No project appointment or record confers legal, regulatory, clinical, institutional, or third-party authority.

## 5. Execution authorization is separate

Before any controlled execution, obtain explicit authorization from the competent authority for the specific action, scope, candidate/source revision, environment, resources/data, permitted methods, duration, and stop conditions. Record authorization identity, basis, date, constraints, and evidence link. Gate-requirement approval, plan acceptance, assessment, gate disposition, or this record does not itself authorize implementation, testing, data access, deployment, release, or external action. A gate approver may authorize a next step only when that authority and action are explicit and within delegated scope.

## 6. Evidence provenance and integrity

Each evidence item must have a stable ID and location and identify its creator/source, creation or acquisition time, collection method, applicable scope/revision, tools/configuration where relevant, transformations or redactions, custodian, access/permission basis, and relationship to criterion IDs. Preserve original/raw evidence and transformation history where lawful and permitted. Bind evidence using a versioned manifest and file size plus cryptographic hash where available; record integrity checks and any custody/access changes. A hash supports identity/integrity checking but does not establish truth, completeness, permission, or acceptance.

## 7. Disposition vocabulary and no implicit pass

Keep document-control status, work progress, assessment result, acceptance, execution authorization, and gate disposition as distinct fields. Use explicit, attributable gate outcomes: PASS/EXIT only when all applicable exit criteria are evidenced and the authorized gate authority records the decision; HOLD/BLOCKED when prerequisites, permissions, evidence, or decisions are missing; FAIL/NO-GO when criteria fail or risk is unacceptable; REWORK when corrective work is required; INCONCLUSIVE/INVALID when evidence cannot support a valid determination; N/A only with criterion-level rationale and authorized scope disposition; and WAIVED only for an explicitly identified criterion with competent risk acceptance, limits, evidence, and review/expiry trigger. Record exceptions/deviations separately with reason, impact, risk owner, compensating controls, limits, approver, and review trigger. A waiver or exception cannot override protected rules or missing legal/data/resource permission.

No progress, completion, test result, review, approval, silence, elapsed time, manifest, or prior gate outcome implicitly passes another gate or criterion. Missing or failed evidence is not a pass. Preserve failures and original evidence. A gate may be recorded PASS/EXIT only through an explicit gate decision record; this requirement baseline records no such decision.

## 8. Corrective action, retest, and audit trail

Link each failure, blocked item, exception, and assessor finding to a tracked corrective action with owner, due/trigger, affected criteria/gates, root-cause or rationale, proposed change, and closure evidence. Preserve the original result. Retest or reassess against the same bound criteria and identify the new candidate/source/environment and evidence; do not overwrite prior evidence or convert a failed result by editing its record. Return to the earliest affected gate and repeat later affected decisions in canonical order.

Maintain an attributable, dated, access-controlled audit trail of scope changes, source versions, evidence additions/replacements, reviews, findings, approvals, authorizations, dispositions, and supersession. Retain the decision record or equivalent identity evidence, hashes/manifests, prior versions, and links to the controlling DCR. Corrections are append-only or issued as a versioned successor with reason and preserved predecessor; no silent overwrite.

## 9. Change control and status boundary

Changes to gate definitions, criteria, source baselines, role/authority assignments, outcome vocabulary, evidence rules, or this requirement set require a DCR and impact assessment before use. Changes to application code, executable configuration, schema, build/deployment, or operational controls require the applicable engineering change control in addition to documentary control. Update affected plans, gate packages, evidence manifests, release index, and status records; preserve previous versions and snapshots. Reassess affected evidence from the earliest impacted gate. No change may merge, rename, bypass, reorder, or deem a canonical gate passed.

## 10. Current disposition

PA-FU-04 is complete for documentary gate-governance requirement definition and verification under delegated authority. This is not gate execution, gate-specific readiness evidence, an independent review, execution authorization, or a gate disposition. No individual gate has been recorded as passed; S0-G0 and G0-G10 remain NOT PASSED absent their own scope-bound evidence and explicit authorized decisions. Actual role appointments, permissions, evidence packages, assessments, execution authorizations, and gate decisions remain future scope-specific work. No application implementation, tests, scientific validation, or repository migration is authorized or claimed by this record.
