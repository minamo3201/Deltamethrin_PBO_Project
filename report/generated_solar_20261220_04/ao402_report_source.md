# AO402 Comparative Evidence Report: Deltamethrin and Piperonyl Butoxide

## 1. Executive Summary and Question

This report assesses the extent to which repository database and literature records support the possibility that Deltamethrin and Piperonyl Butoxide (PBO) are each associated with AO402, decreased cognitive function. The primary task is a comparative evidence assessment; proving mixture synergy is not required. The comparison draws on shared database and literature records.

The central question is: **To what extent do current database and literature records support the possibility that Deltamethrin and PBO are each associated with AO402, decreased cognitive function?**

Deltamethrin's animal cognitive and neurodevelopment findings are reported separately from its voltage-gated sodium-channel experiments. PBO's prenatal child-development association is reported as observational and non-causal; it is not described as a Deltamethrin/PBO co-exposure result. The paired PubChem CYP assay records are presented as assay-specific results, not proof of human metabolic inhibition. The CTD chemical accession C017180 is recorded as decamethrin and is not silently equated with stereospecific Deltamethrin.

## 2. Databases and Extracted Records

This project drew on multiple public databases and curated literature. The table below summarizes the core databases, the extracted information used in the analysis, and their actual role in the current network and figures.

| Database | Extracted information/identifier | Actual use in this report |
|---|---|---|
| PubChem BioAssay | CID/SID, AID, AC50/HITC/BMD, hit call, assay description, source URL | Core: paired CYP assay comparison table; CYP audit for AID 2283108 and 2283113 caveats |
| CTD | Chemical accession, gene symbol, NCBI Gene ID, species, organism ID, PMID, interaction description | Core: SHH/SMO gene-record comparison; C017180 decamethrin caveat retained |
| AOP-Wiki | AO/AOP ID, MIE/KE IDs, KER IDs, direction, evidence | Core: AO402, AOP442, and AOP489 event and KER structure; 6 registered KERs for AOP442, 0 for AOP489 |
| KEGG | Pathway ID, species, gene membership | Core: gene/pathway membership context; does not demonstrate chemical-induced pathway change |
| STRING | Protein ID, species, association score, evidence channel | Core: protein-network context; not chemical binding or functional direction |
| PubMed/primary literature | PMID, DOI, species/model, exposure, endpoint, result, statistics | Core: outcome evidence curated into comparison table; species, route, age, endpoint kept separate |
| ChEMBL | CHEMBL IDs, activity/assay/target records | Screened supporting dataset; not a current network-script input |
| UniProt | Accession, gene symbol, protein name, taxonomy, annotation | Supporting identifier/function context; not a current network-script input |
| Reactome | Stable ID, pathway name, species, participating proteins | Supporting pathway context; not a current network-script input |
| ClinPGx | CYP2C19 pharmacogene/star-allele annotations | Supporting pharmacogene context; does not establish Deltamethrin- or PBO-specific toxicity response |
| dbSNP | rsIDs, functional annotations | Supporting variant context; pesticide association not established in this project |
| EPA ToxCast/invitroDB | Not used as verified AO402 result set | Excluded; local legacy rows are secondary T3DB-derived and not raw EPA release results |
| STITCH | Not used; no verified project extract found | No STITCH result is claimed |
| DisGeNET | Not used; no verified project extract found | No disease association is claimed from DisGeNET |

The current analysis scripts read the curated evidence-edge table, CTD records, PubChem results and CYP audit, AOP-Wiki event/KER tables, KEGG pathway genes/context, STRING network, and directness/mixture audits. ChEMBL, UniProt, Reactome, ClinPGx, dbSNP, and the legacy ToxCast table are not inputs to the current network/figure scripts.

## 3. Identifiers and Linking Method

Compounds were linked across databases by comparing CAS RN, structure, PubChem CID, CTD ID, DTXSID, and ChEMBL ID where available. Alias alone was not used to determine the exact chemical species or stereochemistry. Deltamethrin was identified by PubChem CID 40585; PBO by PubChem CID 5794. The CTD chemical accession C017180 is labeled decamethrin, a qualified record, and is not treated as an unqualified stereospecific Deltamethrin identity.

Genes and proteins were linked by species-included NCBI Gene ID and UniProt accession. The same gene symbol in different species or protein subtypes was kept separate. Human SHH is NCBI Gene ID 6469; human SMO is NCBI Gene ID 6608. Mouse orthologs were recorded separately where present.

Assay results were linked to KE/AOP events only after evaluating whether the measured endpoint matched the event definition. The presence of CYP, neural, or channel in an assay name was not treated as automatic KE evidence. Pathway connections were made through gene/protein ID membership to remain reproducible; the existence of a pathway was separated from a change caused by a substance.

Literature records were identified by PMID/DOI, with species, conditions, and endpoint rechecked from the source where possible. The evidence brief preserves the exact source URLs and retrieval context.

## 4. Comparative AO402 Findings

### 4.1 PubChem CYP Assay Records

Both compounds returned active calls in selected PubChem CYP assays. The paired comparison table below shows record-level results for CYP2C9, CYP2D6, and CYP2C19. Each chemical retains its own SID and assay context; these assays are not pooled.

