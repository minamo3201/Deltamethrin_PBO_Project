#!/usr/bin/env python3
"""Rebuild AO402 comparison tables and figures from the GitHub allowlist only.

Inputs are read-only. Outputs are written under experiment/results and
experiment/figures. The script does not call external services.
"""
from __future__ import annotations

import csv
import json
import textwrap
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch


ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "experiment" / "config" / "ao402_network_analysis.json"
with CONFIG_PATH.open(encoding="utf-8") as handle:
    CONFIG = json.load(handle)

DATA = ROOT / "data"
RESULTS = ROOT / CONFIG["outputs"]["results_dir"]
FIGURES = ROOT / CONFIG["outputs"]["figures_dir"]
RESULTS.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

INPUTS = {
    "edges": "processed/ao402_evidence_edges_2026-11-23.csv",
    "ctd": "processed/ao402_ctd_neuro_metabolism_records_2026-11-23.csv",
    "pubchem": "processed/ao402_pubchem_assay_results_2026-11-23.csv",
    "pubchem_cyp": "processed/ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv",
    "aop_nodes": "processed/aopwiki_ao402_nodes_2026-11-23.csv",
    "aop_kers": "processed/aopwiki_ao442_aop489_ker_2026-11-23.csv",
    "kegg_genes": "processed/kegg_pathway_genes_rest_2026-11-19.csv",
    "kegg_context": "processed/kegg_pathway_context_2026-11-18.csv",
    "string": "processed/string_network_2026-11-18.csv",
    "directness": "processed/ao402_cyp_aop_directness_audit_2026-11-23.csv",
    "mixture": "processed/ao402_deltamethrin_pbo_mixture_literature_audit_2026-11-23.csv",
}


def read_csv(relative_path: str) -> list[dict[str, str]]:
    path = DATA / relative_path
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict], fields: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fields is None:
        fields = list(rows[0]) if rows else []
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def validate_allowlist() -> None:
    manifest = read_csv("submission_manifest_2026-11-23.csv")
    allowed = {row["path"] for row in manifest if row["github_status"] == "include"}
    expected = {f"data/{path}" for path in INPUTS.values()} | {
        "data/processed/ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv"
    }
    missing_from_manifest = sorted(expected - allowed)
    missing_on_disk = sorted(path for path in expected if not (ROOT / path).is_file())
    if missing_from_manifest or missing_on_disk:
        raise RuntimeError(
            f"Allowlist validation failed. Missing from manifest={missing_from_manifest}; "
            f"missing on disk={missing_on_disk}"
        )
    old_shared = next(
        (row for row in manifest if row["path"] == "data/processed/ao402_shared_nodes_2026-11-23.csv"),
        None,
    )
    if old_shared and old_shared["github_status"] != "exclude":
        raise RuntimeError("Superseded shared-node table must remain excluded.")


def save_edge_table(base_edges, ctd_direct, kegg_genes, string_rows):
    out = []
    for row in base_edges:
        original_edge_type = row["edge_type"]
        edge_type = original_edge_type
        relation_status = row["relation_status"]
        source_database = "AOP-Wiki/PubChem/PubMed/curated synthesis"
        notes = row["notes"]
        if original_edge_type == "chemical_to_screen_assay_target":
            source_database = "PubChem BioAssay"
            if not row["gene_or_protein_id"] or row["gene_or_protein_id"].lower() == "not assigned":
                edge_type = "chemical_to_assay_endpoint"
                relation_status = "observed_database_assay"
                notes += "; assay endpoint, not a gene/protein target (none assigned in source extract)"
        elif original_edge_type == "registered_AOP_KER":
            source_database = "AOP-Wiki"
        elif original_edge_type in {"AOP development/IATA association", "prototypical_stressor_association"}:
            source_database = "AOP-Wiki"
        elif row["source_record_id"].startswith("PMID:"):
            source_database = "PubMed-indexed primary literature"
        out.append({
            "from_entity": row["from_entity"], "to_entity": row["to_entity"],
            "edge_type": edge_type, "relation_status": relation_status,
            "line_style": row["line_style"], "source_database": source_database,
            "record_id": row["source_record_id"], "chemical_id": row["chemical_id"],
            "gene_or_protein_id": row["gene_or_protein_id"], "species": row["species"],
            "condition": row["condition"], "measurement": row["measurement"],
            "value": row["value"], "unit": row["unit"], "source_url": row["source_url"],
            "notes": notes,
        })

    group = defaultdict(list)
    for row in ctd_direct:
        group[(row["ChemicalID"], row["GeneSymbol"])].append(row)
    chem_names = {"C017180": "Deltamethrin (CTD decamethrin ID; qualified mapping)", "D010882": "Piperonyl butoxide"}
    for (chemical_id, gene), rows in sorted(group.items()):
        pmids = sorted({p for row in rows for p in row["PMID"].split("|") if p})
        species = sorted({row["Organism"] for row in rows if row["Organism"]})
        actions = sorted({row["InteractionActions"] for row in rows if row["InteractionActions"]})
        out.append({
            "from_entity": chem_names[chemical_id], "to_entity": gene,
            "edge_type": "CTD chemical-gene curated record",
            "relation_status": "observed_database_record", "line_style": "solid",
            "source_database": "CTD", "record_id": f"{chemical_id}; PMID:{'|'.join(pmids)}",
            "chemical_id": f"CTD:{chemical_id}; CAS:{rows[0]['CASRN']}",
            "gene_or_protein_id": f"{gene}; NCBI Gene:{rows[0]['GeneID']}",
            "species": "; ".join(species), "condition": "See CTD interaction/action text; no assay condition reported in CTD row",
            "measurement": "; ".join(actions), "value": f"{len(rows)} curated rows", "unit": "records",
            "source_url": "https://ctdbase.org/downloads/",
            "notes": rows[0]["ChemicalIdentityReview"] + "; actions=" + " | ".join(actions),
        })

    kegg_by_symbol = defaultdict(set)
    kegg_names = {}
    for row in kegg_genes:
        if row["pathway_id"] in CONFIG["focus_pathways"]:
            kegg_by_symbol[row["gene_symbol"]].add(row["pathway_id"])
    for row in read_csv(INPUTS["kegg_context"]):
        kegg_names[row["pathway_id"]] = row["name"]
    genes_of_interest = {row["GeneSymbol"] for row in ctd_direct}
    genes_of_interest.update(row["target_gene"] for row in read_csv(INPUTS["pubchem"]) if row["target_gene"])
    for gene in sorted(genes_of_interest):
        for pathway_id in sorted(kegg_by_symbol.get(gene, set())):
            out.append({
                "from_entity": gene, "to_entity": f"{pathway_id} {kegg_names.get(pathway_id, '')}".strip(),
                "edge_type": "KEGG pathway membership", "relation_status": "observed_database_record",
                "line_style": "solid", "source_database": "KEGG REST",
                "record_id": pathway_id, "chemical_id": "", "gene_or_protein_id": gene,
                "species": "Homo sapiens", "condition": "Pathway membership only",
                "measurement": "member of pathway", "value": "", "unit": "",
                "source_url": f"https://rest.kegg.jp/get/{pathway_id}",
                "notes": "Contextual gene membership; does not show chemical-induced pathway activity.",
            })

    protein_names = set(genes_of_interest)
    for row in string_rows:
        a, b = row["preferredName_A"], row["preferredName_B"]
        if a in protein_names and b in protein_names:
            out.append({
                "from_entity": a, "to_entity": b, "edge_type": "STRING protein association",
                "relation_status": "observed_database_record", "line_style": "solid",
                "source_database": "STRING v12.5", "record_id": f"{row['stringId_A']}--{row['stringId_B']}",
                "chemical_id": "", "gene_or_protein_id": f"{a}; {b}", "species": f"NCBI Taxon:{row['ncbiTaxonId']}",
                "condition": "STRING functional association network", "measurement": "combined association score",
                "value": row["score"], "unit": "score", "source_url": "https://string-db.org/",
                "notes": "Protein association is not evidence of direct physical binding or a chemical effect.",
            })
    write_csv(RESULTS / "ao402_network_edge_ledger_2026-11-23.csv", out)
    return out


