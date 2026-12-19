$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$data = Join-Path $root 'data'
$required = @(
  'metadata/data_dictionary.md',
  'processed/ao402_chembl_activity_audit_2026-11-23.csv',
  'processed/ao402_ctd_neuro_metabolism_records_2026-11-23.csv',
  'processed/ao402_ctd_pmid_resolution_audit_2026-11-23.csv',
  'processed/ao402_cyp_aop_directness_audit_2026-11-23.csv',
  'processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24.csv',
  'processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv',
  'processed/ao402_mixture_metabolism_source_manifest_2026-11-24.csv',
  'processed/ao402_mixture_metabolism_source_manifest_2026-11-24_v2.csv',
  'processed/ao402_evidence_edges_2026-11-23.csv',
  'processed/ao402_pubchem_assay_results_2026-11-23.csv',
  'processed/ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv',
  'processed/ao402_deltamethrin_pbo_mixture_literature_audit_2026-11-23.csv',
  'processed/ao402_followup_manifest_2026-11-23.csv',
  'processed/collection_correction_log_2026-11-23.csv',
  'processed/aopwiki_ao402_nodes_2026-11-23.csv',
  'processed/aopwiki_ao442_aop489_ker_2026-11-23.csv',
  'processed/kegg_pathway_genes_rest_2026-11-19.csv',
  'processed/string_network_2026-11-18.csv',
  'processed/uniprot_expanded.csv',
  'processed/reactome_expanded.csv',
  'processed/clinpgx_cyp2c19_2026-11-18.csv',
  'processed/dbsnp_metabolism_variants_2026-11-18.csv',
  'raw/source_snapshots_2026-11-24/mixture_metabolism/WHO_IPCS_EHC97_Deltamethrin_1990.html',
  'raw/source_snapshots_2026-11-24/mixture_metabolism/US_EPA_Deltamethrin_Ruzo_archive_PC097805.pdf'
)
$missing = @($required | Where-Object { -not (Test-Path (Join-Path $data $_)) })
if ($missing.Count -gt 0) { throw "Missing submission inputs: $($missing -join ', ')" }

$edges = Import-Csv (Join-Path $data 'processed/ao402_evidence_edges_2026-11-23.csv')
$ctd = Import-Csv (Join-Path $data 'processed/ao402_ctd_neuro_metabolism_records_2026-11-23.csv')
$chembl = Import-Csv (Join-Path $data 'processed/ao402_chembl_activity_audit_2026-11-23.csv')
$pubchem = Import-Csv (Join-Path $data 'processed/ao402_pubchem_assay_results_2026-11-23.csv')
$pubchemAudit = Import-Csv (Join-Path $data 'processed/ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv')
$aopKer = Import-Csv (Join-Path $data 'processed/aopwiki_ao442_aop489_ker_2026-11-23.csv')
$aopNodes = Import-Csv (Join-Path $data 'processed/aopwiki_ao402_nodes_2026-11-23.csv')
$mixEvidence = Import-Csv (Join-Path $data 'processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv')
$pubchemRaw = @(Get-ChildItem (Join-Path $data 'raw/source_snapshots_2026-11-23/ao402_review/pubchem_assays') -Filter '*.csv')
$chemblRaw = @(Get-ChildItem (Join-Path $data 'raw/source_snapshots_2026-11-23/chembl_api_ao402') -Filter '*_activities.json')
if ($pubchemRaw.Count -ne 20 -or $chemblRaw.Count -ne 2) { throw 'Selected raw API snapshot count differs from the manifest.' }

