$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$dataRoot = Join-Path $root 'data'
$manifestPath = Join-Path $dataRoot 'submission_manifest_2026-11-23.csv'
$includedProcessed = @(
  'ao402_chembl_activity_audit_2026-11-23.csv',
  'ao402_ctd_neuro_metabolism_records_2026-11-23.csv',
  'ao402_ctd_pmid_resolution_audit_2026-11-23.csv',
  'ao402_cyp_aop_directness_audit_2026-11-23.csv',
  'ao402_cyp_mixture_metabolism_evidence_2026-11-24.csv',
  'ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv',
  'ao402_mixture_metabolism_source_manifest_2026-11-24.csv',
  'ao402_mixture_metabolism_source_manifest_2026-11-24_v2.csv',
  'ao402_mixture_metabolism_source_manifest_2026-11-24_v3.csv',
  'epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv',
  'epa_deltamethrin_metabolism_mrid_summaries_2026-11-24.csv',
  'ao402_data_dictionary_2026-11-23.md',
  'ao402_deltamethrin_pbo_mixture_literature_audit_2026-11-23.csv',
  'ao402_evidence_audit_notes_2026-11-23.md',
  'ao402_evidence_edges_2026-11-23.csv',
  'ao402_followup_manifest_2026-11-23.csv',
  'ao402_pubchem_assay_results_2026-11-23.csv',
  'ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv',
  'aopwiki_ao402_nodes_2026-11-23.csv',
  'aopwiki_ao442_aop489_ker_2026-11-23.csv',
  'clinpgx_cyp2c19_2026-11-18.csv',
  'collection_correction_log_2026-11-23.csv',
  'dbsnp_metabolism_variants_2026-11-18.csv',
  'kegg_chemical_id_links_2026-11-18.csv',
  'kegg_pathway_context_2026-11-18.csv',
  'kegg_pathway_genes_rest_2026-11-19.csv',
  'kegg_pathway_metadata_corrected_2026-11-19.csv',
  'public_evidence_curated.csv',
  'reactome_expanded.csv',
  'string_ids_2026-11-18.csv',
  'string_network_2026-11-18.csv',
  'uniprot_expanded.csv'
)
$selected = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
foreach ($name in $includedProcessed) { [void]$selected.Add("data/processed/$name") }
[void]$selected.Add('data/metadata/data_dictionary.md')

