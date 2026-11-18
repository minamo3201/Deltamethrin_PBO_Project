"""Rebuild supplemental, source-specific CSVs from verified public records.

This is a bounded transcription/curation pipeline, not a comprehensive API
client. It leaves the original seed CSVs and identifier_crosswalk.csv intact.
Records are only included where the cited source displayed the stated data.
"""
from __future__ import annotations
import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW, OUT = ROOT / "data/raw", ROOT / "data/processed"
TODAY = date.today().isoformat()

def save(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            x = {k: "NR" for k in keys}; x.update(r); x.setdefault("access_date", TODAY); w.writerow(x)

CTD = [
 {"db":"CTD via PubChem Gene Target","compound":"deltamethrin","chemical_id":"CTD:C017180; PubChem CID:40585","gene":"CD244A","gene_id":"NCBI Gene:18106","species":"Mus musculus","model":"liver gene-expression evidence; exact model not exposed on gene summary","interaction":"increased expression of CD244A mRNA","measurement":"qualitative curated interaction","unit":"NA","evidence":"curated chemical-gene interaction; PMID:37019170","url":"https://pubchem.ncbi.nlm.nih.gov/gene/18106","notes":"Secondary mirror of CTD record; not a direct VGSC interaction."},
 {"db":"CTD via PubChem Gene Target","compound":"piperonyl butoxide","chemical_id":"CTD chemical accession not resolved; PubChem CID:5794","gene":"BPIFB4","gene_id":"NCBI Gene:149954","species":"Homo sapiens","model":"co-treatment with diethylnitrosamine; exact tissue/model to verify in cited paper","interaction":"affects BPIFB4 gene methylation","measurement":"qualitative curated interaction","unit":"NA","evidence":"curated co-treatment chemical-gene record; PMID:23968726; DOI:10.1016/j.toxlet.2013.08.006","url":"https://pubchem.ncbi.nlm.nih.gov/gene/149954","notes":"Co-treatment with diethylnitrosamine; not an isolated PBO effect nor CYP inhibition assay."},
 {"db":"CTD via PubChem Gene Target","compound":"piperonyl butoxide","chemical_id":"CTD chemical accession not resolved; PubChem CID:5794","gene":"ZFP526","gene_id":"NCBI Gene:210172","species":"Mus musculus","model":"liver DNA methylation screen in two-stage hepatocarcinogenesis model (PMID:23968726)","interaction":"affects ZFP526 gene methylation","measurement":"qualitative curated interaction","unit":"NA","evidence":"curated co-treatment chemical-gene record; PMID:23968726; DOI:10.1016/j.toxlet.2013.08.006","url":"https://pubchem.ncbi.nlm.nih.gov/gene/210172","notes":"PBO plus diethylnitrosamine co-treatment. Underlying CTD chemical accession not verified."},
]

CHEMBL = [
 {"compound":"deltamethrin","cas":"52918-63-5","pubchem_cid":"40585","chembl_id":"CHEMBL1593566","record_type":"compound cross-reference","assay_or_activity":"Not found in verified search","target":"Not found","species":"NA","model":"NA","endpoint":"IC50/EC50 bioactivity not verified","value":"Not found","unit":"NA","evidence":"identifier only; no experimental assay value collected","url":"https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1593566"},
 {"compound":"piperonyl butoxide","cas":"51-03-6","pubchem_cid":"5794","chembl_id":"CHEMBL1201131","record_type":"compound cross-reference","assay_or_activity":"Not found in verified search","target":"Not found","species":"NA","model":"NA","endpoint":"IC50/EC50 bioactivity not verified","value":"Not found","unit":"NA","evidence":"identifier only; no experimental assay value collected","url":"https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL1201131"},
]

TOXCAST = [
 {"compound":"deltamethrin","dtxsid":"DTXSID8020381","assay":"ATG_PXR_TRANS","target":"NR1I2/PXR transcriptional activation","value":"0.16","unit":"µM AC50","species":"Homo sapiens assay construct; assay description not checked","model":"Attagene transcriptional reporter; detailed model NR","database_id":"T3D1035; ToxCast assay endpoint ATG_PXR_TRANS","evidence":"reported assay activity in T3DB sourced to ToxCast 2013; secondary presentation, not raw EPA release row","doi":"10.1021/tx400021f","url":"https://www.t3db.ca/toxins/T3D1035","notes":"Not a neurotoxicity endpoint; concentration-response hit is not itself an adverse outcome."},
 {"compound":"deltamethrin","dtxsid":"DTXSID8020381","assay":"ATG_RARa_TRANS","target":"RARA","value":"0.94","unit":"µM AC50","species":"Homo sapiens assay construct; assay description not checked","model":"Attagene transcriptional reporter; detailed model NR","database_id":"T3D1035; ToxCast assay endpoint ATG_RARa_TRANS","evidence":"reported assay activity in T3DB sourced to ToxCast 2013; secondary presentation, not raw EPA release row","doi":"10.1021/tx400021f","url":"https://www.t3db.ca/toxins/T3D1035","notes":"Not a VGSC assay; AC50 is not IC50."},
 {"compound":"piperonyl butoxide","dtxsid":"DTXSID1021166","assay":"NVS_ADME_hCYP2J2","target":"CYP2J2/P51589","value":"0.08","unit":"µM AC50","species":"Homo sapiens","model":"Novascreen human CYP2J2 ADME assay; detailed system NR","database_id":"T3D4524; ToxCast assay endpoint NVS_ADME_hCYP2J2","evidence":"reported assay activity in T3DB sourced to ToxCast 2013; secondary presentation, not raw EPA release row","doi":"10.1021/tx400021f","url":"https://www.t3db.ca/toxins/T3D4524","notes":"T3DB lists two values (0.08 and 0.04 µM) for this endpoint; retained as separate records. Does not establish broad CYP class potency or in vivo effect."},
 {"compound":"piperonyl butoxide","dtxsid":"DTXSID1021166","assay":"NVS_ADME_hCYP2J2","target":"CYP2J2/P51589","value":"0.04","unit":"µM AC50","species":"Homo sapiens","model":"Novascreen human CYP2J2 ADME assay; detailed system NR","database_id":"T3D4524; ToxCast assay endpoint NVS_ADME_hCYP2J2","evidence":"reported assay activity in T3DB sourced to ToxCast 2013; secondary presentation, not raw EPA release row","doi":"10.1021/tx400021f","url":"https://www.t3db.ca/toxins/T3D4524","notes":"Separate listed activity value; check raw v4.3 record and replicate/curve metadata before analysis."},
 {"compound":"piperonyl butoxide","dtxsid":"DTXSID1021166","assay":"CLZD_SULT2A1_6","target":"SULT2A1 (not CYP)","value":"9.84","unit":"µM AC50","species":"human assay target; exact species/model NR","model":"CellzDirect assay; detailed model NR","database_id":"T3D4524; endpoint CLZD_SULT2A1_6","evidence":"reported assay activity in T3DB sourced to ToxCast 2013; secondary presentation","doi":"10.1021/tx400021f","url":"https://www.t3db.ca/toxins/T3D4524","notes":"Non-CYP enzyme endpoint; retain separately from CYP findings."},
]

UNIPROT = [
 {"gene":"SCN9A","uniprot":"Q15858","name":"Sodium channel protein type 9 subunit alpha (Nav1.7)","species":"Homo sapiens","taxon_id":"9606","function":"Pore-forming voltage-gated Na+ channel alpha subunit; mediates depolarizing phase of action potentials","experimental_evidence":"protein existence at protein level; curated functional annotation","compound_effect_evidence":"None in this UniProt record","url":"https://www.uniprot.org/uniprotkb/Q15858/entry"},
 {"gene":"SCN5A","uniprot":"Q14524","name":"Sodium channel protein type 5 subunit alpha (Nav1.5)","species":"Homo sapiens","taxon_id":"9606","function":"Pore-forming voltage-gated Na+ channel; predominantly cardiac expression","experimental_evidence":"protein existence at protein level; curated functional annotation","compound_effect_evidence":"None in this UniProt record","url":"https://www.uniprot.org/uniprot/q14524"},
 {"gene":"CYP3A4","uniprot":"P08684","name":"Cytochrome P450 3A4","species":"Homo sapiens","taxon_id":"9606","function":"Heme-dependent monooxygenase; oxidative metabolism of xenobiotics and endogenous substrates","experimental_evidence":"reviewed Swiss-Prot; protein-level evidence; curated catalytic activity","compound_effect_evidence":"UniProt function is not evidence that PBO inhibits this protein","url":"https://www.uniprot.org/uniprot/p08684"},
 {"gene":"CYP2J2","uniprot":"P51589","name":"Cytochrome P450 2J2","species":"Homo sapiens","taxon_id":"9606","function":"Monooxygenase; metabolizes arachidonic acid to epoxyeicosatrienoic acids","experimental_evidence":"curated protein functional annotation","compound_effect_evidence":"Separate ToxCast/T3DB CYP2J2 assay record exists; UniProt itself gives no PBO activity value","url":"https://www.uniprot.org/uniprotkb/P51589/entry"},
]

REACTOME = [
 {"stable_id":"R-HSA-983712","pathway":"Ion channel transport","species":"Homo sapiens","entity":"general ion channels","relevance":"broad pathway context for VGSC ion flux; not a deltamethrin interaction record","evidence":"curated pathway","value":"NA","unit":"NA","url":"https://reactome.org/content/detail/R-HSA-983712"},
 {"stable_id":"R-HSA-211981","pathway":"Xenobiotics","species":"Homo sapiens","entity":"xenobiotic metabolism including microsomal CYPs","relevance":"general xenobiotic metabolism context; no PBO-specific event established here","evidence":"curated pathway","value":"NA","unit":"NA","url":"https://reactome.org/content/detail/R-HSA-211981"},
 {"stable_id":"R-HSA-52639","pathway":"CYP3A4 at endoplasmic reticulum membrane","species":"Homo sapiens","entity":"CYP3A4; pathway event includes CYP3A4 inhibitors","relevance":"CYP metabolism pathway context; does not imply PBO is a curated inhibitor participant","evidence":"curated pathway","value":"NA","unit":"NA","url":"https://www.reactome.org/content/detail/R-HSA-52639"},
 {"stable_id":"Interactor:P08684","pathway":"CYP3A4 interactor page","species":"Homo sapiens","entity":"UniProt P08684 / CYP3A4","relevance":"cross-reference only","evidence":"curated interactor mapping","value":"NA","unit":"NA","url":"https://reactome.org/content/detail/interactor/P08684"},
]

STATUS = [
 {"database":"CTD","verified_records":3,"missing":"chemical-disease results not extracted; full CTD chemical-specific table and CTD PBO accession not resolved","analysis":"qualitative gene-expression/methylation links only; do not infer direct protein binding or disease causality"},
 {"database":"ChEMBL","verified_records":2,"missing":"compound IDs only; no CYP/VGSC assay IC50/EC50 values verified","analysis":"not ready for potency analysis"},
 {"database":"UniProt","verified_records":4,"missing":"other relevant VGSC/CYP isoforms not exhaustively collected","analysis":"identifier/function context only; not compound-effect evidence"},
 {"database":"Reactome","verified_records":4,"missing":"specific deltamethrin and PBO pathway membership not verified; organism-specific reaction detail absent","analysis":"contextual pathway mapping only"},
 {"database":"EPA ToxCast via T3DB secondary source","verified_records":5,"missing":"raw invitrodb v4.3 chemical-assay rows and curve metadata not retrieved; only published historical endpoint summaries","analysis":"limited AC50 description; confirm against official raw release before pooling"},
]

def main() -> None:
    for folder, prefix, rows in [(RAW,"ctd",CTD),(RAW,"chembl",CHEMBL),(RAW,"toxcast",TOXCAST),(RAW,"uniprot",UNIPROT),(RAW,"reactome",REACTOME)]:
        save(folder / f"{prefix}_expanded.csv", rows)
    for prefix, rows in [("ctd",CTD),("chembl",CHEMBL),("toxcast",TOXCAST),("uniprot",UNIPROT),("reactome",REACTOME)]:
        save(OUT / f"{prefix}_expanded.csv", rows)
    save(OUT / "collection_status_expanded.csv", STATUS)
    # New file links expansions to the existing identifiers without overwriting it.
    crosswalk = [
      {"entity":"deltamethrin","CAS":"52918-63-5","PubChem_CID":"40585","CTD_chemical_accession":"C017180","DSSTox_DTXSID":"DTXSID8020381","ChEMBL_ID":"CHEMBL1593566","gene_or_protein_IDs":"SCN9A=NCBI Gene 6335/UniProt Q15858; CYP3A4=NCBI Gene 1576/UniProt P08684","notes":"IDs do not imply target interaction; confirm exact stereochemical mapping."},
      {"entity":"piperonyl butoxide","CAS":"51-03-6","PubChem_CID":"5794","CTD_chemical_accession":"Not resolved","DSSTox_DTXSID":"DTXSID1021166","ChEMBL_ID":"CHEMBL1201131","gene_or_protein_IDs":"CYP2J2=NCBI Gene 1573/UniProt P51589; CYP3A4=NCBI Gene 1576/UniProt P08684","notes":"CYP2J2 assay measured activity found in secondary ToxCast-derived source; CYP3A4 protein mapping is contextual only."},
    ]
    save(OUT / "identifier_crosswalk_expanded.csv", crosswalk)

if __name__ == "__main__": main()
