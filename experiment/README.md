# AO402 network analysis

The analysis compares Deltamethrin and piperonyl butoxide (PBO) using only the selected AO402 data files marked `include` in `data/submission_manifest_2026-11-23.csv`.

## Reproduce

From the repository root:

```powershell
python -m pip install -r requirements.txt
python experiment/scripts/analyze_ao402_networks.py
python experiment/scripts/audit_ao402_solid_edges.py
python experiment/scripts/prepare_ao402_mixture_metabolism_evidence_v2.py
python experiment/scripts/create_ao402_mixture_figure_set_v3.py
python experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py
python experiment/scripts/plot_epa_age_cyp_ces_metabolism.py
python experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py
powershell -ExecutionPolicy Bypass -File experiment/scripts/build_data_submission_manifest.ps1
powershell -ExecutionPolicy Bypass -File experiment/scripts/validate_ao402_submission.ps1
```

The analysis uses only included files and makes no network requests. The v2 figure generator and its verifier are historical reproduction options; the report uses the current v3 figure set. The v3 mixture verifier checks figure/table hashes and edge classifications. The EPA age plot reads the processed MRID 49916405 Table A.5 extract, plots the six rat liver-microsome CYP/CES means with source-reported SD, and the verifier requires byte-identical PNG/PDF/SVG after two runs. The submission validator checks the age-plot QA JSON, the six source rows with SD, and manifest inclusion. This local deterministic check does not establish cross-machine reproducibility. The plot is rat-only and Deltamethrin-alone; it is not PBO or AO402 evidence.

## Edge and evidence rules

- Solid edges indicate a source database record, a measured study endpoint, or a registered AOP442 KER. KEGG membership is shown as a thin gray solid contextual edge and does not imply chemical-induced pathway activity.
- Dashed edges in the AO402 evidence map are analyst phenotype-to-outcome concept mappings, not causal evidence and not registered KERs.
- Missing/unverified relationships are not drawn. AID 2283108 has a PBO result but no returned Deltamethrin result; absence is not a negative assay call. Ambiguous AID 2283113 is excluded from strict common-target counts.
- Six PubChem neuro-assay records have no gene/protein assigned. They are typed as assay-endpoint edges in the extended ledger; their assay names are not presented as gene targets.
- AOP489 event boxes are displayed without KER arrows because the checked extract contains zero registered AOP489 KER records.
- CTD C017180 is retained as a qualified decamethrin mapping and is not silently treated as exact stereospecific Deltamethrin identity. CTD co-treatment-only rows are omitted from single-agent counts.
- The shared-node comparison separates same-AID Active records, other assay-specific records, and CTD gene-symbol overlap. SHH records differ by species (mouse vs human); SMO has selected mouse records for both chemicals, but these are not the same experiment. A shared node does not establish a chemical-chemical interaction or an AO402 mechanism.
- Solid epidemiologic association lines report an observed association and do not establish causality. The dashed lines to AO402 are analyst concept mappings. No CYP, SHH, or SMO to AO402 edge is drawn without direct support.

See `results/ao402_analysis_process_log_2026-11-23.md` for selection decisions, errors, corrections, and remaining limits.


## CYP and co-exposure evidence update (2026-11-24)

This non-destructive update adds a versioned evidence table `data/processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv`, its source manifest, a cited edge ledger, and seven v3 figure concepts. The refreshed AO402 map uses high-contrast dashed-line samples; the new mechanism figure distinguishes assay calls from substrate turnover, mouse co-treatment reports from human/rat metabolism, and the untested bridge to AO402. Earlier figures and the v1 evidence extract remain preserved.

From the repository root, after installing `requirements.txt`, run:

```powershell
python experiment/scripts/prepare_ao402_mixture_metabolism_evidence_v2.py
powershell -ExecutionPolicy Bypass -File experiment/scripts/build_data_submission_manifest.ps1
python experiment/scripts/create_ao402_mixture_figure_set_v3.py
python experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py
powershell -ExecutionPolicy Bypass -File experiment/scripts/build_data_submission_manifest.ps1
powershell -ExecutionPolicy Bypass -File experiment/scripts/validate_ao402_submission.ps1
```

The verifier runs the generator twice and compares SHA-256 hashes for the 21 PNG/PDF/SVG files plus two generated CSVs. It also checks AID/SID/value traceability, source URLs, edge styles, and that no direct solid co-exposure-to-AO402 edge is present. This is a deterministic rerun in the current environment, not independent-environment validation. Source snapshots are retained locally under `data/raw/source_snapshots_2026-11-24/mixture_metabolism/`; the compact evidence extract and provenance URLs support repository-based review.

Interpretation caveats: WHO/IPCS and a US EPA archival synopsis support mouse metabolism/excretion changes after metabolic-inhibitor treatment, but precise PBO dose and treatment-arm-specific brain values are not recoverable. Rat liver systems show predominant CYP-mediated oxidation, while human systems predominantly show CES-mediated hydrolysis; later expressed-enzyme/scaling work estimates a small CYP contribution, and an EPA-reviewed MRID could not calculate the human CYP rate. These model-specific findings are kept separate. A rat CYP-induction neurobehavior study supports a possible bioactivation counterpath, and a small historical human antipyrine study found no change at the tested PBO dose. No co-exposure cognition study establishes AO402.

## EPA PDF table extraction audit

An optional local Unstructured audit was added for the EPA 2019 FQPA/CAPHRA assessment PDF. The audit found that Unstructured's `fast` strategy preserves the table values but flattens rows and columns in Tables A.4/A.5; both Unstructured and pypdf omit the leading zero in one reported SD (`.0130` versus `0.0130` in the rendered source). The nine age/enzyme rows were therefore manually transcribed only after viewing the original PDF page. See `experiment/results/pdf_table_extraction_audit_2026-11-24.md` and the two processed CSVs named `epa_deltamethrin_*_2026-11-24.csv`.

To reproduce the PDF-specific audit (no paid API or hosted extraction):

```powershell
python -m pip install -r experiment/requirements_pdf_table_audit.txt
python -m pip install --no-deps unstructured-inference==1.6.17
python experiment/scripts/verify_epa_pdf_table_reproducibility_2026_11_24.py
```

The old EPA archive page containing the Ruzo figure is image-only; the fast parser returns no selectable text there. It is retained as an extraction gap and was not used to create numeric evidence.


## EPA age-specific CYP/CES metabolism figure (2026-11-24)

`plot_epa_age_cyp_ces_metabolism.py` renders the six Table A.5 PND15/21/90 rat liver-microsome Deltamethrin intrinsic-clearance means with the source-reported standard deviations. It reads only `data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv`; it does not recalculate or pool species. Outputs are `experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.{png,pdf,svg}`. The verifier repeats the plot generation twice, checks SHA-256 identity for all three formats, and validates the six source rows/SD fields; its result is `experiment/results/ao402_age_cyp_ces_plot_reproducibility_2026-11-24.json`.

```powershell
python experiment/scripts/plot_epa_age_cyp_ces_metabolism.py
python experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py
powershell -ExecutionPolicy Bypass -File experiment/scripts/build_data_submission_manifest.ps1
powershell -ExecutionPolicy Bypass -File experiment/scripts/validate_ao402_submission.ps1
```

The plot is rat-only, Deltamethrin-alone, reports mean ± SD (not CI), and the EPA summary does not state n. It is not human age-stratified evidence, a PBO co-exposure result, or an AO402 endpoint.
