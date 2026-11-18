"""Write an auditable seed dataset of source-verified public records.

The seed rows below were transcribed from the cited database/paper records
listed in source_url. This script does not make network requests and does not
claim a comprehensive API harvest. Missing assay fields remain explicit.
"""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
TODAY = date.today().isoformat()

FIELDS = [
    "record_id", "substance_name", "substance_role", "database_source",
    "database_record_id", "database_version", "access_date", "species",
    "taxon_id", "experimental_model", "biological_material", "assay_name",
    "assay_id", "assay_type", "target_name", "treatment_condition",
    "combination_status", "concentration_value", "concentration_unit",
    "exposure_duration", "measurement_endpoint", "result_value", "result_unit",
    "relation_operator", "response_direction", "evidence_type", "doi",
    "pmid", "citation", "source_url", "data_location", "quality_control", "notes",
]

ROWS = [
    dict(record_id="PC-DLT", substance_name="deltamethrin", substance_role="test_compound", database_source="PubChem", database_record_id="CID:40585", database_version="NR", species="NA", experimental_model="chemical record", assay_name="chemical identity", target_name="NA", treatment_condition="NA", combination_status="NA", measurement_endpoint="molecular formula; molecular weight", result_value="C22H19Br2NO3; 505.2", result_unit="g/mol (molecular weight)", evidence_type="database_curated", doi="NA", citation="PubChem Compound Summary: Deltamethrin", source_url="https://pubchem.ncbi.nlm.nih.gov/compound/40585", notes="Identity record only; not an experimental assay."),
    dict(record_id="PC-PBO", substance_name="piperonyl butoxide", substance_role="test_compound", database_source="PubChem", database_record_id="CID:5794", database_version="NR", species="NA", experimental_model="chemical record", assay_name="chemical identity", target_name="NA", treatment_condition="NA", combination_status="NA", measurement_endpoint="molecular formula; molecular weight", result_value="C19H30O5; 338.4", result_unit="g/mol (molecular weight)", evidence_type="database_curated", doi="NA", citation="PubChem Compound Summary: Piperonyl Butoxide", source_url="https://pubchem.ncbi.nlm.nih.gov/compound/5794", notes="Identity record only; not an experimental assay."),
    dict(record_id="PM-DLT-NAV-HUMAN", substance_name="deltamethrin", substance_role="test_compound", database_source="PubMed", database_record_id="PMID:34389319", species="Homo sapiens", taxon_id="9606", experimental_model="HEK293T and ND7/23 cells heterologously expressing human Nav1.7, Nav1.8, or Nav1.9_C4", biological_material="whole-cell patch-clamp", assay_name="voltage-gated sodium current electrophysiology", assay_type="functional electrophysiology", target_name="SCN9A/Nav1.7; SCN10A/Nav1.8; SCN11A/Nav1.9", treatment_condition="deltamethrin exposure; detailed concentrations not available in PubMed abstract", combination_status="single", measurement_endpoint="persistent and tail currents; slow inactivation", result_value="increased persistent and tail currents; enhanced slow inactivation", result_unit="qualitative", response_direction="increased currents and slow inactivation", evidence_type="direct_experiment", doi="10.1016/j.taap.2021.115676", pmid="34389319", citation="Bothe SN, Lampert A. Toxicol Appl Pharmacol. 2021;428:115676.", source_url="https://pubmed.ncbi.nlm.nih.gov/34389319/", notes="Human channel isoforms in engineered cells; not an intact-human exposure study. Concentration absent from abstract."),
    dict(record_id="PM-DLT-GH3", substance_name="deltamethrin", substance_role="test_compound", database_source="PubMed / IJMS", database_record_id="DOI:10.3390/ijms232314733", species="Rattus norvegicus (cell line origin as described by source)", taxon_id="10116", experimental_model="GH3 pituitary tumor cells", biological_material="voltage-gated sodium current", assay_name="whole-cell sodium current recording", assay_type="functional electrophysiology", target_name="VGSC/Nav current", treatment_condition="dose-dependent cell exposure", combination_status="single", concentration_value="EC50 11.2 (I_Na(T)); 2.5 (I_Na(L))", concentration_unit="µM", measurement_endpoint="stimulation of transient and late sodium current", result_value="11.2; 2.5", result_unit="µM (EC50)", response_direction="increased peak and sustained currents", evidence_type="direct_experiment", doi="10.3390/ijms232314733", citation="Lin MH et al. Int J Mol Sci. 2022;23(23):14733.", source_url="https://www.mdpi.com/1422-0067/23/23/14733", notes="In vitro rat-derived cell model; not human toxicity evidence."),
    dict(record_id="PM-DLT-DROSOPHILA", substance_name="deltamethrin", substance_role="test_compound", database_source="PubMed", database_record_id="PMID:10694259", species="Drosophila melanogaster", taxon_id="7227", experimental_model="heterologously expressed Drosophila para sodium channels", biological_material="channel electrophysiology", assay_name="channel modification by deltamethrin", assay_type="functional electrophysiology", target_name="para/VGSC", treatment_condition="channel activation/depolarization protocols", combination_status="single", concentration_value="<10", concentration_unit="nM", measurement_endpoint="wild-type channel modification", result_value="modified at <10 nM; kdr mutations reduced potency/efficacy", result_unit="qualitative; nM threshold", response_direction="channel modification", evidence_type="direct_experiment", doi="10.1085/jgp.115.3.305", pmid="10694259", citation="Usherwood PNR et al. J Gen Physiol. 2000;115(3):305.", source_url="https://pubmed.ncbi.nlm.nih.gov/10694259/", notes="Insect channel evidence; must not be presented as direct human neurotoxicity evidence."),
    dict(record_id="PM-PBO-CYP", substance_name="piperonyl butoxide", substance_role="test_compound", database_source="PubMed", database_record_id="PMID:4405369", species="Mus musculus; Rattus norvegicus; Oryctolagus cuniculus (MeSH indexing)", experimental_model="liver / in vitro techniques (MeSH indexing); exact model details require full text", assay_name="hepatic oxidative xenobiotic metabolism inhibition", assay_type="enzyme/metabolism", target_name="cytochrome P450 enzyme system", treatment_condition="details not available in indexed abstract", combination_status="single", measurement_endpoint="oxidative xenobiotic metabolism", result_value="inhibition (indexed title/MeSH)", result_unit="qualitative", evidence_type="direct_experiment", doi="10.1016/0006-2952(72)90093-7", pmid="4405369", citation="Franklin MR. Biochem Pharmacol. 1972;21(24):3287-3299.", source_url="https://pubmed.ncbi.nlm.nih.gov/4405369/", notes="CYP-family-level record; quantitative potency, specific isoform and assay conditions require full text."),
    dict(record_id="PM-COMB-ANOPHELES", substance_name="deltamethrin + piperonyl butoxide", substance_role="co_treatment", database_source="PubMed", database_record_id="PMID:29367924", species="Anopheles stephensi", taxon_id="30069", experimental_model="field strain mosquitoes; semi-field residual spraying surfaces", assay_name="WHO bioassay mortality after residual spraying", assay_type="organismal insecticide efficacy", target_name="NA", treatment_condition="multiple formulated deltamethrin/PBO concentrations; follow-up up to 120 days; exact formulation doses in full text", combination_status="combination", measurement_endpoint="mosquito mortality", result_value="combination treatments retained higher mortality than deltamethrin alone at day 120; abstract reports concentration differences", result_unit="percent mortality (exact values not in retrieved abstract)", evidence_type="direct_experiment", doi="10.1186/s40249-018-0382-y", pmid="29367924", citation="Dawoodian et al. Infect Dis Poverty. 2018.", source_url="https://pubmed.ncbi.nlm.nih.gov/29367924/", notes="Insect vector-control efficacy endpoint; does not establish mammalian or human neurotoxicity or a general toxicological synergy."),
    dict(record_id="PM-COMB-CULEX", substance_name="deltamethrin + piperonyl butoxide", substance_role="co_treatment", database_source="PubMed", database_record_id="PMID:18442073", species="Aedes aegypti; Anopheles culicifacies; Anopheles stephensi; Anopheles vagus; Culex quinquefasciatus; Culex tritaeniorhynchus", experimental_model="field-collected mosquito larvae", assay_name="LC50-based insecticide susceptibility and synergist ratio", assay_type="organismal insecticide efficacy", target_name="NA", treatment_condition="deltamethrin:PBO stock solutions mixed 1:6", combination_status="combination", measurement_endpoint="LC50, synergistic ratio, tolerance suppression", result_value="study reports PBO efficacy as synergist across tested mosquito species; exact per-species numeric values not in retrieved abstract", result_unit="LC50 units/ratio not retrieved", evidence_type="direct_experiment", doi="10.1002/tox.20386", pmid="18442073", citation="J Appl Toxicol. 2008.", source_url="https://pubmed.ncbi.nlm.nih.gov/18442073/", notes="Insect resistance/efficacy evidence, not human neurotoxicity. Retrieve full text/table for numeric values."),
]

