# Report build failure audit — 2026-12-03

## Scope and preservation

Reproduced the requested Python 3.12 build command against Solar Pro 4's existing canonical draft, `report/ao402_report_source.md`. This audit does not author or edit that draft, any validated data, or a final report. No Git commit or push was performed.

## Reproduced outcome

Command: `py -3.12 report/scripts/build_report.py --source report/ao402_report_source.md --overwrite`

The build stops at source preflight and returns failure; it does not create `report/generated/`. The absent output directory is therefore a consequence of the failed preflight, not proof of a successful build or a silent renderer failure.

## Root causes, separated by type

| Finding | Classification | Resolution/status |
|---|---|---|
| Seven/eight-digit bracketed PMIDs were parsed as numbered citation keys and reported as missing references. | QA false positive in citation-number parsing. | The validator now treats short bracket groups as numbered citation keys, separately flags bracketed record IDs as citation-style errors, and keeps bibliography/source coverage checks active. |
| CTD SHH/SMO search selected a database overview table whose prose mentioned both symbols rather than the actual gene comparison table. | QA false positive in table selection. | Table detection now requires the expected gene, NCBI ID, chemical accession, species, and PMID headers and checks row data. |
| Caption used “mice” while a check required the exact word “mouse”. | QA false positive in caption vocabulary. | The check accepts either `mouse` or `mice`; the model scope check remains required. |
| Four current-evidence PMIDs (5007655, 12504175, 16169030, 17576809) lack corresponding References entries in the draft. PMID 16855054 is present in References but is still used as a bracketed record ID in the body. | Genuine manuscript/evidence-coverage and citation-style omissions. | Still fails QA; Solar Pro 4 must add the four verified bibliography entries and use numbered citation keys for all five records. |
| CYP paired comparison table occurs three times. | Genuine manuscript duplication. | Still fails QA; consolidate in the Solar-authored draft without dropping required fields or data. |
| Required AO402 outcome comparison table is absent. | Genuine manuscript omission. | Still fails QA; Solar Pro 4 must produce it from the curated repository evidence and preserve source missingness. |
| References list internal repository paths, including `data/processed/ctd_focal_chem_gene_official_2026-11-23.csv`. | Genuine submission/provenance error in the draft. | The full 11,102-row focal extract is intentionally excluded. Use the included 84-row `data/processed/ao402_ctd_neuro_metabolism_records_2026-11-23.csv` and `experiment/results/ao402_ctd_gene_comparison_2026-11-23.csv`; cite external CTD source records in References and identify repository materials only in the concise reproducibility note. |
| Earlier Solar response claimed success despite no generated files. | Completion-verification failure. | Skill/guidance now require checking the run directory, all four artifacts, and parsed QA JSON `status: PASS`; a model statement or successful unit test is insufficient. |

## Manifest and evidence-file check

The compact CTD evidence extract and the CTD gene comparison are the intended report inputs and are marked for inclusion by the manifest builder. The broad official focal extract remains excluded by design and is not needed for the selected AO402 analysis. The audit itself is added to the required analysis-file inventory so its provenance is visible to the submission validator. Do not change the focal extract's exclusion to make the draft pass.

## Code and regression validation

Updated `report/scripts/build_report.py` to distinguish PMID identifiers from numeric citation keys, map bibliography PMIDs to their numbered references for latest-evidence body coverage, select the CTD comparison table by schema, accept `mouse`/`mice`, and require exactly one CYP, CTD, and AO402 outcome comparison table.

Updated `report/scripts/test_report_pipeline.py` with regression coverage for long bracketed PMIDs, duplicate CYP tables, and “mice” captions; the CTD fixture includes a misleading overview row to prevent recurrence of the table-selection false positive.

Updated the Solar Pro 4 instructions and README with the citation convention, allowed CTD evidence inputs, iterative repair/build/QA process, and artifact/status verification requirement. QA thresholds were not lowered.

Structural tests: `py -3.12 -m unittest report.scripts.test_report_pipeline -v` — 18 tests passed in the current environment. This is a rendering/validator fixture test, not a generated-report or independent-machine reproduction.

After the code fixes, the exact requested production command was run again and returned exit code 2 with `phase: source_preflight`. The genuine source errors were: three paired CYP tables instead of one; no required AO402 outcome comparison table; internal file paths in References (including the excluded CTD focal extract); bracketed record IDs used instead of numbered citations; the excluded CTD focal path cited as a repository dependency; and missing References entries for PMIDs 16169030, 17576809, 12504175, and 5007655. PMID 16855054 is already in References, so its remaining issue is only the bracketed-ID style diagnostic. The latest-evidence and table checks were not suppressed or relaxed. `report/generated/` remained absent, as expected for a preflight failure.

## Remaining work

The current Solar-authored draft still fails preflight for the genuine omissions above. Solar Pro 4 must correct the canonical Markdown using repository evidence, rerun the build and QA loop, and inspect the resulting DOCX/PDF. Until the output folder contains the exact Markdown snapshot, DOCX, PDF, and QA JSON with `status: PASS`, report generation is incomplete.