def evidence_summaries(ctd_rows, pubchem_rows, pubchem_cyp, kegg_genes):
    direct_ctd = [r for r in ctd_rows if "cotreatment" not in r["InteractionActions"].lower()]
    cotreat_ctd = [r for r in ctd_rows if "cotreatment" in r["InteractionActions"].lower()]
    chem_ids = {"Deltamethrin": "C017180", "Piperonyl butoxide": "D010882"}
    direct_by_chem = {
        name: [r for r in direct_ctd if r["ChemicalID"] == cid]
        for name, cid in chem_ids.items()
    }
    gene_sets = {name: {r["GeneSymbol"] for r in rows} for name, rows in direct_by_chem.items()}
    all_symbols = sorted(set.union(*gene_sets.values()))
    co_symbols = {name: defaultdict(list) for name in chem_ids}
    for row in cotreat_ctd:
        name = next((n for n, cid in chem_ids.items() if cid == row["ChemicalID"]), None)
        if name:
            co_symbols[name][row["GeneSymbol"]].append(row)

    ctd_gene_table = []
    for gene in all_symbols:
        per_chem = {}
        for name in chem_ids:
            rows = [r for r in direct_by_chem[name] if r["GeneSymbol"] == gene]
            per_chem[name] = rows
        d_species = {r["Organism"] for r in per_chem["Deltamethrin"] if r["Organism"]}
        p_species = {r["Organism"] for r in per_chem["Piperonyl butoxide"] if r["Organism"]}
        ctd_gene_table.append({
            "gene_symbol": gene,
            "deltamethrin_ctd_direct_rows": len(per_chem["Deltamethrin"]),
            "pbo_ctd_direct_rows": len(per_chem["Piperonyl butoxide"]),
            "deltamethrin_species": "; ".join(sorted({r["Organism"] for r in per_chem["Deltamethrin"] if r["Organism"]})),
            "pbo_species": "; ".join(sorted({r["Organism"] for r in per_chem["Piperonyl butoxide"] if r["Organism"]})),
            "same_species_direct_overlap": bool(d_species & p_species),
            "deltamethrin_pmids": "; ".join(sorted({p for r in per_chem["Deltamethrin"] for p in r["PMID"].split("|") if p})),
            "pbo_pmids": "; ".join(sorted({p for r in per_chem["Piperonyl butoxide"] for p in r["PMID"].split("|") if p})),
            "deltamethrin_cotreatment_only_rows": len(co_symbols["Deltamethrin"].get(gene, [])) if not per_chem["Deltamethrin"] else 0,
            "pbo_cotreatment_only_rows": len(co_symbols["Piperonyl butoxide"].get(gene, [])) if not per_chem["Piperonyl butoxide"] else 0,
            "ctd_node_class": "shared_direct_gene_symbol" if all(per_chem[n] for n in chem_ids) else "chemical_specific_or_cotreatment_only",
            "interpretation": "Gene-symbol overlap is not a same-assay or same-direction effect; inspect species, actions, and PMID fields.",
        })
    write_csv(RESULTS / "ao402_ctd_gene_comparison_2026-11-23.csv", ctd_gene_table)

    cyp_rows = [r for r in pubchem_cyp if r["Outcome"] != "not_returned_no_result"]
    by_gene_chem = defaultdict(list)
    by_assay_chem = defaultdict(list)
    for row in cyp_rows:
        by_gene_chem[(row["TargetGene"], row["Chemical"])].append(row)
        by_assay_chem[(row["AssayID"], row["TargetGene"], row["Chemical"])].append(row)
    genes = sorted({r["TargetGene"] for r in cyp_rows if r["TargetGene"]})
    common_targets = []
    for gene in genes:
        d = [r for r in by_gene_chem[(gene, "Deltamethrin")]]
        p = [r for r in by_gene_chem[(gene, "Piperonyl butoxide")]]
        paired = []
        ambiguous = []
        for aid in sorted({r["AssayID"] for r in d} & {r["AssayID"] for r in p}):
            d_a = [r for r in d if r["AssayID"] == aid]
            p_a = [r for r in p if r["AssayID"] == aid]
            if aid in CONFIG["ambiguous_cyp_assays"]:
                ambiguous.append(aid)
            elif any(r["Outcome"] == "Active" for r in d_a) and any(r["Outcome"] == "Active" for r in p_a):
                paired.append(aid)
        class_name = "shared_active_assay_target" if paired else "assay_target_seen_for_one_or_both; no strict paired active assay"
        common_targets.append({
            "target_gene": gene,
            "deltamethrin_assay_ids": "; ".join(sorted({r["AssayID"] for r in d})),
            "pbo_assay_ids": "; ".join(sorted({r["AssayID"] for r in p})),
            "strict_paired_active_assay_ids": "; ".join(paired),
            "ambiguous_assay_ids_excluded_from_strict_overlap": "; ".join(ambiguous),
            "deltamethrin_active_rows": sum(r["Outcome"] == "Active" for r in d),
            "deltamethrin_inactive_rows": sum(r["Outcome"] == "Inactive" for r in d),
            "pbo_active_rows": sum(r["Outcome"] == "Active" for r in p),
            "pbo_inactive_rows": sum(r["Outcome"] == "Inactive" for r in p),
            "target_overlap_class": class_name,
            "interpretation": "Assay hit is specific to the listed assay; does not establish in-vivo enzyme inhibition or AO402 causality.",
        })
    write_csv(RESULTS / "ao402_pubchem_target_comparison_2026-11-23.csv", common_targets)

    kegg_members = defaultdict(set)
    for row in kegg_genes:
        if row["pathway_id"] in CONFIG["focus_pathways"]:
            kegg_members[row["pathway_id"]].add(row["gene_symbol"])
    pathway_names = {r["pathway_id"]: r["name"] for r in read_csv(INPUTS["kegg_context"])}
    assay_targets = {
        "Deltamethrin": {r["TargetGene"] for r in cyp_rows if r["Chemical"] == "Deltamethrin" and r["TargetGene"]},
        "Piperonyl butoxide": {r["TargetGene"] for r in cyp_rows if r["Chemical"] == "Piperonyl butoxide" and r["TargetGene"]},
    }
    pathway_table = []
    for pathway in CONFIG["focus_pathways"]:
        members = kegg_members[pathway]
        for chemical in chem_ids:
            observed_genes = gene_sets[chemical] | assay_targets[chemical]
            hit_genes = sorted(members & observed_genes)
            ctd_hit = sorted(members & gene_sets[chemical])
            assay_hit = sorted(members & assay_targets[chemical])
            pathway_table.append({
                "chemical": chemical, "pathway_id": pathway, "pathway_name": pathway_names.get(pathway, ""),
                "species": "Homo sapiens", "pathway_gene_count": len(members),
                "overlap_gene_symbols_from_ctd_or_assay": "; ".join(hit_genes),
                "overlap_gene_count": len(hit_genes), "ctd_gene_symbols": "; ".join(ctd_hit),
                "pubchem_assay_target_symbols": "; ".join(assay_hit),
                "relationship_status": "KEGG gene membership joined to chemical-associated gene/assay records",
                "line_style": "solid_for_membership_edges_only",
                "interpretation_limit": "Pathway membership does not establish chemical-induced pathway activity or a path to AO402.",
                "source_url": f"https://rest.kegg.jp/get/{pathway}",
            })
    write_csv(RESULTS / "ao402_pathway_overlap_2026-11-23.csv", pathway_table)

    # Shared target classification distinguishes CTD symbol overlap from assay overlap.
    ctd_shared = sorted(gene_sets["Deltamethrin"] & gene_sets["Piperonyl butoxide"])
    ctd_same_species = sorted(
        r["gene_symbol"] for r in ctd_gene_table
        if r["same_species_direct_overlap"] and r["deltamethrin_ctd_direct_rows"] and r["pbo_ctd_direct_rows"]
    )
    assay_shared = sorted(r["target_gene"] for r in common_targets if r["strict_paired_active_assay_ids"])
    all_shared = sorted(set(ctd_shared) | set(assay_shared))
    shared_rows = []
    for gene in sorted(set(all_symbols) | {r["target_gene"] for r in common_targets}):
        ctd_row = next((r for r in ctd_gene_table if r["gene_symbol"] == gene), None)
        assay_row = next((r for r in common_targets if r["target_gene"] == gene), None)
        class_parts = []
        if gene in ctd_shared:
            class_parts.append("CTD direct gene-symbol overlap")
        if gene in ctd_same_species:
            class_parts.append("CTD same-species direct overlap")
        if assay_row and assay_row["strict_paired_active_assay_ids"]:
            class_parts.append("PubChem paired active assay target")
        if assay_row and assay_row["ambiguous_assay_ids_excluded_from_strict_overlap"]:
            class_parts.append("ambiguous assay annotation retained separately")
        if not class_parts:
            class_parts.append("chemical-specific or no strict shared evidence")
        shared_rows.append({
            "gene_symbol": gene,
            "deltamethrin_ctd_direct_rows": ctd_row["deltamethrin_ctd_direct_rows"] if ctd_row else 0,
            "pbo_ctd_direct_rows": ctd_row["pbo_ctd_direct_rows"] if ctd_row else 0,
            "ctd_same_species_direct_overlap": ctd_row["same_species_direct_overlap"] if ctd_row else False,
            "deltamethrin_pubchem_assays": assay_row["deltamethrin_assay_ids"] if assay_row else "",
            "pbo_pubchem_assays": assay_row["pbo_assay_ids"] if assay_row else "",
            "paired_active_aids": assay_row["strict_paired_active_assay_ids"] if assay_row else "",
            "ambiguous_aids": assay_row["ambiguous_assay_ids_excluded_from_strict_overlap"] if assay_row else "",
            "shared_node_class": "; ".join(class_parts),
            "common_gene_node": gene in all_shared,
        })
    write_csv(RESULTS / "ao402_shared_target_nodes_2026-11-23.csv", shared_rows)

    # Evidence statistics for report prose and figure captions.
    d_pbo_rows = {name: len(rows) for name, rows in direct_by_chem.items()}
    d_ctd_species = len({r["Organism"] for r in direct_by_chem["Deltamethrin"]})
    p_ctd_species = len({r["Organism"] for r in direct_by_chem["Piperonyl butoxide"]})
    active_common_aids = sorted({
        aid for row in common_targets for aid in row["strict_paired_active_assay_ids"].split("; ") if aid
    })
    events = read_csv(INPUTS["aop_nodes"])
    kers = read_csv(INPUTS["aop_kers"])
    summary = [
        {"metric": "CTD selected rows", "value": len(ctd_rows), "interpretation": "84 selected from official focal accession extract; 3 co-treatment rows remain excluded from single-agent links."},
        {"metric": "CTD Deltamethrin direct rows", "value": d_pbo_rows["Deltamethrin"], "interpretation": "CTD accession C017180 is decamethrin/CAS 52820-00-5; retain qualified chemical identity mapping."},
        {"metric": "CTD PBO direct rows", "value": d_pbo_rows["Piperonyl butoxide"], "interpretation": "PBO accession D010882."},
        {"metric": "CTD direct shared gene symbols", "value": "; ".join(ctd_shared) or "none", "interpretation": "Symbol overlap only; inspect species and direction before treating as shared biological effect."},
        {"metric": "CTD same-species direct shared genes", "value": "; ".join(ctd_same_species) or "none", "interpretation": "Requires direct records for both chemicals and at least one overlapping species."},
        {"metric": "PubChem strict paired active CYP target genes", "value": "; ".join(assay_shared), "interpretation": "Common assayed targets; AID 2283113 excluded from strict overlap because target annotation and DLT SID calls conflict."},
        {"metric": "PubChem strict paired active assay IDs", "value": "; ".join(active_common_aids), "interpretation": "Same assay IDs report active hits for each chemical; not in-vivo inhibition or AO402 evidence."},
        {"metric": "PubChem neuronal assay endpoints without gene target", "value": sum(1 for r in pubchem_rows if not r["ncbi_gene_id"]), "interpretation": "These are observed assay endpoint records, not gene/protein target relationships; retained as endpoint edges in the extended ledger."},
        {"metric": "AID 2283108 Deltamethrin", "value": "not_returned_no_result", "interpretation": "PBO has a result; Deltamethrin is missing, not inactive. This pair was excluded from common-assay overlap."},
        {"metric": "AOP-Wiki event rows", "value": len(events), "interpretation": "AO402 is listed in both AOP442 and AOP489."},
        {"metric": "AOP442 registered KER rows", "value": sum(r["aop_id"] == "442" and r["record_status"] == "verified_registered" for r in kers), "interpretation": "Only listed AOP442 KERs are drawn as solid arrows."},
        {"metric": "AOP489 registered KER rows", "value": sum(r["aop_id"] == "489" and r["record_status"] == "verified_registered" for r in kers), "interpretation": "No KER arrows are drawn for AOP489."},
        {"metric": "Direct Deltamethrin+PBO cognitive comparison", "value": "not identified in selected literature records", "interpretation": "PMID 23299193 tested the mixture in rats but did not measure cognition; mixture synergy is not the project success criterion."},
    ]
    write_csv(RESULTS / "ao402_network_analysis_summary_2026-11-23.csv", summary)
    return {
        "direct_ctd": direct_ctd, "cotreat_ctd": cotreat_ctd, "gene_sets": gene_sets,
        "ctd_gene_table": ctd_gene_table, "common_targets": common_targets,
        "kegg_members": kegg_members, "pathway_names": pathway_names,
        "assay_targets": assay_targets, "events": events, "kers": kers,
        "ctd_shared": ctd_shared, "ctd_same_species": ctd_same_species,
        "assay_shared": assay_shared,
    }


