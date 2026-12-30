# V3 Technical Specification Standard

**Version:** 1.0  
**Status:** ACTIVE WORKSTREAM STANDARD  
**Authority:** D03 Catalog v1.0; owner-accepted D02 rev15.13 and D04; execution plan rev1.1.

## Shared contract rules

- Component IDs and responsibilities follow approved D04 A-01…A-17. Components are logical modules in one local modular application; they do not imply independent services or processes.
- Every interface is versioned and typed. Requests carry stable identifiers and correlation IDs. Outputs carry explicit status, provenance references, limitations, and stable errors. Reject unknown fields and validate before side effects.
- Material records are immutable after publication. Corrections create a versioned successor linked with `supersedes`. A failed mutation is atomic.
- Keep decision, work, check, maturity, acceptance, currency, and issue states independent. A document or code artifact cannot promote runtime capability or acceptance.
- Preserve source claim, fact, observation, evidence, inference, hypothesis, recommendation, conclusion, uncertainty, conflict, and missingness as distinct concepts. Numeric scientific values are finite and unit-qualified where applicable.
- Errors include stable code, safe message, correlation ID, retryability, and next action. Do not expose stack traces, secrets, or full scientific payloads. Retry only bounded idempotent transient operations. Report partial side effects explicitly.
- A-12 owns the future technical authorization contract; current runtime has no authentication/authorization behavior. Loopback binding is not identity. Protected operations must fail closed when A-12 is implemented. No legal/licensing/authority/organizational governance decisions are encoded.
- Provenance specifications bind relevant source hashes, versions, method/configuration versions, timestamps, and inputs. Runtime provenance coverage is bounded by WP-4.1/4.3 evidence; provenance does not establish scientific validity.
- Logs capture operational metadata and exclude secrets and sensitive payloads. Durable audit is A-15 and must not be inferred from ordinary application logs.
- No numeric SLA is established by the approved architecture; performance thresholds must be set in an evidence-backed work package. Bound input, concurrency, retries, parsing, and execution resources.
- **Current scope disposition (2026-12-21):** `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` authorizes advisory patient-specific CDSS with qualified-professional review and actual patient records. Technical readiness is not established. Synthetic datasets remain mandatory for development, demonstrations, tests, benchmarks, and other non-production evaluation. Clinical validation claims require separate evidence.

## Cross-component interface matrix

The initial implementation uses ten logical interfaces within one process: UI/API, API/application, application/domain, application/orchestration, domain/persistence, ingestion/provenance, evidence/quality, export/A-11, security/entry points, and composition/persistence. Each uses the canonical command/result/error, correlation, provenance, serialization and authorization contracts in TS-V3-API, APPLICATION, DOMAIN, PERSISTENCE, EVIDENCE, COMPOSITION and A-12. Unsupported interfaces remain capability-disabled: no provider orchestration, protected action, server cancellation, result lookup, or export route may be advertised until its typed port and entry-point contract exist.

Interface compatibility requires matching schema ID/version and semantics at both ends. An adapter may translate representation but may not drop uncertainty, contradiction, missingness, units, provenance, limitations, authorization decision or lifecycle state. Contract tests use the same synthetic fixture at each boundary and assert stable error mapping, correlation propagation, cancellation/timeout meaning, idempotency policy, and lossless round trip. Version mismatch fails before side effects.

## Required specification sections

Each `TS-V3-*` specification documents: purpose/responsibility; scope/exclusions; D03/D02/D04 references; owner and dependency boundaries; interfaces and input/output schemas; data/state lifecycle; processing/validation rules; errors and failure/recovery; technical security, integrity, provenance, and observability; performance/configuration/deployment; measurable acceptance criteria; verification and evidence; ordered implementation tasks and dependencies; and current maturity/status. Mark a dimension `NOT APPLICABLE` only with a component-specific reason.

## Status rules

- `COMPLETE — VERIFICATION PENDING`: design contract is sufficiently detailed for its named scope; implementation/runtime evidence remains separate.
- `PARTIALLY COMPLETE`: an existing spec or capability is bounded and at least one required contract area is still absent.
- `BLOCKED BY SPECIFIC DEPENDENCY`: exact missing decision, source, interface, or prerequisite is stated.
- `MISSING`: no usable specification exists.
- `COMPLETE — VERIFIED`: only after all applicable criteria pass with linked evidence.
- `NOT APPLICABLE`: the dimension is irrelevant to the component and the reason is documented.

## Handoff rule

The specification register is the canonical index. A component cannot be called implementation-ready if its specification is partial, missing, blocked, or its dependencies are unresolved. A complete set of design documents does not imply implementation authorization or runtime verification.
