# Deltamethrin and Piperonyl Butoxide: Comparative Evidence for AO402 (Decreased Cognitive Function)

## 1. Executive summary and question

**Research question:** To what extent do repository database and literature records support the possibility that Deltamethrin and piperonyl butoxide (PBO) are each associated with AO402, decreased cognitive function?

This report is a comparative evidence assessment, not a causal or mixture-synergy proof. The aim is to determine whether the two chemicals share enough independently recorded biological, metabolic, pathway, and outcome evidence to justify a follow-up comparison, and to describe what those records do and do not establish.

The main finding is that the available evidence supports a bounded, testable comparison between Deltamethrin and PBO, but it does not establish a shared AO402 mechanism, a human mixture-cognition effect, or chemical-chemical synergy. Deltamethrin has direct animal cognitive/behavioral findings and direct voltage-gated sodium-channel (VGSC) electrophysiology records. PBO has a human prenatal observational association with child neurodevelopment and independent developmental Sonic hedgehog (SHH)/Smoothened (SMO) records, but the human study did not measure Deltamethrin and the pathway studies did not measure cognition. Shared PubChem cytochrome P450 (CYP) assay calls and shared CTD gene symbols provide a reason to compare the pair; they are database or assay-level overlaps, not measured human metabolic inhibition or cognition outcomes.

The calibrated conclusion is that distinct records—a mouse co-exposure metabolism observation (PMID 512227), rat-versus-human CYP/CES differences (PMID 16855054), and EPA rat Deltamethrin-alone age-specific CYP/CES kinetics (MRID 49916405)—do not establish an AO402 outcome or a human mixture-cognition effect. They are not pooled across species, tissues, or endpoints in this report.

## 2. Databases and extracted records

The comparison used only checked-in GitHub-allowlisted extracts and selected external records identified by their record identifiers. Core usable sources were:

- **PubChem BioAssay** for paired CYP inhibition/antagonist assay responses for Deltamethrin (CID 40585) and PBO (CID 5794).
- **CTD (Comparative Toxicogenomics Database)** for chemical-gene interaction rows, with PMID, species, and interaction-type fields retained.
- **AOP-Wiki** for AOP442 and AOP489 event and Key Event Relationship (KER) records.
- **KEGG** for gene-to-pathway membership context.
- **PubMed-indexed primary studies** for metabolism, outcome, and developmental SHH/SMO evidence.

Supplementary or screened-only sources (ToxCast/ToxPi, ChEMBL, STRING, UniProt, Reactome, ClinPGx/dbSNP, and other broader extracts) were reviewed but are not used as core evidence for the AO402 comparison. Where such material was retained, it appears only as contextual information, not as primary proof. Pseudo-epithelial row or database-wide annotation dumps were excluded by design.

A concise core-database table summarizes the main sources and their actual use:

| Database | Extracted information/identifier | Actual use in this report |
|---|---|---|
| PubChem BioAssay | AID-level CYP2C9, CYP2D6, CYP2C19 antagonist/activity responses; SID-level chemical rows | Paired assay comparison and AID-specific caveats |
| CTD | Chemical-gene interaction rows with PMID, species, interaction text, accession | SHH/SMO comparison and species/identity caveats |
| AOP-Wiki | AOP442 KERs and AOP489 event list | Pathway structure display; KER counts only |
| KEGG | Gene membership in selected human pathways | Contextual membership, not chemical-induced pathway change |
| PubMed/PMID records | Primary metabolism, outcome, and developmental studies | Outcome evidence, counterevidence, and citation metadata |

## 3. Identifiers and linking method

Chemicals were identified by PubChem CID (Deltamethrin CID 40585; PBO CID 5794) and by assay-side Substance ID (SID) where available. CTD records were retained with their chemical accessions and species as recorded. AOP-Wiki records were retained by AOP ID, event ID, and KER ID where present.

Cross-database joins were made on explicit identifiers only. The three generated comparison tables below show the actual joined fields: assay target, AID, SID, species/model, conditions, value/unit, outcome, and source record for PubChem; gene symbol, NCBI Gene ID, chemical accession, species, PMID, and recorded relationship for CTD; and study/model, exposure/conditions, endpoint/result, evidence class, limitation, and PMID/DOI for outcome evidence.

Important identifier caveats were preserved:

- CTD accession **C017180** is recorded as decamethrin; it is treated as a qualified mapping (CAS 52820-00-5), not as an unqualified stereospecific Deltamethrin identity.
- SHH records differ by species across the two chemicals; SMO has selected mouse records for both chemicals but not from a matched experiment.
- PubChem CYP overlap is a database assay overlap, not proof of shared human metabolic inhibition or a shared AO402 mechanism.
- A blank, unreturned, uncollected, inaccessible, or unverified value is not treated as a negative or inactive result.

## 4. Comparative AO402 findings

### 4.1 PubChem CYP assay comparison

The paired same-AID PubChem records were restricted to AIDs with both chemicals represented under comparable assay context: AID 2283107 (human cell-free NVS_ADME_hCYP2D6) and AIDs 2284391, 2284394, and 2284395. Each chemical retains its own SID. An assay activity call is an assay-specific response and is not treated as measured catalytic turnover or in-vivo metabolic effect.

