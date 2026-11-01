# WP-3.2 Approved Work Package Specification

**Record status:** Controlled scope specification based on recorded owner verbal direction; not a signed approval instrument.

## Basis and authority

The active **V3 owner project authority delegation (2026-10-31)** in [`docs/DECISIONS.md`](../DECISIONS.md) is the authority basis for preparing and maintaining this controlled project specification. That decision preserves owner ownership and delegates project access/modification, project-related process execution, and authority to change protected project components and governance rules, limited to this project.

This specification records the owner's attributable project-conversation direction at **2026-10-31T20:48:16Z** accepting WP-3.2 as a foundational, runnable application skeleton rather than a production-complete system, with maturity added by later work packages. At the same timestamp, the owner accepted a roadmap-based closure approach and the following exit gate wording:

> application starts, responds, fails safely and can be tested reproducibly

The scope acceptance in this specification is limited to those verbal/chat statements dated **2026-10-31T20:48:16Z**. The authority decision above supports preparing and maintaining this controlled project record; it does not expand the accepted WP-3.2 scope. This is a contemporaneous written specification of the recorded verbal/chat direction, not a claim that a separately signed WP-3.2 specification existed. Earlier status evidence states that no separate owner-approved WP-3.2 specification was located. This record does not retrospectively make the execution team's detailed criteria owner-approved requirements.

## Supported foundational scope

WP-3.2 provides the minimum runnable and reproducibly testable application skeleton needed to meet the quoted gate. Within that foundation, scope includes:

- a documented application entry point and basic configuration loading;
- predictable validation of invalid startup configuration before service;
- basic liveness and readiness responses after local runtime composition;
- safe, predictable HTTP error responses;
- request correlation and basic structured diagnostics that avoid sensitive payloads and exception internals;
- automated integration and local process lifecycle evidence for start, response, safe failure, stop/restart, and reproducibility.

Closure is assessed using the accepted roadmap-based approach and the quoted gate. Technical evidence must be attributable to the implementation under assessment; a document alone does not establish runtime behavior.

## Explicit boundaries

WP-3.2 is a foundation package, not production-complete software. The following are out of scope unless separately specified and approved in a later applicable work package or decision:

- production-scale hardening or release qualification;
- comprehensive security certification, performance/load qualification, or exhaustive observability/error taxonomies;
- scientific computation, pharmaceutical workflows, clinical capability or claims, AI reasoning, or specialist capability;
- durable audit or external service/database availability as a condition implied by local readiness.

This specification does not assign requirements or package numbers to later work.

## Assessment aid and approval limits

[WP-3.2 acceptance criteria](WP-3.2-acceptance-criteria.md) contains a 14-item mapping of roadmap items into detailed foundational criteria. It is an **implementation-team-authored assessment aid** used to organize evidence. The owner's recorded acceptance supports the foundational scope, roadmap-based closure approach, and exit-gate wording above; it does **not** establish independent owner approval of each of the 14 detailed criteria or their minimum-evidence formulations. The [assessment addendum](WP-3.2-assessment-addendum.md) and execution report are implementation/evidence records, not independent owner approvals.

The recorded verbal direction does not supply verified legal identity or title, a signed approval, an authority register, or item-by-item approval. This specification must not be represented as curing those gaps. Any formal process requiring those artifacts remains subject to that process and competent authority.

## Record control

Created 2026-11-01 from the attributable conversation statements and the existing WP-3.2 roadmap, implementation, report, acceptance-criteria, and addendum records. No signature, meeting, identity, title, or unrecorded approval is asserted.