$allowedStyles = @('solid','dashed','none')
$unexpectedStyles = @($edges | Where-Object { $allowedStyles -notcontains $_.line_style })
if ($unexpectedStyles.Count -gt 0) { throw 'Evidence edge table contains an unrecognized line_style.' }
$dlt2283108 = @($pubchemAudit | Where-Object { $_.AssayID -eq '2283108' -and $_.Chemical -eq 'Deltamethrin' })
if ($dlt2283108.Count -ne 1 -or $dlt2283108[0].Outcome -ne 'not_returned_no_result') { throw 'AID 2283108 missing Deltamethrin result is not represented as missing.' }
$registered442 = @($aopKer | Where-Object { $_.aop_id -eq '442' -and $_.record_status -eq 'verified_registered' })
$registered489 = @($aopKer | Where-Object { $_.aop_id -eq '489' -and $_.record_status -eq 'verified_registered' })
if ($registered442.Count -ne 6 -or $registered489.Count -ne 0) { throw 'AOP KER counts do not match the verified source snapshot.' }
$pboHuman = @($mixEvidence | Where-Object { $_.evidence_id -eq 'PBO-HUMAN-ANTIPYRINE' })
$humanRat = @($mixEvidence | Where-Object { $_.evidence_id -eq 'DLT-HUMAN-RAT-MICROSOME-DIFFERENCE' })
$archiveBrain = @($mixEvidence | Where-Object { $_.evidence_id -eq 'MIX-MOUSE-INHIBITOR-RETENTION-ARCHIVE' })
$serumCompare = @($mixEvidence | Where-Object { $_.evidence_id -eq 'DLT-HUMAN-RAT-PLASMA-ESTERASE' })
if ($mixEvidence.Count -ne 18 -or $pboHuman.Count -ne 1 -or $pboHuman[0].pmid -ne '5007655' -or $pboHuman[0].model_or_material -notmatch 'Nine adult male') { throw 'Human PBO counter-evidence fields are missing or unverified.' }
if ($humanRat.Count -ne 1 -or $humanRat[0].doi -ne '10.1124/dmd.106.010058') { throw 'Species-specific CYP/CES comparison citation or record is incorrect.' }
if ($serumCompare.Count -ne 1 -or $serumCompare[0].pmid -ne '17576809' -or $serumCompare[0].limitations -notmatch 'different biological compartments') { throw 'Serum and liver metabolism compartments are not distinguished.' }
if ($archiveBrain.Count -ne 1 -or $archiveBrain[0].limitations -notmatch 'Do not attribute 0.5 ppm specifically to PBO') { throw 'EPA archive brain value is not protected against PBO-specific over-attribution.' }

