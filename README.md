# Deltamethrin + PBO: comparative AO402 evidence project

## Research question

**To what extent can database and literature evidence explain the possibility that Deltamethrin and piperonyl butoxide (PBO) are each associated with the same adverse outcome, AO402 (decreased cognitive function)?**

The project compares the compounds' target, gene/protein, assay, pathway, AOP, and outcome evidence. It separates source-recorded or directly measured findings from analyst inference and missing links. Demonstrating mixture synergy is not required; insect vector-control findings are not evidence of human neurotoxicity.

## Current status

- Selected source extracts, source identifiers, collection status, correction notes, and the GitHub data allowlist are available under `data/`. The full local collection is larger; `data/submission_manifest_2026-11-23.csv` identifies the selected GitHub subset and explains excluded files.
- AO402 comparison tables and a 102-row extended network edge ledger have been generated. The ledger classifies 94 solid, 4 dashed, and 4 unverified candidate rows. A source-key audit matched all 94 solid rows to retained extracts or reviewed citation records.
- The comparison identifies paired PubChem CYP assay records for CYP2C9, CYP2D6, and CYP2C19, and CTD gene-symbol overlaps SHH and SMO. CTD identity/species caveats and assay-specific discordance remain visible; shared records do not establish a chemical-chemical interaction or an AO402 mechanism.
- AOP-Wiki records contain six registered KERs for AOP442 and no registered KERs for AOP489 in the reviewed extract. KEGG links represent gene membership, not chemical-induced pathway change.
- The current network set has seven v3 Matplotlib figure concepts (PNG/PDF/SVG); the additional EPA age plot has its own PNG/PDF/SVG reproducibility check. Legacy figures remain preserved. The dated verifiers record deterministic reruns in this environment.
- Solar Pro 4 authored a new report in a clean local GitHub clone on 2026-12-19 using reasoning variant `max`. On 2026-12-20, one approved Solar Pro 4 `max` call made only the requested targeted edits (AID 2283107 prose, duplicate rationale, and a PMID 37019170 in-text citation); deterministic caption normalization and duplicate-sentence cleanup followed. The official build and QA passed with an 18-page PDF, 7 tables, and 6 figures. The report source, PDF, DOCX, and QA JSON are in `report/generated_solar_20261220_04/`. The 2026-12-07 PASS report is preserved in `report/generated_solar_20261207_02/` as the prior successful version. A fresh clone of commit `f4d6055` also passed evidence-brief regeneration/check, all 43 regression tests, submission validation, and the official build/QA (18 pages, 7 tables, 6 figures). Details are in `experiment/results/ao402_solar_pro4_finalization_2026-12-20.md`.
- Earlier incomplete and failed attempts remain documented as history, not current status. The 2026-12-14 draft and two 2026-12-18 continuation attempts did not produce a passing report; see `experiment/results/model_report_generation_comparison_2026-12-04.md` and the dated finalization record. The latest PASS is the 2026-12-20 report.

## Model context and reasoning profile

Read the installed OpenCode/Upstage catalog before a report run with `opencode.cmd models upstage --verbose`. At the 2026-12-18 check, OpenCode 1.19.6 listed the following metadata:

| Model ID | Context limit | Maximum output | Reasoning variants |
|---|---:|---:|---|
| `upstage/solar-pro4` | 524,288 tokens | 131,072 tokens | `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` |
| `upstage/solar-mini-4-5` | 524,288 tokens | 131,072 tokens | `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` |

The context is shared by input and output; reasoning tokens count toward output. `max` selects reasoning effort and does not set the output-token cap. These model limits are separate from account request quotas. The stored December 5 and 7 sessions do not record a reasoning variant; treat their setting as unknown. The 2026-12-19 authoring and 2026-12-20 targeted revision used Solar Pro 4 with `max`; the resulting official build and QA passed. This is a verified setting for this run, not a guarantee for future runs.

OpenCode 1.19.6 accepts an explicit model and reasoning variant on `run`. For a clean new report, follow the minimal-prompt workflow below. For a separately authorized targeted revision, set the model and variant outside the report prompt:

```powershell
opencode.cmd run --dir . --session <existing-session-id> --agent build --model upstage/solar-pro4 --variant max "Continue the saved report with only the listed targeted corrections."
```

