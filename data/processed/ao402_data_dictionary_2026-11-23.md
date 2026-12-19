# AO402 evidence curation (2026-11-23)

This is an evidence index, not the final report. No raw project data were overwritten.

## Files

- `aopwiki_ao402_nodes_2026-11-23.csv`: current AOP442/AOP489 events; the shared event IDs are 1353, 1977, and AO402.
- `aopwiki_ao442_aop489_ker_2026-11-23.csv`: six registered AOP442 KERs; AOP489 is explicitly recorded as having no KER rows on the current page.
- `ao402_pubchem_assay_results_2026-11-23.csv`: 39 selected PubChem BioAssay CID/SID rows from 20 AIDs, retaining AC50, HITC, BMD, duplicate SIDs and discordant calls.
- `ao402_evidence_edges_2026-11-23.csv`: edge ledger. `solid` means a registered database relationship or an observed assay/literature result; `dashed` means analyst hypothesis; `none` means unverified and must not be drawn as an observed edge.
- `ao402_shared_nodes_2026-11-23.csv`: separates AOP structural overlap from chemical assay overlap.
- `ao402_collection_manifest_2026-11-23.csv`: source, version, collection outcome, and limitations.

## Interpretation rules

- Assay active calls and AC50 values are assay-specific. They are not automatically enzyme inhibition constants, in-vivo exposure changes, channel effects, or cognitive outcomes.
- Multiple SIDs for one CID/AID are preserved as individual source records. Discordant values are not averaged.
- Deltamethrin human Nav channel patch-clamp results support a channel-function link. A Deltamethrin developmental mouse social-memory result is an animal AO402-like observation. Neither is a human clinical cognitive diagnosis.
- PBO human CYP enzyme-assay effects and a prenatal cohort association with child Mental Development Index are separate observations. The cohort did not measure Deltamethrin exposure and does not show mixture synergy.
- A 28-day rat Deltamethrin+PBO study reported no mortality/serious clinical signs and did report other systemic changes; it did not measure cognition.
- The evidence ledger contains 53 observed/database/literature records, 4 analyst-inference edges, and 4 unverified candidate links. Counts are evidence rows (not deduplicated biological edges).

## Acquisition notes

The 20 raw assay CSVs were queried once through PubChem PUG REST with CIDs 40585 and 5794. AOP442, AOP489 and AO402 HTML pages were saved from AOP-Wiki. Existing EPA invitroDB v4.3 AUG2025 annotations were used to interpret assay target/model metadata. Full curve-level EPA QC data were not retrieved; HITC/BMD fields are retained as provided by the PubChem endpoint.
