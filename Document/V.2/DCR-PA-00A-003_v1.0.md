# DCR-PA-00A-003 â€” Documentation Predecessor Baseline Authority Reconciliation

Record ID: DCR-PA-00A-003  
Version: 1.0  
Date: 2026-10-26  
Status: EXECUTED â€” bounded documentary authority update  
Authority: Current owner instruction explicitly directs that Master Project Documentation Package v2.2 be identified as an owner-approved predecessor baseline and v2.0 as historical/superseded for current-baseline purposes.  
Predecessor: `00_GOVERNANCE/PA-00A_authority_version_register.csv` (preserved unchanged).

## Change and evidence

Issue `00_GOVERNANCE/PA-00A_authority_version_register_v2.0.csv` as the explicitly CURRENT successor authority register. It records v2.2 as owner-approved predecessor documentation baseline on the basis of owner instruction and approval record `APR-2026-10-23-MASTER-PACKAGE-V2.2`, represented by `owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED_APPROVAL_SIDECAR.txt` and the matching verification JSON. The sidecar binds exact archive bytes 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8 (508950 bytes).

The prior PA-00A disposition `00_GOVERNANCE/PA-00A_Derived_Archive_Disposition_Record_v1.0.md` selected bytes 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72 (509997 bytes) as a derivative for its bounded PA-00A selection. The workspace receipt in `08_ARCHIVE/approval_evidence/PA-00A_Release_Verification_Receipt.txt` binds that derivative to source input cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46. These are distinct archive identities with differing members. The owner instruction establishes v2.2 approval at the documentation baseline level; it does not silently establish that 090 and 584 are the same applicable archive, extend the 090 sidecar to 584, or resolve derivative member-scope applicability. Preserve that conflict as unresolved pending authoritative source evidence.

Package v2.0 remains in the successor register as HISTORICAL / SUPERSEDED FOR CURRENT BASELINE PURPOSES. Its original approval provenance is retained; the change does not erase or invalidate historical approvals within their scope.

## Limits and record control

This is a bounded documentation governance change only. Approval of v2.2 as predecessor baseline does not imply S0-G0 or G0 passage, PA-00C entry authorization, application implementation approval, runtime/testing/scientific validation, or independent review. No Roadmap, GDODR, predecessor register, historical decision, ACL, security control, or mutable root task report is changed. No ECR applies because no engineering implementation/configuration changed.

Successor register, verification receipt, and versioned task report are additive versioned records. The approved Roadmap and GDODR byte hashes are checked before and after record creation.