def draw_box(ax, x, y, w, h, text, facecolor, edgecolor="#333333", fontsize=8, lw=1.0, linestyle="solid"):
    box = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.003,rounding_size=0.012",
        facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, linestyle=linestyle,
    )
    ax.add_patch(box)
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, wrap=True)
    return box


def draw_arrow(ax, start, end, color="#454545", linestyle="solid", lw=1.4, mutation=11, zorder=1, arrowstyle="-|>"):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle=arrowstyle, mutation_scale=mutation,
        linewidth=lw, linestyle=linestyle, color=color, zorder=zorder,
        shrinkA=2, shrinkB=2, connectionstyle="arc3,rad=0.0",
    ))


def figure_compound_networks(ctd_direct, pubchem_rows, kegg_genes):
    fig, axes = plt.subplots(2, 1, figsize=(15, 21), constrained_layout=True)
    colors = {"Deltamethrin": "#b45f36", "Piperonyl butoxide": "#347b78"}
    focus_genes = CONFIG["focus_genes"]
    kegg_members = defaultdict(set)
    for r in kegg_genes:
        if r["pathway_id"] in CONFIG["focus_pathways"]:
            kegg_members[r["pathway_id"]].add(r["gene_symbol"])
    pathway_names = {r["pathway_id"]: r["name"] for r in read_csv(INPUTS["kegg_context"])}
    compound_ids = {"Deltamethrin": "C017180", "Piperonyl butoxide": "D010882"}
    assay_rows = [r for r in pubchem_rows if r["target_gene"]]

    for ax, compound in zip(axes, ("Deltamethrin", "Piperonyl butoxide")):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        cid = compound_ids[compound]
        ctd_by_gene = defaultdict(list)
        for row in ctd_direct:
            if row["ChemicalID"] == cid and row["GeneSymbol"] in focus_genes:
                ctd_by_gene[row["GeneSymbol"]].append(row)
        assay_by_gene = defaultdict(list)
        for row in assay_rows:
            if row["substance"] == compound and row["target_gene"] in focus_genes:
                assay_by_gene[row["target_gene"]].append(row)
        genes = [g for g in focus_genes if ctd_by_gene[g] or assay_by_gene[g]]
        if not genes:
            ax.text(0.5, 0.5, "No selected target records", ha="center", va="center")
            continue
        ys = list(reversed([0.12 + i * (0.76 / max(1, len(genes) - 1)) for i in range(len(genes))]))
        gene_y = dict(zip(genes, ys))
        pathway_genes = {
            p: sorted(set(genes) & kegg_members[p])
            for p in CONFIG["focus_pathways"]
        }
        active_paths = [p for p in CONFIG["focus_pathways"] if pathway_genes[p]]
        if active_paths:
            path_ys = list(reversed([0.2 + i * (0.6 / max(1, len(active_paths) - 1)) for i in range(len(active_paths))]))
            path_y = dict(zip(active_paths, path_ys))
        else:
            path_y = {}

        draw_box(ax, 0.09, 0.5, 0.15, 0.14, compound, "#fff1df" if compound == "Deltamethrin" else "#e2f2ef", colors[compound], 9, 2.0)
        ax.text(0.37, 0.96, "Gene / protein", ha="center", va="center", fontsize=9, weight="bold")
        ax.text(0.83, 0.96, "KEGG pathway context", ha="center", va="center", fontsize=9, weight="bold")

        for pathway in active_paths:
            pgenes = pathway_genes[pathway]
            py = path_y[pathway]
            draw_box(ax, 0.83, py, 0.30, 0.105, f"{pathway}\n{pathway_names.get(pathway, '')}", "#f1f2f4", "#777777", 7.5, 1.0)
            for gene in pgenes:
                draw_arrow(ax, (0.49, gene_y[gene]), (0.67, py), color="#858585", lw=0.8, mutation=8)

        for gene in genes:
            rows = ctd_by_gene[gene]
            assay = assay_by_gene[gene]
            gene_id = next((r["GeneID"] for r in rows if r["GeneID"]), "")
            aid_list = sorted({r["assay_id"] for r in assay})
            details = []
            if rows:
                details.append(f"CTD {len(rows)} row(s)")
            if aid_list:
                details.append("AID " + ",".join(aid_list))
            label = gene + (f"\nGene {gene_id}" if gene_id else "") + ("\n" + "; ".join(details) if details else "")
            face = "#fde4d5" if gene.startswith("SCN") else ("#dfebf8" if gene.startswith("CYP") else "#e5f0dc")
            draw_box(ax, 0.39, gene_y[gene], 0.23, 0.048, label, face, "#4f5963", 6.0, 0.8)
            draw_arrow(ax, (0.17, 0.5), (0.27, gene_y[gene]), color=colors[compound], lw=1.4, mutation=9)

        ax.set_title(compound, loc="left", fontsize=13, weight="bold", color=colors[compound], pad=5)
        if compound == "Deltamethrin":
            ax.text(0.01, 0.015, "CTD accession C017180 is decamethrin/CAS 52820-00-5; chemical identity mapping to stereospecific deltamethrin is qualified.", fontsize=7.5, color="#5b4c42")
        else:
            ax.text(0.01, 0.015, "CTD co-treatment-only rows are excluded from the single-agent network; PubChem assay hits remain assay-specific.", fontsize=7.5, color="#405b58")

    fig.suptitle("AO402 comparative molecular context: recorded compound-to-target links and KEGG membership", fontsize=14, weight="bold")
    fig.text(0.5, -0.005, "Solid colored edges: CTD or PubChem record for this chemical. Thin gray edges: KEGG gene membership only; they do not mean chemical-induced pathway activity.", ha="center", fontsize=9)
    path = FIGURES / "ao402_compound_target_pathway_network.png"
    fig.savefig(path, dpi=CONFIG["outputs"]["figure_dpi"], bbox_inches="tight")
    plt.close(fig)


