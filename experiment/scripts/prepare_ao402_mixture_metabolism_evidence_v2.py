#!/usr/bin/env python3
"""Create a versioned evidence table with independently checked metabolism contrasts."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24.csv"
OUT = ROOT / "data/processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv"
SOURCE_MANIFEST = ROOT / "data/processed/ao402_mixture_metabolism_source_manifest_2026-11-24.csv"
SOURCE_MANIFEST_OUT = ROOT / "data/processed/ao402_mixture_metabolism_source_manifest_2026-11-24_v2.csv"

with SOURCE.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
fields = list(rows[0])

# Restore symbols that were previously replaced with question marks in the CSV.
for row in rows:
    for key, value in row.items():
        row[key] = value.replace("?", "±") if key == "value" else value
    row["exposure_or_assay_conditions"] = row["exposure_or_assay_conditions"].replace("?M", "µM")
    row["unit"] = row["unit"].replace("?M", "µM")
    if row["evidence_id"] == "DLT-RAT-CYP-CES":
        row["value"] = ("CYP Vmax 2611.3±134.1; Km 74.9±5.9; "
                        "hepatic CES Vmax 1981.8±132.3; Km 172.5±22.5")
        row["unit"] = "Vmax nmol/h/g liver; Km µM"
    if row["evidence_id"] == "PBO-HUMAN-ANTIPYRINE":
        row["model_or_material"] = "Nine adult male volunteers (WHO/JMPR 1992 summary of Conney et al. 1972)"
        row["exposure_or_assay_conditions"] = "Single oral PBO dose 50 mg (about 0.71 mg/kg); antipyrine metabolism assessed"
        row["reported_result"] = "No detectable change in antipyrine metabolism after the tested PBO dose"
        row["pmid"] = "5007655"
        row["limitations"] = "Small historical human study (n=9 per WHO/JMPR); one probe drug and one dose. Does not exclude all CYP effects, chronic exposure, or Deltamethrin co-exposure effects."
    if row["evidence_id"] == "DLT-RAT-CYP-CES":
        row["source_record_id"] = "Anand et al. 2006 (Epub 2005); PMID 16169030"

rows.extend([
    {
        "evidence_id": "DLT-HUMAN-RAT-MICROSOME-DIFFERENCE",
        "compound_or_pair": "Deltamethrin",
        "relation": "Species-dependent oxidative versus hydrolytic metabolism",
        "species": "Homo sapiens; Rattus norvegicus",
        "model_or_material": "Human and rat liver microsomes; purified human and rat carboxylesterases",
        "exposure_or_assay_conditions": "In vitro parent-depletion assays with and without NADPH; exact concentrations and incubation details are in the primary article",
        "endpoint": "Intrinsic clearance and CES hydrolysis",
        "reported_result": "Rat liver microsomes eliminated Deltamethrin primarily through NADPH-dependent oxidation; human liver microsomes primarily through NADPH-independent hydrolysis. Human CLint per kg was estimated about twofold higher than rat. Human CES1 was more active toward Deltamethrin than tested rat CES hydrolases and human CES2.",
        "value": "approximately 2-fold human:rat CLint per kg",
        "unit": "relative estimate",
        "evidence_class": "direct in vitro comparative metabolism observation",
        "source_type": "peer-reviewed primary article",
        "source_record_id": "Godin et al. 2006; PMID 16855054",
        "doi": "10.1124/dmd.106.010058",
        "pmid": "16855054",
        "source_url": "https://pubmed.ncbi.nlm.nih.gov/16855054/",
        "access_date": "2026-11-24",
        "verification_status": "verified from PubMed abstract",
        "limitations": "Microsomal in vitro comparison; cannot be pooled with the separate rat kinetic experiment, Hedges abundance-scaled CYP fraction, or EPA MRID. Does not test PBO or AO402."
    },
    {
        "evidence_id": "MIX-MOUSE-INHIBITOR-RETENTION-ARCHIVE",
        "compound_or_pair": "Deltamethrin + metabolic inhibitors (PBO and organophosphate inhibitors tested)",
        "relation": "Inhibitor treatment reduced radiolabel excretion and was associated with elevated brain Deltamethrin-equivalent levels",
        "species": "Mus musculus",
        "model_or_material": "Radiolabelled decamethrin/deltamethrin metabolism study summarized in US EPA archive",
        "exposure_or_assay_conditions": "Mouse radiolabel study with oral and intraperitoneal dosing; archive does not provide inhibitor-specific dose or separate the reported brain value by inhibitor arm",
        "endpoint": "Urinary excretion and brain radiolabel concentration",
        "reported_result": "EPA archive synopsis states enzyme-inhibitor treatment decreased urinary excretion; brain levels reached about 0.5 ppm, described in the archive as associated with severe poisoning symptoms. The synopsis does not disaggregate this value to PBO alone.",
        "value": "approximately 0.5",
        "unit": "ppm brain Deltamethrin-equivalent/radiolabel (archive wording; inhibitor-specific attribution unresolved)",
        "evidence_class": "archival agency synopsis of animal co-treatment study; inhibitor-specific attribution unresolved",
        "source_type": "US EPA archival submission/review document",
        "source_record_id": "EPA PC 097805 archive, pp. 44-45; Ruzo et al. study manuscript summary",
        "doi": "10.1021/jf60224a070",
        "pmid": "512227",
        "source_url": "https://archive.epa.gov/pesticides/chemicalsearch/chemical/foia/web/pdf/097805/097805-001.pdf",
        "access_date": "2026-11-24",
        "verification_status": "verified against searchable official EPA archive text; original treatment-arm values not independently recoverable",
        "limitations": "Do not attribute 0.5 ppm specifically to PBO; not a cognition test, not a human result, and not formal mixture synergy."
    },
    {
        "evidence_id": "DLT-HUMAN-RAT-PLASMA-ESTERASE",
        "compound_or_pair": "Deltamethrin",
        "relation": "Species-specific serum/plasma esterase metabolism",
        "species": "Rattus norvegicus; Homo sapiens",
        "model_or_material": "Rat and human serum; purified rat serum carboxylesterase and human serum esterases",
        "exposure_or_assay_conditions": "In vitro parent depletion; exact concentrations and incubation details are in the primary article",
        "endpoint": "Deltamethrin hydrolysis / parent disappearance in serum",
        "reported_result": "Rat serum and purified rat serum carboxylesterase metabolized Deltamethrin effectively; human serum and tested purified human serum esterases (acetylcholinesterase and butyrylcholinesterase) did not. This is a blood/serum result and must not be conflated with human liver CES1/2 activity.",
        "value": "not reported in abstract",
        "unit": "not reported",
        "evidence_class": "direct in vitro comparative metabolism observation",
        "source_type": "peer-reviewed primary article",
        "source_record_id": "Godin et al. 2007; PMID 17576809",
        "doi": "10.1124/dmd.107.015388",
        "pmid": "17576809",
        "source_url": "https://pubmed.ncbi.nlm.nih.gov/17576809/",
        "access_date": "2026-11-24",
        "verification_status": "verified from PubMed abstract",
        "limitations": "Serum/plasma and liver are different biological compartments; no PBO or cognitive outcome was tested."
    }
])

with OUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

with SOURCE_MANIFEST.open(encoding="utf-8-sig", newline="") as f:
    sources = list(csv.DictReader(f))
source_fields = list(sources[0])
for source in sources:
    if source["source_record_id"] == "PMID:16169030":
        source["authors_or_agency"] = "Anand SS; Bruckner JV; Haines WT; Muralidhara S; Fisher JW; Padilla S"
        source["year"] = "2006 (Epub 2005)"
        source["verification_note"] = "PubMed confirms Toxicol Appl Pharmacol. 2006 Apr 15;212(2):156-166; DOI 10.1016/j.taap.2005.07.021; PMID 16169030."
sources.append({
    "source_record_id": "PMID:16855054",
    "title_or_dataset": "Species differences in the in vitro metabolism of deltamethrin and esfenvalerate: differential oxidative and hydrolytic metabolism by humans and rats",
    "authors_or_agency": "Godin SJ; Scollon EJ; Hughes MF; Potter PM; DeVito MJ; Ross MK",
    "year": "2006",
    "source_url": "https://pubmed.ncbi.nlm.nih.gov/16855054/",
    "local_raw_path": "PubMed record; abstract verified; publisher full text not downloaded",
    "raw_type": "PubMed bibliographic record and abstract",
    "scope_used": "Rat NADPH-dependent CYP oxidation vs human NADPH-independent CES hydrolysis; comparative intrinsic clearance and CES1 activity",
    "access_date": "2026-11-24",
    "verification_note": "PubMed confirms Drug Metab Dispos. 2006 Oct;34(10):1764-71; DOI 10.1124/dmd.106.010058; PMID 16855054. Abstract-level verification."
})
sources.append({
    "source_record_id": "EPA archive PC 097805; Ruzo et al. manuscript synopsis",
    "title_or_dataset": "US EPA Deltamethrin (PC Code 097805) archive: oxidative, hydrolytic and conjugative reactions in mouse metabolism",
    "authors_or_agency": "US EPA Office of Pesticide Programs archive; Ruzo LO, Engel JL, Casida JE manuscript synopsis",
    "year": "1983 archive (manuscript prepared 1978; journal article 1979)",
    "source_url": "https://archive.epa.gov/pesticides/chemicalsearch/chemical/foia/web/pdf/097805/097805-001.pdf",
    "local_raw_path": "data/raw/source_snapshots_2026-11-24/mixture_metabolism/US_EPA_Deltamethrin_Ruzo_archive_PC097805.pdf",
    "raw_type": "Official EPA archival PDF / historical study summary",
    "scope_used": "Radiolabelled mouse metabolism; inhibitor-associated urinary excretion and brain radiolabel summary; PBO and other inhibitors tested",
    "access_date": "2026-11-24",
    "verification_note": "Searchable official EPA archive synopsis reports inhibitor-associated decreased urinary excretion and brain Deltamethrin-equivalent level around 0.5 ppm, but does not disaggregate that concentration to PBO alone."
})
sources.append({
    "source_record_id": "WHO/JMPR 1992; Conney et al. PMID 5007655",
    "title_or_dataset": "Piperonyl butoxide: Pesticide residues in food—1992 evaluations, Part II Toxicology",
    "authors_or_agency": "Joint FAO/WHO Meeting on Pesticide Residues",
    "year": "1992",
    "source_url": "https://inchem.org/documents/jmpr/jmpmono/v92pr15.htm",
    "local_raw_path": "Official WHO/JMPR web record; source page not downloaded locally",
    "raw_type": "Official assessment HTML page",
    "scope_used": "Verifies nine men in the historical PBO antipyrine observation and summarizes species-specific PBO enzyme effects",
    "access_date": "2026-11-24",
    "verification_note": "WHO/JMPR page lines 112-114 states nine men and 50 mg (0.71 mg/kg); primary 1972 paper DOI 10.1080/00039896.1972.10666058."
})
with SOURCE_MANIFEST_OUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=source_fields)
    writer.writeheader()
    writer.writerows(sources)

print(f"Wrote {len(rows)} evidence rows and {len(sources)} provenance records")
