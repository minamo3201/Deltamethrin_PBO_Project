#!/usr/bin/env python3
"""Audit each solid edge in the extended AO402 ledger against its local source extract."""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
LEDGER = ROOT / "experiment/results/ao402_network_edge_ledger_2026-11-23.csv"
OUTPUT = ROOT / "experiment/results/ao402_solid_edge_source_audit_2026-11-23.csv"


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


ledger = read(LEDGER)
base = read(DATA / "processed/ao402_evidence_edges_2026-11-23.csv")
ctd = read(DATA / "processed/ao402_ctd_neuro_metabolism_records_2026-11-23.csv")
pubchem = read(DATA / "processed/ao402_pubchem_assay_results_2026-11-23.csv")
kegg = read(DATA / "processed/kegg_pathway_genes_rest_2026-11-19.csv")
string = read(DATA / "processed/string_network_2026-11-18.csv")
kers = read(DATA / "processed/aopwiki_ao442_aop489_ker_2026-11-23.csv")

rows: list[dict[str, str]] = []
for edge in ledger:
    if edge["line_style"] != "solid":
        continue
    etype = edge["edge_type"]
    status = "no_source_match"
    scope = ""
    source_rows = 0
    note = ""

    if etype == "CTD chemical-gene curated record":
        chemical_id = re.search(r"CTD:(C\d+|D\d+)", edge["chemical_id"])
        gene = edge["to_entity"]
        pmids = set(re.findall(r"\d+", edge["record_id"].split("PMID:", 1)[-1]))
        matches = [r for r in ctd if chemical_id and r["ChemicalID"] == chemical_id.group(1) and r["GeneSymbol"] == gene]
        observed_pmids = {p for r in matches for p in r["PMID"].split("|") if p}
        source_rows = len(matches)
        status = "matched_source_extract" if matches and pmids.issubset(observed_pmids) else "mismatch"
        scope = "CTD selected chemical-gene extract"
        note = "CTD accession is a source chemical identifier; Deltamethrin C017180 identity remains qualified as decamethrin."

    elif etype in {"chemical_to_screen_assay_target", "chemical_to_assay_endpoint"}:
        aid = re.search(r"AID:(\d+)", edge["record_id"])
        sid = re.search(r"SID:(\d+)", edge["record_id"])
        cid = "40585" if "Deltamethrin" in edge["from_entity"] else "5794"
        if etype == "chemical_to_assay_endpoint":
            matches = [r for r in pubchem if aid and sid and r["assay_id"] == aid.group(1)
                       and r["tested_substance_sid"] == sid.group(1) and r["pubchem_cid"] == cid
                       and r["assay_name"] == edge["to_entity"]]
            note = "Measured assay endpoint, not a gene/protein target; source extract assigns no gene/protein ID."
        else:
            gene = edge["to_entity"].split(" ", 1)[0]
            matches = [r for r in pubchem if aid and sid and r["assay_id"] == aid.group(1)
                       and r["tested_substance_sid"] == sid.group(1) and r["pubchem_cid"] == cid
                       and r["target_gene"] == gene and r["ncbi_gene_id"]]
            note = "Assay-tested gene/protein target record only; not a universal binding or functional-effect claim."
        source_rows = len(matches)
        status = "matched_source_extract" if len(matches) == 1 else "mismatch"
        scope = "PubChem AID/CID/SID filtered assay result extract"

    elif etype == "KEGG pathway membership":
        pathway = edge["to_entity"].split(" ", 1)[0]
        matches = [r for r in kegg if r["pathway_id"] == pathway and r["gene_symbol"] == edge["from_entity"]]
        source_rows = len(matches)
        status = "matched_source_extract" if matches else "mismatch"
        scope = "KEGG REST pathway-gene membership extract"
        note = "Membership only; does not show chemical-induced pathway activity."

    elif etype == "STRING protein association":
        left, _, right = edge["record_id"].partition("--")
        matches = [r for r in string if {r["stringId_A"], r["stringId_B"]} == {left, right}
                   and {r["preferredName_A"], r["preferredName_B"]} ==
                   {edge["from_entity"], edge["to_entity"]}]
        source_rows = len(matches)
        status = "matched_source_extract" if len(matches) == 1 else "mismatch"
        scope = "STRING network extract"
        note = "STRING functional association, not necessarily direct physical binding or a chemical effect."

    elif etype == "registered_AOP_KER":
        ker_id = re.search(r"KER(\d+)", edge["record_id"])
        matches = [r for r in kers if ker_id and r["aop_id"] == "442"
                   and r["ker_id"] == ker_id.group(1)
                   and f"AOP442:event:{r['upstream_event_id']}" == edge["from_entity"]
                   and f"AOP442:event:{r['downstream_event_id']}" == edge["to_entity"]
                   and r["record_status"] == "verified_registered"]
        source_rows = len(matches)
        status = "matched_source_extract" if len(matches) == 1 else "mismatch"
        scope = "AOP-Wiki registered KER extract"
        note = "AOP442 relationship only; not chemical-specific experimental evidence."

    else:
        matches = [r for r in base if r["source_record_id"] == edge["record_id"]
                   and r["from_entity"] == edge["from_entity"]
                   and r["to_entity"] == edge["to_entity"]
                   and r["edge_type"] == etype and r["line_style"] == "solid"
                   and r["source_url"] == edge["source_url"]]
        source_rows = len(matches)
        status = "matched_curated_evidence_ledger" if len(matches) == 1 else "mismatch"
        scope = "Reviewed AO402 evidence ledger and cited source URL"
        note = "For PubMed/AOP narrative records, this pass verifies the retained citation/edge row; it is not a new full-text re-review."

    rows.append({
        "edge_type": etype, "from_entity": edge["from_entity"], "to_entity": edge["to_entity"],
        "record_id": edge["record_id"], "source_database": edge["source_database"],
        "source_url": edge["source_url"], "source_check_scope": scope,
        "matched_source_rows": str(source_rows), "audit_status": status,
        "species": edge["species"], "condition": edge["condition"],
        "measurement": edge["measurement"], "value": edge["value"], "unit": edge["unit"],
        "audit_note": note,
    })

fields = list(rows[0]) if rows else []
with OUTPUT.open("w", encoding="utf-8-sig", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

failures = [r for r in rows if r["audit_status"] == "mismatch"]
print(f"Solid edges audited: {len(rows)}; matched: {len(rows) - len(failures)}; mismatches: {len(failures)}")
print(f"Source audit: {OUTPUT}")
if failures:
    for row in failures:
        print(f"MISMATCH: {row['edge_type']} | {row['record_id']} | {row['from_entity']} -> {row['to_entity']}")
    raise SystemExit(1)