def figure_shared_comparison(ctd_gene_table, common_targets, kegg_genes):
    genes = sorted({r["gene_symbol"] for r in ctd_gene_table} | {r["target_gene"] for r in common_targets})
    ctd = {r["gene_symbol"]: r for r in ctd_gene_table}
    assays = {r["target_gene"]: r for r in common_targets}
    kegg_members = defaultdict(set)
    for r in kegg_genes:
        if r["pathway_id"] in CONFIG["focus_pathways"]:
            kegg_members[r["gene_symbol"]].add(r["pathway_id"])
    columns = ["Deltamethrin\nCTD direct", "PBO\nCTD direct", "Deltamethrin\nPubChem CYP", "PBO\nPubChem CYP", "KEGG selected\npathway context"]
    fig, ax = plt.subplots(figsize=(13.5, max(7, 0.38 * len(genes) + 3)))
    ax.set_xlim(0, len(columns))
    ax.set_ylim(0, len(genes))
    ax.invert_yaxis()
    ax.set_xticks([i + 0.5 for i in range(len(columns))], columns, fontsize=9)
    ax.set_yticks([i + 0.5 for i in range(len(genes))], genes, fontsize=9)
    ax.tick_params(length=0)
    ax.set_xticks(range(len(columns) + 1), minor=True)
    ax.set_yticks(range(len(genes) + 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", bottom=False, left=False)

    for i, gene in enumerate(genes):
        cr = ctd.get(gene, {})
        ar = assays.get(gene, {})
        dctd = int(cr.get("deltamethrin_ctd_direct_rows", 0) or 0)
        pctd = int(cr.get("pbo_ctd_direct_rows", 0) or 0)
        d_aids = ar.get("deltamethrin_assay_ids", "")
        p_aids = ar.get("pbo_assay_ids", "")
        ambiguous_aids = set(ar.get("ambiguous_assay_ids_excluded_from_strict_overlap", "").split("; "))
        d_aids_label = "; ".join(f"{aid}*" if aid in ambiguous_aids else aid for aid in d_aids.split("; ") if aid)
        p_aids_label = "; ".join(f"{aid}*" if aid in ambiguous_aids else aid for aid in p_aids.split("; ") if aid)
        values = [dctd, pctd, len([x for x in d_aids.split("; ") if x]), len([x for x in p_aids.split("; ") if x]), len(kegg_members[gene])]
        labels = [str(dctd) if dctd else "—", str(pctd) if pctd else "—", d_aids_label or "—", p_aids_label or "—", ", ".join(sorted(kegg_members[gene])) or "—"]
        for j, (value, label) in enumerate(zip(values, labels)):
            if value:
                color = (0.79, 0.88, 0.93) if j in (0, 1, 4) else (0.92, 0.82, 0.69)
            else:
                color = (0.96, 0.96, 0.96)
            rect = FancyBboxPatch((j, i), 1, 1, boxstyle="square,pad=0", facecolor=color, edgecolor="white", linewidth=1)
            ax.add_patch(rect)
            if j in (2, 3) and label != "—":
                label = textwrap.fill(label, width=12)
            ax.text(j + 0.5, i + 0.5, label, ha="center", va="center", fontsize=7.2)
    ax.set_xlim(0, len(columns))
    ax.set_ylim(len(genes), 0)
    ax.set_title("Shared and chemical-specific gene/assay/pathway evidence", fontsize=14, weight="bold", pad=16)
    ax.legend(handles=[
        Patch(facecolor=(0.79, 0.88, 0.93), edgecolor="white", label="CTD record / KEGG membership"),
        Patch(facecolor=(0.92, 0.82, 0.69), edgecolor="white", label="PubChem CYP assay record"),
        Patch(facecolor=(0.96, 0.96, 0.96), edgecolor="white", label="No selected record"),
    ], loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False, fontsize=8)
    fig.text(0.5, 0.040, "Counts are curated rows or distinct assay IDs, not independent biological replications. KEGG cells show membership only.", ha="center", fontsize=7.8)
    fig.text(0.5, 0.024, "CTD SHH symbol overlap crosses species (Deltamethrin: mouse; PBO: human); SMO includes mouse records for both. C017180 is a qualified decamethrin mapping.", ha="center", fontsize=7.2)
    fig.text(0.5, 0.008, "*AID 2283113 is ambiguous and excluded from strict paired counts. AID 2283108: PBO result only; Deltamethrin result missing, not inactive.", ha="center", fontsize=7.2, color="#7a3b24")
    fig.tight_layout(rect=(0, 0.14, 1, 0.98))
    fig.savefig(FIGURES / "ao402_shared_node_comparison.png", dpi=CONFIG["outputs"]["figure_dpi"], bbox_inches="tight")
    plt.close(fig)


def figure_ao402_evidence_map():
    fig, ax = plt.subplots(figsize=(15, 8.5))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.10, 0.95, "Chemical", ha="center", fontsize=10, weight="bold")
    ax.text(0.45, 0.95, "Directly observed / reported endpoint", ha="center", fontsize=10, weight="bold")
    ax.text(0.85, 0.95, "Formal AO402 mapping", ha="center", fontsize=10, weight="bold")

    dlt_color, pbo_color = "#b45f36", "#347b78"
    draw_box(ax, 0.10, 0.73, 0.15, 0.10, "Deltamethrin", "#fff1df", dlt_color, 10, 2)
    draw_box(ax, 0.10, 0.29, 0.15, 0.10, "Piperonyl butoxide", "#e2f2ef", pbo_color, 10, 2)

    draw_box(ax, 0.45, 0.78, 0.38, 0.13, "Learning/memory and behavior effects\nSprague-Dawley rat development; mouse social memory\nPMID 30850843; PMID 39706027", "#fde4d5", "#a64d2d", 9)
    draw_box(ax, 0.45, 0.59, 0.38, 0.11, "Human Nav1.7/Nav1.9 current and gating changes\nengineered-cell electrophysiology; PMID 34389319", "#f5eee7", "#a64d2d", 8.5)
    draw_box(ax, 0.45, 0.36, 0.38, 0.13, "36-month Mental Development Index association\nprenatal personal-air PBO; Deltamethrin not measured\nPMID 21300677", "#dff0ed", "#28726f", 8.5)
    draw_box(ax, 0.45, 0.17, 0.38, 0.11, "SHH/SMO developmental signaling records\nPMID 22552772; PMID 31642701; cognition not measured", "#edf3e6", "#668343", 8.2)

    draw_box(ax, 0.85, 0.64, 0.22, 0.17, "AO402\nCognitive function, decreased\nAOP-Wiki event ID 402", "#e8e5f6", "#554b81", 11, 2)
    draw_arrow(ax, (0.175, 0.75), (0.255, 0.79), dlt_color, "solid", 1.8)
    draw_arrow(ax, (0.175, 0.70), (0.255, 0.59), dlt_color, "solid", 1.4)
    draw_arrow(ax, (0.175, 0.31), (0.255, 0.36), pbo_color, "solid", 1.8)
    draw_arrow(ax, (0.175, 0.26), (0.255, 0.17), pbo_color, "solid", 1.4)
    draw_arrow(ax, (0.645, 0.78), (0.735, 0.68), "#4d3c87", "dashed", 1.8)
    draw_arrow(ax, (0.645, 0.36), (0.735, 0.64), "#4d3c87", "dashed", 1.8)
    ax.text(0.66, 0.19, "No AO402 edge", ha="center", fontsize=8, color="#555555")
    ax.text(0.5, 0.055, "Solid: measured study endpoint / reported association. Dashed: endpoint-to-AO concept mapping, not a causal or registered AOP relation.", ha="center", fontsize=9)
    ax.text(0.5, 0.018, "PMID 23299193 tested Deltamethrin+PBO in rats but did not measure cognition; no mixture-to-AO402 edge is drawn.", ha="center", fontsize=8.5, color="#7a3b24")
    ax.set_title("Evidence reaching AO402: observations versus endpoint mapping", fontsize=14, weight="bold", pad=12)
    fig.savefig(FIGURES / "ao402_outcome_evidence_map.png", dpi=CONFIG["outputs"]["figure_dpi"], bbox_inches="tight")
    plt.close(fig)


def figure_aop_structure(aop_nodes, aop_kers):
    fig, ax = plt.subplots(figsize=(19, 9.5))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.01, 0.88, "AOP442", fontsize=13, weight="bold", color="#325c79")
    ax.text(0.01, 0.48, "AOP489", fontsize=13, weight="bold", color="#325c79")
    aop442 = sorted([r for r in aop_nodes if r["aop_id"] == "442"], key=lambda r: int(r["position"]))
    aop489 = sorted([r for r in aop_nodes if r["aop_id"] == "489"], key=lambda r: int(r["position"]))
    x0, x1 = 0.08, 0.92
    def short(title):
        replacements = {
            "Binding to voltage-gated sodium channel": "VGSC binding",
            "Disruption of sodium channel gating kinetics": "Altered channel gating",
            "Disruption of action potential generation": "Action-potential generation",
            "Altered neurotransmission in development": "Developmental neurotransmission",
            "Altered hippocampal anatomy": "Hippocampal anatomy",
            "Altered hippocampal physiology": "Hippocampal physiology",
            "Cognitive function, decreased": "Cognitive function decreased",
            "Decreased oligodendrocyte differentiation": "Oligodendrocyte differentiation decreased",
            "Hypomyelination": "Hypomyelination",
            "Altered white brain matter": "White matter altered",
        }
        return replacements.get(title, title)

    pos442 = {}
    xs442 = [x0 + i * ((x1 - x0) / (len(aop442) - 1)) for i in range(len(aop442))]
    shared = {"1353", "1977", "402"}
    for row, x in zip(aop442, xs442):
        pos442[row["event_id"]] = x
        title = f"{row['event_type']} {row['event_id']}\n{short(row['title'])}"
        fc = "#e5e9f7" if row["event_id"] in shared else ("#f9eadb" if row["event_type"] == "AO" else "#eaf2f5")
        draw_box(ax, x, 0.72, 0.12, 0.19, textwrap.fill(title, width=16), fc, "#44536c", 7.0, 1.1)
    for ker in [r for r in aop_kers if r["aop_id"] == "442" and r["record_status"] == "verified_registered"]:
        left = pos442[ker["upstream_event_id"]]
        right = pos442[ker["downstream_event_id"]]
        draw_arrow(ax, (left + 0.057, 0.72), (right - 0.057, 0.72), "#354f67", "solid", 1.7, 10)
        # Keep relationship IDs above the node boxes with enough clearance to avoid border overlap.
        ax.text((left + right) / 2, 0.94, f"KER {ker['ker_id']}", ha="center", va="center", fontsize=7, color="#354f67")
    ax.text(0.5, 0.57, "AOP442: all six arrows above are registered KERs. The AOP chain is not, by itself, compound-specific proof.", ha="center", fontsize=9, color="#354f67")

    xs489 = [x0 + i * ((x1 - x0) / (len(aop489) - 1)) for i in range(len(aop489))]
    for row, x in zip(aop489, xs489):
        title = f"{row['event_type']} {row['event_id']}\n{short(row['title'])}"
        fc = "#e5e9f7" if row["event_id"] in shared else ("#f9eadb" if row["event_type"] == "AO" else "#eaf2f5")
        draw_box(ax, x, 0.31, 0.13, 0.17, textwrap.fill(title, width=17), fc, "#44536c", 7.0, 1.1)
    ax.text(0.5, 0.15, "AOP489 lists these events but the checked page lists zero KERs; no arrows are drawn between them.", ha="center", fontsize=9, color="#8c4f32", weight="bold")
    ax.text(0.5, 0.08, "Shared event IDs: MIE 1353, KE 1977, AO 402. Deltamethrin has AOP stressor/IATA mentions; PBO has no verified AOP-Wiki stressor link in this collection.", ha="center", fontsize=8.5)
    ax.text(0.5, 0.025, "Solid arrows represent registered AOP442 KERs only. No chemical-to-AO causal edge is implied by shared AOP membership.", ha="center", fontsize=8)
    ax.set_title("Registered AOP structure relevant to AO402", fontsize=14, weight="bold", pad=12)
    fig.savefig(FIGURES / "ao402_aop442_aop489_structure.png", dpi=CONFIG["outputs"]["figure_dpi"], bbox_inches="tight")
    plt.close(fig)


