# Solar Pro 4 report workflow simplification — 2026-12-03

## Scope and preservation

The user reported repeated identical Edit calls and failure to create the final report. No Solar tool-call transcript was available to independently count those calls. The workflow design was reviewed and simplified based on the reported behavior and the repository's existing source/QA failures. The canonical report manuscript was not written by this task and validated research data were not edited. No collection, commit, or push was performed.

Before changes, `C:\Users\minal\OneDrive\Desktop\Deltamethrin_PBO_Project_Backup_2026-12-03` received copies of the Skill folder, report builder/QA/tests, compatibility launchers, manifest builder/validator, README, and requirements. SHA-256 checks matched all 16 copied source files to the originals at backup time.

## Workflow problems addressed

- The former main Skill was 43,589 bytes and prescribed an 11-stage read sequence spanning five supporting documents, numerous CSVs, raw assay snapshots, figures, and scripts. Drafting, checking, repair, build, and review were repeated as separate prose instructions.
- The source draft had previously failed for genuine structural/content problems (duplicated CYP table, absent outcome table, incomplete citations, internal/excluded file paths). The existing build reports these together, but the Skill did not tell Solar to repair the full source in one batch.
- Report workflow rules were repeated in the main Skill, the Solar companion, research-scope, evidence-handling, and README materials.

## Changes made

- Replaced the main Skill with a compact single workflow, retaining Solar Pro 4 authorship, minimal Korean invocation, all seven report sections, three required comparison tables, four core figures, scientific interpretation boundaries, the ten professor checklist items, output requirements, and completion verification.
- Specified one complete-file Write for the canonical Markdown and one batch correction per aggregated QA result; capped complete repair/build passes at three and prohibited identical retries or QA weakening.
- Added `report/scripts/prepare_report_inputs.py`, a standard-library-only formatter that reads manifest-included checked-in files, emits source-linked CYP/CTD/outcome comparison tables, selected metabolism and EPA age rows, AOP and figure locators, available citation metadata and existing citation-audit findings, plus SHA-256 provenance. It does not collect data or author conclusions.
- Added `report/scripts/test_prepare_report_inputs.py` to verify deterministic generation, required-table/source linkage, assay ambiguity handling, AOP KER counts, and the non-interpretive boundary.
- Removed report-workflow duplication from the Solar companion, research-scope report section, and evidence-handling document. Shortened the README workflow to the brief, one test command, one build command, and actual four-file QA completion rule.
- Added the brief, generator, tests, reference audit, and this process record to the manifest builder and submission validator's required-file inventories.

## Validation record

The report-input preparation and Skill-contract tests passed 7/7 cases. The evidence brief was generated and then checked byte-for-byte with `--check`; it is deterministic in this environment. It includes the three required tables, 18 current metabolism evidence rows indexed to their source records, nine EPA age rows, registered AOP KER records, six figure paths/hashes, citation metadata and the existing citation mismatch audit. Current output size: 34,735 bytes.

Seven evidence-brief/Skill-contract tests and all 18 existing report-pipeline regression tests passed (25 total). The evidence brief was also generated, checked, and tested in an isolated temporary checkout containing the manifest, 20 cited inputs, six figures, generator, test, main Skill, and README (31 files total); all three commands passed. The first fixture omitted the main Skill required by two contract tests and failed; adding that repository file corrected the fixture, after which all seven tests passed. Submission validation passed with 108 required guidance/code/result/figure files listed in the manifest. These validate the report pipeline and evidence-file availability, not a final Solar-authored report. This task does not generate or modify that manuscript.

## Limits and handoff

The brief reduces source hunting and manual transcription; Solar Pro 4 must still write all scientific interpretation and the report narrative. Bibliographic fields absent from repository records remain absent/unverified. The selected CTD compact extract remains the report input; the full local focal CTD extract remains excluded. The brief is a derivative, not a new source of evidence. A final report is complete only after its own build QA is PASS and its DOCX/PDF have been visually reviewed.


## Tooling lessons during this change

- The first isolated test fixture omitted `skill/evidence-report/SKILL.md`, which caused two contract-test setup errors. The fixture was corrected to copy the included main Skill; the seven tests then passed.
- The Skill validator initially used Windows default text decoding and could not decode the UTF-8 Skill. Running the same validator with `py -3.12 -X utf8` passed; the source file remained UTF-8.
- An attempted README replacement used an invalid Python newline argument and temporarily truncated the file. The byte-verified pre-change README backup was restored before the intended rewrite, and the final README was checked. No report manuscript path was involved.
