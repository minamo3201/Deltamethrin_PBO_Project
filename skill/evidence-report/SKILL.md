---
name: ao402-evidence-report
description: Write, build, and verify the final English Deltamethrin + PBO AO402 project report from the GitHub repository.
---

# AO402 final report — Solar Pro 4 or Solar Mini 4.5

## Run the task

This Skill is the controlling report specification. The intended invocation is: "skill/ 폴더의 지침에 따라 최종 보고서를 작성해 줘.". That short request means complete the report workflow; do not summarize this Skill, ask for a longer prompt, or create debug fragments.

Solar Pro 4 and Solar Mini 4.5 are both approved models for writing the report's scientific prose and interpretation. Work only from this GitHub checkout and its allowlisted evidence. Do not collect new data, edit validated evidence, or rely on a local-only file. External access is limited to verifying bibliographic details and links already present in repository records; if unavailable, mark them unverified.

Before a run, inspect the available Upstage model catalog with `opencode.cmd models upstage --verbose`, select an explicit model and supported reasoning variant in OpenCode, and record the OpenCode version, provider/model ID, variant, and catalog context/output limits in the reproducibility record. As checked on 2026-12-18, Solar Pro 4 and Solar Mini 4.5 each report a 524,288-token context and 131,072-token output limit; the supported variants are `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, and `max`. These catalog limits do not state an account's request quota. Input plus output must fit the context, and reasoning tokens count against output. `max` is a reasoning-effort value, not an output-token setting. The current targeted-revision test of the saved 2026-12-14 draft uses Solar Pro 4 with `max` only as a test condition; no previous successful or failed report session has a recorded variant, so do not present `max` as a validated successful setting. If a provider request limit occurs, preserve the source and stop instead of repeatedly retrying.

## Report workflow

1. Use OpenCode 1.19.6 with the default `read`, `write`, `edit`, and `bash` tools. Select the workflow from the request. **New-report mode** is the existing default for the short request to write the final report: prepare the evidence brief, read its listed supporting sources, then author the complete English manuscript. **Targeted-revision mode** applies only when the request explicitly asks for partial/targeted changes and a canonical `report/ao402_report_source.md` exists. In that mode, read the existing manuscript and the named correction handoff; treat the manuscript as the baseline and preserve all content outside the requested changes. Do not turn a targeted revision into a full rewrite, or a new-report request into a build-only task.
2. Before editing, record the canonical source's SHA-256 (or record that it is absent), plus the selected model and reasoning variant. In new-report mode, use `write` once for the complete manuscript. In targeted-revision mode, make only the requested focused changes with the available `edit` or full-file `write` operation; do not save manuscript text through Bash/Python or an intermediate file. After editing, record the SHA-256 again and verify every requested correction is present in the source. Run no build if the source is unchanged, empty, or any requested correction is absent; report the task as incomplete and state why. Do not weaken QA or alter validated evidence.
 3. After the complete manuscript is written, run `py -3.12 report/scripts/build_report.py --source report/ao402_report_source.md --normalize-figure-captions` once. This formatting-only mode copies existing image alt text beginning `Figure N.` into a separate caption paragraph when no explicit caption exists; it does not invent or edit scientific wording. Record the source hash after normalization. Then run from the repository root: `py -3.12 -m unittest report.scripts.test_report_pipeline report.scripts.test_prepare_report_inputs -v`, followed by the official build `py -3.12 report/scripts/build_report.py --source report/ao402_report_source.md --out-dir report/generated_solar_<unique-run-id>`. Choose a new output directory for each build. The evidence-coverage check reads the four reproduction paths from the Data Availability and Reproducibility section, including when that section follows References. Review all diagnostics from a failed preflight/QA together, make one batch of source corrections, confirm the source hash changed, and rebuild in a new output directory. Allow at most **two correction-and-rebuild attempts** after the initial build. If a repeat remains failing, stop and report the unresolved diagnostics; never loop on unchanged diagnostics or weaken checks.
4. In the run directory, confirm `ao402_report_source.md`, `ao402_comparative_evidence_report.docx`, `ao402_comparative_evidence_report.pdf`, and `ao402_report_qa.json` exist and the source snapshot hash matches the edited canonical source. Perform one visual/content-parity review of the DOCX/PDF, then inspect the complete QA JSON once. If `status` is `PASS`, report the run path, page count, and source hash, then stop immediately; do not rerun the build or repeatedly query QA fields. If QA is `FAIL`, use its complete diagnostics for the bounded correction loop above. A draft, passing unit tests, or a previous QA record is not completion.

For **new-report mode**, use repository evidence from the clean GitHub checkout; do not use a previous manuscript, debug file, or temporary build folder as evidence. For an explicit **targeted-revision mode**, the existing canonical manuscript is the required baseline, and the named handoff may guide only the requested edits. In both modes, derive claims from allowlisted repository evidence. The input-preparation script and renderer run from the repository root; the evidence brief is a generated reproducibility aid and may be recreated with the first command above.
## Research question and evidence boundaries

Answer: **To what extent do repository database and literature records support the possibility that Deltamethrin and PBO are each associated with AO402, decreased cognitive function?** The primary task is the comparative evidence assessment. Proving mixture synergy is not required; discuss interaction as a testable, bounded hypothesis.

- Report Deltamethrin's animal cognitive/neurodevelopment findings separately from its voltage-gated sodium-channel experiments. Report PBO's prenatal child-development association as observational and non-causal. Do not describe it as a Deltamethrin/PBO co-exposure result.
- Explain the paired PubChem CYP assay records as assay-specific results, not proof of human metabolic inhibition. AID 2283108 has a PBO result and no returned Deltamethrin result. AID 2283113 has target/SID ambiguity and is not strict common-active evidence.
- CTD C017180 is recorded as decamethrin; do not silently equate it with stereospecific Deltamethrin. SHH records differ by species; SMO has selected records for both chemicals in mouse but from different studies.
- KEGG is gene/pathway membership; STRING is protein-network context; neither demonstrates a chemical-induced pathway change. AOP442 has six registered KERs. The reviewed AOP489 extract has zero registered KERs; never add an arrow from event order alone.
- Separate mouse co-exposure metabolism observations from rat and human CYP/CES findings. State the species, tissue/model, conditions, endpoint, and limitations from the source row. Include counterevidence (rat CYP-modifier findings, human CYP2C9 result, and human antipyrine result) without pooling incompatible systems. EPA MRID 49916405 is rat Deltamethrin-alone liver-microsome age data with source-reported SD, not human, PBO, or AO402 evidence. Carry the mouse finding, rat-human distinction, and age pattern into the calibrated conclusion, while stating they do not establish an AO402 outcome or a human mixture-cognition effect.
- Do not connect shared CYP, SHH, or SMO records directly to AO402 unless a source records that relationship. Distinguish observed/database or literature relationships (solid) from explicitly labeled analyst inference (dashed); draw no edge for missing, ambiguous, or unverified links. Solid epidemiological associations are not causal proof.
- For psychiatric outcomes and individual differences, report only records actually available. Cognitive function is not a psychiatric diagnosis. Animal sex-specific effects and general ClinPGx/dbSNP context do not establish compound-specific human genetic risk. State absent evidence plainly.
- Preserve source identifiers, species/taxon, assay/SID, conditions, endpoint, value/unit, PMID/DOI, source URL, and missingness where available. A blank, unreturned, uncollected, inaccessible, or unverified value is not a negative/inactive result. Do not pool across species, assays, doses, or endpoints.

The project rationale is that shared CYP assay and CTD gene records, together with independently reported metabolism and outcome evidence, make the comparison useful for follow-up. They do not prove chemical-chemical interaction or an AO402 mechanism. Discuss a CYP-mediated toxicokinetic hypothesis as a hypothesis with observable predictions, counterevidence, and the direct measurements still needed; do not claim synergy without matched mixture data and a defined interaction model. Insect vector-control results are not human neurotoxicity evidence.

## Required report content

Write in English, DOCX or PDF, maximum 20 pages. Prefer concise prose and readable tables/figures; 8–10 pages is a target, not a requirement. Preserve the seven main sections:

1. Executive summary and question.
2. Databases and extracted records.
3. Identifiers and linking method.
4. Comparative AO402 findings.
5. AOP structure and candidate-pair assessment.
6. Psychiatric and individual-difference evidence.
7. Attempts, reproducibility, limitations, and calibrated conclusion.

Keep the findings and pair-selection rationale central. Include one concise core-DB table (DB, extracted information/identifier, actual use); summarize supplementary or screened-only sources briefly and do not overstate unused CTD/ToxCast/ChEMBL/STRING/KEGG/UniProt/Reactome/ClinPGx/dbSNP or other material. Explain why the data support comparing this pair and how any follow-up interaction hypothesis could be tested, without ranking it as proven or claiming it is uniquely strongest.

Use the three generated comparison tables from the evidence brief:

- **CYP:** both compounds for CYP2C9, CYP2D6, CYP2C19, with target, AID, SID, species/model, assay conditions, numeric source value, unit, outcome, and source record. Preserve AID 2283108/2283113 caveats separately.
- **CTD:** SHH/SMO rows with gene symbol, NCBI Gene ID, chemical accession, species, PMID, and the C017180 identity/species caveat.
- **AO402 outcomes:** Deltamethrin and PBO study/model, exposure/conditions, endpoint/result, evidence class, limitation, and PMID/DOI.

Do not remove these tables or the four core figures to shorten the report. Use the following PNGs in this order and place each near its interpretation:

1. `experiment/figures/ao402_common_biological_associations_v3.png`
2. `experiment/figures/ao402_shared_candidate_evidence_matrix_v3.png`
3. `experiment/figures/ao402_outcome_evidence_map_v3.png`
4. `experiment/figures/ao402_aop442_aop489_structure_v3.png`

Use `experiment/figures/ao402_mixture_cyp_ao402_hypothesis_v1.png` and `experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.png` where they clarify the mixture hypothesis and rat age data. Keep captions concise and evidence-linked. Figures and tables must match between DOCX and PDF and remain legible at report size.

Include database-use purpose, cross-database joins, actual comparison findings, verifiable external literature/official sources, and about three consequential attempt/error/improvement examples. Include the Unstructured extraction/table-flattening and dropped-leading-zero correction; cite `experiment/results/pdf_table_extraction_audit_2026-11-24.md` and point to the complete experiment log rather than listing many file paths. Report generation/reproduction paths belong in one concise data-availability note; use the exact four current script paths listed in the generated evidence brief. The reproducibility note must identify each model and reasoning variant actually used; do not infer a variant from the model name or from an earlier run.

## Citations, references, and professor checklist

Use sequential numbered citations `[1]` in the body; PMID/DOI are record identifiers, not citation numbers. Use repository bibliographic metadata and the citation-verification audit in the evidence brief. Verify only existing citations externally when possible. Include accurate authors, title, year, journal/volume/pages or article number where verified, and clickable DOI/PMID or official database URL with retrieval date. Do not reproduce audit entries marked mismatch, invent missing metadata, cite local files/Skills/scripts as References, or use placeholder URLs. Put internal reproducibility paths in the data-availability note.

Before completion, retain and answer every professor criterion:

1. Skill/repository materials let another agent follow the same report workflow.
2. GitHub-only files support the main evidence flow and do not reverse the conclusion.
3. Actual attempts, mistakes, corrections, and lessons are recorded.
4. Tables and Matplotlib figures can be regenerated from repository inputs and code.
5. Cross-database joins preserve identifiers, species, and conditions.
6. Observed and inferred relationships are distinguished; unknown links are not shown as observed.
7. Claims have traceable, non-placeholder sources.
8. The report is English, under 20 pages, readable, and concise.
9. Pair rationale and interaction criteria are explained without unsupported synergy.
10. Psychiatric and individual-difference analysis is attempted within the evidence limits.

QA failures are not permission to drop a required result, table, figure, source, or professor criterion. Fix the source or an independently verified pipeline defect; never weaken checks, fabricate evidence, or edit exports separately.

Do not modify validation code or tests to make a manuscript pass, weaken or bypass any validation condition, invoke rendering helpers instead of the official build CLI, or use placeholder/fabricated source hashes. Change the pipeline only for a demonstrated defect, add a regression test, preserve all QA criteria, and verify the official build end to end.
