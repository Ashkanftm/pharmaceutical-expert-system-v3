from pathlib import Path

replacements = {
    "docs/DECISIONS.md": [
        ("## Owner adoption of V2 Project Catalog v0.9 for V3 (2026-11-01)", "## Main controlling V2 Project Catalog v1.0 baseline for V3 (owner-approved 2026-11-06)"),
        ("Decision: The owner explicitly states that the V2 Project Catalog v0.9 remains owner-approved for implementation in V3.", "Decision: The owner has approved the V2 Project Catalog v1.0 content reissue as the sole main controlling requirements baseline for V3."),
        ("Controlling V3 baseline identity: **V2 Project Catalog v0.9 (owner-approved; adopted for V3 on 2026-11-01)**.", "Controlling V3 baseline identity: **V2 Project Catalog v1.0 content reissue (owner-approved; main controlling baseline recorded 2026-11-06)**."),
    ],
    "docs/PROJECT_MEMORY.md": [("V2 Project Catalog v0.9 (owner-approved; adopted for V3 on 2026-11-01)", "V2 Project Catalog v1.0 content reissue (owner-approved; main controlling baseline recorded 2026-11-06)")],
    "docs/EXECUTION_PLAN.md": [("V2 Project Catalog v0.9 (owner-approved; adopted for V3 on 2026-11-01)", "V2 Project Catalog v1.0 content reissue (owner-approved; main controlling baseline recorded 2026-11-06)")],
    "docs/CATALOG_TO_PROFESSOR_IMPLEMENTATION_CONFORMANCE_MATRIX.md": [("V2 Project Catalog v0.9 (owner-approved; adopted for V3 on 2026-11-01)", "V2 Project Catalog v1.0 content reissue (owner-approved; main controlling baseline recorded 2026-11-06)")],
}
for name, pairs in replacements.items():
    p = Path(name)
    text = p.read_text(encoding="utf-8")
    for old, new in pairs:
        text = text.replace(old, new)
    p.write_text(text, encoding="utf-8")
