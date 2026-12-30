# TS-V3-DOMAIN — Domain and Scientific Record Contracts

> **Scope reconciliation notice (2026-12-21):** This contract's blanket exclusion of patient data and clinical recommendations is superseded by owner decision `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`. Domain changes for the expanded scope require versioned reconciliation, including patient/general-knowledge separation and distinct system output, professional review, final decision, and action records. No such capability is established by this notice.

**Version:** 1.0 | **Status:** COMPLETE — VERIFICATION PENDING | **Work:** WP-4.1, Plan Phases 4 and 6

## Purpose and boundaries

> **Supersession note (2026-12-21):** This contract's blanket patient-data and clinical-recommendation exclusions are superseded by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`. Reconcile the domain model for patient/general-knowledge separation and distinct system output, professional review, final decision, and action records before implementing that scope. No such capability is established here.

Defines immutable typed domain records for evidence-linked assessments and scientific observations. Standard-library domain has no transport, persistence, provider, configuration, or orchestration dependencies. Synthetic examples only; structural validation does not establish scientific validity.

## Interfaces and data

Types: Evidence, Claim, ClaimEvidenceLink, Assessment, EvidenceConflict, ScientificRecord, Quantity, MissingValue, SourceMetadata, ProvenanceLink, QualityFlag and enums. IDs are stable and namespaced. Source external identity includes namespace/id/version. Values are finite Decimal/string/bool/Quantity/MissingValue. Censored values require limit and unit; missingness never becomes zero. Derived records require method/version, parameters, assumptions and input lineage. Supersession creates a successor; uncertain duplicates never auto-merge.

### Canonical scientific serialization

The canonical media type is UTF-8 JSON with schema identifier pharma-expert.scientific-record and integer schema_version. Object keys are sorted for hashing; no insignificant formatting is included in the digest input. Decimal values serialize as tagged decimal strings, quantities as tagged decimal value plus UCUM-compatible unit and declared dimension, and missing values as tagged reason plus required censoring limit/unit where applicable. Datetimes use UTC RFC 3339 with an explicit offset. Unknown fields and unknown tagged values fail closed.

Every record contains stable namespaced id, record version, kind, nature, source identity/version, values, provenance links, quality flags, and optional supersession. Derived records additionally contain method identity/version, parameters, assumptions, and input record IDs/hashes. Claims, evidence, assessments, contradictions and conclusions remain separate typed records or fields; codecs must not flatten them into generic text. Canonical serialization is versioned independently of database schema. Readers reject unsupported future versions without mutation. Compatible additive evolution requires a new schema version and an explicit reader; destructive migration requires a separately planned migration.

## State and validation

Records are immutable after publication. Assessment/record correction is a versioned successor. Construction rejects invalid IDs, enum values, units/dimensions, missing limits, bad digest syntax, broken lineage and absent derived method metadata. Conflict and uncertainty are preserved. Source URI syntax is constrained to HTTP(S) references without embedded credentials or absolute URNs; whitespace and malformed authorities are rejected. Quantity values and original values must be finite Decimal instances; original units must match the declared dimension. Censored limits are finite, non-negative Decimals. Unsupported dimension labels are rejected rather than accepted from caller metadata. These checks are structural only and do not establish that a source is reachable or a measurement scientifically valid.

## Errors and recovery

Typed validation errors occur before persistence. Repository owns transaction/rollback behavior; domain does not perform recovery I/O.

## Security, provenance and observability

No secrets, identity, clinical recommendation, patient data, I/O or logs in domain. Preserve source version, technical locator, method identity and hashes.

## Dependencies and performance

Python standard library; no numeric SLA. Bounded collection sizes are enforced at API/repository boundary.

## Acceptance and verification

Unit/property tests cover valid and invalid constructors, dimensions, missing/censored values, provenance, duplicates, conflicts and supersession. Existing WP-4.1 records document bounded evidence; no new run claimed. Evidence binds exact build, tests, synthetic fixtures and limitations.
