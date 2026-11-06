#!/usr/bin/env python3
"""Fail-closed L01 redesign audit. Structural binding cannot imply semantic completion."""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs/source_inputs/l01/L01_89_Clause_Inventory_STRUCTURED_EXTRACTED.json"
TRACE = ROOT / "docs/l01/L01_ATOMIC_OBLIGATION_TRACEABILITY.csv"
DESIGN = ROOT / "docs/l01/L01_CLAUSE_SPECIFIC_ARCHITECTURAL_REDESIGN.md"
ADDENDA = ROOT / "docs/l01/L01_CONTRACT_AND_RESPONSIBILITY_ADDENDA.md"
CONFLICTS = ROOT / "docs/l01/L01_CONFLICT_DUPLICATION_REGISTER.csv"
COMPONENTS = {f"A-{i:02}" for i in range(1, 18)}
TOPICS = {f"AT-{i:03}" for i in range(1, 26)}
FIELDS = {
    "obligation_id", "clause_id", "source_span_exact", "source_text_sha256",
    "primary_component", "supporting_components", "AT_topics", "context_trigger",
    "decision_logic", "expected_behavior", "mechanism", "typed_io",
    "durable_records_events_version", "invariants", "state_machine", "dependencies",
    "failure_recovery", "provenance_observability", "acceptance_positive",
    "acceptance_negative", "acceptance_boundary", "acceptance_failure",
    "planned_evidence", "implementation_status", "runtime_status", "classification",
}

def main():
    errors=[]; warnings=[]
    source=json.loads(SRC.read_text(encoding="utf-8")); rows=source["rows"]
    ids=[r["clause_id"] for r in rows]
    if len(rows)!=89 or len(set(ids))!=89: errors.append("source inventory must contain exactly 89 unique clauses")
    if not all(set(r)==set(source["headers"]) for r in rows): errors.append("source row fields differ from declared 14-field inventory")
    if not TRACE.exists(): errors.append("traceability CSV missing")
    trace=list(csv.DictReader(TRACE.open(encoding="utf-8-sig",newline=""))) if TRACE.exists() else []
    if trace and not FIELDS.issubset(trace[0]): errors.append("trace columns incomplete")
    tids=[r.get("obligation_id","") for r in trace]
    if len(tids)!=len(set(tids)): errors.append("duplicate obligation IDs")
    by_clause=Counter(r.get("clause_id") for r in trace)
    for cid in ids:
        if by_clause[cid]<1: errors.append(f"no forward obligation for {cid}")
    for r in trace:
        cid=r.get("clause_id",""); source_row=next((x for x in rows if x["clause_id"]==cid),None)
        if not source_row: errors.append(f"orphan obligation clause {cid}"); continue
        phrase=r.get("source_span_exact","")
        if not phrase or phrase not in source_row["full_catalog_text"]: errors.append(f"source span not bound to exact text: {r.get('obligation_id')}")
        if r.get("source_text_sha256") != __import__('hashlib').sha256(source_row["full_catalog_text"].encode()).hexdigest(): errors.append(f"source hash mismatch {r.get('obligation_id')}")
        if r.get("primary_component") not in COMPONENTS: errors.append(f"invalid/missing accountable owner {r.get('obligation_id')}")
        for c in [r.get("primary_component","")]+re.findall(r"A-\d{2}",r.get("supporting_components", "")):
            if c not in COMPONENTS: errors.append(f"invalid component ref {c}")
        for t in re.findall(r"AT-\d{3}",r.get("AT_topics", "")):
            if t not in TOPICS: errors.append(f"invalid topic ref {t}")
        for f in FIELDS-{"obligation_id","clause_id","source_span_exact","source_text_sha256","primary_component","supporting_components","AT_topics","classification","implementation_status","runtime_status"}:
            if len(r.get(f,"" ).strip())<20: errors.append(f"missing/underspecified {f} for {r.get('obligation_id')}")
        if r.get("implementation_status")!="NOT IMPLEMENTED" or r.get("runtime_status")!="NOT VERIFIED": errors.append(f"status inflation {r.get('obligation_id')}")
        if re.search(r"generic|as applicable|normal, ambiguous|valid synthetic context satisfying this clause predicate",r.get("mechanism","")+r.get("acceptance_positive",""),re.I): errors.append(f"generic-template mechanism/fixture {r.get('obligation_id')}")
        if "->" in r.get("state_machine","") and not re.search(r"retry|abstain|failure",r.get("failure_recovery", ""),re.I): errors.append(f"stateful row lacks recovery {r.get('obligation_id')}")
    text=DESIGN.read_text(encoding="utf-8") if DESIGN.exists() else ""
    add=ADDENDA.read_text(encoding="utf-8") if ADDENDA.exists() else ""
    if not text: errors.append("design dossier missing")
    if not add: errors.append("contract addenda missing")
    for cid in ids:
        if cid not in text: errors.append(f"design dossier lacks reverse trace {cid}")
    for name in ["Task Intake Contract","Plan Contract","Authorization Decision Contract","Tool Invocation Contract","Source Ingestion Contract","Evidence Qualification Contract","Claim Assessment Contract","Artifact Publication Contract","Change / Event Contract"]:
        if name not in add: errors.append(f"missing D04 contract refinement: {name}")
    if not CONFLICTS.exists() or len(list(csv.DictReader(CONFLICTS.open(encoding="utf-8-sig",newline=""))))<1: errors.append("conflict/duplication register missing")
    forbidden=["identifiable patient data", "clinical recommendations", "automated legal", "external governance"]
    if not all(x in text.lower()+add.lower() for x in forbidden): errors.append("V3 boundary declarations incomplete")
    if "INDEPENDENT REVIEW COMPLETE" in text.upper(): errors.append("author must not claim independent review")
    fa=sum(any("؀"<=ch<="ۿ" for ch in r["full_catalog_text"]) for r in rows)
    if fa: errors.append(f"semantic atomization requires qualified Persian review; {fa}/89 source clauses contain Persian text; structural source sentences cannot establish real atomic obligations")
    if len(trace)==0: errors.append("no obligation trace rows; semantic design absent")
    print(f"SOURCE_BINDING: {'PASS' if len(rows)==89 and len(set(ids))==89 else 'FAIL'} ({len(rows)} clauses)")
    print(f"TRACE_ROWS: {len(trace)}; variable obligations/clause: {'PASS' if all(by_clause[c]>0 for c in ids) else 'FAIL'}")
    print(f"COMPONENTS: {len(COMPONENTS)} known; D04 contracts: 9 required")
    print("SEMANTIC_DESIGN: FAIL — exact wording and populated fields cannot substitute for language-aware obligation decomposition, clause-specific logic, types, fixtures and review")
    print(f"FAILURES: {len(errors)}")
    for e in errors: print(f"- {e}")
    print("RESULT: FAIL" if errors else "RESULT: PASS")
    return 1 if errors else 0

if __name__=="__main__": sys.exit(main())