| Target | Chemical | AID | SID | Species/model | Assay conditions | Measured value | Unit | Outcome | Source record |
|---|---|---|---|---|---|---|---|---|---|
| CYP2C19 | Deltamethrin | AID 2284395 | 528252442 | Not stated in selected PubChem summary | Tox21 CYP2C19 antagonist assay; detailed model/conditions not recovered | 7.04067 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284395/CSV?cid=40585,5794 |
| CYP2C19 | Deltamethrin | AID 2284395 | 528252443 | Not stated in selected PubChem summary | Tox21 CYP2C19 antagonist assay; detailed model/conditions not recovered | 6.98679 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284395/CSV?cid=40585,5794 |
| CYP2C19 | Piperonyl butoxide | AID 2284395 | 528257877 | Not stated in selected PubChem summary | Tox21 CYP2C19 antagonist assay; detailed model/conditions not recovered | 1.02834 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284395/CSV?cid=40585,5794 |
| CYP2C19 | Piperonyl butoxide | AID 2284395 | 528257878 | Not stated in selected PubChem summary | Tox21 CYP2C19 antagonist assay; detailed model/conditions not recovered | 1.03089 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284395/CSV?cid=40585,5794 |
| CYP2C9 | Deltamethrin | AID 2284391 | 528252442 | Not stated in selected PubChem summary | Tox21 CYP2C9 antagonist assay; detailed model/conditions not recovered | 4.2229 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284391/CSV?cid=40585,5794 |
| CYP2C9 | Deltamethrin | AID 2284391 | 528252443 | Not stated in selected PubChem summary | Tox21 CYP2C9 antagonist assay; detailed model/conditions not recovered | 3.23409 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284391/CSV?cid=40585,5794 |
| CYP2C9 | Piperonyl butoxide | AID 2284391 | 528257877 | Not stated in selected PubChem summary | Tox21 CYP2C9 antagonist assay; detailed model/conditions not recovered | 0.68151 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284391/CSV?cid=40585,5794 |
| CYP2C9 | Piperonyl butoxide | AID 2284391 | 528257878 | Not stated in selected PubChem summary | Tox21 CYP2C9 antagonist assay; detailed model/conditions not recovered | 0.603565 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284391/CSV?cid=40585,5794 |
| CYP2D6 | Deltamethrin | AID 2283107 | 528252435 | Human | Biochemical cell-free enzyme activity | 2.27358 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2283107/CSV?cid=40585,5794 |
| CYP2D6 | Piperonyl butoxide | AID 2283107 | 528257880 | Human | Biochemical cell-free enzyme activity | 3.87126 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2283107/CSV?cid=40585,5794 |
| CYP2D6 | Deltamethrin | AID 2284394 | 528252442 | Not stated in selected PubChem summary | Tox21 CYP2D6 antagonist assay; detailed model/conditions not recovered | 0.000147129 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284394/CSV?cid=40585,5794 |
| CYP2D6 | Deltamethrin | AID 2284394 | 528252443 | Not stated in selected PubChem summary | Tox21 CYP2D6 antagonist assay; detailed model/conditions not recovered | 59.4224 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284394/CSV?cid=40585,5794 |
| CYP2D6 | Piperonyl butoxide | AID 2284394 | 528257877 | Not stated in selected PubChem summary | Tox21 CYP2D6 antagonist assay; detailed model/conditions not recovered | 7.98262 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284394/CSV?cid=40585,5794 |
| CYP2D6 | Piperonyl butoxide | AID 2284394 | 528257878 | Not stated in selected PubChem summary | Tox21 CYP2D6 antagonist assay; detailed model/conditions not recovered | 9.4304 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284394/CSV?cid=40585,5794 |

The paired human cell-free CYP2D6 assay (AID 2283107) returned Active calls for both compounds: Deltamethrin SID 528252435 at 2.27358 µM and PBO SID 528257880 at 3.87126 µM. These are assay response calls; they are not evidence of in-vivo metabolism, catalytic turnover, or interaction between the two substances.

**Excluded or qualified records (retained in prose, not counted as strict paired evidence):**

- AID 2283108 returned a PBO result (CYP2C9, SID 528257880, call Active) but no Deltamethrin row was returned. This is not a negative Deltamethrin call and not a shared-node pair [1].
- AID 2283113 has a CYP2C19 annotation conflict: the AID description mentions CYP2C18 while the EPA annotation and GeneID 1557 map CYP2C19. Deltamethrin shows distinct SID active and inactive calls across SIDs 528252439 (Inactive) and 528252435 (Active); PBO shows an Active call at SID 528257880. These are not averaged [2].

An assay activity call is not catalytic turnover or a measured in-vivo metabolic effect. Independent metabolism papers establish substrate turnover only for some CYPs and show a CYP2C9 discrepancy for Deltamethrin (see below).

### 4.2 CTD SHH/SMO Gene-Record Comparison

CTD chemical accessions and organisms are reproduced as recorded. C017180 is labeled decamethrin in the selected record; this accession is not silently equated with stereospecific Deltamethrin. Blank organism fields remain missing.

| Gene | NCBI Gene ID | Chemical name | CTD accession | Species | Taxon ID | PMID | Recorded relationship | Source record |
|---|---|---|---|---|---|---|---|---|---|
| SHH | 6469 | decamethrin | C017180 | Mus musculus | 10090 | 37019170 | decamethrin results in decreased expression of SHH mRNA | https://ctdbase.org/downloads/ |
| SHH | 6469 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide inhibits the reaction [SHH protein results in increased expression of SMO mRNA] | https://ctdbase.org/downloads/ |
| SHH | 6469 | Piperonyl Butoxide | D010882 | Homo sapiens | 9606 | 31642701 | Piperonyl Butoxide inhibits the reaction [SHH protein results in increased expression of GLI1 mRNA] | https://ctdbase.org/downloads/ |
| SMO | 6608 | decamethrin | C017180 | Mus musculus | 10090 | 37019170 | decamethrin results in decreased expression of SMO mRNA | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide inhibits the reaction [cyclopamine binds to SMO protein] | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide inhibits the reaction [SHH protein results in increased expression of SMO mRNA] | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide inhibits the reaction [SMO protein binds to ARRB2 protein] | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide inhibits the reaction [SMO protein results in increased expression of GLI1 mRNA] | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide results in decreased activity of SMO protein | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Mus musculus | 10090 | 31642701 | Piperonyl Butoxide inhibits the reaction [SMO protein results in increased expression of GLI1 protein] | https://ctdbase.org/downloads/ |

SHH records differ by species: the decamethrin record is mouse (PMID 37019170) [14], while PBO SHH records include human (PMID 31642701) and a record with species not reported (PMID 22552772). SMO has selected records for both chemicals in mouse but from different studies. CTD curation is not itself proof of causal effect. Co-treatment rows are not counted as single-agent records.

### 4.3 AO402-Related Outcome Evidence

The outcome comparison below comes from the reviewed network evidence ledger. A human observational association remains non-causal; animal cognitive/behavioral observations are not human diagnoses. These rows do not establish a mixture effect.

| Chemical | Study/model | Exposure/conditions | Endpoint/result | Evidence class | Limitation | PMID/DOI | Source record URL |
|---|---|---|---|---|---|---|---|
| Deltamethrin (PubChem CID 40585) | Mus musculus; offspring | Maternal exposure during pregnancy/lactation; 1 mg/kg/day; assessment in offspring | Social memory and hippocampal LTP; social-memory deficit; LTP deficit in adult male but not female offspring (qualitative; sex-specific) | Observed experiment | Animal developmental observation, not a human clinical diagnosis; does not test PBO or mixture | PMID 39706027; DOI 10.1016/j.jhazmat.2024.136893 | https://pubmed.ncbi.nlm.nih.gov/39706027/ |
| Piperonyl butoxide exposure | Human children, age 36 months | Prenatal PBO personal-air exposure; highest category >4.34 ng/m3; permethrin also assessed; Deltamethrin not measured | Mental Development Index; adjusted mean decrement 3.9 points; 95% CI -0.25 to -7.49; p=0.04 MDI points; exposure in ng/m3 | Observed literature association | PBO exposure association in cohort, not Deltamethrin+PBO synergy nor AOP442 mechanism; preliminary | PMID 21300677; DOI 10.1542/peds.2010-0133 | https://pubmed.ncbi.nlm.nih.gov/21300677/ |

