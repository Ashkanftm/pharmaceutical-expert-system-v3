# Proposed ECR lifecycle and workflow

**Status:** TEMPLATE / PROPOSED - NOT APPROVED FOR OPERATION. Authority: PA-00C Addendum section 7; delegated readiness requirements sections 2, 4-8; GDODR risk/authority/status principles. A DCR-only documentary change does not authorize application implementation.

## Lifecycle

1. Register: assign an immutable change ID only after a competent process owner adopts the convention. Until then use TEMPLATE-ID. Record requester, timestamp/timezone, objective, scope, exclusions, baselines and linked requirements/decisions.
2. Screen/classify: documentary (DCR), executable/software/configuration/schema/build/deployment/operational control (ECR), mixed (linked DCR+ECR), or protected-control/authority change (hold for explicit control-owner and owner authorization). Classification grants no permission.
3. Assess impact/risk: record requirements, gates, data/rights, security/privacy/safety, architecture, operations, dependencies, environment, evidence invalidation, reversibility, likelihood/severity, controls, residual risk, stop/rollback triggers and risk owner.
4. Review/authorize: preparer submits; resource owner grants access separately; qualified independent reviewer assesses material/high-risk changes; domain/security/privacy/data-rights specialists review as required. Competent change authority authorizes exact action, candidate, environment, duration, outputs and stop conditions. Protected-control owner separately authorizes changes in their remit. No self-authorization.
5. Plan/implement: preserve baseline; link approved plan and configuration; record start/stop and deviations. Authorization is specific and bounded.
6. Verify: executor records conformance evidence against requirements/design; retain failures.
7. Validate: qualified evidence addresses stated intended use, distinct from verification and execution. N/A requires rationale and authorized disposition.
8. Accept: designated acceptor decides exact deliverable/scope and records conditions/limits. Acceptance does not itself authorize deployment/release.
9. Rollback/rework: define triggers and responsible authority before execution; stop on boundary breach, permission loss, unexpected impact, integrity mismatch or unsafe condition. Preserve failure and rollback evidence; reassess earliest affected criterion.
10. Close: close only when reviews, evidence, deviations, residual risks, disposition, manifest/readback and follow-up owners are recorded. Link superseding records; never overwrite history.

## ECR template fields

TEMPLATE - NOT AN ECR: proposed ID; version; requester; timestamp/zone; status; class; reason/objective; scope/exclusions; exact source/candidate baseline; linked requirements/gates; affected files/resources/data; permission basis; impact and risk analysis/owner; evidence invalidation; alternatives; implementation plan; verification plan; validation plan; reviewers/conflicts; authorizing authority/action/scope/expiry; stop/rollback plan; execution log; deviations/failures; acceptance decision; residual risks; closure; manifest IDs; related/superseded records.