$files = Get-ChildItem $dataRoot -Recurse -File | Where-Object { $_.FullName -ne $manifestPath }
$rows = foreach ($file in $files) {
  $relative = $file.FullName.Substring($root.Length + 1).Replace('\','/')
  $include = $selected.Contains($relative)
  if ($relative -match '^data/raw/source_snapshots_2026-11-23/ao402_review/pubchem_assays/[^/]+\.csv$') { $include = $true }
  if ($relative -match '^data/raw/source_snapshots_2026-11-23/chembl_api_ao402/CHEMBL(1201131|1593566)_activities\.json$') { $include = $true }
  if ($relative -match '^data/raw/source_snapshots_2026-11-24/mixture_metabolism/(WHO_IPCS_EHC97_Deltamethrin_1990\.html|US_EPA_Deltamethrin_Ruzo_archive_PC097805\.pdf|US_EPA_2019_Pyrethroid_FQPA_CAPHRA\.pdf)$') { $include = $true }

  $sourceUrl = 'See the record-level source_url or current collection manifest when available.'
  $downloadMethod = 'Use the primary source URL and record IDs retained in the selected evidence tables; do not download a complete database.'
  if ($relative -match 'ctd') {
    $sourceUrl = 'https://ctdbase.org/downloads/'
    $downloadMethod = 'CTD Downloads -> CTD_chem_gene_ixns.csv.gz. Full archive is excluded; selected official CTD rows with their PMID/species/interaction fields are included.'
  } elseif ($relative -match 'toxcast|invitrodb|clowder') {
    $sourceUrl = 'https://www.epa.gov/comptox-tools/exploring-toxcast-data'
    $downloadMethod = 'EPA ToxCast/invitrodb downloads or CTX/CompTox APIs. Large full summary and unfiltered metadata/QC extracts are excluded; selected PubChem-linked assay records are retained.'
  } elseif ($relative -match 'pubchem|PubChem') {
    $sourceUrl = 'https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest'
    $downloadMethod = 'PubChem PUG REST; selected AID requests use /rest/pug/assay/aid/{AID}/CSV?cid=40585,5794.'
  } elseif ($relative -match 'chembl|CHEMBL') {
    $sourceUrl = 'https://www.ebi.ac.uk/chembl/api/data/activity.json'
    $downloadMethod = 'ChEMBL activity API filtered by molecule_chembl_id CHEMBL1593566 or CHEMBL1201131; raw JSON snapshots are retained.'
  } elseif ($relative -match 'aopwiki|ao402_review') {
    $sourceUrl = 'https://aopwiki.org/aops/442 ; https://aopwiki.org/aops/489 ; https://aopwiki.org/events/402'
    $downloadMethod = 'AOP-Wiki event/AOP records. Compact event and KER tables are retained; full HTML snapshots are excluded.'
  } elseif ($relative -match 'kegg') {
    $sourceUrl = 'https://rest.kegg.jp/get/hsa00980 (see pathway-specific source_url fields)'
    $downloadMethod = 'KEGG REST GET for the listed hsa pathway ID; compact gene membership and pathway metadata are retained.'
  }

  if ($include) {
    $reason = 'INCLUDE: selected AO402 evidence, AOP structure, cross-database context, or raw API response needed to review/reproduce current evidence tables.'
  } elseif ($relative -match 'CTD_chem_gene_ixns\.csv\.gz$') {
    $reason = 'EXCLUDE: complete CTD archive (large); the focused CTD gene rows needed for current AO402 analysis are included separately.'
  } elseif ($relative -match 'toxcast_assay_annotations|toxcast_analytical_qc|toxcast_assay_target_mappings|assay_annotations_invitrodb|analytical_qc_invitrodb|assay_target_mappings_invitrodb|INVITRODB_SUMMARY') {
    $reason = 'EXCLUDE: unfiltered database-wide assay annotation/QC or archive; not a chemical-filtered response table and unnecessary for the selected evidence ledger.'
  } elseif ($relative -match 'cid_.*assaysummary|pubchem_assay_summaries|pubchem_assay_activity_values') {
    $reason = 'EXCLUDE: broad assay summary/value dump duplicates selected per-AID PubChem responses and includes many records outside this analysis.'
  } elseif ($relative -match 'ctd_focal_chem_gene_official') {
    $reason = 'EXCLUDE: 11,102-row focal chemical-gene extract is broader than needed; the 84 AO402/neuro-metabolism rows are included.'
  } elseif ($relative -match 'kegg_pathway_genes_rest_2026-11-18') {
    $reason = 'EXCLUDE: older overlapping pathway-gene snapshot; later 2026-11-19 table is included.'
  } elseif ($relative -match 'aop442\.html|aop489\.html|ao402\.html') {
    $reason = 'EXCLUDE: full page snapshots duplicate the compact AOP event/KER tables; stable AOP-Wiki URLs are retained.'
  } elseif ($relative -match 'ao402_shared_nodes') {
    $reason = 'EXCLUDE: superseded derived summary contains an unsupported AID 2283108 CYP2C9 pair claim; original remains local, corrected AID audit is included.'
  } elseif ($relative -match 'collection_status|collection_manifest|existing_data_audit|ctd_accession_crosscheck|source_verification|manual_download_guide') {
    $reason = 'EXCLUDE: older or superseded status/audit snapshot; current follow-up manifest and correction log are included.'
  } elseif ($relative -match 'raw/(chembl_expanded|ctd_expanded|public_evidence_seed|reactome_expanded|uniprot_expanded|toxcast_expanded)') {
    $reason = 'EXCLUDE: legacy seed/raw copy duplicates a processed table or has not been verified for the AO402 comparison.'
  } else {
    $reason = 'EXCLUDE: not in the minimal AO402 evidence set; retain locally. If later used, add the file and its provenance to the manifest.'
  }

  [pscustomobject]@{
    path=$relative; size_bytes=$file.Length; size_kb=[math]::Round($file.Length/1KB,1)
    github_status=if ($include) {'include'} else {'exclude'}
    reason=$reason; source_url=$sourceUrl; download_method=$downloadMethod
  }
}
# The data manifest also enumerates the analysis files required to reproduce
# the AO402 comparison from a GitHub clone, including generated figures.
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
  'experiment/config/ao402_network_analysis.json',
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
  'experiment/scripts/validate_ao402_submission.ps1',
  'experiment/results/ao402_analysis_process_log_2026-11-23.md',
  'experiment/results/report_build_failure_audit_2026-12-03.md',
  'experiment/results/solar_pro4_report_workflow_audit_2026-12-03.md',
  'experiment/results/opencode_report_autocapture_implementation_2026-12-04.md',
  'experiment/results/ao402_report_evidence_brief.md',
  'experiment/results/ao402_reference_verification_2026-11-24.md',
  'experiment/results/ao402_solid_edge_source_audit_2026-11-23.csv',
  'experiment/results/ao402_ctd_gene_comparison_2026-11-23.csv',
  'experiment/results/ao402_network_analysis_summary_2026-11-23.csv',
  'experiment/results/ao402_network_analysis_summary_2026-11-23.md',
  'experiment/results/ao402_network_edge_ledger_2026-11-23.csv',
  'experiment/results/ao402_pathway_overlap_2026-11-23.csv',
  'experiment/results/ao402_pubchem_target_comparison_2026-11-23.csv',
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
  'experiment/figures/ao402_aop442_aop489_structure.png',
  'experiment/figures/ao402_compound_target_pathway_network.png',
  'experiment/figures/ao402_outcome_evidence_map.png',
  'experiment/figures/ao402_shared_node_comparison.png',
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
  'experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.svg',
  'experiment/results/model_report_generation_comparison_2026-12-04.md',
  'report/ao402_report_source.md',
  'report/generated_solar_20261207_02/ao402_report_source.md',
  'report/generated_solar_20261207_02/ao402_comparative_evidence_report.docx',
  'report/generated_solar_20261207_02/ao402_comparative_evidence_report.pdf',
  'report/generated_solar_20261207_02/ao402_report_qa.json',
  'report/generated_solar_20261220_04/ao402_report_source.md',
  'report/generated_solar_20261220_04/ao402_comparative_evidence_report.docx',
  'report/generated_solar_20261220_04/ao402_comparative_evidence_report.pdf',
  'report/generated_solar_20261220_04/ao402_report_qa.json',
  'experiment/results/ao402_solar_pro4_finalization_2026-12-20.md'
)
foreach ($relative in $analysisFiles) {
  $filePath = Join-Path $root $relative
  if (-not (Test-Path $filePath -PathType Leaf)) { throw "Required analysis submission file missing: $relative" }
  $file = Get-Item $filePath
  $rows += [pscustomobject]@{
    path=$relative; size_bytes=$file.Length; size_kb=[math]::Round($file.Length/1KB,1)
    github_status='include'
    reason='INCLUDE: required AO402 analysis code, configuration, reproducibility guidance, generated evidence table, or figure.'
    source_url='Project-generated from allowlisted local source data; see source-level provenance in the evidence ledger and selected input tables.'
    download_method='Recreate network tables with experiment/scripts/analyze_ao402_networks.py, then figures with experiment/scripts/create_ao402_figure_set_v2.py or the CYP/co-exposure update with experiment/scripts/create_ao402_mixture_figure_set_v3.py from repository root.'
  }
}
$rows | Sort-Object github_status,path -Unique | Export-Csv $manifestPath -NoTypeInformation -Encoding utf8
$includedRows = @($rows | Where-Object { $_.github_status -eq 'include' })
$excludedRows = @($rows | Where-Object { $_.github_status -eq 'exclude' })
Write-Output "Manifest written: data/submission_manifest_2026-11-23.csv"
Write-Output "Included submission files: $($includedRows.Count); $([math]::Round((($includedRows | Measure-Object size_bytes -Sum).Sum)/1MB,2)) MB"
Write-Output "Excluded local data files: $($excludedRows.Count); $([math]::Round((($excludedRows | Measure-Object size_bytes -Sum).Sum)/1MB,2)) MB"