Additional Deltamethrin outcome evidence includes a postnatal rat exposure study (PMID 30850843) reporting learning/memory deficits and behavioral/neurochemical effects with some outcomes male-preferential at 0-1 mg/kg/day [3]. Human Nav isoform electrophysiology (PMID 34389319) reported that deltamethrin enhances sodium channel slow inactivation of human Nav1.9, Nav1.8, and Nav1.7 in a qualitative direction; the retained source record explicitly lacks concentration/duration in the abstract-backed record [4].

Figure 1 shows the separate source-record associations for Deltamethrin and PBO; it does not depict a direct AO402 connection or a dashed analyst concept link.

![Figure 1. Separate Deltamethrin and PBO source-record associations to genes, assays, and outcomes. Solid arrows reflect recorded database associations or observed literature results; the figure has no dashed concept link and does not depict a direct AO402 connection.](experiment/figures/ao402_common_biological_associations_v3.png)

Figure 1. Separate Deltamethrin and PBO source-record associations to genes, assays, and outcomes. Solid arrows reflect recorded database associations or observed literature results; the figure has no dashed concept link and does not depict a direct AO402 connection.

### 4.4 Metabolism, Counterevidence, and Age Records

The table below is a short locator for the detailed metabolism evidence; full conditions, model/material details, evidence class, and limitations remain in the source file `data/processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv`.

| Evidence ID | Compound/pair | Species | Endpoint | Reported result | Value/unit | PMID/DOI or source record |
|---|---|---|---|---|---|---|
| MIX-MOUSE-OX | Deltamethrin + PBO | Mus musculus | Oxidative metabolite profile | WHO/IPCS assessment attributes reduced oxidation products to PBO treatment; source article is Ruzo et al. 1979 | Not reported in source row | PMID 512227; DOI 10.1021/jf60224a070 |
| MIX-MOUSE-SENS | Deltamethrin + PBO | Mus musculus | Metabolism delay and sensitivity/toxicity | WHO/IPCS reports delayed metabolism and greater mouse sensitivity with PBO; not a cognitive endpoint | Not reported in source row | PMID 512227; DOI 10.1021/jf60224a070 |
| DLT-RAT-CYP-CES | Deltamethrin | Rattus norvegicus | Parent disappearance; CYP/CES kinetics | Liver microsomal CYP metabolism had higher capacity and affinity than carboxylesterase detoxification; CYP1A2, CYP1A1, CYP2C11 metabolized Deltamethrin in descending quantitative importance | CYP Vmax 2611.3±134.1; Km 74.9±5.9; hepatic CES Vmax 1981.8±132.3; Km 172.5±22.5 (Vmax nmol/h/g liver; Km µM) | PMID 16169030; DOI 10.1016/j.taap.2005.07.021 |
| DLT-HUMAN-ISOFORM | Deltamethrin | Homo sapiens | Deltamethrin metabolism and scaled intrinsic clearance | CYP2B6 and CYP2C19 metabolized Deltamethrin; CES1 and CES2 also metabolized it; scaled total adult liver metabolism attributed only about 2% to CYP and extensive metabolism to CES | CYP contribution estimated 2% fraction of total Deltamethrin metabolism in adult human liver model | PMID 29779438; DOI 10.1080/00498254.2018.1474283 |
| DLT-HUMAN-CYP2C9-NEG | Deltamethrin | Homo sapiens | Deltamethrin parent depletion | CYP2C9 metabolized esfenvalerate but not Deltamethrin | Not reported in source row | PMID 17576809; DOI 10.1124/dmd.107.015388 |
| DLT-HUMAN-CYP-SUBSTRATES | Deltamethrin | Homo sapiens | Deltamethrin disappearance | Reported capable isoforms include CYP2C8, CYP2C19, CYP3A5; human CYP2C9 did not metabolize Deltamethrin in this study | Not reported in source row | PMID 17576809; DOI 10.1124/dmd.107.015388 |
| DLT-HUMAN-TOXCAST-INTERP | Deltamethrin | Homo sapiens | Assay activity calls vs catalytic turnover | Paired "Active" records are assay-specific response calls; independent metabolism papers establish substrate turnover only for some CYPs and show CYP2C9 discrepancy | Not reported in source row | PMID 17576809; PMID 29779438; AIDs 2284391, 2284395, 2283107, 2284394 |
| RAT-CYP-MODIFIER-NEURO | Deltamethrin (with CYP modifiers; no PBO) | Rattus norvegicus | Tremor, choreoathetosis, spontaneous locomotor activity | Inducers enhanced selected behavioral toxicity; CYP depletor group lacked tremor/choreoathetosis; authors proposed CYP-generated reactive metabolite | Not reported in source row | PMID 12504175; DOI 10.1016/S0278-6915(02)00249-1 |
| PBO-HUMAN-ANTIPYRINE | PBO | Homo sapiens | Antipyrine half-life/metabolism | No detectable change in antipyrine metabolism after the tested PBO dose | 0.71 mg/kg PBO | PMID 5007655; DOI 10.1080/00039896.1972.10666058 |
| PBO-HUMAN-MICROSOME-DEPLETION | PBO | Homo sapiens | PBO parent depletion and residual Shh antagonism | SKF-525A reduced PBO depletion; CYP2C19/CYP2C9/CYP3A4 greatest depletion capacity; CYP1A2/CYP2D6 moderate; microsomal depletion reduced but did not eliminate Shh antagonism | Not reported in source row | PMID 41062045; DOI 10.1016/j.tiv.2025.106156 |
| RAT-MIX-28D | Deltamethrin + PBO | Rattus norvegicus | Clinical chemistry, pathology, feed consumption | Male biochemical changes/liver findings reported; group-3 feed consumption decrease noted in PubMed abstract; cognition not tested/reported | Deltamethrin 1 + PBO 5 mg/kg/day | PMID 23299193; DOI 10.1177/0748233712469651 |
| DLT-AO402-SINGLE | Deltamethrin | Rattus norvegicus | Adult learning and memory, startle, contextual freezing, neurochemistry/LTP | Learning/memory deficits and behavioral/neurochemical effects; some outcomes male-preferential | 0-1 mg/kg/day | PMID 30850843; DOI 10.1093/toxsci/kfz067 |
| PBO-AO402-EPID | PBO | Homo sapiens | Mental Development Index | Association reported in highest exposure category; observational | >4.34 ng/m3 personal air | PMID 21300677; DOI 10.1542/peds.2010-0133 |
| PBO-RODENT-CYP | PBO | Mus musculus; Rattus norvegicus | Probe-drug metabolism / microsomal enzyme function | Publisher abstract reports PBO inhibited microsomal enzyme function in mice; rats required >100-fold higher dose than mice for antipyrine inhibition. Human study at 0.71 mg/kg did not alter antipyrine metabolism. | >100-fold relative dose requirement (rats vs mice; source abstract) | PMID 5007655; DOI 10.1080/00039896.1972.10666058 |
| DLT-HUMAN-EPA-MRID | Deltamethrin | Homo sapiens; Rattus norvegicus (PND 15, 21, 90) | Metabolic rate by CYP vs CES | Rat liver Deltamethrin metabolism predominantly CYP-mediated at all tested ages; human liver microsome metabolism attributed entirely to CES because CYP rates could not be calculated. | CYP rates not calculable in human microsomes (qualitative result) | MRID 50600304 |
| DLT-HUMAN-RAT-MICROSOME-DIFFERENCE | Deltamethrin | Homo sapiens; Rattus norvegicus | Intrinsic clearance and CES hydrolysis | Rat liver microsomes eliminated Deltamethrin primarily through NADPH-dependent oxidation; human liver microsomes primarily through NADPH-independent hydrolysis. Human CLint per kg was estimated about twofold higher than rat. Human CES1 was more active toward Deltamethrin than tested rat CES hydrolases and human CES2. | Approximately 2-fold human:rat CLint per kg relative estimate | PMID 16855054; DOI 10.1124/dmd.106.010058 |
| MIX-MOUSE-INHIBITOR-RETENTION-ARCHIVE | Deltamethrin + metabolic inhibitors (PBO and organophosphate inhibitors tested) | Mus musculus | Urinary excretion and brain radiolabel concentration | EPA archive synopsis states enzyme-inhibitor treatment decreased urinary excretion; brain levels reached about 0.5 ppm, described in the archive as associated with severe poisoning symptoms. The synopsis does not disaggregate this value to PBO alone. | Approximately 0.5 ppm brain Deltamethrin-equivalent/radiolabel (archive wording; inhibitor-specific attribution unresolved) | PMID 512227; DOI 10.1021/jf60224a070; EPA PC 097805 archive |
| DLT-HUMAN-RAT-PLASMA-ESTERASE | Deltamethrin | Rattus norvegicus; Homo sapiens | Deltamethrin hydrolysis / parent disappearance in serum | Rat serum and purified rat serum carboxylesterase metabolized Deltamethrin effectively; human serum and tested purified human serum esterases (acetylcholinesterase and butyrylcholinesterase) did not. This is a blood/serum result and must not be conflated with human liver CES1/2 activity. | Not reported in abstract | PMID 17576809; DOI 10.1124/dmd.107.015388 |