def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        for i, row in enumerate(rows, 1):
            out = {key: "NR" for key in FIELDS}
            out.update(row)
            out["access_date"] = TODAY
            out["database_version"] = row.get("database_version", "NR")
            writer.writerow(out)

def main() -> None:
    write_csv(RAW / "public_evidence_seed.csv", ROWS)
    # Curated copy retains all evidence fields; unverified synergy and predictions are not inferred.
    write_csv(PROCESSED / "public_evidence_curated.csv", ROWS)
    ids = [
        {"substance_name":"deltamethrin","cas_rn":"52918-63-5","pubchem_cid":"40585","epa_dsstox_dtxsid":"Not collected","chembl_id":"Not collected","notes":"Confirm structure/isomer identity before cross-database joins."},
        {"substance_name":"piperonyl butoxide","cas_rn":"51-03-6","pubchem_cid":"5794","epa_dsstox_dtxsid":"Not collected","chembl_id":"Not collected","notes":"Confirm substance vs formulation records before joins."},
        {"substance_name":"human VGSC alpha subunits","cas_rn":"NA","pubchem_cid":"NA","epa_dsstox_dtxsid":"NA","chembl_id":"Not collected","gene_ids":"SCN1A=6323; SCN2A=6326; SCN3A=6328; SCN8A=6334; SCN9A=6335; SCN10A=6336; SCN11A=11280","notes":"NCBI Gene IDs; included as identifiers, not evidence of compound association."},
        {"substance_name":"Drosophila para VGSC","cas_rn":"NA","pubchem_cid":"NA","epa_dsstox_dtxsid":"NA","chembl_id":"Not collected","gene_ids":"para=40856 (verify current NCBI Gene record before automated merge)","notes":"Insect target; taxon ID 7227."},
        {"substance_name":"human CYP family","cas_rn":"NA","pubchem_cid":"NA","epa_dsstox_dtxsid":"NA","chembl_id":"Not collected","gene_ids":"CYP3A4=1576; CYP2C9=1559; CYP2C19=1557; CYP1A2=1544","notes":"Candidate cross-reference identifiers only; PBO isoform-specific interaction not asserted by this mapping."},
    ]
    id_fields = sorted({k for row in ids for k in row})
    with (PROCESSED / "identifier_crosswalk.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=id_fields)
        w.writeheader(); w.writerows(ids)

if __name__ == "__main__":
    main()
