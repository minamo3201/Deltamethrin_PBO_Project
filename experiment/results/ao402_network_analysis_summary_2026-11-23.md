# AO402 comparative network analysis (2026-11-23)

## Main results

- CTD selected rows: 84; direct CTD rows are Deltamethrin=73 and PBO=8. Deltamethrin CTD accession C017180 is a qualified mapping (decamethrin/CAS 52820-00-5), not an exact stereospecific identity assertion.
- CTD direct gene-symbol overlap: SHH, SMO. Same-species direct overlap: SMO.
- Strict PubChem paired-active CYP target genes: CYP2C19, CYP2C9, CYP2D6. Strict paired assay IDs: 2283107; 2284391; 2284394; 2284395.
- AID 2283108 contains a PBO CYP2C9 result but no Deltamethrin result; it is missing/unreturned, not inactive. AID 2283113 is retained as ambiguous and excluded from strict shared-target counts because the assay label/target mapping and Deltamethrin SID calls conflict.
- Selected KEGG pathways with at least one CTD/assay-linked target gene: hsa00980, hsa00982, hsa04728, hsa05012, hsa05022. These are membership joins, not evidence that either chemical changed pathway activity.
- AOP442 has 6 registered KERs; AOP489 has 0. The figure draws AOP489 events without causal arrows.
- The extended edge ledger contains 102 rows, including 94 solid, 4 dashed, and 4 unconfirmed (`none`) records. Source-key audit matched 86 solid edges to source-specific tables (39 PubChem, 18 CTD, 17 KEGG, 6 STRING, 6 registered KERs); 8 additional solid rows match the reviewed citation ledger (6 cited studies and 2 AOP-page associations), so the solid set is not exclusively a database-curated interaction set.

## AO402 interpretation

Deltamethrin has direct animal cognitive/behavioral studies and direct engineered-cell Nav current/gating results. These are separate endpoints and models. PBO has a human observational association with the 36-month Mental Development Index and developmental SHH/SMO evidence, but the cohort did not measure Deltamethrin and the pathway studies did not measure cognition. The endpoint-to-AO402 arrows in `ao402_outcome_evidence_map.png` are dashed concept mappings, not registered AOP KERs or causal proof.

The rat Deltamethrin+PBO study (PMID 23299193) did not measure cognition. The comparison does not require mixture synergy as a success criterion.

## Reproduction

From the repository root, install dependencies with `python -m pip install -r requirements.txt`, then run `python experiment/scripts/analyze_ao402_networks.py`. The script reads only files marked `include` in `data/submission_manifest_2026-11-23.csv`; it makes no network calls and writes tables under `experiment/results/` and PNG figures under `experiment/figures/`.
