# PA-FU-02 Greenfield Verification and Validation Strategy

Record ID: VV-STRATEGY-PA-FU-02-2026-10-24-01  
Version: 1.0  
Status: REQUIREMENT BASELINE APPROVED UNDER DELEGATION; PACKAGE EXECUTION DEFERRED  
Authority: Explicit owner delegation recorded in PA-FU delegated approval record v1.0  
Change record: DCR-PA-FU-003

## 1. Purpose, scope, and boundary

This is a greenfield strategy for an application to be built from zero. It defines how later bounded packages will plan, authorize, execute, assess, and accept verification and validation evidence. There is no existing application candidate to evaluate. No application tests, implementation, or scientific/intended-use validation were performed for this record.

The strategy uses the project gate order **S0-G0 → G0 → G1 → G2 → G3 → G4 → G5 → G6 → G7 → G8 → G9 → G10** and the existing gate definitions. It does not amend their meaning or imply that any gate passed. Each implementation or evaluation package must set its own bounded objectives, targets, scope, and authorization before execution.

## 2. Staged V&V lifecycle

| Stage | Required planning or evidence | Exit decision |
|---|---|---|
| A. Intended use and requirements | Identify user groups, intended use, excluded use, operating context, hazards/risks, stakeholder needs, requirements and unique IDs. Define which claims need verification versus validation. | Authorized scope and approved, versioned requirements are suitable to design against; unresolved authority, rights, or safety assumptions are held. |
| B. Architecture and design assurance | Bind architecture/design revisions to requirements; record key risks, controls, interfaces, data flows, security/privacy boundaries, and planned verification methods. Review higher-risk design independently. | Design reviews and planned evidence cover applicable requirements and risks; open decisions have an owner and hold condition. |
| C. Package and build verification | For each bounded implementation package, bind source revision, dependencies, build inputs, configuration, and output identity. Execute approved unit/component, static, interface/contract, and build checks selected by risk. | Required package checks meet predeclared criteria; failures and deviations are dispositioned; evidence is reproducible enough for the package. |
| D. Integration and system verification | Exercise approved component interactions and end-to-end system requirements in a controlled environment using versioned fixtures. Include failure, recovery, access-control, and performance checks where requirements and risks call for them. | In-scope requirements have objective verification evidence or an approved N/A rationale; blocking defects are resolved or the package is held. |
| E. Intended-use validation | Use representative, rights-cleared tasks and users/qualified evaluators to assess fitness for the declared intended use. Define domain/scientific validity methods and expert qualifications in the bounded package. Keep validation distinct from verification and from product approval. | Predeclared intended-use criteria are met for the exact candidate and scope, or the decision is no-go/conditional with explicit limits and authority. |
| F. Release and lifecycle evidence | Recheck the exact release candidate manifest, traceability, risk and defect dispositions, deployment/rollback readiness, approvals, and monitoring/maintenance plan. Preserve post-release change and incident evidence. | Gate authorities record explicit decisions for the exact candidate and scope; later lifecycle changes return to affected checks/gates. |

The stages organize evidence and do not replace the canonical gates. A package may combine stages only when its scope, risks, entry/exit evidence, roles, and gate authority make that combination traceable and defensible.

## 3. Traceability and candidate identity

Maintain bidirectional links from each approved requirement and risk control to design elements, verification/validation methods, criteria, run records, findings, defect/change records, and final decisions. Every in-scope requirement must have one of: (a) a planned, approved method and acceptance criterion; (b) objective evidence for the exact candidate; or (c) an authorized N/A/exclusion rationale. Traceability is measured as the count and percentage of applicable requirements with complete links; target for a package exit is 100% linked, with no unapproved exclusions.

Before a run is authorized, identify the candidate to the degree available for its lifecycle stage: repository commit/snapshot; source and build artifact SHA-256; build procedure/toolchain; dependency lock or inventory; configuration; model/provider/endpoint versions when relevant; data and fixture IDs/versions/hashes; and environment image or version inventory. Record fields not yet applicable as pending, with an owner and closure stage. Never claim an unidentified or changed candidate has the evidence of another candidate.

## 4. Environment, data, and fixture controls

