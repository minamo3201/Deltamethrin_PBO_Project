# AO402 focused evidence audit (2026-11-23)

This audit adds dated files without replacing earlier raw or processed data.

## Source and interpretation rules
- Official CTD chemical-gene source: local compressed `CTD_chem_gene_ixns.csv.gz`; focal CTD accessions C017180 and D010882. The Deltamethrin mapping is qualified: CTD calls C017180 `decamethrin` with CAS 52820-00-5, while standard stereospecific deltamethrin is commonly CAS 52918-63-5. Do not silently treat that as exact stereochemical identity.
- PBO is CTD D010882, CAS 51-03-6.
- ChEMBL activities were fetched through the official activity endpoint for CHEMBL1593566 (Deltamethrin) and CHEMBL1201131 (Piperonyl butoxide). The raw JSON is retained under `data/raw/source_snapshots_2026-11-23/chembl_api_ao402/`.
- PubChem assay rows are selected from existing dated result extract and retain AID, SID, endpoint, model, values and source API URL. Distinct SIDs stay separate; discordance is not averaged.
- The 84 selected CTD gene records map to 29 unique PubMed identifiers; all 29 resolved through NCBI PubMed ESummary on 2026-11-23. This validates identifier resolution, not an independent re-review of each article's full text.
- ChEMBL returned 160 Deltamethrin and 54 PBO activity records. CYP2C9/2D6/2C19 and VGSC target records were not present under those target labels. PBO has four CYP3A4-labeled records and one inconclusive KCNH2 (potassium channel) record; Deltamethrin has no corresponding CYP3A4 record in the queried set. A pair of PBO CYP3A4 records shares 501.2 nM across distinct assay records with conflicting Active/Not Active comments; retain separately.
- EPA ToxCast local files provide assay annotations, target mappings, and analytical-QC metadata, not the full chemical-assay concentration-response result tables. The indexed INVITRODB_SUMMARY.zip is about 7.50 GB; the separate PubChem-linked v4.3 archive is about 193 MB. These archives were not downloaded; selected paired assay result summaries were obtained by PubChem PUG REST instead.
- The previous `ao402_shared_nodes_2026-11-23.csv` contains a claimed Deltamethrin/PBO overlap for AID 2283108 CYP2C9. Raw AID 2283108 query returned PBO only, so that specific paired-assay claim is not supported. The corrected assay audit marks the Deltamethrin value as absent/unreturned, not inactive.
- Solid edges mean only a database-recorded association or measured assay result at that source's stated level. Dashed edges mean analyst inference. Missing rows are not negative results.

## AOP link rule
AO402 is registered in AOP442 and AOP489. CYP2C9, CYP2D6, CYP2C19 are not AOP event nodes and no registered KER in those AOPs links these CYPs to AO402. Any CYP-mediated change in internal Deltamethrin exposure leading to AO402 is therefore a dashed hypothesis. AOP489 has no registered KERs in the verified project snapshot. No PBO-to-AO402 relationship was verified.

## Mixture literature
PMID 23299193 directly tested oral Deltamethrin+PBO in Wistar rats for 28 days, but its PubMed abstract does not report a cognitive or neurobehavioral test. It is direct mixture evidence for the reported clinical/pathological endpoints only. PMID 30850843 reports single-agent developmental Deltamethrin learning/memory effects in rats and supports an AO402-relevant phenotype; it cannot establish mixture effects. Mosquito/vector studies are not evidence of human neurotoxicity synergy.

## Rebuild
Run `powershell -ExecutionPolicy Bypass -File data/processed/build_ao402_evidence_audit_2026-11-23.ps1` from repository root to regenerate the five CSV audits from the retained local inputs. This script does not call external services or change source snapshots. The PubMed identifier-resolution table is a separately retained API response result and is not recreated by the script.
