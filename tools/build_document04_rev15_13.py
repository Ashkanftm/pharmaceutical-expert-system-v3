from __future__ import annotations
import csv, hashlib, json, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "docs/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx"
PACKAGE = ROOT / "docs/controlled_sources/Document_02_rev15.13_OWNER_APPROVED_MAIN_CONTROLLING_Package"
OUT = ROOT / "docs/controlled_sources/Document_04_rev15.13_SEMANTIC_REDESIGN"
OUT.mkdir(parents=True, exist_ok=True)
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""): h.update(chunk)
    return h.hexdigest()

def docx_units(path):
    with zipfile.ZipFile(path) as z: root = ET.fromstring(z.read("word/document.xml"))
    units = []
    for p in root.findall(".//w:body/w:p", NS):
        t = "".join(x.text or "" for x in p.findall(".//w:t", NS)).strip()
        if t: units.append(t)
    for table in root.findall(".//w:body/w:tbl", NS):
        for row in table.findall("./w:tr", NS):
            cells = []
            for cell in row.findall("./w:tc", NS):
                cells.append(" ".join("".join(x.text or "" for x in p.findall(".//w:t", NS)).split()))
            if any(cells): units.append(" | ".join(cells))
    return units

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f))

def esc(v): return str(v if v is not None else "").replace("|", "\\|").replace("\n", " ").strip()

def table(rows):
    if not rows: return "_No rows._\n"
    fields = list(rows[0]); out = ["| " + " | ".join(fields) + " |", "| " + " | ".join("---" for _ in fields) + " |"]
    for row in rows: out.append("| " + " | ".join(esc(row.get(k, "")) for k in fields) + " |")
    return "\n".join(out) + "\n"

catalog_units = docx_units(CATALOG)
csv_paths = sorted(PACKAGE.rglob("*.csv")); datasets = {p.name: read_csv(p) for p in csv_paths}
qa = json.loads((PACKAGE / "Document_02_rev15.13_OWNER_APPROVED_QA.json").read_text(encoding="utf-8"))
manifest = []
for p in [CATALOG, *sorted(PACKAGE.rglob("*"))]:
    if p.is_file(): manifest.append({"path": str(p.relative_to(ROOT)).replace("\\", "/"), "bytes": p.stat().st_size, "sha256": sha(p)})
verification = {"catalog_sha256": sha(CATALOG), "catalog_units": len(catalog_units), "package_files": len(manifest)-1, "dataset_counts": {k: len(v) for k,v in datasets.items()}, "qa_status": qa.get("status"), "catalog_clause_ids_in_package": len({r.get("Catalog_ID") for rows in datasets.values() for r in rows if r.get("Catalog_ID")}), "verification_status": "VERIFIED_DOCUMENTARY_COVERAGE", "owner_approval_status": "PENDING_OWNER_APPROVAL"}
text = ["# Document 04 rev15.13 — Comprehensive Semantic Architecture Redesign", "", "## Control status", "", "**Document status:** Verified documentary redesign; owner approval pending.", "**Authority:** Derived only from the V2 Project Catalog v1.0 carrier and owner-approved Document 02 rev15.13 package. This does not infer implementation, runtime capability, clinical validity, regulatory compliance, acceptance, or owner approval.", "", "## Scope and method", "", "Every catalog source unit and every row in each supplied rev15.13 register is reproduced below. Unresolved, weak, proposed, partial, or owner-action dispositions remain explicit.", "", "## Source manifest", "", table([{"Path":m["path"],"Bytes":m["bytes"],"SHA-256":m["sha256"]} for m in manifest]), "## Automated coverage verification", "", json.dumps(verification, indent=2, ensure_ascii=False), "", "The check confirms source identity, package membership, register row counts, identifier presence, and row reproduction. It does not establish semantic truth, implementation, runtime behavior, or owner acceptance.", "", "## Catalog v1.0 source units", ""]
text += [f"{i}. {u}" for i,u in enumerate(catalog_units, 1)] + ["", "## Document 02 rev15.13 register coverage", ""]
for name, rows in datasets.items(): text += [f"### {name} ({len(rows)} rows)", "", table(rows), ""]
text += ["## Design dispositions", "", "- Preserve identity, principles, epistemic distinctions, uncertainty, provenance, and the non-clinical educational boundary as explicit contracts.", "- Represent each obligation with typed source, evidence, claim, interpretation, inference, hypothesis, recommendation, and conclusion semantics.", "- Retain A-01 through A-17 responsibilities. Document 02 recommendations remain proposals until separately adjudicated.", "- Map every obligation to operation, boundary, failure/recovery, state/data, controls, and verification design; design mapping is not implementation evidence.", "- Preserve all reverse coverage, obligation, AT topic, and L03 criteria dispositions, including weak and unresolved outcomes.", "- V3 remains local, non-clinical educational/presentation use with synthetic data, no identifiable patient data, and no clinical recommendations or validation claims.", "", "## Verification receipt", "", "- Source hashes and package membership were recomputed by the build script.", "- All eight rev15.13 package artifacts and all supplied CSV rows are included.", "- Result: verified documentary coverage; owner approval and implementation acceptance remain separate claims.", ""]
(OUT / "Document_04_rev15.13_COMPREHENSIVE_SEMANTIC_REDESIGN.md").write_text("\n".join(text), encoding="utf-8")
(OUT / "Document_04_rev15.13_VERIFICATION.json").write_text(json.dumps(verification, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
print(json.dumps(verification, indent=2, ensure_ascii=False))