Each package records environment purpose, isolation, operating system/runtime/tool versions, service/provider dependencies, network/access boundaries, clock/locale settings where material, and relevant configuration hashes. Record deviations and determine whether they limit results. Protect secrets; bind a secret reference/version without copying secret values into evidence.

For every dataset, prompt/task set, fixture, benchmark, or external service input, record source, owner, version, hash where permitted, license/consent/contract or other rights basis, permitted purpose, access restrictions, privacy/security classification, retention/disposal rule, and any transformation/sampling lineage. Rights/access must be evidenced by the controlling owner; project delegation cannot create third-party permission. Use synthetic or otherwise authorized fixtures when rights for representative data are absent. Record fixture selection and known representativeness limits.

## 5. Measurable acceptance criteria

Each bounded package approves its own numeric product thresholds and measurement methods before execution. Criteria must state metric, unit, denominator/population, sampling method, calculation, threshold, uncertainty/tolerance, exclusions, and decision rule. Do not derive thresholds after observing outcomes. Product-specific performance, scientific, retrieval, safety, or intended-use limits remain deferred until requirements and package scope are known.

Minimum process exit criteria for a verification/validation package are measurable and mandatory:

- 100% of applicable approved requirements are mapped to an approved method and criterion, and to a result/evidence record or authorized N/A at exit.
- 100% of high/critical risk controls designated for the package have evidence and a recorded assessment; no unmitigated high/critical issue is silently accepted.
- 0 open blocker/critical defects at acceptance. Every other open defect has severity, impact, workaround, risk acceptor, owner, target disposition, and explicit acceptance or hold.
- 100% of used datasets/fixtures have an evidenced rights/access disposition and version identity before use.
- 100% of runs identify candidate, environment, procedure, inputs, evaluator, timestamp, raw output, deviations, and evidence hashes sufficient to distinguish reruns.
- 100% of failed or inconclusive checks have a recorded disposition and retest/waiver decision; no result is omitted from the package summary.

These are process-completeness criteria, not proof that the application meets its intended use. A package may add stricter scope-specific exit criteria but may not weaken these without an explicit, authorized change and rationale.

## 6. Roles, authorization, and assessment

Before execution name the package owner/authorizer, preparer/executor, evaluator, independent assessor, required domain/security/privacy/data-rights specialists, and final acceptor. Record authority and scope for each role. The executor may not be the sole independent assessor of the same evidence. The acceptor must be separate from the executor for consequential or high-risk acceptance; specialist review is required where criteria need that competence. A reviewer assesses evidence and limitations; the gate authority/acceptor records the decision. Neither role is inferred from document authorship.

Each run requires a separate written authorization identifying candidate or permitted candidate range, scope, environment, fixtures/data, procedure, people, evidence destination, stop conditions, and allowed actions. A strategy, approved criterion, ADR acceptance, or gate plan is not execution authorization. Any scope/input/threshold/environment change after authorization triggers impact assessment and, where material, a new authorization.

## 7. Evidence, defects, failures, and retest

Preserve approved plan/procedure versions; source/build/environment/input manifests; authorization; raw outputs and logs; evaluator notes; deviations; calculations; assessor findings; defect records; retest links; and acceptor/gate decisions. Use immutable or access-controlled storage and record SHA-256 values where permitted. Evidence must identify author, timestamp, candidate, version, and provenance.

Record each failed, blocked, inconclusive, or invalid run. Do not delete or overwrite failed evidence. Link corrective changes to affected requirements and prior findings; define retest scope from impact analysis and include regression checks for unaffected-but-at-risk behavior. A retest uses a new run ID and candidate identity. A passed rerun does not erase the earlier failure. Waivers are explicit, bounded, reasoned, risk-accepted by competent authority, and have an expiry/review trigger; no waiver converts missing evidence into a pass.

## 8. Stop rules and current status

Stop and hold affected work for missing authority or rights, candidate/manifest mismatch, loss of evidence integrity, unapproved scope change, unmitigated critical risk, environment mismatch, or a failure that meets the package stop threshold. Record impact, notify the designated authority, preserve evidence, and resume only under a recorded disposition and, where needed, new authorization.

This strategy is approved as a planning requirement baseline. It does not define final application-specific test targets, identify a candidate, establish data rights, authorize execution, provide assessment/acceptance evidence, or pass a gate. **No tests were run and no scientific validation was performed.**