The mouse co-exposure metabolism observation (PMID 512227) reports reduced oxidative metabolite profiles and delayed metabolism with PBO in mice [5]. This is a mouse toxicokinetic observation, not a cognitive endpoint. Human CYP2C9 did not metabolize Deltamethrin in the Godin et al. study (PMID 17576809), which is a direct counterevidence record to any implied human CYP2C9 activation pathway [7]. Human PBO antipyrine data (PMID 5007655) showed no detectable change at the tested dose [8].

Figure 2 maps the shared candidate evidence across chemical-target-assay-outcome dimensions with explicit evidence-class and limitation notation.

![Figure 2. Shared candidate evidence matrix for Deltamethrin and PBO across CYP assays, CTD gene records, and outcome evidence. Each cell carries its evidence class and limitation rather than a pooled summary.](experiment/figures/ao402_shared_candidate_evidence_matrix_v3.png)

Figure 2. Shared candidate evidence matrix for Deltamethrin and PBO across CYP assays, CTD gene records, and outcome evidence. Each cell carries its evidence class and limitation rather than a pooled summary.

### 4.5 EPA Rat Age-Specific CYP/CES Kinetics (MRID 49916405)

These are Deltamethrin-alone rat liver-microsome records, not PBO or human results. Means and SDs are copied from the processed source table; detailed substrate and incubation fields remain there. The EPA 2019 summary states that rat liver metabolism was CYP-predominant at PND15, PND21, and PND90, while human liver-microsome results were CES-predominant and a human CYP rate could not be calculated. "Not calculable" is not treated as a measured zero.

| Age group | Enzyme component | CLint mean | Source-reported SD | Unit | Source page/record |
|---|---|---|---|---|---|
| PND15 | CYP+CES total | 67.29 | 15.73 | µl/min/mg protein | 22; US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND21 | CYP+CES total | 225.55 | 77.68 | µl/min/mg protein | 22; US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND90 | CYP+CES total | 503.26 | 109.75 | µl/min/mg protein | 22; US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND15 | CYP | 59.96 | 12.94 | µl/min/mg protein | 22; US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND21 | CYP | 185.30 | 66.19 | µl/min/mg protein | 22; US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND90 | CYP | 438.92 | 90.58 | µl/min/mg protein | 22; US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND15 | CES | 11.10 | 1.89 | µl/min/mg protein | 22; US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND21 | CES | 43.10 | 11.86 | µl/min/mg protein | 22; US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND90 | CES | 68.75 | 22.72 | µl/min/mg protein | 22; US EPA 2019 FQPA CAPHRA report; MRID 49916405 |

Figure 3 displays the outcome evidence map, separating animal cognitive observations, human observational associations, and Nav electrophysiology by evidence class.

![Figure 3. Outcome evidence map for Deltamethrin and PBO, separating animal cognitive/behavioral observations, human observational prenatal association, and human Nav electrophysiology by evidence class and species.](experiment/figures/ao402_outcome_evidence_map_v3.png)

Figure 3. Outcome evidence map for Deltamethrin and PBO, separating animal cognitive/behavioral observations, human observational prenatal association, and human Nav electrophysiology by evidence class and species.

## 5. AOP Structure and Candidate-Pair Assessment

### 5.1 AOP442 and AOP489 Registered Events and KERs

AOP-Wiki records were checked for AO402, AOP442, and AOP489. Figure 4 shows the reviewed registered KER relationships; no missing KER is inferred from event order alone.

