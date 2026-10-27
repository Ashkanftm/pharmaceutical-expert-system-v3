# Architecture decisions

## Evidence-linked assessment boundary

Decision:
Keep Evidence, Claim, Assessment, Provenance, Uncertainty, and EvidenceConflict as explicit records. An assessment references only evidence already linked to its claim. Claim review status remains independent from assessment outcome.

Reason:
The separation preserves traceability and prevents a workflow status from being mistaken for a scientific or clinical conclusion.

Impact:
Adapters must supply explicit evidence links, provenance, outcome, uncertainty, and rationale. No automatic clinical or scientific inference occurs in the domain or application layers.

Status:
ACTIVE

Supersedes:
None

Date:
2026-10-27

## Repository boundary

Decision:
Application use cases depend on an `AssessmentRepository` protocol. The initial in-memory implementation is a replaceable adapter.

Reason:
This keeps persistence details out of domain rules and allows durable storage to be added without changing assessment semantics.

Impact:
The current process loses records on restart. Future persistence adapters must preserve uniqueness and lookup behavior.

Status:
ACTIVE

Supersedes:
None

Date:
2026-10-27