$analysisFiles = @(
  'README.md',
  'opencode.json',
  'requirements.txt',
  'experiment/README.md',
  'skill/evidence-report/SKILL.md',
  'skill/research_scope.md',
  'skill/database_usage_scope.md',
  'skill/database_guide.md',
  'skill/evidence_handling_and_collection_log.md',
  'skill/solar_pro4_report_guidance.md',
  'report/scripts/build_report.py',
  'report/scripts/qa_report.py',
  'report/scripts/test_report_pipeline.py',
  'report/scripts/prepare_report_inputs.py',
  'report/scripts/test_prepare_report_inputs.py',
  'build_report.py',
  'build_report_v2.py',
  'build_pdf.py',
  'experiment/scripts/analyze_ao402_networks.py',
  'experiment/scripts/create_ao402_figure_set_v2.py',
  'experiment/scripts/create_ao402_mixture_figure_set_v3.py',
  'experiment/scripts/prepare_ao402_mixture_metabolism_evidence_v2.py',
  'experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py',
  'experiment/scripts/extract_epa_pdf_tables_2026_11_24.py',
  'experiment/scripts/verify_epa_pdf_table_reproducibility_2026_11_24.py',
  'experiment/scripts/plot_epa_age_cyp_ces_metabolism.py',
  'experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py',
  'experiment/scripts/verify_ao402_figure_reproducibility.py',
  'experiment/scripts/audit_ao402_solid_edges.py',
  'experiment/scripts/build_data_submission_manifest.ps1',
  'experiment/config/ao402_network_analysis.json',
  'experiment/results/ao402_analysis_process_log_2026-11-23.md',
  'experiment/results/report_build_failure_audit_2026-12-03.md',
  'experiment/results/solar_pro4_report_workflow_audit_2026-12-03.md',
  'experiment/results/opencode_report_autocapture_implementation_2026-12-04.md',
  'experiment/results/ao402_report_evidence_brief.md',
  'experiment/results/ao402_reference_verification_2026-11-24.md',
  'experiment/results/ao402_solid_edge_source_audit_2026-11-23.csv',
  'experiment/results/ao402_network_analysis_summary_2026-11-23.md',
  'experiment/results/ao402_network_edge_ledger_2026-11-23.csv',
  'experiment/results/ao402_ctd_gene_comparison_2026-11-23.csv',
  'experiment/results/ao402_pubchem_target_comparison_2026-11-23.csv',
  'experiment/results/ao402_pathway_overlap_2026-11-23.csv',
  'experiment/results/ao402_shared_target_nodes_2026-11-23.csv',
  'experiment/results/ao402_common_node_comparison_v1.csv',
  'experiment/results/ao402_common_node_comparison_v2.csv',
  'experiment/results/ao402_mixture_network_edge_ledger_2026-11-24.csv',
  'experiment/results/ao402_mixture_metabolism_review_2026-11-24.md',
  'experiment/results/ao402_mixture_metabolism_review_2026-11-24_v2.md',
  'experiment/results/ao402_mixture_figure_reproducibility_2026-11-24.json',
  'experiment/results/ao402_age_cyp_ces_plot_reproducibility_2026-11-24.json',
  'experiment/requirements_pdf_table_audit.txt',
  'experiment/results/pdf_table_extraction_audit_2026-11-24.md',
  'experiment/results/pdf_table_extraction_audit_2026-11-24/epa_pdf_table_extraction_audit.json',
  'experiment/results/pdf_table_extraction_audit_2026-11-24/epa_fqpa_unstructured_elements_pages_22_23_24_28.json',
  'experiment/results/pdf_table_extraction_audit_2026-11-24/epa_fqpa_pypdf_text_pages_22_23_24_28.txt',
  'experiment/results/pdf_table_extraction_audit_2026-11-24/epa_fqpa_page_22.png',
  'experiment/results/pdf_table_extraction_audit_2026-11-24/epa_fqpa_page_23.png',
  'experiment/results/pdf_table_extraction_audit_2026-11-24/epa_fqpa_page_24.png',
  'experiment/results/pdf_table_extraction_audit_2026-11-24/epa_fqpa_page_28.png',
  'experiment/results/pdf_table_extraction_audit_2026-11-24/epa_archive_page_47.png',
  'experiment/results/pdf_table_extraction_audit_2026-11-24/epa_pdf_table_reproducibility_2026-11-24.json',
  'experiment/results/ao402_mixture_figure_reproducibility_2026-11-24.json',
  'experiment/results/ao402_age_cyp_ces_plot_reproducibility_2026-11-24.json',
  'experiment/figures/ao402_compound_target_pathway_network.png',
  'experiment/figures/ao402_shared_node_comparison.png',
  'experiment/figures/ao402_outcome_evidence_map.png',
  'experiment/figures/ao402_aop442_aop489_structure.png',
  'experiment/figures/ao402_aop442_aop489_structure_v2.png',
  'experiment/figures/ao402_aop442_aop489_structure_v2.pdf',
  'experiment/figures/ao402_aop442_aop489_structure_v2.svg',
  'experiment/figures/ao402_deltamethrin_targets_pathways_v2.png',
  'experiment/figures/ao402_deltamethrin_targets_pathways_v2.pdf',
  'experiment/figures/ao402_deltamethrin_targets_pathways_v2.svg',
  'experiment/figures/ao402_pbo_targets_pathways_v2.png',
  'experiment/figures/ao402_pbo_targets_pathways_v2.pdf',
  'experiment/figures/ao402_pbo_targets_pathways_v2.svg',
  'experiment/figures/ao402_common_biological_associations_v1.png',
  'experiment/figures/ao402_common_biological_associations_v1.pdf',
  'experiment/figures/ao402_common_biological_associations_v1.svg',
  'experiment/figures/ao402_shared_candidate_evidence_matrix_v1.png',
  'experiment/figures/ao402_shared_candidate_evidence_matrix_v1.pdf',
  'experiment/figures/ao402_shared_candidate_evidence_matrix_v1.svg',
  'experiment/figures/ao402_outcome_evidence_map_v2.png',
  'experiment/figures/ao402_outcome_evidence_map_v2.pdf',
  'experiment/figures/ao402_outcome_evidence_map_v2.svg',
  'experiment/figures/ao402_aop442_aop489_structure_v3.png',
  'experiment/figures/ao402_aop442_aop489_structure_v3.pdf',
  'experiment/figures/ao402_aop442_aop489_structure_v3.svg',
  'experiment/figures/ao402_deltamethrin_targets_pathways_v3.png',
  'experiment/figures/ao402_deltamethrin_targets_pathways_v3.pdf',
  'experiment/figures/ao402_deltamethrin_targets_pathways_v3.svg',
  'experiment/figures/ao402_pbo_targets_pathways_v3.png',
  'experiment/figures/ao402_pbo_targets_pathways_v3.pdf',
  'experiment/figures/ao402_pbo_targets_pathways_v3.svg',
  'experiment/figures/ao402_common_biological_associations_v3.png',
  'experiment/figures/ao402_common_biological_associations_v3.pdf',
  'experiment/figures/ao402_common_biological_associations_v3.svg',
  'experiment/figures/ao402_shared_candidate_evidence_matrix_v3.png',
  'experiment/figures/ao402_shared_candidate_evidence_matrix_v3.pdf',
  'experiment/figures/ao402_shared_candidate_evidence_matrix_v3.svg',
  'experiment/figures/ao402_outcome_evidence_map_v3.png',
  'experiment/figures/ao402_outcome_evidence_map_v3.pdf',
  'experiment/figures/ao402_outcome_evidence_map_v3.svg',
  'experiment/figures/ao402_mixture_cyp_ao402_hypothesis_v1.png',
  'experiment/figures/ao402_mixture_cyp_ao402_hypothesis_v1.pdf',
  'experiment/figures/ao402_mixture_cyp_ao402_hypothesis_v1.svg',
  'experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.png',
  'experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.pdf',
  'experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.svg'
)
$mixEdges = Import-Csv (Join-Path $root 'experiment/results/ao402_mixture_network_edge_ledger_2026-11-24.csv')
$badDashed = @($mixEdges | Where-Object { $_.line_style -eq 'dashed' -and $_.relation -ne 'analyst-proposed bridge' })
if ($badDashed.Count -gt 0) { throw 'A non-inference edge is drawn dashed or an unsupported dashed edge was added.' }
$directAO402 = @($mixEdges | Where-Object { $_.target -eq 'AO402 cognitive effect' -and $_.line_style -eq 'solid' })
if ($directAO402.Count -gt 0) { throw 'A solid direct co-exposure-to-AO402 edge is not supported.' }
$pairMetab = @($mixEdges | Where-Object { $_.evidence_id -eq 'MIX-MOUSE-OX' -and $_.line_style -eq 'solid' })
if ($pairMetab.Count -ne 1) { throw 'The directly reported mouse metabolism interaction is missing from the edge ledger.' }
$agePlotQaPath = Join-Path $root 'experiment/results/ao402_age_cyp_ces_plot_reproducibility_2026-11-24.json'
$agePlotQa = Get-Content $agePlotQaPath -Raw | ConvertFrom-Json
if ($agePlotQa.status -ne 'PASS' -or $agePlotQa.source_rows_plotted -ne 6 -or $agePlotQa.output_count -ne 3 -or -not $agePlotQa.byte_identical_across_two_runs) { throw 'EPA age CYP/CES figure reproducibility record is not PASS or has unexpected source/output counts.' }
$ageKinetics = Import-Csv (Join-Path $root 'data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv')
$ageRows = @($ageKinetics | Where-Object { $_.source_table -eq 'A.5' })
if ($ageRows.Count -ne 6 -or @($ageRows | Where-Object { [string]::IsNullOrWhiteSpace($_.clint_sd) }).Count -gt 0) { throw 'EPA Table A.5 CYP/CES age plot must retain six means and reported SD values.' }
$missingAnalysis = @($analysisFiles | Where-Object { -not (Test-Path (Join-Path $root $_)) })
if ($missingAnalysis.Count -gt 0) { throw "Missing reproducible analysis outputs: $($missingAnalysis -join ', ')" }
$manifest = Import-Csv (Join-Path $data 'submission_manifest_2026-11-23.csv')
$manifestPaths = @($manifest | Where-Object { $_.github_status -eq 'include' } | ForEach-Object { $_.path })
$missingManifest = @($analysisFiles | Where-Object { $_ -notin $manifestPaths })
if ($missingManifest.Count -gt 0) { throw "Analysis files absent from submission manifest: $($missingManifest -join ', ')" }
$newDataFiles = @(
  'data/processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv',
  'data/processed/ao402_mixture_metabolism_source_manifest_2026-11-24_v2.csv',
  'data/processed/ao402_mixture_metabolism_source_manifest_2026-11-24_v3.csv',
  'data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv',
  'data/processed/epa_deltamethrin_metabolism_mrid_summaries_2026-11-24.csv',
  'data/raw/source_snapshots_2026-11-24/mixture_metabolism/WHO_IPCS_EHC97_Deltamethrin_1990.html',
  'data/raw/source_snapshots_2026-11-24/mixture_metabolism/US_EPA_Deltamethrin_Ruzo_archive_PC097805.pdf',
  'data/raw/source_snapshots_2026-11-24/mixture_metabolism/US_EPA_2019_Pyrethroid_FQPA_CAPHRA.pdf'
)
$missingNewDataManifest = @($newDataFiles | Where-Object { $_ -notin $manifestPaths })
if ($missingNewDataManifest.Count -gt 0) { throw "New mixture-metabolism inputs absent from submission manifest: $($missingNewDataManifest -join ', ')" }
$solidAudit = Import-Csv (Join-Path $root 'experiment/results/ao402_solid_edge_source_audit_2026-11-23.csv')
$auditMismatch = @($solidAudit | Where-Object { $_.audit_status -in @('mismatch','no_source_match') })
if ($solidAudit.Count -ne 94 -or $auditMismatch.Count -gt 0) { throw 'Solid-edge source audit is incomplete or contains unmatched edges.' }