#### Table 1. Paired PubChem CYP assay records

| Target | Chemical | AID | SID | Species/model | Assay conditions | Measured value | Unit | Outcome | Source record |
|---|---|---|---|---|---|---|---|---|---|
| CYP2C19 | Deltamethrin | AID 2284395 | 528252442 | not stated in selected PubChem summary | Tox21 CYP2C19 antagonist assay; detailed model/conditions not recovered | 7.04067 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284395/CSV?cid=40585,5794 |
| CYP2C19 | Deltamethrin | AID 2284395 | 528252443 | not stated in selected PubChem summary | Tox21 CYP2C19 antagonist assay; detailed model/conditions not recovered | 6.98679 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284395/CSV?cid=40585,5794 |
| CYP2C19 | Piperonyl butoxide | AID 2284395 | 528257877 | not stated in selected PubChem summary | Tox21 CYP2C19 antagonist assay; detailed model/conditions not recovered | 1.02834 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284395/CSV?cid=40585,5794 |
| CYP2C19 | Piperonyl butoxide | AID 2284395 | 528257878 | not stated in selected PubChem summary | Tox21 CYP2C19 antagonist assay; detailed model/conditions not recovered | 1.03089 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284395/CSV?cid=40585,5794 |
| CYP2C9 | Deltamethrin | AID 2284391 | 528252442 | not stated in selected PubChem summary | Tox21 CYP2C9 antagonist assay; detailed model/conditions not recovered | 4.2229 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284391/CSV?cid=40585,5794 |
| CYP2C9 | Deltamethrin | AID 2284391 | 528252443 | not stated in selected PubChem summary | Tox21 CYP2C9 antagonist assay; detailed model/conditions not recovered | 3.23409 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284391/CSV?cid=40585,5794 |
| CYP2C9 | Piperonyl butoxide | AID 2284391 | 528257877 | not stated in selected PubChem summary | Tox21 CYP2C9 antagonist assay; detailed model/conditions not recovered | 0.68151 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284391/CSV?cid=40585,5794 |
| CYP2C9 | Piperonyl butoxide | AID 2284391 | 528257878 | not stated in selected PubChem summary | Tox21 CYP2C9 antagonist assay; detailed model/conditions not recovered | 0.603565 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284391/CSV?cid=40585,5794 |
| CYP2D6 | Deltamethrin | AID 2283107 | 528252435 | human | biochemical cell-free enzyme activity | 2.27358 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2283107/CSV?cid=40585,5794 |
| CYP2D6 | Piperonyl butoxide | AID 2283107 | 528257880 | human | biochemical cell-free enzyme activity | 3.87126 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2283107/CSV?cid=40585,5794 |
| CYP2D6 | Deltamethrin | AID 2284394 | 528252442 | not stated in selected PubChem summary | Tox21 CYP2D6 antagonist assay; detailed model/conditions not recovered | 0.000147129 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284394/CSV?cid=40585,5794 |
| CYP2D6 | Deltamethrin | AID 2284394 | 528252443 | not stated in selected PubChem summary | Tox21 CYP2D6 antagonist assay; detailed model/conditions not recovered | 59.4224 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284394/CSV?cid=40585,5794 |
| CYP2D6 | Piperonyl butoxide | AID 2284394 | 528257877 | not stated in selected PubChem summary | Tox21 CYP2D6 antagonist assay; detailed model/conditions not recovered | 7.98262 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284394/CSV?cid=40585,5794 |
| CYP2D6 | Piperonyl butoxide | AID 2284394 | 528257878 | not stated in selected PubChem summary | Tox21 CYP2D6 antagonist assay; detailed model/conditions not recovered | 9.4304 | uM | Active | https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2284394/CSV?cid=40585,5794 |

Two qualified records are retained in the text and are **not** used as strict shared-node evidence:

1. **AID 2283108 (CYP2C9):** PBO has a returned Active record (SID 528257880). Deltamethrin has no returned row in the retrieved AID result, so it is recorded as not returned/unavailable rather than as inactive or negative. Source: https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2283108/CSV?cid=40585,5794
2. **AID 2283113 (CYP2C19):** The assay description refers to CYP2C18, while EPA annotation/GeneID 1557 maps CYP2C19. The record also contains distinct SID active and inactive calls. Because of this target/SID ambiguity, the AID is excluded from strict common-active CYP2C19 evidence and is not averaged. Sources: https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2283113/CSV?cid=40585,5794

These records are discussed as assay-specific results, not as proof of human metabolic inhibition.

### 4.2 CTD SHH/SMO gene-record comparison

CTD direct gene-symbol overlap in the selected rows is SHH and SMO. The same-species direct overlap is SMO only. The table preserves CTD chemical accessions and organism fields exactly as recorded; blank organism fields remain missing.

#### Table 2. CTD SHH/SMO gene-record comparison

