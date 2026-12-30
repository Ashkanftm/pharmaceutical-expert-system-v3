$ErrorActionPreference = 'Stop'
$base = Join-Path (Get-Location).Path 'evidence/p2_01'
$trace = Import-Csv (Join-Path $base 'P2-01_ATOMIC_OBLIGATION_TO_DESIGN_TRACEABILITY.csv')
$exceptions = Import-Csv (Join-Path $base 'P2-01_TRACEABILITY_EXCEPTION_REGISTER.csv')
$catalog = Import-Csv (Join-Path (Get-Location).Path 'evidence/subplan_a/v3_working_baseline/catalog_to_professor_conformance_matrix.csv')
$reverse = Import-Csv (Join-Path (Get-Location).Path 'docs/controlled_sources/Document_02_rev15.13_OWNER_APPROVED_MAIN_CONTROLLING_Package/Source_Registers/Independent_174_Reverse_Obligation_Coverage.csv')
$forward = Import-Csv (Join-Path (Get-Location).Path 'docs/controlled_sources/Document_02_rev15.13_OWNER_APPROVED_MAIN_CONTROLLING_Package/Source_Registers/Independent_127_Obligation_Ledger.csv')
$alloc = Import-Csv (Join-Path (Get-Location).Path 'docs/reviews/component_allocation_reconciliation.csv')
$specs = Import-Csv (Join-Path (Get-Location).Path 'docs/TECHNICAL_SPECIFICATION_REGISTER.csv')
$at = Import-Csv (Join-Path (Get-Location).Path 'docs/reviews/AT_topic_reference_reconciliation.csv')
$validComponentIds = @($alloc.Component_ID | Sort-Object -Unique)
$validSpecIds = @($specs.Specification_ID)
$fail = [Collections.Generic.List[string]]::new()
if ($trace.Count -ne $reverse.Count) { $fail.Add('trace row count differs from D02 reverse source') }
if (($trace.Obligation_ID | Sort-Object -Unique).Count -ne $trace.Count) { $fail.Add('trace obligation IDs not unique') }
if (($trace.Parent_Catalog_ID | Sort-Object -Unique).Count -ne 174) { $fail.Add('trace Catalog clause count not 174') }
if (($catalog.clause_id | Sort-Object -Unique).Count -ne 174) { $fail.Add('canonical engineering matrix ID count not 174') }
if (@(Compare-Object ($trace.Obligation_ID | Sort-Object -Unique) ($reverse.Obligation_ID | Sort-Object -Unique)).Count -gt 0) { $fail.Add('trace does not preserve all reverse IDs') }
if (($trace.Forward_Ledger_Obligation_ID | Where-Object {$_ -notlike 'NO_*'} | Sort-Object -Unique).Count -ne $forward.Count) { $fail.Add('exact forward links do not equal forward register count') }
if (($alloc | ForEach-Object { '{0}/{1}' -f $_.Catalog_ID,$_.Component_ID } | Sort-Object -Unique).Count -ne 595) { $fail.Add('component assignments are not 595 unique pairs') }
if (($at | Where-Object Semantic_Screen_Result -like 'WEAK*').Count -ne 243) { $fail.Add('weak AT reference count not 243') }
foreach ($r in $trace) {
  if ($r.Parent_Catalog_ID -notin $catalog.clause_id) { $fail.Add(('invalid Catalog ID {0}' -f $r.Parent_Catalog_ID)) }
  if ($r.Scope_Disposition -notin @('IN_SCOPE','CONDITIONAL','OUT_OF_SCOPE','NEEDS_SCOPE_REVIEW')) { $fail.Add(('bad scope status {0}' -f $r.Obligation_ID)) }
  if ($r.Decision -ne 'APPROVED (source baselines only; no per-obligation approval inferred)' -or $r.Work -notin @('NOT STARTED','IN PROGRESS','DONE') -or $r.Check -notin @('NOT CHECKED','PASS','FAIL') -or $r.Acceptance -notin @('NOT ACCEPTED','CONDITIONALLY ACCEPTED','ACCEPTED','REJECTED') -or $r.Currency -notin @('CURRENT','SUPERSEDED','WITHDRAWN','EXPIRED','UNDER REVIEW') -or $r.Issue -notin @('OPEN','BLOCKED','MITIGATING','CLOSED')) { $fail.Add(('invalid status dimension {0}' -f $r.Obligation_ID)) }
  if ($r.Verification_Design_Reference -ne 'NO_STABLE_CASE_ID') { $fail.Add(('unexpected verification case {0}' -f $r.Obligation_ID)) }
  foreach ($token in ([regex]::Matches($r.Existing_Component_Assignments,'A-\d{2}') | ForEach-Object Value)) { if ($token -notin $validComponentIds) { $fail.Add(('invalid component {0} on {1}' -f $token,$r.Obligation_ID)) } }
  foreach ($token in ([regex]::Matches($r.Candidate_Technical_Specifications,'TS-V3-[A-Z0-9-]+') | ForEach-Object Value)) { if ($token -notin $validSpecIds) { $fail.Add(('invalid spec {0} on {1}' -f $token,$r.Obligation_ID)) } }
}
$forwardMapped = @{}; foreach ($r in $trace | Where-Object Forward_Ledger_Obligation_ID -notlike 'NO_*') { $forwardMapped[$r.Forward_Ledger_Obligation_ID] = $true }
if ($exceptions.Count -ne 554) { $fail.Add(('exception count expected 554 got {0}' -f $exceptions.Count)) }
$cats = @{}; foreach ($x in $exceptions) { if (!$cats.ContainsKey($x.Category)) { $cats[$x.Category] = 0 }; $cats[$x.Category]++ }
if ($cats['WEAK_AT_NOT_USED'] -ne 243 -or $cats['STEP30_ALLOCATION_FLAG'] -ne 93 -or $cats['D02_PRODUCT_SCOPE_EXCLUSION'] -ne 53 -or $cats['WEAK_OR_NARRATIVE_VERIFICATION'] -ne 159 -or $cats['UNRESOLVED_SCOPE'] -ne 6) { $fail.Add('exception category counts differ') }
if ($fail.Count) { $fail | ForEach-Object { Write-Error $_ }; exit 1 }
'PASS trace={0}; unique IDs={1}; clauses=174; exact forward links={2}; assignments=595; weak AT preserved=243; exceptions={3}; candidate spec/component refs resolve; no writes performed.' -f $trace.Count,($trace.Obligation_ID|Sort-Object -Unique).Count,$forwardMapped.Count,$exceptions.Count