| AOP ID | Relationship | KER ID | Upstream event | Downstream event | Title | Status | Source URL |
|---|---|---|---|---|---|---|---|
| 442 | KER | 2605 | 1353 | 1977 | Binding to VGSC leads to altered sodium-channel kinetics | Verified, registered | https://aopwiki.org/relationships/2605 |
| 442 | KER | 2625 | 1977 | 1983 | Altered sodium-channel kinetics leads to action-potential generation disruption | Verified, registered | https://aopwiki.org/relationships/2625 |
| 442 | KER | 3242 | 1983 | 2005 | Action-potential generation disruption leads to altered neurotransmission in development | Verified, registered | https://aopwiki.org/relationships/3242 |
| 442 | KER | 3243 | 2005 | 2005 | Altered neurotransmission in development leads to altered hippocampal anatomy | Verified, registered | https://aopwiki.org/relationships/3243 |
| 442 | KER | 749 | 757 | 758 | Altered hippocampal anatomy leads to altered hippocampal physiology | Verified, registered | https://aopwiki.org/relationships/749 |
| 442 | KER | 748 | 758 | 402 | Altered hippocampal physiology leads to decreased cognitive function | Verified, registered | https://aopwiki.org/relationships/748 |
| 489 | KER | Not reported in source row | Not reported in source row | Not reported in source row | No KER rows listed on current AOP-Wiki page | Verified, none listed | https://aopwiki.org/aops/489 |

AOP442's registered KER chain runs from VGSC binding (KE 1353) through altered sodium-channel kinetics (KE 1977), action-potential disruption (KE 1983), altered neurotransmission in development (KE 2005), altered hippocampal anatomy (KE 757), altered hippocampal physiology (KE 758), and decreased cognitive function (AO 402). Deltamethrin's Nav electrophysiology records (PMID 34389319) measured slow inactivation of human Nav isoforms but the retained source record lacks concentration/duration; the result is qualitative and the detailed protocol was not found in the retained rows [4]. PBO's SHH/SMO CTD records are curated interactions, not measured AO402 endpoints.

### 5.2 Candidate-Pair Rationale

Deltamethrin and PBO are the prespecified comparison pair. The comparison is motivated by (1) both compounds returning active records in selected PubChem CYP assays (CYP2C9, CYP2D6, CYP2C19); (2) both compounds having curated CTD SHH/SMO records, with the decamethrin record noted as a qualified accession; and (3) independently reported metabolism and outcome evidence that makes the pair useful for follow-up. These shared nodes do not establish an AO402 mechanism or a chemical-chemical interaction.

Figure 4 shows the AOP442 and AOP489 structure with registered KERs only.

![Figure 4. AOP442 and AOP489 structure from AOP-Wiki. AOP442 has six registered KERs; AOP489 has zero registered KER rows in the reviewed extract. Only registered relationships are shown; missing KERs are not inferred from event order.](experiment/figures/ao402_aop442_aop489_structure_v3.png)

Figure 4. AOP442 and AOP489 structure from AOP-Wiki. AOP442 has six registered KERs; AOP489 has zero registered KER rows in the reviewed extract. Only registered relationships are shown; missing KERs are not inferred from event order.

### 5.3 Mixture Hypothesis and Counterevidence

A CYP-mediated toxicokinetic hypothesis can be stated as a hypothesis with observable predictions, counterevidence, and the direct measurements still needed. The hypothesis is that PBO inhibition of CYP-mediated Deltamethrin metabolism could increase Deltamethrin exposure in a species- and tissue-dependent manner, and that this could be relevant to the AO402 pathway if Deltamethrin reaches the necessary target at the necessary concentration and duration. This is an inference and is not drawn as a solid edge.

The hypothesis has observable predictions: (1) PBO should reduce oxidative Deltamethrin metabolite formation in the relevant species and tissue; (2) Deltamethrin brain or target-tissue concentration should increase under PBO co-exposure; and (3) the functional outcome should be measurable under matched mixture conditions.

The available evidence provides partial and species-separated support and counterevidence:

- Mouse co-exposure data (PMID 512227) report reduced oxidative metabolite profiles and delayed metabolism with PBO; the EPA archive synopsis describes brain radiolabel levels of about 0.5 ppm under enzyme-inhibitor treatment but does not disaggregate the value to PBO alone [5].
- Rat liver microsomes eliminate Deltamethrin primarily through NADPH-dependent oxidation, while human liver microsomes eliminate it primarily through NADPH-independent hydrolysis; human CLint per kg was estimated about twofold higher than rat, and human CES1 was more active toward Deltamethrin than tested rat CES hydrolases [9].
- Human CYP2C9 did not metabolize Deltamethrin in the Godin et al. study (PMID 17576809) [7].
- Human CYP contribution to total Deltamethrin metabolism was estimated at about 2% in an adult human liver model (PMID 29779438), with extensive CES-mediated metabolism [10].
- Human PBO at 0.71 mg/kg did not alter antipyrine metabolism (PMID 5007655) [8]; rats required more than 100-fold higher dose than mice for antipyrine inhibition.
- Rat CYP-modifier data (PMID 12504175) tested CYP inducers and depletors without PBO and cannot be generalized to a PBO mixture [6].
- The EPA age-kinetics data (MRID 49916405) are Deltamethrin-alone rat liver records; they do not test PBO co-exposure, human PBO inhibition, cognition, or AO402 [11].

Figure 5 illustrates the mixture CYP-AO402 hypothesis with the mouse co-exposure observation and its unverified status explicitly noted, and Figure 6 shows the rat age-specific CYP/CES metabolism data with source-reported SD.

![Figure 5. CYP-mediated mixture hypothesis diagram. The mouse co-exposure metabolism observation (PMID 512227) is shown as an unverified link in the hypothesis chain; the figure does not establish an AO402 outcome or a human mixture-cognition effect.](experiment/figures/ao402_mixture_cyp_ao402_hypothesis_v1.png)

Figure 5. CYP-mediated mixture hypothesis diagram. The mouse co-exposure metabolism observation (PMID 512227) is shown as an unverified link in the hypothesis chain; the figure does not establish an AO402 outcome or a human mixture-cognition effect.

![Figure 6. EPA rat age-specific CYP/CES metabolism (MRID 49916405). Deltamethrin-alone rat liver-microsome CLint means with source-reported SD at PND15, PND21, and PND90. These are not PBO, human, or AO402 data.](experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.png)

Figure 6. EPA rat age-specific CYP/CES metabolism (MRID 49916405). Deltamethrin-alone rat liver-microsome CLint means with source-reported SD at PND15, PND21, and PND90. These are not PBO, human, or AO402 data.

## 6. Psychiatric and Individual-Difference Evidence

### 6.1 Psychiatric Outcomes

Cognitive function is not a psychiatric diagnosis. AO402 is an adverse outcome describing decreased cognitive function; it is not a psychiatric disorder. The available records do not include psychiatric diagnosis data for Deltamethrin or PBO exposure. DisGeNET records were not used; no disease association is claimed from DisGeNET. Animal learning/memory/behavioral results are described as animal evidence for a cognitive-related AO, not as human diagnoses or clinical causation.

### 6.2 Individual-Difference Evidence

Sex-specific effects were observed in the Deltamethrin developmental mouse study (PMID 39706027), where social-memory and LTP deficits were present in adult male but not female offspring in a qualitative, sex-specific pattern [1]. The postnatal rat study (PMID 30850843) reported some outcomes as male-preferential [3]. These are animal sex-specific observations, not human sex-specific risk estimates.