| Gene | NCBI Gene ID | Chemical name | CTD accession | Species | Taxon ID | PMID | Recorded relationship | Source record |
|---|---|---|---|---|---|---|---|---|
| SHH | 6469 | decamethrin | C017180 | Mus musculus | 10090 | 37019170 | decamethrin results in decreased expression of SHH mRNA | https://ctdbase.org/downloads/ |
| SHH | 6469 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide inhibits the reaction [SHH protein results in increased expression of SMO mRNA] | https://ctdbase.org/downloads/ |
| SHH | 6469 | Piperonyl Butoxide | D010882 | Homo sapiens | 9606 | 31642701 | Piperonyl Butoxide inhibits the reaction [SHH protein results in increased expression of GLI1 mRNA] | https://ctdbase.org/downloads/ |
| SMO | 6608 | decamethrin | C017180 | Mus musculus | 10090 | 37019170 | decamethrin results in decreased expression of SMO mRNA | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide inhibits the reaction [cyclopamine binds to SMO protein] | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide inhibits the reaction [SHH protein results in increased expression of SMO mRNA] | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide inhibits the reaction [SMO protein binds to ARRB2 protein] | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Not reported in source row | Not reported in source row | 22552772 | Piperonyl Butoxide inhibits the reaction [SMO protein results in increased expression of GLI1 mRNA] | https://ctdbase.org/downloads/ |
| SMO | 6608 | Piperonyl Butoxide | D010882 | Mus musculus | 10090 | 31642701 | Piperonyl Butoxide inhibits the reaction [SMO protein results in increased expression of GLI1 protein] | https://ctdbase.org/downloads/ |

The shared CTD symbols are a gene-level overlap. The Deltamethrin-related records are qualified by the decamethrin accession and do not share species with the PBO SHH records; the mouse SMO records exist for both chemicals but are not from the same experiment. Therefore, these rows do not by themselves establish a matched Deltamethrin/PBO mechanism.

### 4.3 AO402-related outcome evidence comparison

The outcome comparison is limited to the records reviewed in the network evidence ledger. A human observational association remains non-causal; animal cognitive/behavioral observations are not human diagnoses. These rows do not establish a mixture effect.

#### Table 3. AO402-related outcome evidence comparison

| Chemical | Study/model | Exposure/conditions | Endpoint/result | Evidence class | Limitation | PMID/DOI | Source record URL |
|---|---|---|---|---|---|---|---|
| Deltamethrin (PubChem CID 40585) | Mus musculus; offspring | maternal exposure during pregnancy/lactation; 1 mg/kg/day; assessment in offspring | social memory and hippocampal LTP; social-memory deficit; LTP deficit in adult male but not female offspring (qualitative); sex-specific | observed_experiment | animal developmental observation, not a human clinical diagnosis; does not test PBO or mixture | PMID:39706027 | https://pubmed.ncbi.nlm.nih.gov/39706027/ |
| Piperonyl butoxide exposure | human children, age 36 months | prenatal PBO personal-air exposure; highest category >4.34 ng/m3; permethrin also assessed; Deltamethrin not measured | Mental Development Index; adjusted mean decrement 3.9 points; 95% CI -0.25 to -7.49; p=0.04 MDI points; exposure ng/m3 | observed_literature_association | PBO exposure association in cohort, not Deltamethrin+PBO synergy nor AOP442 mechanism; preliminary | PMID:21300677; PMCID:PMC3065142; DOI:10.1542/peds.2010-0133 | https://pubmed.ncbi.nlm.nih.gov/21300677/ |

Additional outcome-related and metabolism-related records were reviewed and are discussed in the next sections, including the Deltamethrin-only developmental rat study (PMID 30850843) and the 28-day rat Deltamethrin/PBO study without a cognitive endpoint (PMID 23299193).

### 4.4 Shared biological associations and candidate evidence matrix

Figure 1 shows the selected common biological associations across the two chemicals as a network of source-supported solid edges and analyst-drawn dashed concept links. Figure 2 shows the candidate evidence matrix with species, chemical, and evidence-class context. These visuals are evidence-linked; they do not upgrade a database symbol overlap or an assay overlap into a verified AO402 pathway.

![Figure 1. Selected common biological associations across Deltamethrin (CID 40585) and PBO (CID 5794) records, with solid database/assay edges and dashed analyst concept links.](experiment/figures/ao402_common_biological_associations_v3.png)
Figure 1. Selected common biological associations across Deltamethrin (CID 40585) and PBO (CID 5794) records, with solid database/assay edges and dashed analyst concept links.

![Figure 2. Shared candidate evidence matrix with species, chemical, and evidence-class context; AO402-related comparisons remain unverified for a shared mechanism.](experiment/figures/ao402_shared_candidate_evidence_matrix_v3.png)
Figure 2. Shared candidate evidence matrix with species, chemical, and evidence-class context; AO402-related comparisons remain unverified for a shared mechanism.

### 4.5 Outcome evidence map

Figure 3 maps the reviewed outcome and developmental records against the AO402 concept. The dashed arrows represent analyst endpoint-to-AO402 concept mapping, not registered AOP KERs or causal proof. The solid PBO epidemiology association is explicitly non-causal.

![Figure 3. Outcome evidence map for the reviewed Deltamethrin and PBO records, with solid non-causal epidemiology and dashed analyst endpoint-to-AO402 concept mapping.](experiment/figures/ao402_outcome_evidence_map_v3.png)
Figure 3. Outcome evidence map for the reviewed Deltamethrin and PBO records, with solid non-causal epidemiology and dashed analyst endpoint-to-AO402 concept mapping.

