$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$z=[System.IO.Compression.ZipFile]::OpenRead("01_SOURCE_BASELINE/source_packages/Master_Project_Documentation_Package_v2.2_CORRECTED_REVIEW.zip")
$e=$z.GetEntry("release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx")
$m=[IO.MemoryStream]::new();$s=$e.Open();$s.CopyTo($m);$s.Dispose();$m.Position=0
$d=[System.IO.Compression.ZipArchive]::new($m,[System.IO.Compression.ZipArchiveMode]::Read)
$r=[IO.StreamReader]::new($d.GetEntry("word/document.xml").Open());$x=[xml]$r.ReadToEnd();$r.Dispose()
$n=[Xml.XmlNamespaceManager]::new($x.NameTable);$n.AddNamespace("w","http://schemas.openxmlformats.org/wordprocessingml/2006/main")
$p=@();foreach($q in $x.SelectNodes("//w:body//w:p",$n)){$p+=,((($q.SelectNodes(".//w:t",$n)|%{$_.InnerText}) -join ""))}
$h=@();$nodes=$x.SelectNodes("//w:body//w:p",$n);for($i=0;$i -lt $p.Count;$i++){$st=$nodes[$i].SelectSingleNode("./w:pPr/w:pStyle",$n);if($st -and $p[$i] -match "^L0[123]-S[0-9]{2}-C[0-9]{2} — .+" ){$h+=,[pscustomobject]@{I=$i;ID=$p[$i].Substring(0,12);Title=$p[$i].Substring(15)}}}
$u=@($h.ID|Sort-Object -Unique);if($u.Count -ne 174 -or $h.Count -ne 174){throw "unexpected heading count $($h.Count)"}
$ah=(Get-FileHash "01_SOURCE_BASELINE/source_packages/Master_Project_Documentation_Package_v2.2_CORRECTED_REVIEW.zip" -Algorithm SHA256).Hash.ToLower();if($ah -ne "cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46"){throw "hash mismatch"}
$rows=@();for($k=0;$k -lt $h.Count;$k++){$q=$h[$k];$end=if($k+1 -lt $h.Count){$h[$k+1].I}else{$p.Count};$body=@($p[($q.I+1)..($end-1)]|?{$_ -and $_ -notmatch "^(L0[123]-S[0-9]{2}|V2 outline|Transfer status|Status:|Purpose$)"}) -join "`n";$rows+=,[pscustomobject]@{Clause_ID=$q.ID;Exact_Source_Wording=$q.Title+"`n"+$body;Source_Document_Member=$e.FullName;Source_Member_SHA256="87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b";Source_Archive_SHA256=$ah;Authority_Version="Catalog v1.0; active baseline selected by DCR-PA-FU-011; package register authority wording conflict retained";Applicability_Disposition_Rationale="Clause applicability/disposition needs accountable scope owner";Requirement_Type_Boundary="Clause-specific classification review required";Ambiguity_Questions="Clause-specific interpretation/domain boundary review required";Proposed_Architecture_Component="PROPOSED; component assignment unapproved";Dependencies_Prerequisite_Gates="Assess dependencies; S0-G0 precedes G0; no gate pass inferred";WP_Mapping_Exclusions="PROPOSED WP-00; downstream WP mapping/exclusions require review";Acceptance_Criteria="AC-01: 100% mapping, named primary owner, zero referential errors; implementation mapping unmet";Verification_Method_Evidence="EV-01 automated join and reviewer sign-off; downstream evidence absent";Approval_Status="Active Catalog reference selected; no downstream acceptance";Unresolved_Status="OPEN: applicability, type, mappings, owner, independent verification and acceptance"}}
$out="06_REPORTS/PA-00B_174_clause_traceability_matrix_v1.2.csv";$rows|Export-Csv -NoTypeInformation -Encoding UTF8 $out;"headings=$($h.Count) ids=$($u.Count) rows=$($rows.Count) source=$ah";$d.Dispose();$m.Dispose();$z.Dispose()