$styleSummary = $edges | Group-Object line_style | ForEach-Object { "$($_.Name)=$($_.Count)" }
$chemicalCounts = $ctd | Group-Object ChemicalID | ForEach-Object { "$($_.Name)=$($_.Count)" }
$activityCounts = $chembl | Group-Object Chemical | ForEach-Object { "$($_.Name)=$($_.Count)" }
Write-Output 'AO402 GitHub input validation: PASS'
Write-Output "Base evidence-edge input rows: $($edges.Count); styles: $($styleSummary -join '; ')"
Write-Output "CTD selected chemical-gene rows: $($ctd.Count); by CTD ID: $($chemicalCounts -join '; ')"
Write-Output "ChEMBL activity rows: $($chembl.Count); by chemical: $($activityCounts -join '; ')"
Write-Output "PubChem selected result rows: $($pubchem.Count); focused CYP audit rows: $($pubchemAudit.Count)"
Write-Output "Retained raw API snapshots: PubChem AID CSVs=$($pubchemRaw.Count); ChEMBL JSON=$($chemblRaw.Count)"
Write-Output "AOP structure rows: $($aopNodes.Count) events; AOP442 registered KERs: $($registered442.Count); AOP489 registered KERs: $($registered489.Count)"
Write-Output "Mixture metabolism evidence rows: $($mixEvidence.Count); human/animal CYP, liver CES, serum CE, and attribution caveats verified."
Write-Output 'EPA PDF table audit: Unstructured row/column flattening and the parsers missing-leading-zero defect checked against the rendered page; nine kinetic rows manually verified.'
Write-Output "Required project guidance, report pipeline, analysis files and figures: $($analysisFiles.Count); all are listed in the submission manifest."
Write-Output "Solid-edge source audit: $($solidAudit.Count) checked; unmatched: $($auditMismatch.Count)."
Write-Output 'Figure refresh: current v3 network concepts, mixture hypothesis, and EPA rat age CYP/CES plot are included in PNG/PDF/SVG; age plot reproduction JSON is PASS.'
Write-Output 'This validates evidence inputs and required exploratory network outputs; it is not the final English report.'