## 5. AOP structure and candidate-pair assessment

### 5.1 AOP442 and AOP489 structure

AOP442 has six registered KERs in the reviewed extract; AOP489 has zero registered KERs. The figure shows AOP489 events as separate event boxes without inferred causal arrows, because no KER record was available. KEGG pathway relationships shown in the source tables are gene-membership context, not evidence that either chemical changed pathway activity.

#### Table 4. AOP442 registered KERs and AOP489 status

| AOP ID | Relationship | KER ID | Upstream event | Downstream event | Title | Status | Source URL |
|---|---|---|---|---|---|---|---|
| 442 | KER | 2605 | 1353 | 1977 | Binding to VGSC leads to altered sodium-channel kinetics | verified_registered | https://aopwiki.org/relationships/2605 |
| 442 | KER | 2625 | 1977 | 1983 | Altered sodium-channel kinetics leads to action-potential generation disruption | verified_registered | https://aopwiki.org/relationships/2625 |
| 442 | KER | 3242 | 1983 | 2005 | Action-potential generation disruption leads to altered neurotransmission in development | verified_registered | https://aopwiki.org/relationships/3242 |
| 442 | KER | 3243 | 2005 | 757 | Altered neurotransmission in development leads to altered hippocampal anatomy | verified_registered | https://aopwiki.org/relationships/3243 |
| 442 | KER | 749 | 757 | 758 | Altered hippocampal anatomy leads to altered hippocampal physiology | verified_registered | https://aopwiki.org/relationships/749 |
| 442 | KER | 748 | 758 | 402 | Altered hippocampal physiology leads to decreased cognitive function | verified_registered | https://aopwiki.org/relationships/748 |
| 489 | KER | Not reported in source row | Not reported in source row | Not reported in source row | No KER rows listed on current AOP-Wiki page | verified_none_listed | https://aopwiki.org/aops/489 |

![Figure 4. AOP442 registered KER structure and AOP489 event boxes without inferred KER arrows; AOP489 relationships are unverified in the reviewed extract.](experiment/figures/ao402_aop442_aop489_structure_v3.png)
Figure 4. AOP442 registered KER structure and AOP489 event boxes without inferred KER arrows; AOP489 relationships are unverified in the reviewed extract.

### 5.2 Why this pair was compared

The pair was examined because the repository contains shared CYP assay records, shared CTD gene symbols, and independently reported metabolism and outcome evidence for each chemical. These shared nodes make a comparison informative for follow-up, but they do not prove chemical-chemical interaction or an AO402 mechanism. Insect vector-control results are not used as human neurotoxicity evidence.

### 5.3 A falsifiable CYP-mediated toxicokinetic hypothesis

A testable hypothesis is that PBO inhibits CYP-mediated Deltamethrin oxidative metabolism in a way that could alter Deltamethrin parent or metabolite levels under some conditions, thereby changing downstream endpoints. This hypothesis has observable predictions: matched human microsome or recombinant CYP/CES experiments with concentration/time courses and metabolite identification; matched co-exposure pharmacokinetics; and a defined additivity or interaction model.

The current evidence is insufficient to support that hypothesis as proven. It is limited by the following:

- Shared PubChem CYP calls are assay-specific and do not by themselves demonstrate matched substrate turnover for both chemicals in the same human system.
- Independent metabolism papers show substrate turnover for some CYPs but also show discrepancies, including human CYP2C9 not metabolizing Deltamethrin in the tested recombinant system (PMID 17576809).
- Rat and human CYP/CES balance differs by species, tissue, and experimental design (PMID 16855054; PMID 16169030; PMID 29779438).
- CYP may also bioactivate Deltamethrin in some rodent contexts (PMID 12504175), so CYP inhibition is not assumed to uniformly reduce neurobehavioral effects.
- No verified source links the mouse co-exposure metabolism shift or the shared CYP assay calls directly to a Deltamethrin+PBO cognitive outcome (PMID 512227; PMID 23299193).
- A formal synergy claim would additionally require a suitable dose-response design and a specified interaction model.

Figure 5 shows the mixture CYP/AO402 hypothesis as a conceptual, dashed bridge only.

![Figure 5. Conceptual CYP-mediated mixture hypothesis toward AO402 in mouse/mice and human contexts; the pathway is unverified and dashed, not a demonstrated causal AO402 mechanism.](experiment/figures/ao402_mixture_cyp_ao402_hypothesis_v1.png)
Figure 5. Conceptual CYP-mediated mixture hypothesis toward AO402 in mouse/mice and human contexts; the pathway is unverified and dashed, not a demonstrated causal AO402 mechanism.

### 5.4 Metabolism, counterevidence, and species differences

The available metabolism evidence was reviewed by species and tissue and is summarized below without pooling incompatible systems.

