#!/usr/bin/env python3
"""Build a provenance-linked evidence brief for Solar Pro 4 from allowlisted files.

This script only formats existing records. It does not collect evidence, infer
causal links, resolve missing values, or write a report manuscript.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Iterable


INPUTS = [
    "data/processed/public_evidence_curated.csv",
    "data/processed/ao402_evidence_edges_2026-11-23.csv",
    "data/processed/ao402_cyp_aop_directness_audit_2026-11-23.csv",
    "data/processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv",
    "data/processed/ao402_mixture_metabolism_source_manifest_2026-11-24_v3.csv",
    "data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv",
    "data/processed/epa_deltamethrin_metabolism_mrid_summaries_2026-11-24.csv",
    "data/processed/ao402_pubchem_assay_results_2026-11-23.csv",
    "data/processed/ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv",
    "data/processed/ao402_ctd_neuro_metabolism_records_2026-11-23.csv",
    "data/processed/ao402_ctd_pmid_resolution_audit_2026-11-23.csv",
    "experiment/results/ao402_ctd_gene_comparison_2026-11-23.csv",
    "data/processed/aopwiki_ao402_nodes_2026-11-23.csv",
    "data/processed/aopwiki_ao442_aop489_ker_2026-11-23.csv",
    "data/processed/kegg_pathway_genes_rest_2026-11-19.csv",
    "experiment/results/ao402_pathway_overlap_2026-11-23.csv",
    "experiment/results/ao402_mixture_network_edge_ledger_2026-11-24.csv",
    "experiment/results/ao402_network_edge_ledger_2026-11-23.csv",
    "experiment/results/ao402_reference_verification_2026-11-24.md",
    "experiment/results/pdf_table_extraction_audit_2026-11-24.md",
]
FIGURES = [
    "experiment/figures/ao402_common_biological_associations_v3.png",
    "experiment/figures/ao402_shared_candidate_evidence_matrix_v3.png",
    "experiment/figures/ao402_outcome_evidence_map_v3.png",
    "experiment/figures/ao402_aop442_aop489_structure_v3.png",
    "experiment/figures/ao402_mixture_cyp_ao402_hypothesis_v1.png",
    "experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.png",
]
OUTPUT = "experiment/results/ao402_report_evidence_brief.md"
MANIFEST = "data/submission_manifest_2026-11-23.csv"
PAIRED_CYP_AIDS = {"2283107", "2284391", "2284394", "2284395"}
OUTCOME_PMIDS = {"39706027", "21300677"}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def cell(value: object) -> str:
    text = "" if value is None else str(value).strip()
    if not text:
        return "Not reported in source row"
    if text.upper() in {"NR", "NA", "N/A", "NOT REPORTED"}:
        return f"{text} (source value)"
    return text.replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def table(headers: list[str], rows: Iterable[Iterable[object]]) -> list[str]:
    output = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for row in rows:
        output.append("| " + " | ".join(cell(value) for value in row) + " |")
    return output


def require_columns(rows: list[dict[str, str]], path: str, required: set[str]) -> None:
    available = set(rows[0]) if rows else set()
    missing = sorted(required - available)
    if missing:
        raise ValueError(f"Input schema mismatch in {path}: missing columns {missing}")


def load_inputs(root: Path) -> tuple[dict[str, list[dict[str, str]]], dict[str, str]]:
    manifest_path = root / MANIFEST
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Required GitHub submission manifest is missing: {MANIFEST}")
    manifest = {row["path"]: row for row in read_csv(manifest_path)}
    tables: dict[str, list[dict[str, str]]] = {}
    hashes: dict[str, str] = {}
    for relative in INPUTS:
        path = root / relative
        if not path.is_file():
            raise FileNotFoundError(f"Required evidence input is missing: {relative}")
        status = manifest.get(relative, {}).get("github_status", "").casefold()
        if status != "include":
            raise ValueError(f"Evidence input is not GitHub-included in the manifest: {relative} ({status or 'not listed'})")
        tables[relative] = read_csv(path) if path.suffix.casefold() == ".csv" else []
        hashes[relative] = sha256(path)
    for relative in FIGURES:
        path = root / relative
        if not path.is_file():
            raise FileNotFoundError(f"Required report figure is missing: {relative}")
        if manifest.get(relative, {}).get("github_status", "").casefold() != "include":
            raise ValueError(f"Required report figure is not GitHub-included in the manifest: {relative}")
        hashes[relative] = sha256(path)
    return tables, hashes


def render_brief(root: Path) -> str:
    tables, hashes = load_inputs(root)
    get = lambda suffix: next(rows for name, rows in tables.items() if name.endswith(suffix))
    out = [
        "# AO402 report evidence brief (generated from repository records)",
        "",
        "> Mechanical extraction only. This file does not make scientific interpretations or causal claims. Preserve each source value, model, identifier, and missingness note. Solar Pro 4 writes the report narrative, synthesis, hypotheses, limitations, and conclusion.",
        "",
        "## Required report comparison tables",
        "",
        "### Paired PubChem CYP assay records",
        "",
        "Paired same-AID records are shown for AID 2283107 (human cell-free NVS_ADME_hCYP2D6) and AIDs 2284391/2284394/2284395. Each chemical retains its own SID and assay context; do not pool these assays. AIDs 2283108 and 2283113 are listed separately because the former lacks a Deltamethrin result and the latter has target/SID ambiguity. An assay activity call is not catalytic turnover or a measured in-vivo metabolic effect.",
        "",
    ]
    cyp = get("ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv")
    require_columns(cyp, "data/processed/ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv", {"Chemical", "AssayID", "TargetGene", "SID", "SpeciesOrModel", "AssayConditions", "Value", "Unit", "Outcome", "SourceURL", "AuditNote"})
    cyp_rows = [r for r in cyp if r["AssayID"] in PAIRED_CYP_AIDS and r["TargetGene"] in {"CYP2C9", "CYP2D6", "CYP2C19"}]
    cyp_rows.sort(key=lambda r: (r["TargetGene"], r["AssayID"], r["Chemical"], r["SID"]))
    out += table(["Target", "Chemical", "AID", "SID", "Species/model", "Assay conditions", "Measured value", "Unit", "Outcome", "Source record"], [
        [r["TargetGene"], r["Chemical"], "AID " + r["AssayID"], r["SID"], r["SpeciesOrModel"], r["AssayConditions"], r["Value"], r["Unit"], r["Outcome"], r["SourceURL"]] for r in cyp_rows
    ])
    out += ["", "**Excluded/qualified assay records (retain in prose or a note; do not count as strict paired evidence):**", ""]
    for r in cyp:
        if r["AssayID"] in {"2283108", "2283113"}:
            out.append(f"- AID {r['AssayID']}, {cell(r['Chemical'])}, {cell(r['TargetGene'])}, SID {cell(r['SID'])}, call {cell(r['Outcome'])}: {cell(r['AuditNote'])} Source: {r['SourceURL']}")
    out += ["", "### CTD SHH/SMO gene-record comparison", "", "CTD chemical accessions and organisms are reproduced as recorded. C017180 is labeled decamethrin in the selected record; do not silently equate that accession with stereospecific Deltamethrin. Blank organism fields remain missing.", ""]
    ctd = get("ao402_ctd_neuro_metabolism_records_2026-11-23.csv")
    require_columns(ctd, "data/processed/ao402_ctd_neuro_metabolism_records_2026-11-23.csv", {"ChemicalName", "ChemicalID", "GeneSymbol", "GeneID", "Organism", "OrganismID", "Interaction", "PMID", "SourceURL"})
    ctd_rows = [r for r in ctd if r["GeneSymbol"] in {"SHH", "SMO"}]
    ctd_rows.sort(key=lambda r: (r["GeneSymbol"], r["ChemicalID"], r["PMID"], r["Organism"]))
    out += table(["Gene", "NCBI Gene ID", "Chemical name", "CTD accession", "Species", "Taxon ID", "PMID", "Recorded relationship", "Source record"], [
        [r["GeneSymbol"], r["GeneID"], r["ChemicalName"], r["ChemicalID"], r["Organism"], r["OrganismID"], r["PMID"], r["Interaction"], r["SourceURL"]] for r in ctd_rows
    ])
    out += ["", "### AO402-related outcome evidence comparison", "", "The comparison rows below come from the reviewed network evidence ledger. A human observational association remains non-causal; animal cognitive/behavioral observations are not human diagnoses. These rows do not establish a mixture effect.", ""]
    edge_rows = get("ao402_network_edge_ledger_2026-11-23.csv")
    require_columns(edge_rows, "experiment/results/ao402_network_edge_ledger_2026-11-23.csv", {"from_entity", "to_entity", "edge_type", "relation_status", "record_id", "species", "condition", "measurement", "value", "unit", "source_url", "notes"})
    outcomes = [r for r in edge_rows if any(pmid in r["record_id"] for pmid in OUTCOME_PMIDS)]
    out += table(["Chemical", "Study/model", "Exposure/conditions", "Endpoint/result", "Evidence class", "Limitation", "PMID/DOI", "Source record URL"], [
        [r["from_entity"], r["species"], r["condition"], r["measurement"] + "; " + r["value"] + " " + r["unit"], r["relation_status"], r["notes"], r["record_id"], r["source_url"]] for r in outcomes
    ])
    for pmid in OUTCOME_PMIDS:
        if not any(pmid in r["record_id"] for r in outcomes):
            raise ValueError(f"Required reviewed outcome record is missing from the source ledger: PMID {pmid}")

    out += ["", "## Current metabolism, counterevidence, and age records", "", "### Deltamethrin/PBO and CYP/CES evidence index", "", "Detailed experimental conditions and limitations remain in the cited source rows; the table is a short locator for synthesis, not a replacement dataset.", ""]
    mix = get("ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv")
    require_columns(mix, "data/processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv", {"evidence_id", "compound_or_pair", "relation", "species", "model_or_material", "exposure_or_assay_conditions", "endpoint", "reported_result", "value", "unit", "evidence_class", "source_record_id", "doi", "pmid", "source_url", "limitations"})
    out += table(["Evidence ID", "Compound/pair", "Species", "Endpoint", "Reported result", "Value/unit", "PMID/DOI or source record"], [
        [r["evidence_id"], r["compound_or_pair"], r["species"], r["endpoint"], r["reported_result"], r["value"] + " " + r["unit"], "PMID " + r["pmid"] + "; DOI " + r["doi"] + "; " + r["source_record_id"]] for r in mix
    ])
    out += ["", "Conditions, model/material details, evidence class, and limitations are preserved in `data/processed/ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv`; cite each row by `evidence_id` and verify its detailed source row before writing conditions.", "", "### EPA rat age-specific CYP/CES kinetics (MRID 49916405)", "", "These are Deltamethrin-alone rat liver-microsome records, not PBO or human results. Means and SDs are copied from the processed source table; detailed substrate and incubation fields remain there.", ""]
    age = get("epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv")
    require_columns(age, "data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv", {"source_record_id", "species", "sex", "strain", "age_group", "material", "enzyme_component", "substrate_concentrations", "incubation_condition", "clint_mean", "clint_sd", "clint_unit", "source_page", "source_url", "caveat"})
    out += table(["Age group", "Enzyme component", "CLint mean", "Source-reported SD", "Unit", "Source page/record"], [
        [r["age_group"], r["enzyme_component"], r["clint_mean"], r["clint_sd"], r["clint_unit"], r["source_page"] + "; " + r["source_record_id"]] for r in age
    ])
    out += ["", "## AOP/pathway records and report figures", ""]
    aop = get("aopwiki_ao442_aop489_ker_2026-11-23.csv")
    out += [f"- AOP442 registered KER rows: {sum(r.get('aop_id') in {'442', 'AOP442'} and bool(r.get('ker_id')) for r in aop)}; AOP489 registered KER rows: {sum(r.get('aop_id') in {'489', 'AOP489'} and bool(r.get('ker_id')) for r in aop)}. Source: `data/processed/aopwiki_ao442_aop489_ker_2026-11-23.csv`. These counts do not add unregistered links.", ""]
    out += table(["AOP ID", "Relationship", "KER ID", "Upstream event", "Downstream event", "Title", "Status", "Source URL"], [
        [r.get("aop_id"), r.get("relationship_type"), r.get("ker_id"), r.get("upstream_event_id"), r.get("downstream_event_id"), r.get("title"), r.get("record_status"), r.get("source_url")] for r in aop
    ])
    pathways = get("ao402_pathway_overlap_2026-11-23.csv")
    out += ["", "KEGG/pathway relationships in the source table are gene-membership context, not chemical-induced pathway changes. See `experiment/results/ao402_pathway_overlap_2026-11-23.csv` for full rows.", "", "### Current figure files", ""]
    for relative in FIGURES:
        path = root / relative
        out.append(f"- `{relative}` — {path.stat().st_size} bytes; SHA-256 `{hashes[relative]}`.")
    out += ["", "## Citation metadata available in repository", "", "Use this as a source locator, not permission to fill missing bibliographic fields from memory. Only metadata present in repository files is shown; incomplete entries require the limited bibliographic check allowed by the Skill, or must be marked unverified.", ""]
    refs = get("ao402_mixture_metabolism_source_manifest_2026-11-24_v3.csv")
    out += table(["Record ID", "Authors/agency as recorded", "Year as recorded", "Title as recorded", "Source URL", "Metadata source"], [
        [r["source_record_id"], r["authors_or_agency"], r["year"], r["title_or_dataset"], r["source_url"], "data/processed/ao402_mixture_metabolism_source_manifest_2026-11-24_v3.csv"] for r in refs
    ])
    audit_path = root / "experiment/results/ao402_reference_verification_2026-11-24.md"
    audit_lines = audit_path.read_text(encoding="utf-8").splitlines()
    in_table = False
    audit_rows: list[list[str]] = []
    for line in audit_lines:
        if line.startswith("| Report item | Verified bibliographic record |"):
            in_table = True
            continue
        if in_table and line.startswith("## "):
            break
        if not in_table or not line.startswith("|"):
            continue
        parsed = [part.strip() for part in line.strip().strip("|").split("|")]
        if parsed and all(re.fullmatch(r":?-{3,}:?", part) for part in parsed):
            continue
        if len(parsed) == 4:
            audit_rows.append(parsed)
    out += ["", "### Existing citation-verification findings", "", "These recorded matches/mismatches are copied from the dated audit, not rechecked here. Resolve them using the verified metadata in that audit; do not reproduce a manuscript citation marked as mismatched.", "", f"Source: `experiment/results/ao402_reference_verification_2026-11-24.md`.", ""]
    if audit_rows:
        out += table(["Report item", "Verified bibliographic record", "Recorded discrepancy", "Audit status"], audit_rows)
    else:
        raise ValueError("Could not extract the existing bibliographic audit table; do not omit citation verification status.")
    out += ["", "### Primary-source bibliographic metadata cross-check", "", "The listed high-use records were checked against their PubMed records on 2026-12-05; PMID 37019170 was additionally verified on 2026-12-08. Treat each PMID as the record key; if a manuscript's DOI, title, year, journal, volume/pages, or authors disagree, correct the citation from this metadata before building. Source links are the official PubMed records. This cross-check does not validate uncited claims in the paper.", ""]
    verified_refs = [
        ["PMID 39706027", "Di Re J, Koff L, Avchalumov Y, Singh AK, Baumgartner TJ, Marosi M, et al.", 2025, "Environmental exposure to common pesticide induces synaptic deficit and social memory impairment driven by neurodevelopmental vulnerability of hippocampal parvalbumin interneurons.", "Journal of Hazardous Materials", "485:136893", "10.1016/j.jhazmat.2024.136893", "https://pubmed.ncbi.nlm.nih.gov/39706027/"],
        ["PMID 21518722", "Council on Environmental Health.", 2011, "Chemical-management policy: prioritizing children's health.", "Pediatrics", "127(5):983-990", "10.1542/peds.2011-0523", "https://pubmed.ncbi.nlm.nih.gov/21518722/"],
        ["PMID 21300677", "Horton MK, Rundle A, Camann DE, Barr DB, Rauh VA, Whyatt RM.", 2011, "Impact of prenatal exposure to piperonyl butoxide and permethrin on 36-month neurodevelopment.", "Pediatrics", "127(3):e699-e706", "10.1542/peds.2010-0133", "https://pubmed.ncbi.nlm.nih.gov/21300677/"],
        ["PMID 30850843", "Pitzer EM, Sugimoto C, Gudelsky GA, Huff Adams CL, Williams MT, Vorhees CV.", 2019, "Deltamethrin Exposure Daily From Postnatal Day 3-20 in Sprague-Dawley Rats Causes Long-term Cognitive and Behavioral Deficits.", "Toxicological Sciences", "169(2):511-523", "10.1093/toxsci/kfz067", "https://pubmed.ncbi.nlm.nih.gov/30850843/"],
        ["PMID 34389319", "Bothe SN, Lampert A.", 2021, "The insecticide deltamethrin enhances sodium channel slow inactivation of human Nav1.9, Nav1.8 and Nav1.7.", "Toxicology and Applied Pharmacology", "428:115676", "10.1016/j.taap.2021.115676", "https://pubmed.ncbi.nlm.nih.gov/34389319/"],
        ["PMID 16855054", "Godin SJ, Scollon EJ, Hughes MF, Potter PM, DeVito MJ, Ross MK.", 2006, "Species differences in the in vitro metabolism of deltamethrin and esfenvalerate: differential oxidative and hydrolytic metabolism by humans and rats.", "Drug Metabolism and Disposition", "34(10):1764-1771", "10.1124/dmd.106.010058", "https://pubmed.ncbi.nlm.nih.gov/16855054/"],
        ["PMID 17576809", "Godin SJ, Crow JA, Scollon EJ, Hughes MF, DeVito MJ, Ross MK.", 2007, "Identification of rat and human cytochrome p450 isoforms and a rat serum esterase that metabolize the pyrethroid insecticides deltamethrin and esfenvalerate.", "Drug Metabolism and Disposition", "35(9):1664-1671", "10.1124/dmd.107.015388", "https://pubmed.ncbi.nlm.nih.gov/17576809/"],
        ["PMID 29779438", "Hedges L, Brown S, MacLeod AK, Vardy A, Doyle E, Song G, Moreau M, Yoon M, Osimitz TG, Lake BG.", 2019, "Metabolism of deltamethrin and cis- and trans-permethrin by human expressed cytochrome P450 and carboxylesterase enzymes.", "Xenobiotica", "49(5):521-527", "10.1080/00498254.2018.1474283", "https://pubmed.ncbi.nlm.nih.gov/29779438/"],
        ["PMID 16169030", "Anand SS, Bruckner JV, Haines WT, Muralidhara S, Fisher JW, Padilla S.", 2006, "Characterization of deltamethrin metabolism by rat plasma and liver microsomes.", "Toxicology and Applied Pharmacology", "212(2):156-166", "10.1016/j.taap.2005.07.021", "https://pubmed.ncbi.nlm.nih.gov/16169030/"],
        ["PMID 12504175", "Dayal M, Parmar D, Dhawan A, Ali M, Dwivedi UN, Seth PK.", 2003, "Effect of pretreatment of cytochrome P450 (P450) modifiers on neurobehavioral toxicity induced by deltamethrin.", "Food and Chemical Toxicology", "41(3):431-437", "10.1016/S0278-6915(02)00249-1", "https://pubmed.ncbi.nlm.nih.gov/12504175/"],
        ["PMID 5007655", "Conney AH, Chang R, Levin WM, Garbut A, Munro-Faure AD, Peck AW, Bye A.", 1972, "Effects of piperonyl butoxide on drug metabolism in rodents and man.", "Archives of Environmental Health", "24(2):97-106", "10.1080/00039896.1972.10666058", "https://pubmed.ncbi.nlm.nih.gov/5007655/"],
        ["PMID 23299193", "Yavuz O, Aksoy A, Das YK, Gulbahar MY, Guvenc D, Atmaca E, Yarim FG, Cenesiz M.", 2015, "Subacute oral toxicity of combinations of selected synthetic pyrethroids, piperonyl butoxide, and tetramethrin in rats.", "Toxicology and Industrial Health", "31(4):289-297", "10.1177/0748233712469651", "https://pubmed.ncbi.nlm.nih.gov/23299193/"],
        ["PMID 22552772", "Wang J, Lu J, Mook RA Jr, Zhang M, Zhao S, Barak LS, et al.", 2012, "The insecticide synergist piperonyl butoxide inhibits hedgehog signaling: assessing chemical risks.", "Toxicological Sciences", "128(2):517-523", "10.1093/toxsci/kfs165", "https://pubmed.ncbi.nlm.nih.gov/22552772/"],
        ["PMID 31642701", "Everson JL, Sun MR, Fink DM, Heyne GW, Melberg CG, Nelson KF, et al.", 2019, "Developmental Toxicity Assessment of Piperonyl Butoxide Exposure Targeting Sonic Hedgehog Signaling and Forebrain and Face Morphogenesis in the Mouse: An in Vitro and in Vivo Study.", "Environmental Health Perspectives", "127(10):107006", "10.1289/EHP5260", "https://pubmed.ncbi.nlm.nih.gov/31642701/"],
        ["PMID 41062045", "Rivera-González KS, Scarlett CO, Lipinski RJ.", 2026, "Metabolic stability and effects of microsomal enzymes on the activity of the sonic hedgehog pathway inhibitor piperonyl butoxide.", "Toxicology in Vitro", "111:106156", "10.1016/j.tiv.2025.106156", "https://pubmed.ncbi.nlm.nih.gov/41062045/"],
        ["PMID 512227", "Ruzo LO, Engel JL, Casida JE.", 1979, "Decamethrin metabolites from oxidative, hydrolytic, and conjugative reactions in mice.", "Journal of Agricultural and Food Chemistry", "27(4):725-731", "10.1021/jf60224a070", "https://pubmed.ncbi.nlm.nih.gov/512227/"],
        ["PMID 37019170", "Lesseur C, Kaur K, Kelly SD, Hermetz K, Williams R, Hao K, Marsit CJ, Caudle WM, Chen J.", 2023, "Effects of prenatal pesticide exposure on the fetal brain and placenta transcriptomes in a rodent model.", "Toxicology", "490:153498", "10.1016/j.tox.2023.153498", "https://pubmed.ncbi.nlm.nih.gov/37019170/"],
    ]
    out += table(["Record", "Authors", "Year", "Exact title", "Journal", "Volume/pages or article", "DOI", "Official record"], verified_refs)
    out += ["", "Identifier-conflict warning: DOI 10.1542/peds.2011-0523 belongs to PMID 21518722 (Council on Environmental Health, *Chemical-management policy: prioritizing children's health*), while PMID 39706027 is the 2025 *Journal of Hazardous Materials* article with DOI 10.1016/j.jhazmat.2024.136893. Do not combine either record's metadata with the other.", ""]
    out += ["", "## Provenance and reproducibility", "", "Every item above is derived from the checked-in files below. File hashes identify the exact evidence snapshot used to generate this brief. No network request is performed.", "", "| Input path | Rows (CSV) | SHA-256 |", "|---|---:|---|"]
    for relative in INPUTS:
        rows = tables[relative]
        out.append(f"| `{relative}` | {len(rows) if relative.endswith('.csv') else 'n/a'} | `{hashes[relative]}` |")
    out += ["", f"The data submission manifest is checked for all evidence and figure inclusion on each run (`{MANIFEST}`).", "", "### Report-writing boundary", "", "Solar Pro 4 or Solar Mini 4.5 must write the seven-section English report and explain evidence strength, shared-node meaning, species/model differences, mixture-metabolism hypothesis and counterevidence, psychiatric/individual-difference limits, AO402 linkage, limitations, and conclusion. The brief supplies traceable rows; it does not supply the scientific synthesis. The report's reproducibility note must name the exact model or models actually used and distinguish initial drafting from later editing.", "", "In the calibrated conclusion, synthesize the mouse co-exposure metabolism finding (PMID 512227), rat-human CYP/CES differences (PMID 16855054), and EPA rat Deltamethrin-alone age-specific CYP/CES means and SDs (MRID 49916405). State that these distinct records do not establish an AO402 outcome or a human mixture-cognition effect; do not pool their models or endpoints.", "", "Cite `experiment/results/pdf_table_extraction_audit_2026-11-24.md` for the Unstructured table-flattening and leading-zero correction. Put these exact current reproduction paths together in one concise data-availability note:", "", "- `experiment/scripts/create_ao402_mixture_figure_set_v3.py`", "- `experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py`", "- `experiment/scripts/plot_epa_age_cyp_ces_metabolism.py`", "- `experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py`", ""]
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=OUTPUT)
    parser.add_argument("--check", action="store_true", help="Fail if the checked-in/generated brief differs from current inputs")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    target = (root / args.output).resolve()
    try:
        content = render_brief(root)
    except (OSError, ValueError, KeyError) as error:
        print(f"Evidence brief generation failed: {error}", file=sys.stderr)
        return 2
    if args.check:
        if not target.is_file() or target.read_text(encoding="utf-8") != content:
            print(f"Evidence brief is stale or missing: {target}", file=sys.stderr)
            return 1
        print(f"Evidence brief is current: {target}")
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="\n")
    print(f"Evidence brief written: {target}")
    print(f"Inputs: {len(INPUTS)}; figures: {len(FIGURES)}; bytes: {target.stat().st_size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
