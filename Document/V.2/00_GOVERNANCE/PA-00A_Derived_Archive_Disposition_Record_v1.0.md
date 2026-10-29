# PA-00A Derived Archive Disposition Record

Record ID: PA-00A-DEC-01
Record type: Owner disposition / derived archive selection
Version: 1.0
Status: Disposition recorded; archive selection resolved
Decision date: 2026-10-23
Decision authority: Project owner, explicit instruction in current task
Scope: The two preserved derived v2.2 OWNER_APPROVED archives only

## Owner disposition

“They both are the same by context, choose the latest and dismiss the other.”

This is an explicit owner disposition to choose the latest applicable derived package based on dated/versioned context. It is not a byte-identity determination. Both archives remain preserved unchanged.

## Selected archive

File: 08_ARCHIVE\derived_releases\Master_Project_Documentation_Package_v2.2_OWNER_APPROVED.zip
Package version/status: v2.2 / OWNER-APPROVED
Exact SHA-256: 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72
Size: 509,997 bytes
Decision: Selected as the latest applicable derived package and controlling derivative for PA-00A.

## Superseded archive

File: 08_ARCHIVE\derived_releases\Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1).zip
Package version/status: v2.2 / OWNER-APPROVED claim inside package
Exact SHA-256: 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8
Size: 508,950 bytes
Status: Superseded / non-controlling by the owner's explicit disposition. Preserved unchanged as historical evidence.

## Rationale and evidence

1. The v2.2 release/control entries in the selected 584dc7… archive (README/package status, owner approval record, release note, and document version register) have internal ZIP member timestamps of 2026-10-22 23:46. The corresponding entries in the 090b09… archive have timestamps of 2026-10-22 23:44. This package-internal chronology supports 584dc7… as the later issue. Both packages state prepared/decision date 2026-10-23 and version v2.2; those date/version labels alone do not distinguish them.
2. The preserved PA-00A release receipt names output SHA-256 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72, binds it to source archive SHA-256 cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46, and records ZIP integrity PASS. The prior PA-00A reconciliation report also identifies this exact output.
3. The 090b09… archive's approval/verification records say its final ZIP hash is in an external sidecar. No matching sidecar is present in this workspace's bounded source evidence. This candidate's local file modification time is later than the selected file's, but that records copy/write chronology, not the package-internal version chronology.
4. Local SHA-256 recomputation and ZIP integrity checks confirmed both distinct preserved files. This disposition does not claim the two ZIPs are byte-identical or that the superseded archive is invalid.

## Scope and remaining status

This decision resolves CON-01's choice between the two derived variants. It does not resolve the Roadmap gate-definition gap, approve Roadmap v1.6, establish implementation readiness, or authorize implementation. At this record''s issue PA-00A remained PARTIAL / HOLD pending Roadmap reconciliation and exact-version approval. This interim status is superseded by the current owner disposition and closure v1.1.


## Current reconciliation status addendum — 2026-10-23

The selected archive and superseded alternate dispositions above remain in force unchanged. The former PARTIAL / HOLD statement records the state before the current owner decisions and is superseded as to PA-00A closure by PA-00A-OWNER-DISPOSITION-2026-10-23-01 and closure record v1.1. The archive-choice decision remains resolved; PA-00A is now CLOSED only for the bounded reconciliation scope. No gate pass or implementation readiness is implied.