CYP2C19 pharmacogene and star-allele annotations (ClinPGx) provide a general example of metabolic variability but do not establish Deltamethrin- or PBO-specific toxicity response or a clinical risk estimate. dbSNP records (including rs4244285, rs4986893, rs12248560, rs1799853, rs1057910, rs776746, and rs3892097) are retained as background variant context; the selected table states pesticide association is not established, and several functional descriptions are limited or not validated in this project. No compound-specific genotype-stratified outcome analysis is available. Drug-genetic knowledge is not transferred directly to environmental toxicant responses without direct study; where direct research is absent, the status is marked as hypothesis/unverified.

## 7. Attempts, Reproducibility, Limitations, and Calibrated Conclusion

### 7.1 Attempts and Corrections

The project maintained a dated collection and correction log. Three consequential examples are summarized below; the complete experiment log contains the full record.

1. **Unstructured PDF table extraction and leading-zero correction (2026-11-24):** The EPA 2019 FQPA/CAPHRA PDF page 22 contains Table A.4 (total rat liver-microsomal metabolism) and Table A.5 (CYP and CES components) for MRID 49916405. Unstructured `partition_pdf(strategy="fast")` found the relevant text and numeric tokens but flattened table cells into separate fragments without reliable row/column association. Both the Unstructured and independent `pypdf` outputs had a transcription defect: the CYP PND15 Km standard deviation appeared as `.0130` while the rendered original table visibly read `0.0130`. The processed CSV preserves the visually verified source value. The CES PND15 Km entry `1.4381 ± 1.486` is exactly what the original page shows and was not normalized. The nine rows in the processed age-kinetics CSV are a manually checked transcription cross-referenced to the Unstructured and pypdf extracts. The extraction lesson is recorded in `experiment/results/pdf_table_extraction_audit_2026-11-24.md`; the image-only 1983 EPA scan and the inaccessible publisher article remain extraction gaps rather than negative results [11].

2. **Citation verification and correction (2026-11-24, with follow-up 2026-12-05 and 2026-12-08):** Bibliographic identity was checked against PubMed records. Several mismatches were identified in the saved report source: Reference [1] attributed PMID 39706027 to "Yavuz et al." with a descriptive short title and no journal/year/DOI; the PMID belongs to Di Re et al. (2025, *Journal of Hazardous Materials*, 485:136893, DOI 10.1016/j.jhazmat.2024.136893) [1]. Reference [5] attributed PMID 21300677 to "Wolff MS" with a shortened description and 2010;125(5):e1215-e1222; the DOI and PMID point to Horton et al. (2011, *Pediatrics*, 127(3):e699-e706, DOI 10.1542/peds.2010-0133) [12]. Reference [2] (PMID 30850843) and Reference [9] (PMID 23299193) had incomplete bibliographic metadata though the PMIDs were verified [3, 13]. Reference [3] (PMID 34389319) had a paraphrased title rather than the indexed title [4]. PMID 37019170 (Lesseur et al. 2023, *Toxicology*, 490:153498, DOI 10.1016/j.tox.2023.153498) was verified on 2026-12-08 [14]. This report uses the corrected sequential numbered citations with verified metadata.

3. **PubChem assay record handling (2026-11-23):** AID 2283108 returned a PBO result but no Deltamethrin row; this was recorded as "not returned" rather than a negative Deltamethrin call. AID 2283113 was recorded with its CYP2C19 annotation conflict and distinct SID active/inactive calls, and was excluded from strict common-active counts. Paired same-AID records were separated by chemical and SID rather than pooled [2, 15].

### 7.2 Limitations

- **Chemical identity:** CTD C017180 is a qualified decamethrin record, not an unqualified stereospecific Deltamethrin identity. The CTD curation relationship is not itself proof of causal effect.
- **Assay interpretation:** PubChem assay activity calls are assay-specific response records, not catalytic turnover or measured in-vivo metabolic effects. AID 2283108 has no returned Deltamethrin result, not an inactive call. AID 2283113 has target/SID ambiguity and is not strict common-active evidence.
- **Species and model separation:** Mouse co-exposure metabolism data (PMID 512227) are not human data. Rat CYP/CES kinetics (PMID 16169030) and rat CYP-modifier behavioral data (PMID 12504175) are rat data. Human CYP/CES metabolism data (PMIDs 17576809, 29779438, 16855054) are human data. These distinct records are not pooled. The EPA age-kinetics data (MRID 49916405) are Deltamethrin-alone rat liver-microsome records, not PBO or human results.
- **Outcome evidence separation:** The PBO prenatal MDI association (PMID 21300677) is observational and did not measure Deltamethrin; it is not a Deltamethrin/PBO co-exposure result. Deltamethrin animal behavior and Nav measurements are different endpoints.
- **AOP structure:** Only registered KERs are shown. Missing KERs are not inferred from event order or from a chemical appearing in an AOP context.
- **Missing values:** Blank, unreturned, uncollected, inaccessible, or unverified values are not treated as negative/inactive results. "Not calculable" in the EPA human microsome summary is not treated as a measured zero.
- **Psychiatric and individual-difference evidence:** Cognitive function is not a psychiatric diagnosis. Animal sex-specific effects and general ClinPGx/dbSNP context do not establish compound-specific human genetic risk. Absent evidence is stated plainly.

### 7.3 Calibrated Conclusion

Repository database and literature records support comparing Deltamethrin and PBO as a candidate pair for follow-up study of AO402, decreased cognitive function. The comparison is supported by shared database and literature records. These records do not prove chemical-chemical interaction or an AO402 mechanism.

Deltamethrin has animal developmental cognitive evidence (PMID 39706027, social memory and hippocampal LTP deficit in male offspring; PMID 30850843, learning/memory deficits in rats) and human Nav electrophysiology evidence (PMID 34389319, qualitative slow inactivation of Nav1.9/1.8/1.7). PBO has a human prenatal observational association with MDI (PMID 21300677, adjusted mean decrement 3.9 points in the highest exposure category), which is non-causal and did not measure Deltamethrin.

The mouse co-exposure metabolism observation (PMID 512227) reports reduced oxidative metabolite profiles and delayed metabolism with PBO, and the EPA archive synopsis describes brain radiolabel levels of about 0.5 ppm under enzyme-inhibitor treatment without disaggregating the value to PBO alone [5]. Rat-human CYP/CES differences show that rat liver microsomes eliminate Deltamethrin primarily through NADPH-dependent oxidation while human liver microsomes eliminate it primarily through NADPH-independent hydrolysis, with human CLint per kg estimated about twofold higher than rat and human CES1 more active toward Deltamethrin than tested rat CES hydrolases (PMID 16855054) [9]. The EPA rat Deltamethrin-alone age-specific CYP/CES data (MRID 49916405) show CYP-predominant rat liver metabolism at PND15, PND21, and PND90, with source-reported SDs of 15.73, 77.68, and 109.75 µl/min/mg protein for total Clint at those ages [11].