- **Mouse co-treatment metabolism:** WHO/IPCS reports that PBO pretreatment reduced oxidative Deltamethrin products and that PBO or the esterase inhibitor DEF delayed metabolism and increased mouse sensitivity. The EPA archive synopsis reports reduced urinary excretion after enzyme-inhibitor treatment and an approximately 0.5 ppm brain Deltamethrin-equivalent level described as associated with severe poisoning; that synopsis does not assign the brain value specifically to PBO. These are metabolism/toxicity observations, not cognition or AO402 outcomes, and they do not provide a dose-response interaction estimate. Sources: WHO EHC 97; US EPA archive PC 097805; Ruzo et al. 1979, PMID 512227.
- **Rat liver CYP/CES kinetics:** Rat liver microsome CYP metabolism had higher capacity and affinity than carboxylesterase detoxification under that study's conditions; CYP1A2, CYP1A1, and CYP2C11 were identified in descending quantitative importance. Source: Anand et al. 2006, PMID 16169030.
- **Rat-versus-human microsome differences:** A distinct comparison found rat Deltamethrin elimination primarily NADPH-dependent oxidation, while human liver microsomes showed predominantly NADPH-independent hydrolysis; estimated human intrinsic clearance per kg was about twofold higher than rat; human CES1 was more active toward Deltamethrin than tested rat CES hydrolases and human CES2. Source: Godin et al. 2006, PMID 16855054.
- **Human expressed-enzyme metabolism:** A later human expressed-enzyme study found CES1/2 metabolism and estimated CYP at about 2% of total adult liver metabolism after abundance scaling. Source: Hedges et al. 2019, PMID 29779438.
- **Isoform-specific counterevidence:** Godin et al. 2007 found human CYP2C9 metabolized esfenvalerate but not Deltamethrin in its tested recombinant system. Source: PMID 17576809.
- **CYP as possible bioactivation route:** In young male rats, CYP inducers potentiated selected acute Deltamethrin neurobehavioral signs and CYP depletion removed selected signs; the authors proposed a reactive metabolite. This was neither PBO co-exposure nor a cognitive-function study. Source: Dayal et al. 2003, PMID 12504175.
- **Human PBO evidence is limited and mixed:** Rodent species/dose differences were reported, with rats requiring more than 100-fold the mouse dose for antipyrine-metabolism inhibition. A historical human study reported no detectable change in antipyrine metabolism after the tested PBO dose. A newer human microsome study shows CYP-dependent depletion of PBO itself but does not test PBO inhibition of human Deltamethrin turnover. Sources: Conney et al. 1972, PMID 5007655; WHO/JMPR 1992; Rivera-González et al. 2026 (online 2025), PMID 41062045.

Figure 6 shows the EPA rat age-specific CYP/CES data as rat Deltamethrin-alone metabolism only.

![Figure 6. EPA rat age-specific CYP and CES metabolism for Deltamethrin alone (MRID 49916405); mean ± source-reported SD, rat liver microsomes, not PBO or human.](experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.png)
Figure 6. EPA rat age-specific CYP and CES metabolism for Deltamethrin alone (MRID 49916405); mean ± source-reported SD, rat liver microsomes, not PBO or human.

### 5.5 EPA rat age-specific CYP/CES kinetics (MRID 49916405)

The EPA rat age data are Deltamethrin-alone rat liver-microsome records, not PBO or human results. Mean and source-reported SD values are reproduced from the processed source table.

#### Table 5. EPA rat age-specific CYP/CES kinetics (MRID 49916405)

| Age group | Enzyme component | CLint mean | Source-reported SD | Unit | Source page/record |
|---|---|---|---|---|---|
| PND15 | CYP+CES total | 67.29 | 15.73 | µl/min/mg protein | 22 (printed and PDF page); US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND21 | CYP+CES total | 225.55 | 77.68 | µl/min/mg protein | 22 (printed and PDF page); US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND90 | CYP+CES total | 503.26 | 109.75 | µl/min/mg protein | 22 (printed and PDF page); US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND15 | CYP | 59.96 | 12.94 | µl/min/mg protein | 22 (printed and PDF page); US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND21 | CYP | 185.30 | 66.19 | µl/min/mg protein | 22 (printed and PDF page); US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND90 | CYP | 438.92 | 90.58 | µl/min/mg protein | 22 (printed and PDF page); US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND15 | CES | 11.10 | 1.89 | µl/min/mg protein | 22 (printed and PDF page); US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND21 | CES | 43.10 | 11.86 | µl/min/mg protein | 22 (printed and PDF page); US EPA 2019 FQPA CAPHRA report; MRID 49916405 |
| PND90 | CES | 68.75 | 22.72 | µl/min/mg protein | 22 (printed and PDF page); US EPA 2019 FQPA CAPHRA report; MRID 49916405 |

## 6. Psychiatric and individual-difference evidence

This section reports only records actually available in the repository evidence set.

**Psychiatric outcomes:** Cognitive function is not a psychiatric diagnosis. No Deltamethrin+PBO psychiatric outcome comparison was found in the selected evidence. Animal sex-specific effects and general ClinPGx/dbSNP context do not establish compound-specific human genetic risk for this pair. Individual susceptibility (age, sex, genotype/metabolic phenotype) remains contextual and inadequately quantified for this pair.

**Individual differences and genetic context:** ClinPGx/dbSNP context was reviewed for relevance but no compound-specific human genetic risk conclusion could be supported from the available records. Where such context appears, the report states the absence of compound-specific human evidence plainly rather than implying a defined pharmacogenetic risk.