Explicitly request only listed corrections to the saved `report/ao402_report_source.md`; do not use the new-report prompt for a targeted revision. Record the actual model, variant, source hashes, output files, and QA result in the dated run log. If an API request limit occurs, stop and preserve the manuscript; do not repeat the call in a loop.

## Repository map

| Location | Role |
|---|---|
| `data/raw/` | Selected source snapshots retained for direct record review; large or superseded local collections are excluded from GitHub. |
| `data/processed/` | Curated database extracts, identifiers, evidence rows, verification/audit tables, and correction records. |
| `data/metadata/` | Data dictionary and file/field descriptions. |
| `data/submission_manifest_2026-11-23.csv` | GitHub include/exclude list with file sizes, reasons, source URLs, and reacquisition notes. |
| `experiment/config/` | Explicit analysis scope, pathway/gene selection, and evidence-display rules. |
| `experiment/scripts/` | Local-data analysis, edge-source audit, Matplotlib generation, validation, and reproducibility scripts. |
| `experiment/results/` | Derived comparison tables, summaries, expanded edge ledger, source audit, and dated process log. |
| `experiment/figures/` | Legacy figures and current report-ready PNG/PDF/SVG figure set. |
| `skill/` | Research scope, database-use scope, evidence rules, and Solar Pro 4 report instructions. |
| `report/` | Canonical source and generator/QA scripts are under `report/`; the latest verified Solar Pro 4 outputs are in `report/generated_solar_20261220_04/`. The prior successful report remains in `report/generated_solar_20261207_02/`. New runs use `report/generated_solar_<unique-run-id>/`. |

See [`skill/database_usage_scope.md`](skill/database_usage_scope.md) for which databases are core analysis inputs, supporting context, screened-only, or not currently used.

## Evidence interpretation

- **Solid:** a source database relationship, registered AOP KER, or directly measured/reported endpoint, limited to what that source measured or recorded. A solid epidemiologic association is not proof of causality.
- **Dashed:** an analyst-proposed conceptual bridge. The AO402 map uses dashed links to align measured cognitive/developmental endpoints with the AO402 concept; these are not registered KERs or causal proof.
- **No edge:** missing, unavailable, ambiguous, or unverified relationships. Absence of an assay row is not a negative result.
- AID 2283108 has a PBO result and no returned Deltamethrin result. AID 2283113 is excluded from strict common-active counts due to target/SID ambiguity.
- CTD C017180 is a qualified decamethrin mapping, not an unqualified stereospecific Deltamethrin identity. SHH records differ by species; SMO has selected mouse records for both chemicals, but not from the same experiment.
- CYP, SHH, or SMO records are not directly connected to AO402 by the available evidence. Do not infer a CYP-to-cognition pathway from target overlap or pathway membership.
- Deltamethrin animal behavioral findings, Nav-channel measurements, PBO prenatal observational findings, in-vitro assays, and database annotations are distinct evidence classes and must not be pooled.

## Reproduce from a GitHub checkout

Run from the repository root. Current analyses use the checked-in allowlisted data and make no network requests. Python 3.12 is required; `requirements.txt` includes the verified plotting and report-rendering dependencies.

```powershell
# Create the environment once, then install repository packages.
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Rebuild the source-backed comparison, audit solid edges, and render current v3 evidence figures.
& .\.venv\Scripts\python.exe experiment/scripts/analyze_ao402_networks.py
& .\.venv\Scripts\python.exe experiment/scripts/audit_ao402_solid_edges.py
& .\.venv\Scripts\python.exe experiment/scripts/prepare_ao402_mixture_metabolism_evidence_v2.py
& .\.venv\Scripts\python.exe experiment/scripts/create_ao402_mixture_figure_set_v3.py
& .\.venv\Scripts\python.exe experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py

# Rebuild and verify the EPA rat age CYP/CES plot (mean 짹 source-reported SD).
& .\.venv\Scripts\python.exe experiment/scripts/plot_epa_age_cyp_ces_metabolism.py
& .\.venv\Scripts\python.exe experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py

# Refresh the GitHub file list and validate all required inputs, evidence, plots, and audit records.
powershell -ExecutionPolicy Bypass -File experiment/scripts/build_data_submission_manifest.ps1
powershell -ExecutionPolicy Bypass -File experiment/scripts/validate_ao402_submission.ps1

# Test report rendering/QA structure only; outputs are temporary fixtures, not a report draft.
& .\.venv\Scripts\python.exe -m unittest report.scripts.test_report_pipeline -v
```

