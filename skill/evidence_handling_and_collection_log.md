# Evidence handling and collection history rules

## Evidence curation rules

- Treat the AO402 question as a comparative evidence question for Deltamethrin and PBO individually. Do not make mixture synergy the required result.
- Assign each proposed link one of: `observed/database_record`, `reported_literature`, `inference`, or `missing/unverified`. A recorded database association is direct evidence only for what that database records; it does not automatically demonstrate biological causality.
- Mark a graph edge solid only for an actual database record or a directly measured paper result, with the endpoint stated. Mark an analyst-proposed mechanistic bridge with a dashed edge. Do not draw missing or unverified links.
- Keep AO402 phenotype evidence separate from AOP structure. An AO is an adverse outcome entry; it does not show that a specific chemical caused that outcome. Include only KERs actually registered in AOP-Wiki. Do not infer a KER from two events appearing in the same AOP.
- Preserve raw values and source files. Correct a derived interpretation by adding a dated correction/audit record; do not silently edit or remove the old source row. Identify which newer file supersedes the earlier interpretation.
- Distinguish a measured negative/inactive call from a missing result, a failed query, an uncollected dataset, and an assay whose source record is unavailable.
- Preserve species, taxon, cell or biochemical model, sex/age where available, exposure route/time, assay conditions, endpoint, unit, substance SID, and QC. Do not combine incompatible assay values or conflicting SIDs into a single estimate without a justified method.
- Do not generalize insect vector efficacy, resistance reversal, or mosquito CYP findings to human neurotoxicity. Do not use a compound binding/assay record as direct evidence of cognitive impairment.
- For every network relation, retain record ID, source URL, collection date, relation type, evidence class, model/species, result/value if present, and limitations. If a field cannot be recovered, state that; never invent it.
- During report drafting, use the checked-in evidence and existing collection/correction records; do not recollect data or rewrite those records. External access may verify only bibliographic details or links already recorded in the repository. If verification cannot be completed, mark it unverified. Prefer the newest dated, source-audited processed evidence and current figures while retaining earlier versions as history. The 2026-11-24 EPA age plot is rat liver, Deltamethrin-alone mean ± SD; it must not be interpreted as human, PBO, or AO402 evidence. Report the Unstructured table-flattening and dropped-leading-zero issue, source-page correction, and image-only extraction gap from `experiment/results/pdf_table_extraction_audit_2026-11-24.md` as an extraction lesson, not as biological evidence.

## Collection attempt and correction log

Maintain the dated project log at `data/processed/collection_correction_log_*.csv`. Each entry should include date, source/endpoint, search term or identifier, attempted action, outcome, failure or error, correction/improvement, files preserved or added, and any interpretation affected. Record unsuccessful or blocked retrievals once their reason is clear; do not repeat a failed large download or access attempt without a specific reason.

## Report workflow boundary

This document governs evidence preservation, missingness, and collection history. Report structure and interpretation are controlled only by `skill/evidence-report/SKILL.md`.