**Absent evidence:** The report explicitly notes missing evidence, including the absence of a verified direct human PBO inhibition of Deltamethrin turnover, the absence of a verified human co-exposure cognition outcome, and the absence of a CYP/SHH/SMO causal demonstration of AO402 in the available data.

## 7. Attempts, reproducibility, limitations, and calibrated conclusion

### 7.1 Principal attempts and corrections

Three consequential attempts, errors, and corrections are summarized here.

1. **Unstructured PDF table extraction and leading-zero correction.** An optional PDF audit of the local EPA pyrethroid FQPA/CAPHRA PDF and the older EPA Deltamethrin archive scan showed that Unstructured `partition_pdf(strategy="fast")` recovered the relevant numeric tokens but flattened table cells into separate fragments, losing reliable row/column association. It also produced a transcription defect where the CYP PND15 Km standard deviation appeared as `.0130` instead of the visually verified `0.0130`. The leading-zero value was preserved from the rendered original and the processed CSV was manually cross-checked. This is documented in `experiment/results/pdf_table_extraction_audit_2026-11-24.md`, and the complete experiment log and reproduction commands are referenced rather than listing many file paths.

2. **Corrected AID 2283108 handling.** An earlier derived common-node table incorrectly implied a Deltamethrin CYP2C9 result for AID 2283108. That superseded table was excluded, and the corrected AID audit records PBO's result and Deltamethrin as not returned/unavailable. The report does not count AID 2283108 as strict shared-node evidence.

3. **AID 2283113 target/SID ambiguity.** AID 2283113 was retained as ambiguous and excluded from strict shared CYP2C19 evidence because of the assay target-label/SID-call conflict. The paired comparison was limited to AIDs 2283107, 2284391, 2284394, and 2284395 subject to their assay-specific records.

Additional project-level corrections included figure label/overlap fixes, CTD species and chemical-identity caveats made visible on the shared-node panel, AOP KER labels moved out of node borders, and Solid/Dashed/No-edge display rules made explicit. A later build pipeline correction corrected several validator false positives, including PMID-identifier parsing, CTD table selection, caption vocabulary, and Markdown link parsing for DOIs with balanced parentheses. Genuine manuscript issues were also identified in prior drafts, including duplicate CYP comparison tables, a missing AO402 outcome comparison table, internal repository paths in References, and missing numbered references for some verified PMIDs. Those issues inform the current report's required content rules and are not treated as completed simply because a prior unit test passed.

### 7.2 Reproducibility

From the repository root, the comparison and figures can be regenerated from checked-in allowlisted data without network access:

- Network analysis: `experiment/scripts/analyze_ao402_networks.py`
- Mixture evidence and figures: `experiment/scripts/create_ao402_mixture_figure_set_v3.py` and `experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py`
- EPA rat age plot: `experiment/scripts/plot_epa_age_cyp_ces_metabolism.py` and `experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py`

Report generation and reproduction paths used for this report are:

- `experiment/scripts/create_ao402_mixture_figure_set_v3.py`
- `experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py`
- `experiment/scripts/plot_epa_age_cyp_ces_metabolism.py`
- `experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py`

The PDF table extraction audit path is `experiment/results/pdf_table_extraction_audit_2026-11-24.md`. These items are provided as a concise data-availability/reproducibility note, not as bibliography entries.

### 7.3 Limitations

Several limits bound the conclusion:

- Database target associations, pathway membership, electrophysiology, animal behavior, and human observational MDI findings are different evidence types and are not pooled.
- No Deltamethrin+PBO cognitive comparison was found in the selected audit; the 28-day rat study (PMID 23299193) did not measure cognition.
- The available PBO AO402 link is indirect: the human prenatal exposure study reports a developmental index association, did not measure Deltamethrin, and did not establish causality.
- The PBO SHH/SMO records do not measure cognition.
- CYP overlap does not create a verified path to AO402.
- Shared CYP, SHH, or SMO records are not directly connected to AO402 by the available evidence.
- EPA MRID 49916405 is rat Deltamethrin-alone liver-microsome age data with source-reported SD, not human, PBO, or AO402 evidence.

### 7.4 Calibrated conclusion

The repository records support a bounded comparison between Deltamethrin and PBO because they share CYP assay records, shared CTD gene symbols, and independently reported metabolism and outcome evidence. They do not demonstrate chemical-chemical interaction, a shared AO402 mechanism, or a human mixture-cognition effect.

The calibrated conclusion integrates three distinct records without pooling them across species, tissues, or endpoints: the mouse co-exposure metabolism observation (PMID 512227), the rat-versus-human CYP/CES differences (PMID 16855054), and the EPA rat Deltamethrin-alone age-specific CYP/CES means and SDs (MRID 49916405). Together these records do not establish an AO402 outcome or a human mixture-cognition effect.

The mixture CYP-mediated toxicokinetic hypothesis remains a testable hypothesis with observable predictions and clear missing measurements, not a proven mechanism. Proving or falsifying a human-relevant mixture-cognition effect would require matched human metabolic experiments and a matched co-exposure cognitive/developmental study, with a defined interaction model if synergy is to be claimed.

## References