If `python` is not on `PATH`, use the installed Python 3.12 executable for the one-time virtual-environment creation. The age-plot verifier hashes PNG/PDF/SVG after two runs and checks the six plotted CYP/CES rows and SD values against the EPA Table A.5 processed extract. The mixture figure verifier checks the v3 output hashes and evidence edge classifications. These are deterministic reruns in the current environment, not an independent-machine test. The optional PDF extraction audit has separate dependencies and is documented in `experiment/README.md`; normal analysis and report drafting use the checked-in processed table and do not need Unstructured.

`requirements.txt` lists `matplotlib`, `python-docx`, `reportlab`, `pypdf`, and `Pillow`; only versions verified in the project are pinned. Package installation requires PyPI access or cached wheels. The report renderer creates PDF directly from the canonical Markdown source; LibreOffice, Microsoft Word, Pandoc, and network access are not required at render time.

## Solar report generation

The controlling workflow is [`skill/evidence-report/SKILL.md`](skill/evidence-report/SKILL.md). Open this repository in OpenCode 1.19.6, select Solar Pro 4 or Solar Mini 4.5, attach the complete `skill/` folder, and enter only this prompt: "skill/ 폴더의 지침에 따라 최종 보고서를 작성해 줘.". The `build` agent must expose OpenCode's standard `read`, `write`, `edit`, and `bash` tools. Use `read` as a separate tool call; do not invoke it from inside Bash. The selected model performs the full report workflow without another user prompt.

For a clean checkout, install the listed Python dependencies once before report drafting:

```powershell
py -3.12 -m pip install -r requirements.txt
```

The selected model follows the Skill's order: use Bash to create the source-linked evidence brief, read the brief and required repository records with OpenCode `read`, write the complete English Markdown manuscript to `report/ao402_report_source.md` with OpenCode `write`, run `py -3.12 report/scripts/build_report.py --source report/ao402_report_source.md --normalize-figure-captions`, then run structural tests and the official report builder. Caption normalization only promotes existing `Figure N.` image alt text to a standalone caption paragraph; it adds no scientific wording. In the report's reproducibility note, name the exact model or models actually used and distinguish initial drafting from later editing. DOCX and PDF come from the same Markdown source. Each build uses a new `report/generated_solar_<unique-run-id>/` directory and must contain the source snapshot, DOCX, PDF, and QA JSON with `status: PASS`. Do not use a temporary manuscript path or change data, evidence, or QA criteria.

For manual build and regression verification from the repository root:

```powershell
py -3.12 report/scripts/prepare_report_inputs.py
py -3.12 report/scripts/build_report.py --source report/ao402_report_source.md --normalize-figure-captions
py -3.12 -m unittest report.scripts.test_report_pipeline report.scripts.test_prepare_report_inputs -v
py -3.12 report/scripts/build_report.py --source report/ao402_report_source.md --out-dir report/generated_solar_<unique-run-id>
```

The renderer creates matching DOCX/PDF exports and QA JSON; LibreOffice, Word, Pandoc, or network access are not required at render time. Provider credentials remain in the user's OpenCode configuration.

## EPA age-related metabolism figure

The latest report-ready age plot uses EPA MRID 49916405 Table A.5 (rat liver microsomes; PND15/21/90; Deltamethrin alone) and displays the source-reported mean 짹 SD for CYP and CES. Rebuild and verify it from the repository root:

```powershell
& .\.venv\Scripts\python.exe experiment/scripts/plot_epa_age_cyp_ces_metabolism.py
& .\.venv\Scripts\python.exe experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py
powershell -ExecutionPolicy Bypass -File experiment/scripts/build_data_submission_manifest.ps1
powershell -ExecutionPolicy Bypass -File experiment/scripts/validate_ao402_submission.ps1
```

The verifier compares PNG/PDF/SVG SHA-256 hashes across two runs and checks all six plotted means and SDs against the processed EPA table. Interpret this as rat Deltamethrin-alone metabolism only; it is not human age evidence, PBO interaction evidence, or an AO402 measure.
