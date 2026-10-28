from __future__ import annotations

import csv
import hashlib
import json
import re
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence" / "subplan_a"
# V.3 is the authoritative working root. Its owner package is used for
# current source bytes; the nested V.2 tree is retained only for historical
# reports and comparison artifacts.
V2 = ROOT / "V.2"
OWNER_PACKAGE = ROOT / "owner files" / "Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)"
RELEASE = OWNER_PACKAGE / "release"
REPORTS = V2 / "06_REPORTS"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

SOURCES = {
    "active_archive_584": ROOT / "owner files" / "Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1).zip",
    "archive_090_historical": V2 / "08_ARCHIVE" / "derived_releases" / "Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1).zip",
    "document_02_rev15.7": RELEASE / "02_Architecture_Topics_and_Decisions_Register_rev15.7.docx",
    "document_03_v1.0": RELEASE / "03_Project_Catalog_v1.0_CONTENT_REISSUE.docx",
    "document_04_v1.1": RELEASE / "04_Architecture_v1.1_APPROVED_CONTROLLED_REISSUE.docx",
    "document_07_v1.1": RELEASE / "07_Project_Governance_and_Control_Protocol_v1.1_OWNER_APPROVED.docx",
    "document_08_v1.1": RELEASE / "08_Verification_and_Validation_Framework_v1.1_OWNER_APPROVED.docx",
    "roadmap_v1.6": V2 / "00_GOVERNANCE" / "roadmap" / "DOC-05_Project_Roadmap_v1.6_PROPOSED.docx",
    "roadmap_v1.6_approval_record": V2 / "00_GOVERNANCE" / "source_controls" / "Roadmap_v1.6_Exact_Baseline_Approval_Record_v1.0.md",
    "roadmap_v1.7_current": V2 / "00_GOVERNANCE" / "roadmap" / "DOC-05_Project_Roadmap_v1.7_OWNER_APPROVED_CURRENT.docx",
    "generic_execution_plan": RELEASE / "New Microsoft Word Document.docx",
    "clause_matrix_v1.6": REPORTS / "PA-00B_174_clause_traceability_matrix_v1.6.csv",
    "owner_disposition_successor": REPORTS / "PA-PhaseA-Closeout_2026-10-26" / "PhaseA_Owner_Disposition_Successor_2026-10-27.md",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def doc_root(path: Path) -> ET.Element:
    with zipfile.ZipFile(path) as package:
        return ET.fromstring(package.read("word/document.xml"))


def paragraphs(path: Path) -> list[tuple[int, str]]:
    root = doc_root(path)
    body = root.find(".//" + W + "body")
    assert body is not None
    result = []
    for index, node in enumerate(list(body), 1):
        if node.tag == W + "p":
            value = "".join(part.text or "" for part in node.iter(W + "t"))
            if value:
                result.append((index, value))
    return result


def tables(path: Path) -> list[list[list[str]]]:
    result = []
    for table in doc_root(path).iter(W + "tbl"):
        rows = []
        for row in table.iter(W + "tr"):
            cells = []
            for cell in row.findall(W + "tc"):
                parts = []
                for para in cell.iter(W + "p"):
                    parts.append("".join(x.text or "" for x in para.iter(W + "t")).strip())
                cells.append(" ".join(x for x in parts if x).strip())
            rows.append(cells)
        result.append(rows)
    return result


def write_csv(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def normalized_lines(text: str) -> list[str]:
    return [unicodedata.normalize("NFC", line) for line in text.replace("\r\n", "\n").split("\n")]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    failures: list[str] = []

    inventory = []
    for source_id, path in SOURCES.items():
        exists = path.is_file()
        inventory.append({
            "source_id": source_id, "path": str(path), "exists": str(exists).upper(),
            "bytes": path.stat().st_size if exists else "", "sha256": sha256(path) if exists else "",
            "verification": "BYTE-VERIFIED" if exists else "UNVERIFIED — BYTES ABSENT",
        })
        if not exists:
            failures.append(f"missing bound source: {source_id}")
    write_csv(OUT / "source_inventory.csv", inventory, list(inventory[0]))

    source_paragraphs = paragraphs(SOURCES["document_03_v1.0"])
    with SOURCES["clause_matrix_v1.6"].open(encoding="utf-8-sig", newline="") as fh:
        matrix_rows = list(csv.DictReader(fh))
    if len(matrix_rows) != 174:
        failures.append(f"matrix row count {len(matrix_rows)} != 174")
    if len({row["Original_Matrix_ID"] for row in matrix_rows}) != 174:
        failures.append("matrix IDs are not 174 unique values")

    comparisons = []
    for row in matrix_rows:
        expected_lines = normalized_lines(row["Exact_Source_Wording"])
        occurrences: list[tuple[int, int]] = []
        for pos, (start, value) in enumerate(source_paragraphs):
            if unicodedata.normalize("NFC", value) != expected_lines[0]:
                continue
            actual = [unicodedata.normalize("NFC", item[1]) for item in source_paragraphs[pos:pos + len(expected_lines)]]
            if actual == expected_lines:
                occurrences.append((start, source_paragraphs[pos + len(expected_lines) - 1][0]))
        status = "EXACT_UNIQUE_MATCH" if len(occurrences) == 1 else ("EXACT_DUPLICATE_MATCH" if occurrences else "MISMATCH_NO_EXACT_SEQUENCE")
        comparisons.append({
            "clause_id": row["Original_Matrix_ID"],
            "expected_text_sha256": hashlib.sha256(row["Exact_Source_Wording"].encode("utf-8")).hexdigest(),
            "expected_characters": len(row["Exact_Source_Wording"]), "exact_occurrence_count": len(occurrences),
            "actual_locator": "; ".join(f"word/document.xml body paragraphs {a}-{b}" for a, b in occurrences),
            "matrix_locator": row["Source_Locator"], "result": status, "task": "SA-CLAUSE-VERIFY",
            "acceptance_criterion": "Exact NFC-normalized paragraph sequence occurs once in the byte-bound Catalog member",
            "evidence": "tools/validate_subplan_a.py + source_inventory.csv",
        })
    write_csv(OUT / "clause_text_comparison.csv", comparisons, list(comparisons[0]))
    result_counts = Counter(row["result"] for row in comparisons)
    if result_counts["EXACT_UNIQUE_MATCH"] != 170 or result_counts["MISMATCH_NO_EXACT_SEQUENCE"] != 4:
        failures.append(f"unexpected clause results: {dict(result_counts)}")

    d02_tables = tables(SOURCES["document_02_rev15.7"])
    topic_table = next(table for table in d02_tables if table and table[0] and table[0][0] == "Topic key / title")
    topics = []
    for row in topic_table[1:]:
        match = re.match(r"(AT-\d{3})\s+[—-]\s+(.*)", row[0])
        assert match
        topics.append({
            "topic_key": match.group(1), "title": match.group(2), "classification_and_source": row[1],
            "decision_status": row[2], "work_status": row[3], "check_status": row[4], "source_next_action": row[5],
            "subplan_a_disposition": "INVENTORIED — approval/implementation not inferred", "task": "SA-D02-TOPICS",
            "acceptance_criterion": "All AT-001..AT-025 occur once with verbatim D02 fields",
            "verification_evidence": "D02 table 5; tools/validate_subplan_a.py",
        })
    write_csv(OUT / "d02_topic_traceability.csv", topics, list(topics[0]))
    if [r["topic_key"] for r in topics] != [f"AT-{i:03d}" for i in range(1, 26)]:
        failures.append("D02 topic keys are not exactly AT-001..AT-025")

    issue_table = next(table for table in d02_tables if table and table[0] and table[0][0] == "Issue ID")
    issues = []
    for row in issue_table[1:]:
        issues.append({
            "issue_id": row[0], "issue": row[1], "source_status": row[2], "closure_condition": row[3],
            "current_disposition": "OPEN — UNVERIFIED closure", "task": "SA-D02-OPEN",
            "acceptance_criterion": "Closure condition satisfied with byte-bound evidence and competent disposition",
            "verification_evidence": "D02 table 7; clause_text_comparison.csv; architecture_traceability.csv",
        })
    write_csv(OUT / "d02_open_items.csv", issues, list(issues[0]))
    if [r["issue_id"] for r in issues] != [f"D02-OPEN-{i:02d}" for i in range(1, 6)]:
        failures.append("D02 open items are not exactly 01..05")

    d04_tables = tables(SOURCES["document_04_v1.1"])
    invariant_table = next(table for table in d04_tables if table and table[0] and table[0][0] == "Driver / invariant")
    component_table = next(table for table in d04_tables if table and table[0] and table[0][0] == "Component")
    contract_table = next(table for table in d04_tables if table and table[0] and table[0][0] == "Contract")

    contracts = []
    for number, row in enumerate(contract_table[1:], 1):
        contracts.append({
            "contract_id": f"D04-CONTRACT-{number:02d}", "contract": row[0], "inputs": row[1], "outputs_or_effects": row[2],
            "reject_or_failure_behavior": row[3], "primary_components": row[4], "status": "PROPOSED in D04 v1.1 — UNVERIFIED implementation",
            "task": "SA-D04-CONTRACTS", "acceptance_criterion": "Verbatim contract inventory with linked primary A-components",
            "verification_evidence": "D04 table 8; tools/validate_subplan_a.py",
        })
    write_csv(OUT / "d04_contract_traceability.csv", contracts, list(contracts[0]))

    invariants = []
    for number, row in enumerate(invariant_table[1:], 1):
        invariants.append({
            "invariant_id": f"D04-INVARIANT-{number:02d}", "driver_or_invariant": row[0], "architectural_consequence": row[1],
            "status": "DOCUMENTED in D04 v1.1 — UNVERIFIED implementation", "task": "SA-D04-INVARIANTS",
            "acceptance_criterion": "Verbatim inventory; later implementation evidence must demonstrate each consequence",
            "verification_evidence": "D04 table 3; tools/validate_subplan_a.py",
        })
    write_csv(OUT / "d04_invariant_traceability.csv", invariants, list(invariants[0]))

    components = []
    for row in component_table[1:]:
        match = re.match(r"(A-\d{2})\s+(.*)", row[0])
        assert match
        related = [item["contract_id"] for item in contracts if match.group(1) in item["primary_components"]]
        components.append({
            "component_id": match.group(1), "title": match.group(2), "responsibility": row[1],
            "related_contract_ids": ";".join(related),
            "applicable_invariants": "D04-INVARIANT-01..10 (architecture-wide; component-specific allocation UNVERIFIED)",
            "source_version": "Document 04 v1.1; requested v1.2 bytes absent", "disposition": "INVENTORIED — UNVERIFIED implementation/acceptance",
            "task": "SA-D04-COMPONENTS", "acceptance_criterion": "All A-01..A-17 occur once and link to source contracts/invariants",
            "verification_evidence": "D04 tables 3, 7, 8; tools/validate_subplan_a.py",
        })
    write_csv(OUT / "architecture_traceability.csv", components, list(components[0]))
    if [r["component_id"] for r in components] != [f"A-{i:02d}" for i in range(1, 18)]:
        failures.append("architecture components are not exactly A-01..A-17")
    if len(contracts) != 9 or len(invariants) != 10:
        failures.append(f"D04 expected 9 contracts/10 invariants, found {len(contracts)}/{len(invariants)}")

    summary = {
        "source_count": len(inventory), "clause_rows": len(comparisons),
        "clause_comparison_scope": "Historical V2 matrix wording against historical V2 Document 03; separate from the owner-approved V3 working extraction corrections",
        "clause_results": dict(result_counts),
        "topic_rows": len(topics), "open_item_rows": len(issues), "component_rows": len(components),
        "contract_rows": len(contracts), "invariant_rows": len(invariants), "validation_failures": failures,
    }
    (OUT / "validation_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