1. Di Re J, Koff L, Avchalumov Y, Singh AK, Baumgartner TJ, Marosi M, et al. Environmental exposure to common pesticide induces synaptic deficit and social memory impairment driven by neurodevelopmental vulnerability of hippocampal parvalbumin interneurons. *Journal of Hazardous Materials*. 2025;485:136893. DOI: [10.1016/j.jhazmat.2024.136893](https://doi.org/10.1016/j.jhazmat.2024.136893). PMID: [39706027](https://pubmed.ncbi.nlm.nih.gov/39706027/).

2. Pitzer EM, Sugimoto C, Gudelsky GA, Huff Adams CL, Williams MT, Vorhees CV. Deltamethrin Exposure Daily From Postnatal Day 3-20 in Sprague-Dawley Rats Causes Long-term Cognitive and Behavioral Deficits. *Toxicological Sciences*. 2019;169(2):511-523. DOI: [10.1093/toxsci/kfz067](https://doi.org/10.1093/toxsci/kfz067). PMID: [30850843](https://pubmed.ncbi.nlm.nih.gov/30850843/).

3. Bothe SN, Lampert A. The insecticide deltamethrin enhances sodium channel slow inactivation of human Nav1.9, Nav1.8 and Nav1.7. *Toxicology and Applied Pharmacology*. 2021;428:115676. DOI: [10.1016/j.taap.2021.115676](https://doi.org/10.1016/j.taap.2021.115676). PMID: [34389319](https://pubmed.ncbi.nlm.nih.gov/34389319/).

4. US EPA. Comparative Toxicogenomics Database (CTD) chemical-gene interaction downloads. [https://ctdbase.org/downloads/](https://ctdbase.org/downloads/). Accessed 2026-12-05.

5. Horton MK, Rundle A, Camann DE, Barr DB, Rauh VA, Whyatt RM. Impact of prenatal exposure to piperonyl butoxide and permethrin on 36-month neurodevelopment. *Pediatrics*. 2011;127(3):e699-e706. DOI: [10.1542/peds.2010-0133](https://doi.org/10.1542/peds.2010-0133). PMID: [21300677](https://pubmed.ncbi.nlm.nih.gov/21300677/).

6. US National Library of Medicine. PubChem BioAssay records for Deltamethrin (CID 40585) and piperonyl butoxide (CID 5794). [https://pubchem.ncbi.nlm.nih.gov/](https://pubchem.ncbi.nlm.nih.gov/). Accessed 2026-12-05. Selected AID requests: AID 2283107, 2283108, 2283113, 2284391, 2284394, 2284395.

7. CTD. Chemical-gene interaction data for selected neurodevelopmental and metabolism records. [https://ctdbase.org/downloads/](https://ctdbase.org/downloads/). Accessed 2026-12-05.

8. AOP-Wiki. AOP442 and AOP489 event and Key Event Relationship records. [https://aopwiki.org/aops/442](https://aopwiki.org/aops/442); [https://aopwiki.org/aops/489](https://aopwiki.org/aops/489); [https://aopwiki.org/events/402](https://aopwiki.org/events/402). Accessed 2026-12-05.

9. Yavuz O, Aksoy A, Das YK, Gulbahar MY, Guvenc D, Atmaca E, Yarim FG, Cenesiz M. Subacute oral toxicity of combinations of selected synthetic pyrethroids, piperonyl butoxide, and tetramethrin in rats. *Toxicology and Industrial Health*. 2015;31(4):289-297. DOI: [10.1177/0748233712469651](https://doi.org/10.1177/0748233712469651). PMID: [23299193](https://pubmed.ncbi.nlm.nih.gov/23299193/).

10. Anand SS, Bruckner JV, Haines WT, Muralidhara S, Fisher JW, Padilla S. Characterization of deltamethrin metabolism by rat plasma and liver microsomes. *Toxicology and Applied Pharmacology*. 2006;212(2):156-166. DOI: [10.1016/j.taap.2005.07.021](https://doi.org/10.1016/j.taap.2005.07.021). PMID: [16169030](https://pubmed.ncbi.nlm.nih.gov/16169030/).

11. Dayal M, Parmar D, Dhawan A, Ali M, Dwivedi UN, Seth PK. Effect of pretreatment of cytochrome P450 (P450) modifiers on neurobehavioral toxicity induced by deltamethrin. *Food and Chemical Toxicology*. 2003;41(3):431-437. DOI: [10.1016/S0278-6915(02)00249-1](https://doi.org/10.1016/S0278-6915(02)00249-1). PMID: [12504175](https://pubmed.ncbi.nlm.nih.gov/12504175/).

12. Godin SJ, Crow JA, Scollon EJ, Hughes MF, DeVito MJ, Ross MK. Identification of rat and human cytochrome p450 isoforms and a rat serum esterase that metabolize the pyrethroid insecticides deltamethrin and esfenvalerate. *Drug Metabolism and Disposition*. 2007;35(9):1664-1671. DOI: [10.1124/dmd.107.015388](https://doi.org/10.1124/dmd.107.015388). PMID: [17576809](https://pubmed.ncbi.nlm.nih.gov/17576809/).

13. Godin SJ, Scollon EJ, Hughes MF, Potter PM, DeVito MJ, Ross MK. Species differences in the in vitro metabolism of deltamethrin and esfenvalerate: differential oxidative and hydrolytic metabolism by humans and rats. *Drug Metabolism and Disposition*. 2006;34(10):1764-1771. DOI: [10.1124/dmd.106.010058](https://doi.org/10.1124/dmd.106.010058). PMID: [16855054](https://pubmed.ncbi.nlm.nih.gov/16855054/).

14. Hedges L, Brown S, MacLeod AK, Vardy A, Doyle E, Song G, Moreau M, Yoon M, Osimitz TG, Lake BG. Metabolism of deltamethrin and cis- and trans-permethrin by human expressed cytochrome P450 and carboxylesterase enzymes. *Xenobiotica*. 2019;49(5):521-527. DOI: [10.1080/00498254.2018.1474283](https://doi.org/10.1080/00498254.2018.1474283). PMID: [29779438](https://pubmed.ncbi.nlm.nih.gov/29779438/).

15. Conney AH, Chang R, Levin WM, Garbut A, Munro-Faure AD, Peck AW, Bye A. Effects of piperonyl butoxide on drug metabolism in rodents and man. *Archives of Environmental Health*. 1972;24(2):97-106. DOI: [10.1080/00039896.1972.10666058](https://doi.org/10.1080/00039896.1972.10666058). PMID: [5007655](https://pubmed.ncbi.nlm.nih.gov/5007655/).

16. US EPA Office of Pesticide Programs. USEPA Office of Pesticide Programs’ Re-Evaluation of the FQPA Safety Factor for Pyrethroids: Updated Literature and CAPHRA Program Data Review. 2019. MRID 49916405. [https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf](https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf). Accessed 2026-12-05.

17. Ruzo LO, Engel JL, Casida JE. Decamethrin metabolites from oxidative, hydrolytic, and conjugative reactions in mice. *Journal of Agricultural and Food Chemistry*. 1979;27(4):725-731. DOI: [10.1021/jf60224a070](https://doi.org/10.1021/jf60224a070). PMID: [512227](https://pubmed.ncbi.nlm.nih.gov/512227/).

18. WHO/IPCS/UNEP/ILO. Deltamethrin (Environmental Health Criteria 97). 1990. [https://www.inchem.org/documents/ehc/ehc/ehc97.htm](https://www.inchem.org/documents/ehc/ehc/ehc97.htm). Accessed 2026-12-05.

19. US EPA Office of Pesticide Programs. Deltamethrin review archive, includes Ruzo et al. study document. EPA PC 097805. [https://www3.epa.gov/pesticides/chem_search/cleared_reviews/csr_PC-097805_8-Jul-83_001.pdf](https://www3.epa.gov/pesticides/chem_search/cleared_reviews/csr_PC-097805_8-Jul-83_001.pdf). Accessed 2026-12-05.

20. Rivera-González KS, Scarlett CO, Lipinski RJ. Metabolic stability and effects of microsomal enzymes on the activity of the sonic hedgehog pathway inhibitor piperonyl butoxide. *Toxicology in Vitro*. 2026;111:106156. DOI: [10.1016/j.tiv.2025.106156](https://doi.org/10.1016/j.tiv.2025.106156). PMID: [41062045](https://pubmed.ncbi.nlm.nih.gov/41062045/).

21. Wang J, Lu J, Mook RA Jr, Zhang M, Zhao S, Barak LS, et al. The insecticide synergist piperonyl butoxide inhibits hedgehog signaling: assessing chemical risks. *Toxicological Sciences*. 2012;128(2):517-523. DOI: [10.1093/toxsci/kfs165](https://doi.org/10.1093/toxsci/kfs165). PMID: [22552772](https://pubmed.ncbi.nlm.nih.gov/22552772/).

22. Everson JL, Sun MR, Fink DM, Heyne GW, Melberg CG, Nelson KF, et al. Developmental Toxicity Assessment of Piperonyl Butoxide Exposure Targeting Sonic Hedgehog Signaling and Forebrain and Face Morphogenesis in the Mouse: An in Vitro and in Vivo Study. *Environmental Health Perspectives*. 2019;127(10):107006. DOI: [10.1289/EHP5260](https://doi.org/10.1289/EHP5260). PMID: [31642701](https://pubmed.ncbi.nlm.nih.gov/31642701/).

23. US EPA. USEPA Office of Pesticide Programs’ Re-Evaluation of the FQPA Safety Factor for Pyrethroids: Updated Literature and CAPHRA Program Data Review (MRID 50600304). 2019. [https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf](https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf). Accessed 2026-12-05.

24. KEGG. Human pathway gene membership records for selected pathways. [https://www.kegg.jp/](https://www.kegg.jp/). Accessed 2026-12-05. KEGG links are used as gene-membership context and are not interpreted as chemical-induced pathway change.

25. US EPA Office of Pesticide Programs. Deltamethrin (PC Code 097805) archive: oxidative, hydrolytic and conjugative reactions in mouse metabolism. EPA PC 097805 archive synopsis; Ruzo et al. manuscript synopsis. [https://archive.epa.gov/pesticides/chemicalsearch/chemical/foia/web/pdf/097805/097805-001.pdf](https://archive.epa.gov/pesticides/chemicalsearch/chemical/foia/web/pdf/097805/097805-001.pdf). Accessed 2026-12-05.