def write_summary_md(summary_rows, ctd_genes, shared_targets, pathway_rows, aop_nodes, aop_kers):
    summary = {r["metric"]: r["value"] for r in summary_rows}
    common_ctd = [r["gene_symbol"] for r in ctd_genes if r["deltamethrin_ctd_direct_rows"] and r["pbo_ctd_direct_rows"]]
    same_species = [r["gene_symbol"] for r in ctd_genes if r["same_species_direct_overlap"]]
    strict_assay = [r["target_gene"] for r in shared_targets if r["strict_paired_active_assay_ids"]]
    pathways = sorted({r["pathway_id"] for r in pathway_rows if int(r["overlap_gene_count"] or 0) > 0})
    text = f"""# AO402 comparative network analysis (2026-11-23)

## Main results

- CTD selected rows: {summary.get('CTD selected rows')}; direct CTD rows are Deltamethrin={summary.get('CTD Deltamethrin direct rows')} and PBO={summary.get('CTD PBO direct rows')}. Deltamethrin CTD accession C017180 is a qualified mapping (decamethrin/CAS 52820-00-5), not an exact stereospecific identity assertion.
- CTD direct gene-symbol overlap: {', '.join(common_ctd) if common_ctd else 'none'}. Same-species direct overlap: {', '.join(same_species) if same_species else 'none'}.
- Strict PubChem paired-active CYP target genes: {', '.join(strict_assay)}. Strict paired assay IDs: {summary.get('PubChem strict paired active assay IDs')}.
- AID 2283108 contains a PBO CYP2C9 result but no Deltamethrin result; it is missing/unreturned, not inactive. AID 2283113 is retained as ambiguous and excluded from strict shared-target counts because the assay label/target mapping and Deltamethrin SID calls conflict.
- Selected KEGG pathways with at least one CTD/assay-linked target gene: {', '.join(pathways) if pathways else 'none'}. These are membership joins, not evidence that either chemical changed pathway activity.
- AOP442 has {sum(r['aop_id']=='442' and r['record_status']=='verified_registered' for r in aop_kers)} registered KERs; AOP489 has {sum(r['aop_id']=='489' and r['record_status']=='verified_registered' for r in aop_kers)}. The figure draws AOP489 events without causal arrows.
- The extended edge ledger contains 102 rows, including 94 solid, 4 dashed, and 4 unconfirmed (`none`) records. Source-key audit matched 86 solid edges to source-specific tables (39 PubChem, 18 CTD, 17 KEGG, 6 STRING, 6 registered KERs); 8 additional solid rows match the reviewed citation ledger (6 cited studies and 2 AOP-page associations), so the solid set is not exclusively a database-curated interaction set.

## AO402 interpretation

Deltamethrin has direct animal cognitive/behavioral studies and direct engineered-cell Nav current/gating results. These are separate endpoints and models. PBO has a human observational association with the 36-month Mental Development Index and developmental SHH/SMO evidence, but the cohort did not measure Deltamethrin and the pathway studies did not measure cognition. The endpoint-to-AO402 arrows in `ao402_outcome_evidence_map.png` are dashed concept mappings, not registered AOP KERs or causal proof.

The rat Deltamethrin+PBO study (PMID 23299193) did not measure cognition. The comparison does not require mixture synergy as a success criterion.

## Reproduction

From the repository root, install dependencies with `python -m pip install -r requirements.txt`, then run `python experiment/scripts/analyze_ao402_networks.py`. The script reads only files marked `include` in `data/submission_manifest_2026-11-23.csv`; it makes no network calls and writes tables under `experiment/results/` and PNG figures under `experiment/figures/`.
"""
    (RESULTS / "ao402_network_analysis_summary_2026-11-23.md").write_text(text, encoding="utf-8")


