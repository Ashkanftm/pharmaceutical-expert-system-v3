# PA-00B-016 Row Comparison v2.0

Status: EXECUTED AND REPRODUCIBLY EXTRACTED; row-level exact equivalence NOT VERIFIED; NOT ACCEPTED as closure evidence.

## Bound inputs

- Archive: `owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1).zip`, 508950 bytes, SHA-256 `090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8`. Sidecar `Master_Project_Documentation_Package_v2.2_OWNER_APPROVED_APPROVAL_SIDECAR.txt` and verification JSON bind these exact bytes; the sidecar states OWNER-APPROVED and scope Documents 01–09 plus supporting records. This package-level approval conflicts with its embedded version register and with other baseline/authority records; no conflict is adjudicated here.
- Catalog member: `release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx`, 78508 bytes, SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`.
- Matrix: `06_REPORTS/PA-00B_174_clause_traceability_matrix_v1.6.csv`, 447689 bytes (SHA-256 recorded in receipt).

## Method and normalization

PowerShell 5.1.26100.9711 / .NET Framework CLR 4.0.30319.42000; `Add-Type -AssemblyName System.IO.Compression.FileSystem`; `ZipFile.OpenRead`; read the named DOCX member stream in memory; open nested DOCX with `ZipArchive`; parse `word/document.xml` using `System.Xml.XmlDocument`; select `//w:body/w:p` in document order and concatenate descendant `w:t` text in each paragraph without inserted separators. Paragraph indices are 1-based. The matrix was parsed with `Import-Csv`. Canonical heading candidate rule: paragraph starts with `Ldd-Sdd-Cdd`, whitespace, then em dash or hyphen. Exact comparison normalization is Unicode NFC, CR/LF folded to LF, and XML text runs concatenated as above; no case folding, punctuation removal, whitespace collapse, or semantic equivalence is allowed. Embedded tables, headers, footnotes, revisions, fields, and text boxes are not included in this paragraph method; Catalog's one table yielded no candidate clause IDs.

## Results

The DOCX yields 876 body paragraphs, 180 candidate heading paragraphs, 174 unique canonical IDs. Duplicate headings: L01-S01-C01 x4; L01-S01-C04 x2; C05 x2; C06 x2. Matrix v1.6 has 174 rows and 174 unique IDs; set comparison gives zero missing and zero extra IDs. All 174 matrix rows reference the selected 090 outer hash and the exact Catalog member hash. The matrix carries 174 `SOURCE-TEXT MAPPED; documentary identity only` dispositions. A header/body occurrence search alone is not proof of row text: duplicate C01 requires contextual canonical-occurrence adjudication, and its row locator says occurrence 3 while current extraction finds four headings (matrix itself notes source headings=3). The matrix's first-row `Original_Matrix_Text` remains an unresolved placeholder. Current matrix exact-source text and paragraph spans can be independently read, but there is no verified source selection/precedence decision that resolves whether v1.6's asserted span is the controlling canonical occurrence for every row. Accordingly wording differences are NOT DETERMINED, not zero. No semantic CSV structural check is substituted for this result.

The precise closure action is an authorized source authority decision binding archive bytes, applicable member and canonical Catalog structure/occurrence policy, followed by a reviewer-readable normalized row comparison and correction successor if mismatches exist. No predecessor was edited.