These distinct records do not establish an AO402 outcome or a human mixture-cognition effect. The CYP-mediated toxicokinetic hypothesis remains a testable hypothesis with observable predictions and substantial counterevidence: human CYP2C9 did not metabolize Deltamethrin (PMID 17576809) [7]; human CYP contribution to total Deltamethrin metabolism was estimated at about 2% in an adult human liver model (PMID 29779438) [10]; human PBO at 0.71 mg/kg did not alter antipyrine metabolism (PMID 5007655) [8]; and rat CYP-modifier data without PBO (PMID 12504175) cannot be generalized to a PBO mixture [6]. Definitive assessment would require matched mixture data in a defined interaction model, direct measurement of PBO's effect on Deltamethrin metabolism and target-tissue concentration in the relevant species and tissue, and cognitive or neurodevelopmental endpoints under those conditions.

## References

[1] Di Re J, Koff L, Avchalumov Y, Singh AK, Baumgartner TJ, Marosi M, et al. Environmental exposure to common pesticide induces synaptic deficit and social memory impairment driven by neurodevelopmental vulnerability of hippocampal parvalbumin interneurons. *Journal of Hazardous Materials*. 2025;485:136893. DOI: [10.1016/j.jhazmat.2024.136893](https://doi.org/10.1016/j.jhazmat.2024.136893). [PubMed](https://pubmed.ncbi.nlm.nih.gov/39706027/).

[2] Ruzo LO, Engel JL, Casida JE. Decamethrin metabolites from oxidative, hydrolytic, and conjugative reactions in mice. *Journal of Agricultural and Food Chemistry*. 1979;27(4):725-731. DOI: [10.1021/jf60224a070](https://doi.org/10.1021/jf60224a070). [PubMed](https://pubmed.ncbi.nlm.nih.gov/512227/).

[3] Pitzer EM, Sugimoto C, Gudelsky GA, Huff Adams CL, Williams MT, Vorhees CV. Deltamethrin Exposure Daily From Postnatal Day 3-20 in Sprague-Dawley Rats Causes Long-term Cognitive and Behavioral Deficits. *Toxicological Sciences*. 2019;169(2):511-523. DOI: [10.1093/toxsci/kfz067](https://doi.org/10.1093/toxsci/kfz067). [PubMed](https://pubmed.ncbi.nlm.nih.gov/30850843/).

[4] Bothe SN, Lampert A. The insecticide deltamethrin enhances sodium channel slow inactivation of human Nav1.9, Nav1.8 and Nav1.7. *Toxicology and Applied Pharmacology*. 2021;428:115676. DOI: [10.1016/j.taap.2021.115676](https://doi.org/10.1016/j.taap.2021.115676). [PubMed](https://pubmed.ncbi.nlm.nih.gov/34389319/).

[5] World Health Organization/International Programme on Chemical Safety. Deltamethrin (Environmental Health Criteria 97). Geneva: WHO; 1990. Available at: [https://www.inchem.org/documents/ehc/ehc/ehc97.htm](https://www.inchem.org/documents/ehc/ehc/ehc97.htm). Retrieved 2026-11-24.

[6] Dayal M, Parmar D, Dhawan A, Ali M, Dwivedi UN, Seth PK. Effect of pretreatment of cytochrome P450 (P450) modifiers on neurobehavioral toxicity induced by deltamethrin. *Food and Chemical Toxicology*. 2003;41(3):431-437. DOI: [10.1016/S0278-6915(02)00249-1](https://doi.org/10.1016/S0278-6915(02)00249-1). [PubMed](https://pubmed.ncbi.nlm.nih.gov/12504175/).

[7] Godin SJ, Crow JA, Scollon EJ, Hughes MF, DeVito MJ, Ross MK. Identification of rat and human cytochrome P450 isoforms and a rat serum esterase that metabolize the pyrethroid insecticides deltamethrin and esfenvalerate. *Drug Metabolism and Disposition*. 2007;35(9):1664-1671. DOI: [10.1124/dmd.107.015388](https://doi.org/10.1124/dmd.107.015388). [PubMed](https://pubmed.ncbi.nlm.nih.gov/17576809/).

[8] Conney AH, Chang R, Levin WM, Garbut A, Munro-Faure AD, Peck AW, Bye A. Effects of piperonyl butoxide on drug metabolism in rodents and man. *Archives of Environmental Health*. 1972;24(2):97-106. DOI: [10.1080/00039896.1972.10666058](https://doi.org/10.1080/00039896.1972.10666058). [PubMed](https://pubmed.ncbi.nlm.nih.gov/5007655/).

[9] Godin SJ, Scollon EJ, Hughes MF, Potter PM, DeVito MJ, Ross MK. Species differences in the in vitro metabolism of deltamethrin and esfenvalerate: differential oxidative and hydrolytic metabolism by humans and rats. *Drug Metabolism and Disposition*. 2006;34(10):1764-1771. DOI: [10.1124/dmd.106.010058](https://doi.org/10.1124/dmd.106.010058). [PubMed](https://pubmed.ncbi.nlm.nih.gov/16855054/).

[10] Hedges L, Brown S, MacLeod AK, Vardy A, Doyle E, Song G, Moreau M, Yoon M, Osimitz TG, Lake BG. Metabolism of deltamethrin and cis- and trans-permethrin by human expressed cytochrome P450 and carboxylesterase enzymes. *Xenobiotica*. 2019;49(5):521-527. DOI: [10.1080/00498254.2018.1474283](https://doi.org/10.1080/00498254.2018.1474283). [PubMed](https://pubmed.ncbi.nlm.nih.gov/29779438/).

[11] US EPA Office of Pesticide Programs. USEPA Office of Pesticide Programs' Re-Evaluation of the FQPA Safety Factor for Pyrethroids: Updated Literature and CAPHRA Program Data Review. Washington, DC: US EPA; 2019. Available at: [https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf](https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf). Retrieved 2026-11-24. MRID 49916405.

[12] Horton MK, Rundle A, Camann DE, Barr DB, Rauh VA, Whyatt RM. Impact of prenatal exposure to piperonyl butoxide and permethrin on 36-month neurodevelopment. *Pediatrics*. 2011;127(3):e699-e706. DOI: [10.1542/peds.2010-0133](https://doi.org/10.1542/peds.2010-0133). [PubMed](https://pubmed.ncbi.nlm.nih.gov/21300677/).

[13] Yavuz O, Aksoy A, Das YK, Gulbahar MY, Guvenc D, Atmaca E, Yarim FG, Cenesiz M. Subacute oral toxicity of combinations of selected synthetic pyrethroids, piperonyl butoxide, and tetramethrin in rats. *Toxicology and Industrial Health*. 2015;31(4):289-297. DOI: [10.1177/0748233712469651](https://doi.org/10.1177/0748233712469651). [PubMed](https://pubmed.ncbi.nlm.nih.gov/23299193/).

[14] Lesseur C, Kaur K, Kelly SD, Hermetz K, Williams R, Hao K, Marsit CJ, Caudle WM, Chen J. Effects of prenatal pesticide exposure on the fetal brain and placenta transcriptomes in a rodent model. *Toxicology*. 2023;490:153498. DOI: [10.1016/j.tox.2023.153498](https://doi.org/10.1016/j.tox.2023.153498). [PubMed](https://pubmed.ncbi.nlm.nih.gov/37019170/).

[15] PubChem BioAssay. AID 2283107, 2284391, 2284394, 2284395, 2283108, 2283113. Bethesda (MD): National Library of Medicine. Available at: [https://pubchem.ncbi.nlm.nih.gov/](https://pubchem.ncbi.nlm.nih.gov/). Retrieved 2026-11-23.

[16] Comparative Toxicogenomics Database. Chemical-gene interactions for Deltamethrin (CID 40585, CTD accession C017180) and Piperonyl Butoxide (CID 5794, CTD accession D010882). Durham (NC): North Carolina State University. Available at: [https://ctdbase.org/](https://ctdbase.org/). Retrieved 2026-11-23.

[17] AOP-Wiki. AO402, AOP442, AOP489 event and KER records. Available at: [https://aopwiki.org/](https://aopwiki.org/). Retrieved 2026-11-23.

[18] KEGG. Pathway gene membership for human pathways including hsa00980, hsa00982, hsa04728, hsa05012, hsa05022. Kyoto University. Available at: [https://www.kegg.jp/](https://www.kegg.jp/). Retrieved 2026-11-19.

[19] STRING. Protein association network for selected human proteins (taxon 9606). Copenhagen: Novo Nordisk Foundation. Available at: [https://string-db.org/](https://string-db.org/). Retrieved 2026-11-18.

[20] Wang J, Lu J, Mook RA Jr, Zhang M, Zhao S, Barak LS, et al. The insecticide synergist piperonyl butoxide inhibits hedgehog signaling: assessing chemical risks. *Toxicological Sciences*. 2012;128(2):517-523. DOI: [10.1093/toxsci/kfs165](https://doi.org/10.1093/toxsci/kfs165). [PubMed](https://pubmed.ncbi.nlm.nih.gov/22552772/).

[21] Everson JL, Sun MR, Fink DM, Heyne GW, Melberg CG, Nelson KF, et al. Developmental Toxicity Assessment of Piperonyl Butoxide Exposure Targeting Sonic Hedgehog Signaling and Forebrain and Face Morphogenesis in the Mouse: An in Vitro and in Vivo Study. *Environmental Health Perspectives*. 2019;127(10):107006. DOI: [10.1289/EHP5260](https://doi.org/10.1289/EHP5260). [PubMed](https://pubmed.ncbi.nlm.nih.gov/31642701/).

[22] Rivera-González KS, Scarlett CO, Lipinski RJ. Metabolic stability and effects of microsomal enzymes on the activity of the sonic hedgehog pathway inhibitor piperonyl butoxide. *Toxicology in Vitro*. 2026;111:106156. DOI: [10.1016/j.tiv.2025.106156](https://doi.org/10.1016/j.tiv.2025.106156). [PubMed](https://pubmed.ncbi.nlm.nih.gov/41062045/).

[23] Anand SS, Bruckner JV, Haines WT, Muralidhara S, Fisher JW, Padilla S. Characterization of deltamethrin metabolism by rat plasma and liver microsomes. *Toxicology and Applied Pharmacology*. 2006;212(2):156-166. DOI: [10.1016/j.taap.2005.07.021](https://doi.org/10.1016/j.taap.2005.07.021). [PubMed](https://pubmed.ncbi.nlm.nih.gov/16169030/).

[24] US EPA Office of Pesticide Programs. Deltamethrin review archive (PC Code 097805). Washington, DC: US EPA; 1983. Available at: [https://archive.epa.gov/pesticides/chemicalsearch/chemical/foia/web/pdf/097805/097805-001.pdf](https://archive.epa.gov/pesticides/chemicalsearch/chemical/foia/web/pdf/097805/097805-001.pdf). Retrieved 2026-11-24.

[25] Joint FAO/WHO Meeting on Pesticide Residues. Piperonyl butoxide: Pesticide residues in food—1992 evaluations, Part II Toxicology. Rome: FAO; 1992. Available at: [https://inchem.org/documents/jmpr/jmpmono/v92pr15.htm](https://inchem.org/documents/jmpr/jmpmono/v92pr15.htm). Retrieved 2026-11-24.

[26] US EPA Office of Pesticide Programs. Deltamethrin metabolism in rat and human plasma, liver microsomes, and liver cytosol (MRID 50600304). Washington, DC: US EPA; 2019. Available at: [https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf](https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf). Retrieved 2026-11-24.

[27] Council on Environmental Health. Chemical-management policy: prioritizing children's health. *Pediatrics*. 2011;127(5):983-990. DOI: [10.1542/peds.2011-0523](https://doi.org/10.1542/peds.2011-0523). [PubMed](https://pubmed.ncbi.nlm.nih.gov/21518722/).

## Data Availability and Reproducibility

This report was written from a clean local clone of the [GitHub repository](https://github.com/minamo3201/Deltamethrin_PBO_Project). The evidence brief was generated from the checked-in processed data and figure files listed in the brief's provenance table; no network request was performed during brief generation. The canonical source manuscript was authored in new-report mode by Solar Pro 4 with reasoning variant `max` on 2026-12-19.

Current figure reproduction paths:
- `experiment/scripts/create_ao402_mixture_figure_set_v3.py`
- `experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py`
- `experiment/scripts/plot_epa_age_cyp_ces_metabolism.py`
- `experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py`

The full collection and correction record is in `data/processed/collection_correction_log_*.csv`. The PDF table extraction lesson is in `experiment/results/pdf_table_extraction_audit_2026-11-24.md`. The complete experiment log contains the remaining attempt/error/improvement records.

Library dependencies for the report build are in `requirements.txt` and the figure reproducibility scripts' own requirements. The official build command used for this report was `py -3.12 report/scripts/build_report.py --source report/ao402_report_source.md --out-dir report/generated_solar_20261219`.