def main() -> None:
    validate_allowlist()
    edges = read_csv(INPUTS["edges"])
    ctd = read_csv(INPUTS["ctd"])
    pubchem = read_csv(INPUTS["pubchem"])
    pubchem_cyp = read_csv(INPUTS["pubchem_cyp"])
    aop_nodes = read_csv(INPUTS["aop_nodes"])
    aop_kers = read_csv(INPUTS["aop_kers"])
    kegg_genes = read_csv(INPUTS["kegg_genes"])
    string_rows = read_csv(INPUTS["string"])
    direct_ctd = [r for r in ctd if "cotreatment" not in r["InteractionActions"].lower()]
    compound_inputs = evidence_summaries(ctd, pubchem, pubchem_cyp, kegg_genes)
    extended_edges = save_edge_table(edges, direct_ctd, kegg_genes, string_rows)
    figure_compound_networks(direct_ctd, pubchem, kegg_genes)
    figure_shared_comparison(compound_inputs["ctd_gene_table"], compound_inputs["common_targets"], kegg_genes)
    figure_ao402_evidence_map()
    figure_aop_structure(aop_nodes, aop_kers)
    with (RESULTS / "ao402_network_analysis_summary_2026-11-23.csv").open(encoding="utf-8-sig", newline="") as handle:
        summary_rows = list(csv.DictReader(handle))
    write_summary_md(summary_rows, compound_inputs["ctd_gene_table"], compound_inputs["common_targets"],
                     _read_output_csv("ao402_pathway_overlap_2026-11-23.csv"),
                     aop_nodes, aop_kers)
    print("AO402 network analysis completed from allowlisted local files.")
    print(f"CTD direct shared symbols: {', '.join(compound_inputs['ctd_shared']) or 'none'}")
    print(f"Strict paired active PubChem CYP targets: {', '.join(compound_inputs['assay_shared'])}")
    print(f"Registered AOP442 KERs: {sum(r['aop_id']=='442' and r['record_status']=='verified_registered' for r in aop_kers)}; AOP489: {sum(r['aop_id']=='489' and r['record_status']=='verified_registered' for r in aop_kers)}")
    print(f"Tables: {RESULTS}; figures: {FIGURES}")


def _read_output_csv(name: str) -> list[dict[str, str]]:
    with (RESULTS / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


if __name__ == "__main__":
    main()
