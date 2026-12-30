"""Build deterministic Phase 2 Steps 28-38 candidate design evidence.

Controlled source registers are read-only inputs. Generated records are derived design
evidence and do not amend Catalog, D02, D04, or the main execution plan. The
keyword/rule-based derivation is not an independent semantic adjudication and must
not be used by itself to claim Step 28, 30, 34, or 39 completion.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs/controlled_sources/Document_02_rev15.13_OWNER_APPROVED_MAIN_CONTROLLING_Package/Source_Registers"
OUT = ROOT / "evidence/p2_01"
CATALOG_HASH = "87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b"
TODAY = date.today().isoformat()

FILES = {
    "reverse": "Independent_174_Reverse_Obligation_Coverage.csv",
    "forward": "Independent_127_Obligation_Ledger.csv",
    "components": "Independent_127_Component_Responsibility_Review.csv",
    "at": "Independent_127_AT_Topic_Definition_Crosswalk.csv",
}

SPEC = {
    "A-01": "TS-V3-API.md#canonical-transport-contract",
    "A-02": "TS-V3-UI.md#2-interaction-and-navigation-model",
    "A-03": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-03-domain-capability-registry",
    "A-04": "TS-V3-APPLICATION.md#command-and-result-boundary",
    "A-05": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-05-model-tool-router-and-execution-scheduler",
    "A-06": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-06-source-document-and-retrieval-services",
    "A-07": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-07-evidence-qualification-service",
    "A-08": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-08-claim-evidence-graph-and-assessment-service",
    "A-09": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-09-scientific-reasoning-and-synthesis-service",
    "A-10": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-10-experiment-observation-and-failure-service",
    "A-11": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-11-artifact-and-project-memory-service",
    "A-12": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-12-policy-identity-and-authorization-service",
    "A-13": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-13-decision-and-change-control-service",
    "A-14": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-14-evaluation-observability-and-quality-service",
    "A-15": "TS-V3-EVIDENCE.md#shared-provenance-and-audit-event-model",
    "A-16": "TS-V3-COMPONENTS-A03-A17.md#ts-v3-a-16-pharmaceutical-lifecycle-capability-pack",
    "A-17": "TS-V3-QUALITY.md#acceptance-and-verification",
}

BOUNDARY_CLAUSES = {
    "L02-S06-C02": "Technical ownership and read/write/execute separation applies; external authority remains owner-handled.",
    "L02-S06-C03": "Technical mission, resource, and operation prerequisites apply; legal or institutional approval is excluded.",
    "L02-S06-C04": "External approval workflow is excluded; explicit user confirmation may apply only to supported local actions.",
    "L02-S06-C06": "Technical local resource access applies; external disclosure and governance workflows remain disabled.",
    "L02-S06-C07": "Synthetic educational output evaluation applies; consequential-person decision workflows are excluded.",
    "L03-S10-C05": "Project-document governance is excluded; runtime IDs and versioning apply only when independently required.",
}

def read(name: str) -> list[dict[str, str]]:
    with (SRC / FILES[name]).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = fields or list(rows[0])
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)

def reviewed_overlay(path: Path, stable_id: str, generated: list[dict[str, str]],
                     review_marker: str = "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION") -> list[dict[str, str]]:
    """Preserve explicit row decisions in the prior generated register.

    Only rows carrying the explicit review marker are overlaid. Rule-derived rows are
    regenerated, while reviewed fields are retained by stable source ID.
    """
    overlay_path = OUT / "P2-28_REVIEWED_DECISION_OVERLAY.csv"
    prior: dict[str, dict[str, str]] = {}
    prior_source: dict[str, Path] = {}
    # The explicit review overlay is authoritative over the previously generated
    # register, which may legitimately be stale after an adjudication changes.
    for candidate in (path, overlay_path):
        if not candidate.exists():
            continue
        with candidate.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None or stable_id not in reader.fieldnames:
                raise ValueError(f"review overlay missing stable key {stable_id}: {candidate}")
            if len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise ValueError(f"duplicate overlay columns: {candidate}")
            seen_in_file: set[str] = set()
            for r in reader:
                if None in r or any(value is None for value in r.values()):
                    raise ValueError(f"malformed overlay CSV row: {candidate}")
                if r.get("Decision") == review_marker and r.get(stable_id):
                    key = r[stable_id]
                    if key in seen_in_file:
                        raise ValueError(f"duplicate reviewed decision for {key}: {candidate}")
                    seen_in_file.add(key)
                    if key in prior and prior_source[key] == candidate and any(prior[key].get(k) != r.get(k) for k in prior[key]):
                        raise ValueError(f"conflicting reviewed decisions for {key}")
                    prior[key] = r
                    prior_source[key] = candidate
    protected = {"Disposition", "Scope", "Rationale", "Decision", "Work",
                 "Check", "Maturity", "Acceptance", "Currency", "Issue",
                 "Source_Span", "Derived_Atomic_IDs"}
    for row in generated:
        old = prior.get(row.get(stable_id, ""))
        if old:
            for key in protected & row.keys() & old.keys():
                row[key] = old[key]
            if old.get("Decision") == review_marker:
                # Keep explicit adjudication evidence and statuses as entered.
                row.update({k: old.get(k, row.get(k, "")) for k in protected if k in row})
                for key in ("Source_Span", "Forward_ID", "Forward_Relationship", "D02_Status_Preserved", "Derived_Atomic_IDs"):
                    if key in row:
                        row[key] = old.get(key, row[key])
    # Persist the review-only fields separately. This deterministic overlay is
    # authoring data, not another generated source register.
    if prior:
        fields = [stable_id, "Source_Span", "Forward_ID", "Forward_Relationship",
                  "D02_Status_Preserved", "Derived_Atomic_IDs", "Disposition", "Scope",
                  "Rationale", "Decision", "Work", "Check", "Maturity",
                  "Acceptance", "Currency", "Issue"]
        write_csv(overlay_path, [{k: prior[key].get(k, "") for k in fields} for key in sorted(prior)], fields)
    return generated

def apply_row_overlay(filename: str, key: str, generated: list[dict[str, str]]) -> list[dict[str, str]]:
    """Apply explicit row-level authoring decisions after deterministic generation."""
    path = OUT / filename
    if not path.exists():
        return generated
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or key not in reader.fieldnames:
            raise ValueError(f"row overlay missing key {key}: {filename}")
        overlay = list(reader)
    if any(not row.get(key) for row in overlay) or len({row[key] for row in overlay}) != len(overlay):
        raise ValueError(f"duplicate row overlay key in {filename}")
    by_key = {row[key]: row for row in overlay}
    generated_keys = {row[key] for row in generated}
    if not set(by_key) <= generated_keys:
        raise ValueError(f"row overlay contains stale {key} in {filename}: {sorted(set(by_key)-generated_keys)}")
    for row in generated:
        if row[key] in by_key:
            row.update(by_key[row[key]])
    return generated

def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()

def ids(text: str) -> list[str]:
    return sorted(set(re.findall(r"A-\d{2}", text)))

def classify(row: dict[str, str], duplicate: bool) -> tuple[str, str, str]:
    text = row["Verbatim_Catalog_Obligation_Unit"].strip()
    lower = text.lower()
    status = row["Reverse_Coverage_Status"]
    if re.match(r"^L\d{2}-S\d{2}-C\d{2}(?:-D\d{2})?\s+", text):
        return "HEADING", "NOT_APPLICABLE", "Catalog structural heading; retained for lineage and creates no independent product duty."
    if "EXPLICIT PRODUCT-SCOPE EXCLUSION" in status:
        return "EXPLICIT_EXCLUSION", "NOT_APPLICABLE", "D02 explicitly excludes product-feature coverage; V3 boundary is preserved."
    if duplicate:
        return "OVERLAP_DUPLICATE", "TRACE_ONLY", "Text duplicates another source unit; the first stable source ID owns realization while this row retains lineage."
    if any(x in lower for x in ("only if", "unless", "except", "must not", "shall not", "without ")):
        return "RESTRICTION_EXCEPTION", "APPLICABLE", "Normative condition or restriction constrains the related behavior and is verified as a negative case."
    if any(x in lower for x in ("must ", "shall ", "should ", "required", "requires ", "is responsible", "will ", "must be able", "capability")):
        return "OBLIGATION", "APPLICABLE", "Normative or capability-bearing statement requires a concrete design realization."
    if lower.startswith(("for example", "examples", "this includes", "including")):
        return "CONTEXT_RATIONALE", "TRACE_ONLY", "Illustrative context qualifies the parent clause and is preserved without inventing a separate duty."
    if any(x in lower for x in ("is envisioned", "intended scope", "refers to", "means ", "is defined", "represents")):
        return "IDENTITY_PRINCIPLE", "APPLICABLE", "Catalog identity or principle constrains Professor behavior and evaluation even when it is not a standalone feature."
    if text.endswith(":") or len(text.split()) < 6:
        return "CONTEXT_RATIONALE", "TRACE_ONLY", "Short label or lead-in supplies context for adjacent source units."
    return "OBLIGATION", "APPLICABLE", "Declarative Catalog statement defines required knowledge, behavior, capability, boundary, or evaluation semantics."

def semantic_disposition(row: dict[str, str], duplicate: bool) -> tuple[str, str, str]:
    """Adjudicate against D02 disposition fields and explicit V3 boundary."""
    disp, scope, rationale = classify(row, duplicate)
    oid = row.get("Obligation_ID", "")
    if oid == "L01-S01-C06-O05":
        return "OBLIGATION", "APPLICABLE", "Product scope and responsibility/authority/access/execution/safety/legal/governance boundaries apply as an invariant; external owner workflows excluded."
    if row.get("Obligation_ID") == "L01-S01-C06-O03":
        return "CONTEXT_RATIONALE", "TRACE_ONLY", "Exact Catalog fragment This version of C06 is frozen; is frozen-version provenance metadata retained for traceability only, consistent with C05-O29 and C06-O02."
    status = row["Reverse_Coverage_Status"]
    mechanism = row.get("Current_or_Proposed_Realization", "")
    boundary = row.get("Control_Boundary", "")
    catalog_id = row["Catalog_ID"]
    text = row["Verbatim_Catalog_Obligation_Unit"].strip()
    # L03 is project-document governance and is explicitly excluded by the root
    # boundary. Runtime primitives are traced elsewhere only where independently
    # required by an in-scope L01/L02 duty.
    if catalog_id.startswith("L03-") and ("project-document" in mechanism.lower() or "project-document" in boundary.lower()):
        return "EXPLICIT_EXCLUSION", "NOT_APPLICABLE", (
            "D02 realization explicitly excludes project-document governance from the product build;"
            " external owner-handled governance stays outside runtime. Reuse a runtime primitive only"
            " where independently required by an in-scope L01/L02 source unit.")
    if "EXPLICIT PRODUCT-SCOPE EXCLUSION" in status:
        return "EXPLICIT_EXCLUSION", "NOT_APPLICABLE", "D02 source status explicitly excludes product-feature coverage; no runtime workflow is inferred."
    if duplicate:
        return "OVERLAP_DUPLICATE", "TRACE_ONLY", "Verbatim source text duplicates the first stable unit; retain this ID and trace link without double-counting a duty."
    if row["Obligation_ID"].endswith("-O01") and re.match(r"^L\d{2}-S\d{2}-C\d{2}\s+", text):
        return "HEADING", "NOT_APPLICABLE", "Catalog clause title/heading is retained for lineage and carries no independent obligation."
    if "RESTRICTION" in row.get("Obligation_Type", "").upper() or any(x in (text.lower()) for x in ("only if", "unless", "except", "must not", "shall not", "without ")):
        return "RESTRICTION_EXCEPTION", "APPLICABLE", "D02 records a condition/restriction; verify both its triggering condition and prohibited/required branch without broadening V3 scope."
    if "TRACE ONLY" in status.upper() or "TRACE-ONLY" in status.upper() or "CONTEXT" in row.get("Obligation_Type", "").upper() or disp == "CONTEXT_RATIONALE":
        return "CONTEXT_RATIONALE", "TRACE_ONLY", "D02 source unit is contextual rather than a standalone product duty; preserve parent-clause lineage and do not count as an independent capability."
    if "PRINCIPLE" in row.get("Obligation_Type", "").upper() or disp == "IDENTITY_PRINCIPLE":
        return "IDENTITY_PRINCIPLE", "APPLICABLE", "D02 type and source meaning establish an identity/principle constraint; realize as a cross-cutting behavior invariant, not a standalone feature."
    if not row.get("Recommended_Primary_Component") or row.get("Recommended_Primary_Component") == "NOT ASSIGNED":
        return "CONTEXT_RATIONALE", "TRACE_ONLY", "D02 assigns no runtime primary; source is retained as trace context unless the explicit exclusion above applies."
    return "OBLIGATION", "APPLICABLE", "D02 identifies a concrete realization mechanism and primary component for this source unit; retain it as an applicable atomic duty subject to the stated boundary."

def split_atoms(source_id: str, text: str, disposition: str) -> list[tuple[str, str, str]]:
    if disposition not in {"OBLIGATION", "RESTRICTION_EXCEPTION", "IDENTITY_PRINCIPLE"}:
        return []
    parts = [x.strip(" ;") for x in re.split(r"(?<=[.!?])\s+(?=[A-Z])|;\s+(?=[A-Za-z])", text) if x.strip(" ;")]
    # Lists remain one duty when splitting would lose the governing verb. Only complete
    # independent sentences become derived atoms.
    complete = [p for p in parts if len(p.split()) >= 6]
    if len(complete) <= 1:
        return [(source_id, text, "SOURCE_UNIT_RETAINED_AS_ATOMIC")]
    return [(f"{source_id}-D{i:02d}", p, f"DERIVED_FROM:{source_id};SPAN:{text.find(p)}-{text.find(p)+len(p)}") for i,p in enumerate(complete,1)]

def primary_for(row: dict[str, str]) -> tuple[str, list[str]]:
    primary = ids(row.get("Recommended_Primary_Component", ""))
    support = ids(row.get("Recommended_Supporting_Components", ""))
    # Do not invent component ownership where the controlling source register
    # leaves the primary unassigned. Design anchors can still be selected
    # independently as cross-cutting references.
    return (primary[0] if primary else "NOT_ASSIGNED", support)

def compact(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()

def behavior(atom: str, source: dict[str, str], primary: str) -> str:
    proposed = source.get("Current_or_Proposed_Realization", "").strip()
    control = source.get("Control_Boundary", "").strip()
    if proposed:
        base = proposed
    else:
        base = (
            f"{primary} shall enforce the atomic rule exactly as stated: {compact(atom)} "
            "The responsible operation shall expose the rule through a typed result or "
            "evaluation record, preserve every distinction in the statement, and record "
            "the result version, provenance, limitations, and any unmet condition."
        )
    if control:
        base += f" Boundary: {control}"
    return base

def trigger_for(aid: str, primary: str, atom: str) -> str:
    return (
        f"Invocation of a typed {primary} operation or an A-17 evaluation scenario for {aid} that "
        f"targets atomic duty '{compact(atom)}'."
    )

def inputs_for(aid: str, atom: str) -> str:
    return (
        f"Synthetic fixture {aid}; versioned typed command; correlation ID; declared "
        f"dependency state; oracle statement '{compact(atom)}'; source/method versions "
        "and hashes when applicable."
    )

def expected_for(a: dict[str, str]) -> str:
    if a.get("Catalog_ID") == "L01-S02-C03":
        if a["Atomic_Obligation_ID"].endswith("O01"):
            return (f"{a['Atomic_Obligation_ID']}: Source requirement: {compact(a['Atomic_Text'])}. For a synthetic scenario whose result has a declared scientific basis, context, known limitation, and applicable rule, "
                    "the A-03 evaluation record must expose all four typed fields and identify the rule/version; when any field is absent, return "
                    "UNSUPPORTED or NEEDS_REVIEW with the missing field and provenance, and do not emit a compliant/pass state.")
        return (f"{a['Atomic_Obligation_ID']}: Source requirement: {compact(a['Atomic_Text'])}. Given a professional-standard fixture tagged role=research-educational and environment=local-demo with applicability restricted to "
                "role=licensed-professional/environment=clinical, return NOT_APPLICABLE with the scope mismatch and prohibit any formal-compliance claim; "
                "when applicability metadata is missing, return NEEDS_REVIEW and prohibit pass/compliance output.")
    return (
        f"For {a['Atomic_Obligation_ID']}, the {('identified ' + a['Primary_Component']) if a['Primary_Component'] != 'NOT_ASSIGNED' else 'unassigned-primary'} operation "
        f"for source duty {compact(a['Atomic_Text'])}, the source-specific mechanism is: {compact(a['Behavior_Rules'])} "
        "The result is typed and versioned, identifies provenance and limitations, and records "
        "an explicit unmet/unsupported outcome instead of silently passing when the rule cannot be shown."
    )

def main() -> None:
    reverse, forward, components, topics = (read(x) for x in ("reverse", "forward", "components", "at"))
    assert (len(reverse), len(forward), len(components), len(topics)) == (865, 294, 595, 418)
    forward_by_id = {x["Obligation_ID"]: x for x in forward}
    seen: dict[str, str] = {}
    dispositions=[]; atoms=[]
    for row in reverse:
        oid=row["Obligation_ID"]; text=row["Verbatim_Catalog_Obligation_Unit"].strip(); key=norm(text)
        disp,scope,rationale=semantic_disposition(row, key in seen and bool(key))
        if row["Catalog_ID"] in BOUNDARY_CLAUSES: rationale += " " + BOUNDARY_CLAUSES[row["Catalog_ID"]]
        relationship = "SAME_ID_FORWARD" if oid in forward_by_id else "REVERSE_ONLY_NO_FORWARD_DUTY_INFERRED"
        dispositions.append({
            "Source_Unit_ID":oid, "Catalog_ID":row["Catalog_ID"], "Source_Text":text,
            "Source_Span":f"D02 reverse register row {len(dispositions)+2}; Catalog {row['Catalog_ID']}",
            "Forward_ID":oid if oid in forward_by_id else "", "Forward_Relationship":relationship,
            "Disposition":disp, "Scope":scope, "Rationale":rationale,
            "D02_Status_Preserved":row["Reverse_Coverage_Status"],
            "Derived_Atomic_IDs":";".join(x[0] for x in split_atoms(oid,text,disp)),
            "Decision":"DELEGATED_TECHNICAL_DISPOSITION", "Work":"COMPLETED", "Check":"VALIDATOR_PENDING",
            "Maturity":"DESIGN_EVIDENCE", "Acceptance":"NOT_ACCEPTED", "Currency":"CURRENT", "Issue":"NONE"
        })
        if key and key not in seen: seen[key]=oid
    dispositions = reviewed_overlay(OUT/"P2-28_SOURCE_UNIT_DISPOSITIONS.csv", "Source_Unit_ID", dispositions)
    # Apply reviewed source decisions before deriving dependent atoms/cases.
    if len({x["Source_Unit_ID"] for x in dispositions}) != len(dispositions):
        raise ValueError("duplicate source disposition ID")
    reviewed_by_id = {x["Source_Unit_ID"]: x for x in dispositions
                      if x["Decision"] == "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION"}
    for row, decision in zip(reverse, dispositions):
        oid=row["Obligation_ID"]; text=row["Verbatim_Catalog_Obligation_Unit"].strip(); disp=decision["Disposition"]
        basis=forward_by_id.get(oid,row)
        primary,support=primary_for(basis)
        # Preserve D02 obligation-level realization when available. The reverse
        # register has no primary for excluded L03 units by design.
        proposed = basis.get("Current_or_Proposed_Realization", "").strip()
        if proposed and "Project-document governance content is outside the build backlog" not in proposed:
            if "Obligation-specific application:" in proposed:
                proposed = proposed.split("Obligation-specific application:",1)[1].strip()
            elif "Normal:" in proposed:
                proposed = proposed.split("Normal:",1)[1].split(" Boundary:",1)[0].strip()
        reviewed = reviewed_by_id.get(oid)
        if reviewed:
            disp = reviewed["Disposition"]
        generated_atoms = split_atoms(oid,text,disp)
        if reviewed:
            declared = reviewed["Derived_Atomic_IDs"].split(";") if reviewed["Derived_Atomic_IDs"] else []
            if not declared:
                generated_atoms = []
            elif declared == [oid]:
                generated_atoms = [(oid, text, "SOURCE_UNIT_RETAINED_AS_ATOMIC")]
            elif declared != [x[0] for x in generated_atoms]:
                raise ValueError(f"reviewed atomic IDs disagree with source: {oid}")
            if reviewed["Scope"] == "APPLICABLE" and declared == [oid] and (oid.startswith("L01-S01-C05-O") or oid.startswith("L01-S01-C06-O")):
                primary, support = "NOT_ASSIGNED", set()
        for aid,atext,lineage in generated_atoms:
            case=f"P2-DV-{aid}"
            if row["Catalog_ID"] == "L01-S01-C01":
                primary, support = "", set()
            anchor=SPEC.get(primary,"TS-V3-CROSS-CUTTING-FOUNDATION.md#scope")
            source_mechanism = proposed or behavior(atext,basis,primary)
            atoms.append({
                "Atomic_Obligation_ID":aid,"Source_Unit_ID":oid,"Catalog_ID":row["Catalog_ID"],"Atomic_Text":atext,"Lineage":lineage,
                "Trigger":trigger_for(aid, primary, atext),
                "Inputs":inputs_for(aid, atext),
                "Behavior_Rules":source_mechanism,
                "Outputs_State":"Typed result or stable error; explicit uncertainty/limitations; immutable version and provenance; no mutation on validation failure.",
                "Primary_Component":primary,"Supporting_Components":";".join(support),
                "Dependencies":"A-12 for protected operations; A-15 for durable audit; configured adapters and exact schema versions.",
                "Failures_Limits":"Fail closed for invalid, unavailable, unauthorized, incompatible, timed-out, cancelled, or unknown-commit states; no clinical or patient-data use.",
                "Specification_Anchor":anchor,"Interface_Contract":"IF-04" if primary in {"A-04","A-05","A-09","A-10","A-16"} else "IF-03",
                "Verification_Case_ID":case,"Decision":"DESIGNED","Work":"SPECIFIED","Check":"STATIC_VALIDATION_PENDING",
                "Maturity":"IMPLEMENTATION_READY_DESIGN","Acceptance":"NOT_RUNTIME_ACCEPTED","Currency":"CURRENT","Issue":("Source-reviewed design; component mapping NOT_ASSIGNED; Step 30 not started" if reviewed and reviewed["Scope"]=="APPLICABLE" and (oid.startswith("L01-S01-C05-O") or oid.startswith("L01-S01-C06-O")) else "NONE")
            })
    # Adjudicate every D02 assignment against its recommended semantic contract.
    alloc=[]
    for i,row in enumerate(components,1):
        rationale = ""
        rec=row["Recommended_Allocation"]; prim=re.search(r"primary=(A-\d{2})",rec); supports=set(re.findall(r"A-\d{2}",rec.split("support=")[-1] if "support=" in rec else ""))
        component=row["Component_ID"]
        if row["Current_Role"] == "PRIMARY":
            relationship = "PRIMARY_RECOMMENDED_PRIMARY" if prim and component == prim.group(1) else ("PRIMARY_RECOMMENDED_SUPPORTING" if component in supports else "PRIMARY_POTENTIAL_PRIMARY_REVIEW")
        else:
            relationship = "SUPPORTING_RECOMMENDED_PRIMARY" if prim and component == prim.group(1) else ("SUPPORTING_RECOMMENDED_SUPPORTING" if component in supports else "SUPPORTING_OUTSIDE_RECOMMENDED_SET")
        if row["Fit_Disposition"].startswith("REVIEW") or not prim:
            role="RETAIN_D04_RESPONSIBILITY"; decision="RETAIN_OWNER_APPROVED_D04_BASELINE"
            rationale="D02 marks this responsibility REVIEW or supplies no recommended primary; retain owner-approved D04 responsibility without inventing a mismatch. This is a cross-cutting/unresolved mapping, not a new primary allocation."
        elif prim and component==prim.group(1): role="PRIMARY"; decision="CONFIRM_OR_REALIGN_PRIMARY"
        elif component in supports: role="SUPPORTING"; decision="CONFIRM_SUPPORTING"
        else:
            if component in {"A-12","A-14","A-15","A-17"} and any(k in (row["Title"]+row["D04_Responsibility"]).lower() for k in ("author","quality","evaluat","audit","verify","test","observ")):
                role="CROSS_CUTTING";decision="RETAIN_CROSS_CUTTING"
            else: role="REJECTED";decision="REMOVE_FROM_ACTIVE_ALLOCATION"
            rationale=f"D02 recommendation explicitly names primary {prim.group(1) if prim else 'none'} and supports {', '.join(sorted(supports)) or 'none'}; {component} D04 responsibility does not own or support this clause behavior. Preserve the historical row as trace evidence."
        alloc.append({**row,"Assignment_ID":f"P2-ALLOC-{i:03d}","Role_Relationship":relationship,"Adjudicated_Role":role,"Adjudication":decision,
            "Rationale":rationale or f"D02 recommendation assigns {component} as {'primary' if prim and component==prim.group(1) else 'supporting'}; D04 responsibility is retained unchanged and maps to the linked component specification.",
            "Spec_Anchor":SPEC[component],"Decision":"DELEGATED_TECHNICAL_DISPOSITION","Work":"COMPLETED","Check":"VALIDATOR_PENDING","Acceptance":"NOT_ACCEPTED"})
    # AT topics remain architecture context and never become Catalog requirements.
    at=[]
    for i,row in enumerate(topics,1):
        screen=row["Semantic_Screen_Result"]
        if screen.startswith("WEAK"): disp="CONTEXTUAL_NON_NORMATIVE_REMOVED_FROM_REQUIREMENT_COVERAGE"; direct="NO"
        elif screen.startswith("DIRECT"): disp="DIRECT_CONTEXT_LINK_RETAINED_NON_NORMATIVE"; direct="YES"
        else: disp="CROSS_CUTTING_CONTEXT_RETAINED_NON_NORMATIVE"; direct="NO"
        title=(row.get("AT_Title","") or "").lower()
        rationale=(f"Weak link retained as topic context only because {title} is a concept rather than a Catalog duty; source register states: {row.get('Next_Action_or_Closure','')}") if screen.startswith("WEAK") else f"Non-weak D02 topic link retained as non-normative context because its screen is {screen}; it cannot establish Catalog requirement coverage."
        at.append({**row,"AT_Reference_ID":f"P2-AT-{i:03d}","Phase2_Disposition":disp,"Clause_Specific_Direct_Support":direct,
            "Rationale":rationale,
            "Prior_Decision":"PRESERVED_FROM_D02_REGISTER","Phase2_Decision":"WEAK_TOPIC_ONLY" if screen.startswith("WEAK") else "RETAIN_CONTEXT_ONLY",
            "Adjudication_Basis":f"AT topic {row.get('AT_ID','')} title/evidence/next-action reviewed; topic IDs never constitute requirements.",
            "Decision_Status_Preserved":row["Decision_Status"],"Work_Status_Preserved":row["Work_Status"],"Check_Status_Preserved":row["Check_Status"],
            "Phase2_Work":"COMPLETED","Phase2_Check":"VALIDATOR_PENDING","Acceptance":"NOT_ACCEPTED"})
    cases=[]
    for a in atoms:
        cases.append({
            "Verification_Case_ID":a["Verification_Case_ID"],"Atomic_Obligation_ID":a["Atomic_Obligation_ID"],"Catalog_ID":a["Catalog_ID"],
            "Purpose":f"Verify the observable design contract for {a['Atomic_Obligation_ID']}.","Preconditions":"Identified build/spec version; synthetic fixture; required dependency state declared; clean correlation ID.",
            "Inputs":a["Inputs"],"Expected_Observable_Result":expected_for(a),
            "Boundary_Failure":f"A negative or boundary fixture for {a['Atomic_Obligation_ID']} records the unmet condition or specified stable error, creates no forbidden mutation, and fails closed when a required dependency is unavailable.",
            "Evidence_Artifact":f"evidence/phase3/{a['Verification_Case_ID']}/result.json plus fixture hash, logs, state diff, build and environment IDs",
            "Pass_Criteria":f"Evidence for {a['Atomic_Obligation_ID']} matches its source-specific mechanism '{compact(a['Behavior_Rules'])}' and source oracle '{compact(a['Atomic_Text'])}'; expected status/error, state transition, provenance/version, correlation, and no-forbidden-side-effect checks all match.",
            "Acceptance_Authority":"A-17 records verification; owner or delegated release authority accepts at the applicable future gate.",
            "Case_Type":"DESIGN_VERIFICATION_CASE_NOT_EXECUTED_RUNTIME_TEST","Execution_Status":"NOT_RUN","Acceptance":"NOT_ACCEPTED"})
    interfaces = build_interfaces()
    reviewed_nonapplicable = {x["Source_Unit_ID"] for x in dispositions
        if x["Decision"] == "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION" and x["Scope"] != "APPLICABLE"}
    atoms = [x for x in atoms if x["Source_Unit_ID"] not in reviewed_nonapplicable]
    cases = [x for x in cases if x["Atomic_Obligation_ID"] not in reviewed_nonapplicable]
    atoms = apply_row_overlay("P2-29_REVIEWED_ROW_OVERLAY.csv", "Atomic_Obligation_ID", atoms)
    for atom in atoms:
        if atom["Catalog_ID"] == "L01-S01-C01":
            atom["Primary_Component"] = "NOT_ASSIGNED"
            atom["Supporting_Components"] = ""
            atom["Specification_Anchor"] = "TS-V3-CROSS-CUTTING-FOUNDATION.md#scope"
            atom["Issue"] = "D02 component and AT mappings absent for C01"
    alloc = apply_row_overlay("P2-30_REVIEWED_ROW_OVERLAY.csv", "Assignment_ID", alloc)
    cases = apply_row_overlay("P2-34_REVIEWED_ROW_OVERLAY.csv", "Verification_Case_ID", cases)
    at = apply_row_overlay("P2-35_REVIEWED_ROW_OVERLAY.csv", "AT_Reference_ID", at)
    # A reviewed source decision is authoritative for applicability. Dependent
    # design overlays must be a one-to-one reflection of its declared IDs.
    atom_by_source = {x["Source_Unit_ID"]: x for x in atoms}
    case_by_atom = {x["Atomic_Obligation_ID"]: x for x in cases}
    if len(atom_by_source) != len(atoms) or len(case_by_atom) != len(cases):
        raise ValueError("duplicate stable source/atomic/case identity in dependent registers")
    if any(x["Atomic_Obligation_ID"] != x["Source_Unit_ID"] for x in atoms):
        raise ValueError("unstable reviewed atomic ID; expected source-unit ID")
    if any(x["Verification_Case_ID"] != f"P2-DV-{x['Atomic_Obligation_ID']}" for x in cases):
        raise ValueError("unstable verification case ID for atomic obligation")
    # Every candidate atom must retain its exact D02 reverse source text; every
    # case must map back through exactly one atom. Reviewed rows additionally
    # must exactly equal their explicit source disposition.
    disposition_by_id = {x["Source_Unit_ID"]: x for x in dispositions}
    reverse_by_id = {x["Obligation_ID"]: x for x in reverse}
    if len(disposition_by_id) != len(dispositions):
        raise ValueError("duplicate source disposition identity")
    if set(atom_by_source) != {x["Source_Unit_ID"] for x in atoms}:
        raise ValueError("atom source coverage mismatch")
    if set(case_by_atom) != {x["Atomic_Obligation_ID"] for x in atoms}:
        raise ValueError("source/atom/case coverage mismatch")
    for atom in atoms:
        source_id = atom["Source_Unit_ID"]
        source = disposition_by_id.get(source_id)
        reverse_row = reverse_by_id.get(source_id)
        if not source or not reverse_row or atom["Atomic_Obligation_ID"] != source_id:
            raise ValueError(f"atom lacks exact source lineage: {source_id}")
        if atom["Atomic_Text"] != reverse_row["Verbatim_Catalog_Obligation_Unit"]:
            raise ValueError(f"atom text differs from exact D02 source: {source_id}")
        if source["Scope"] == "APPLICABLE" and source["Decision"] == "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION":
            if source["Derived_Atomic_IDs"] != source_id:
                raise ValueError(f"reviewed applicable source lacks exact declared atom: {source_id}")
        if source_id.startswith("L01-S01-C01-"):
            if atom["Primary_Component"] != "NOT_ASSIGNED" or atom["Supporting_Components"]:
                raise ValueError(f"unsupported C01 fallback component mapping: {source_id}")
    for source_id, decision in reviewed_by_id.items():
        declared = [x for x in decision["Derived_Atomic_IDs"].split(";") if x]
        if decision["Scope"] == "APPLICABLE":
            if declared != [source_id] or source_id not in atom_by_source or source_id not in case_by_atom:
                raise ValueError(f"reviewed applicable source lacks exact atom/case: {source_id}")
            if atom_by_source[source_id]["Verification_Case_ID"] != case_by_atom[source_id]["Verification_Case_ID"]:
                raise ValueError(f"reviewed atom/case link mismatch: {source_id}")
        elif declared or source_id in atom_by_source or source_id in case_by_atom:
            raise ValueError(f"reviewed non-applicable source has dependent design row: {source_id}")
    for overlay_name, key in (("P2-29_REVIEWED_ROW_OVERLAY.csv", "Source_Unit_ID"),
                              ("P2-34_REVIEWED_ROW_OVERLAY.csv", "Atomic_Obligation_ID")):
        overlay_path = OUT / overlay_name
        if not overlay_path.exists():
            continue
        with overlay_path.open(encoding="utf-8", newline="") as handle:
            overlay_rows = list(csv.DictReader(handle))
        for overlay_row in overlay_rows:
            source_id = overlay_row.get(key, "")
            decision = reviewed_by_id.get(source_id)
            if decision and decision["Scope"] != "APPLICABLE":
                raise ValueError(f"dependent row overlay {overlay_name} creates design for {decision['Scope']} source {source_id}")
    if set(disposition_by_id) != {x["Obligation_ID"] for x in reverse}:
        raise ValueError("reverse source/disposition population mismatch")
    for atom in atoms:
        if atom["Source_Unit_ID"].startswith("L01-S01-C01-") and atom["Primary_Component"] != "NOT_ASSIGNED":
            raise ValueError(f"C01 has no D02 primary component assignment: {atom['Source_Unit_ID']}")
    write_csv(OUT/"P2-28_SOURCE_UNIT_DISPOSITIONS.csv",dispositions)
    write_csv(OUT/"P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv",atoms)
    write_csv(OUT/"P2-30_COMPONENT_ASSIGNMENT_ADJUDICATIONS.csv",alloc)
    write_csv(OUT/"P2-34_DESIGN_VERIFICATION_CASES.csv",cases)
    write_csv(OUT/"P2-35_AT_REFERENCE_DISPOSITIONS.csv",at)
    write_csv(OUT/"P2-36_INTERFACE_CONTROL_CONTRACTS.csv",interfaces)
    summary={
        "generated_on":TODAY,"catalog_sha256":CATALOG_HASH,"source_counts":{"reverse":len(reverse),"forward":len(forward),"reverse_only":len(reverse)-len(forward),"component_assignments":len(components),"at_references":len(topics),"weak_at_references":sum(x.get("Semantic_Screen_Result","").startswith("WEAK") for x in topics)},
        "generated_counts":{"source_dispositions":len(dispositions),"atomic_obligations":len(atoms),"verification_cases":len(cases),"component_adjudications":len(alloc),"at_dispositions":len(at),"interfaces":len(interfaces),"non_atomic_or_out_of_scope_source_units":sum(not x["Derived_Atomic_IDs"] for x in dispositions),"source_units_without_atom_by_final_disposition":dict(Counter(x["Scope"] for x in dispositions if not x["Derived_Atomic_IDs"]))},
        "source_dispositions":dict(Counter(x["Disposition"] for x in dispositions)),
        "scope":dict(Counter(x["Scope"] for x in dispositions)),
        "reviewed_scope":dict(Counter(x["Scope"] for x in dispositions if x["Decision"] == "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION")),
        "component_roles":dict(Counter(x["Adjudicated_Role"] for x in alloc)),"component_relationships":dict(Counter(x["Role_Relationship"] for x in alloc)),"at_dispositions":dict(Counter(x["Phase2_Disposition"] for x in at)),
        "claims":{"design_work":"CANDIDATE_STRUCTURAL_PACKAGE_SEMANTIC_REVIEW_REQUIRED","runtime_tests":"NOT_ESTABLISHED_BY_GENERATED_DESIGN_EVIDENCE","acceptance":"NOT_ACCEPTED"}
    }
    generated=[p for p in OUT.glob("P2-*.csv") if p.name in {"P2-28_SOURCE_UNIT_DISPOSITIONS.csv","P2-28_REVIEWED_DECISION_OVERLAY.csv","P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv","P2-29_REVIEWED_ROW_OVERLAY.csv","P2-30_COMPONENT_ASSIGNMENT_ADJUDICATIONS.csv","P2-30_REVIEWED_ROW_OVERLAY.csv","P2-34_DESIGN_VERIFICATION_CASES.csv","P2-34_REVIEWED_ROW_OVERLAY.csv","P2-35_AT_REFERENCE_DISPOSITIONS.csv","P2-35_REVIEWED_ROW_OVERLAY.csv","P2-36_INTERFACE_CONTROL_CONTRACTS.csv"}]
    summary["artifact_sha256"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(generated)}
    (OUT/"P2-PHASE2-CLOSURE-SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

def build_interfaces() -> list[dict[str,str]]:
    names=[
        ("IF-01","UI to API","UICommandV1","APIResultV1","TS-V3-UI.md; TS-V3-API.md"),
        ("IF-02","API to application","ApplicationCommandV1","ApplicationResultV1","TS-V3-API.md; TS-V3-APPLICATION.md"),
        ("IF-03","Application to domain","DomainOperationV1","DomainRecordV1","TS-V3-APPLICATION.md; TS-V3-DOMAIN.md"),
        ("IF-04","Application to orchestration","OrchestrationRequestV1","OrchestrationResultV1","TS-V3-APPLICATION.md; TS-V3-COMPONENTS-A03-A17.md"),
        ("IF-05","Domain to persistence","PersistenceEnvelopeV1","PersistenceResultV1","TS-V3-DOMAIN.md; TS-V3-PERSISTENCE.md"),
        ("IF-06","Ingestion to provenance","SourceAcquisitionV1","ProvenanceRecordV1","TS-V3-EVIDENCE.md; TS-V3-COMPONENTS-A03-A17.md"),
        ("IF-07","Evidence to quality tooling","EvidenceManifestV1","QualityEvaluationV1","TS-V3-QUALITY.md; TS-V3-EVIDENCE.md"),
        ("IF-08","Export to A-11/provenance/persistence","ExportRequestV1","ArtifactManifestV1","TS-V3-COMPONENTS-A03-A17.md; TS-V3-EVIDENCE.md"),
        ("IF-09","Security to entry points","AuthorizationRequestV1","AuthorizationDecisionV1","TS-V3-COMPONENTS-A03-A17.md; TS-V3-API.md"),
        ("IF-10","Composition to persistence","AdapterConfigurationV1","ReadinessResultV1","TS-V3-COMPOSITION.md; TS-V3-PERSISTENCE.md"),
    ]
    rows=[]
    for iid,name,request,response,anchor in names:
        enabled="DISABLED_UNTIL_TYPED_PORT_EXISTS" if iid in {"IF-04","IF-08","IF-09"} else "DESIGN_ENABLED_IMPLEMENTATION_EVIDENCE_SEPARATE"
        rows.append({
            "Interface_ID":iid,"Boundary":name,"Interface_Name":name,"Request_Schema":request+": schema_id, schema_version, command_id, correlation_id, causation_id, operation, resource, payload, deadline, idempotency_key?",
            "Response_Schema":response+": status, resource/version refs, payload/partial stages, provenance refs, limitations, error?",
            "Validation":"Strict known schema/version and fields; bounded sizes/counts; semantic types/units; validate before side effects.",
            "Error_Taxonomy":"invalid_request, forbidden, not_found, conflict, incompatible_schema, dependency_unavailable, timeout, cancelled, integrity_error, outcome_unknown, internal_error",
            "Correlation":"Propagate correlation and causation unchanged through request, result, event, and safe log metadata.",
            "Idempotency":"Mutation retries require a stable key plus request digest; same digest returns original result, changed digest conflicts.",
            "Versioning":"Exact major schema compatibility before side effects; explicit adapters for supported additive versions; unknown versions fail closed.",
            "Authorization":"A-12 decision required for protected operations; absent A-12 means capability disabled; loopback is not identity.",
            "Timeouts":"Propagate monotonic absolute deadline; API request default 30 s and startup/shutdown 10 s; dependency timeout is min(remaining deadline, adapter cap); expiry maps to timeout only when commit is known absent, else outcome_unknown.",
            "Retries":"Default none. One bounded retry maximum for classified transient idempotent reads or keyed mutations before known commit, same key+digest; never retry validation, authorization, conflict, integrity, or unknown commit.",
            "Cancellation":"Cooperative token checked at stage boundaries before commit. Before commit return CANCELLED with no mutation; after commit return committed result. Unsupported cancellation returns cancellation_unsupported; disconnect is not cancellation.",
            "Partial_Result":"Allowed only when schema declares completed and missing stages, contains usable typed output, and no atomicity invariant is violated; otherwise return one stable failure with no partial payload.",
            "Transaction":"One mutation transaction; validation has no mutation; unknown commit is outcome_unknown and never blind-retried.",
            "Compatibility":"Adapters preserve uncertainty, contradiction, missingness, units, provenance, limitations, authorization and lifecycle state.",
            "Observability":"Safe event name, component, duration, outcome, correlation and error category; no payload, source text, DSN, or secret.",
            "Capability_Status":enabled,"Specification_Anchors":anchor,"Design_Check":"P2-IF-"+iid[-2:],"Runtime_Status":"NOT_VERIFIED_BY_PHASE2_DESIGN"})
    return rows

if __name__ == "__main__": main()
