#!/usr/bin/env python3
"""Create audited, readable AO402 figure updates from allowlisted project tables."""
from __future__ import annotations

import csv
import json
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/processed"
RESULTS = ROOT / "experiment/results"
FIGURES = ROOT / "experiment/figures"
MANIFEST = ROOT / "data/submission_manifest_2026-11-23.csv"
COLORS = {"Deltamethrin": "#B6532E", "PBO": "#287A78", "shared": "#52668C", "context": "#777777"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 16,
                     "axes.labelsize": 11, "legend.fontsize": 10, "savefig.facecolor": "white",
                     "figure.facecolor": "white", "svg.fonttype": "none", "pdf.fonttype": 42})
plt.rcParams["svg.hashsalt"] = "ao402-figure-set-v2"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def require_allowlisted(paths: list[Path]) -> None:
    allowed = {r["path"] for r in read_csv(MANIFEST) if r["github_status"] == "include"}
    for path in paths:
        rel = path.relative_to(ROOT).as_posix()
        if rel not in allowed:
            raise ValueError(f"Input is not GitHub-allowlisted: {rel}")


def save(fig, stem: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    options = (("png", {"dpi": 300}, None),
               ("pdf", {}, {"CreationDate": None, "ModDate": None, "Creator": "AO402 figure generator"}),
               ("svg", {}, {"Date": None, "Creator": "AO402 figure generator"}))
    for suffix, kwargs, metadata in options:
        fig.savefig(FIGURES / f"{stem}.{suffix}", bbox_inches="tight", pad_inches=0.16,
                    metadata=metadata, **kwargs)
    plt.close(fig)


def add_box(ax, xy, wh, label, *, fc="#F4F6F8", ec="#44536C", fs=11, lw=1.4):
    x, y = xy
    w, h = wh
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.02",
                                facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3))
    ax.text(x+w/2, y+h/2, label, ha="center", va="center", fontsize=fs, zorder=4)


def add_arrow(ax, start, end, color="#45515E", *, style="solid", lw=1.6, rad=0):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13,
                                 linewidth=lw, linestyle=style, color=color,
                                 connectionstyle=f"arc3,rad={rad}", zorder=2))


def clean(ax):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")


def figure_aop(nodes, kers):
    fig, axs = plt.subplots(1, 2, figsize=(8.5, 10.5), gridspec_kw={"width_ratios": [1.08, .92]})
    titles = {r["event_id"]: r["title"] for r in nodes}
    for ax, aop in zip(axs, ("442", "489")):
        subset = sorted((r for r in nodes if r["aop_id"] == aop), key=lambda r: int(r["position"]))
        clean(ax)
        ax.set_title(f"AOP {aop}", fontsize=14, weight="bold", pad=12)
        top, bottom = .88, .17
        ys = [top-i*(top-bottom)/max(1, len(subset)-1) for i in range(len(subset))]
        for row, y in zip(subset, ys):
            label = f"{row['event_type']} {row['event_id']}\n{textwrap.fill(titles[row['event_id']], width=21)}"
            fc = "#E8EBF8" if row["event_type"] in {"MIE", "AO"} else "#EAF2F5"
            add_box(ax, (.08, y-.052), (.74, .104), label, fc=fc, fs=11.5)
        if aop == "442":
            pos = {r["event_id"]: y for r, y in zip(subset, ys)}
            regs = [r for r in kers if r["aop_id"] == "442" and r["record_status"] == "verified_registered"]
            for row in regs:
                y1 = pos[row["upstream_event_id"]]-.046
                y2 = pos[row["downstream_event_id"]]+.046
                add_arrow(ax, (.5, y1), (.5, y2), COLORS["shared"], lw=1.8)
                ax.text(.835, (y1+y2)/2, f"KER {row['ker_id']}", va="center", ha="left", fontsize=10.0,
                        color=COLORS["shared"], bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
            ax.text(.5, .035, "6 registered KERs; not chemical-specific evidence.",
                    ha="center", va="bottom", fontsize=8.2)
        else:
            ax.text(.5, .035, "0 registered KERs; events are unconnected.",
                    ha="center", va="bottom", fontsize=8.2, color="#8A4D31")
    fig.suptitle("AOP-Wiki event structure relevant to AO402", fontsize=15, weight="bold", y=.99)
    save(fig, "ao402_aop442_aop489_structure_v2")


def figure_compound(compound, ctd, pubchem, kegg, pathway_meta, focus_pathways):
    chem_id = "C017180" if compound == "Deltamethrin" else "D010882"
    ctd_rows = [r for r in ctd if r["ChemicalID"] == chem_id and r.get("GeneSymbol")]
    ctd_genes = {}
    for row in ctd_rows:
        ctd_genes.setdefault(row["GeneSymbol"], []).append(row)
    cid = "40585" if compound == "Deltamethrin" else "5794"
    assay_genes = {}
    for row in pubchem:
        gene = row.get("target_gene", "")
        if row["pubchem_cid"] == cid and gene and gene != "not assigned":
            assay_genes.setdefault(gene, []).append(row)
    pathways = {r["pathway_id"]: r["name"].replace(" - Homo sapiens (human)", "") for r in pathway_meta}
    gene_paths = {}
    for row in kegg:
        if row["pathway_id"] in focus_pathways and row["pathway_id"] in pathways:
            gene_paths.setdefault(row["gene_symbol"], set()).add(row["pathway_id"])
    # Keep the figure focused. Detailed IDs and assay conditions remain in the evidence tables.
    priority = ["CYP2C9", "CYP2D6", "CYP2C19", "SCN1A", "SCN2A", "SCN8A", "BDNF", "CAMK2A", "SHH", "SMO"]
    genes = [g for g in priority if g in ctd_genes or g in assay_genes]
    pathways_used = sorted({p for g in genes for p in gene_paths.get(g, set())})
    fig, ax = plt.subplots(figsize=(8.5, 10))
    clean(ax)
    ax.set_title(f"{compound}: selected target and pathway records", fontsize=15, weight="bold", pad=14)
    ax.text(.15, .93, "Chemical", ha="center", fontsize=11.5, weight="bold")
    ax.text(.50, .93, "Gene / protein record", ha="center", fontsize=11.5, weight="bold")
    ax.text(.86, .93, "KEGG pathway membership", ha="center", fontsize=11.5, weight="bold")
    add_box(ax, (.035, .47), (.22, .10), compound,
            fc="#FFF0E2" if compound == "Deltamethrin" else "#E3F3EF", ec=COLORS[compound], fs=13, lw=2)
    ytop, ybot = .84, .25
    ymap = {g: ytop-i*(ytop-ybot)/max(1, len(genes)-1) for i, g in enumerate(genes)}
    path_y = {p: .82-i*(.62/max(1, len(pathways_used)-1)) for i, p in enumerate(pathways_used)}
    for gene in genes:
        details = []
        if gene in ctd_genes:
            details.append("CTD")
        if gene in assay_genes:
            aids = ", ".join(sorted({r["assay_id"] for r in assay_genes[gene] if r["assay_id"] != "2283113"}))
            if aids:
                details.append(f"AID {aids}" if len(aids) <= 11 else "multiple AIDs")
        info = textwrap.fill(" | ".join(details), width=24) if details else ""
        label = gene + ("\n" + info if info else "")
        add_box(ax, (.34, ymap[gene]-.026), (.33, .052), label, fc="#E8EEF5", fs=10.2)
        add_arrow(ax, (.255, .52), (.335, ymap[gene]), COLORS[compound], lw=1.35)
        for path in sorted(gene_paths.get(gene, set())):
            if path not in path_y:
                continue
            if not any(p.get_gid() == path for p in ax.patches):
                label = f"{path}\n{textwrap.fill(pathways[path], width=19)}"
                patch = FancyBboxPatch((.73, path_y[path]-.06), .25, .12,
                                       boxstyle="round,pad=0.004,rounding_size=0.02",
                                       facecolor="#F0F1F3", edgecolor="#777777", linewidth=1.2, zorder=3)
                patch.set_gid(path)
                ax.add_patch(patch)
                ax.text(.855, path_y[path], label, ha="center", va="center", fontsize=10.0, zorder=4)
            add_arrow(ax, (.67, ymap[gene]), (.725, path_y[path]), COLORS["context"], lw=.85)
    ax.legend(handles=[Patch(facecolor="#E8EEF5", edgecolor="#44536C", label="CTD or PubChem source record"),
                       Patch(facecolor="#F0F1F3", edgecolor="#777777", label="KEGG gene membership")],
              loc="lower center", bbox_to_anchor=(.5, .105), ncol=2, frameon=False, fontsize=9.6)
    caveat = ("CTD C017180 is decamethrin (CAS 52820-00-5); mapping to stereospecific deltamethrin is qualified. "
              if compound == "Deltamethrin" else "CTD co-treatment-only rows are excluded. ")
    extra = " *AID 2283113 is ambiguous and excluded from strict shared-active evidence. " if compound == "Deltamethrin" else ""
    ax.text(.5, .035, textwrap.fill(caveat + extra + "KEGG edges indicate membership, not chemical-induced pathway activity.", width=105),
            ha="center", fontsize=8.8)
    save(fig, "ao402_" + ("deltamethrin" if compound == "Deltamethrin" else "pbo") + "_targets_pathways_v2")


def figure_shared_network():
    fig, ax = plt.subplots(figsize=(8.5, 9.5))
    clean(ax)
    ax.set_title("Shared biological records: Deltamethrin and PBO", fontsize=15, weight="bold", pad=14)
    add_box(ax, (.015, .44), (.24, .12), "Deltamethrin\nPubChem CID 40585", fc="#FFF0E2", ec=COLORS["Deltamethrin"], fs=10.5, lw=2)
    add_box(ax, (.745, .44), (.24, .12), "PBO\nPubChem CID 5794", fc="#E3F3EF", ec=COLORS["PBO"], fs=10.5, lw=2)
    items = [
        ("CYP2C9", "AID 2284391: Active in both\nAID 2283108: PBO only; DLT no result"),
        ("CYP2D6", "AIDs 2283107 and 2284394: Active in both\nDifferent assay systems"),
        ("CYP2C19", "AID 2284395: Active in both\nAID 2283113 ambiguous; excluded"),
        ("SHH", "CTD symbol overlap\nDeltamethrin: mouse; PBO: human"),
        ("SMO", "CTD overlap\nMouse records for both chemicals"),
    ]
    ys = [.82, .65, .48, .31, .14]
    for (gene, note), y in zip(items, ys):
        add_box(ax, (.34, y-.055), (.32, .11), f"{gene}\n{textwrap.fill(note, width=28)}", fc="#EEF0F7", ec=COLORS["shared"], fs=10.3)
        add_arrow(ax, (.255, .50), (.335, y), COLORS["Deltamethrin"], lw=1.45, rad=.025 if y > .5 else -.025)
        add_arrow(ax, (.745, .50), (.665, y), COLORS["PBO"], lw=1.45, rad=-.025 if y > .5 else .025)
    ax.legend(handles=[Patch(facecolor=COLORS["Deltamethrin"], edgecolor=COLORS["Deltamethrin"], label="Deltamethrin source records"),
                       Patch(facecolor=COLORS["PBO"], edgecolor=COLORS["PBO"], label="PBO source records")],
              loc="upper center", bbox_to_anchor=(.5, .94), ncol=2, frameon=False, fontsize=9.4)
    ax.text(.5, .066, "Separate source records do not imply chemical interaction or an AO402 mechanism.",
            ha="center", fontsize=8.8)
    caveat = ("AID 2283113 is ambiguous and excluded; AID 2283108 has PBO data but no returned Deltamethrin row. "
              "CTD C017180 is decamethrin, with only a qualified mapping to stereospecific Deltamethrin; SHH species differ.")
    ax.text(.5, .022, textwrap.fill(caveat, width=105),
            ha="center", va="center", fontsize=8.0, color="#8B4D31")
    save(fig, "ao402_common_biological_associations_v1")


def figure_outcome():
    # Reserve a dedicated lower band for the legend and footer. The previous
    # axes-relative legend anchor intruded into the final SHH/SMO node because
    # its three-line label extended below the fixed-height box.
    fig, ax = plt.subplots(figsize=(8.5, 8.8))
    clean(ax)
    ax.set_title("AO402 evidence: observed findings and analyst mapping", fontsize=15, weight="bold", pad=14)
    add_box(ax, (.02, .66), (.22, .12), "Deltamethrin", fc="#FFF0E2", ec=COLORS["Deltamethrin"], fs=11, lw=2)
    add_box(ax, (.02, .27), (.22, .12), "Piperonyl\nbutoxide", fc="#E3F3EF", ec=COLORS["PBO"], fs=10.5, lw=2)
    observed = [
        (.60, .80, "Animal learning, memory and behavior\nPMIDs 30850843; 39706027", "#FCE9DC"),
        (.60, .62, "Human Nav1.7 / Nav1.9 current and gating\nEngineered-cell study: PMID 34389319", "#F1ECE7"),
        (.60, .44, "Prenatal PBO exposure and 36-month MDI association\nPMID 21300677; observational; DLT not measured", "#E2F1EE"),
        (.60, .27, "SHH / SMO developmental records\nPMIDs 22552772; 31642701; cognition not measured", "#ECF2E5"),
    ]
    for x, y, label, fc in observed:
        wrapped = "\n".join(textwrap.fill(line, width=31) for line in label.split("\n"))
        add_box(ax, (x-.19, y-.075), (.38, .15), wrapped, fc=fc, fs=9.8)
    add_box(ax, (.82, .47), (.17, .20), "AO402\nCognitive\nfunction\ndecreased", fc="#E9E5F7", ec="#554B81", fs=10.0, lw=1.8)
    add_arrow(ax, (.22, .72), (.395, .80), COLORS["Deltamethrin"], lw=1.7)
    add_arrow(ax, (.22, .69), (.395, .62), COLORS["Deltamethrin"], lw=1.7)
    add_arrow(ax, (.22, .33), (.395, .44), COLORS["PBO"], lw=1.7)
    add_arrow(ax, (.22, .31), (.395, .27), COLORS["PBO"], lw=1.7)
    add_arrow(ax, (.79, .80), (.815, .61), "#554B81", style="dashed", lw=1.7)
    add_arrow(ax, (.79, .44), (.815, .54), "#554B81", style="dashed", lw=1.7)
    ax.text(.5, .91, "No direct CYP / SHH / SMO to AO402 relationship is drawn.", ha="center", fontsize=9.0, color="#555555")
    ax.legend(handles=[Patch(facecolor="white", edgecolor="#555555", label="Solid: reported endpoint or association; not proof of causality"),
                       Patch(facecolor="white", edgecolor="#554B81", linestyle="dashed", label="Dashed: analyst endpoint-to-AO concept mapping")],
              loc="lower center", bbox_to_anchor=(.5, .105), ncol=1, frameon=False, fontsize=9.0)
    ax.text(.5, .025, "AOP442 has six registered KERs; AOP489 has none in the checked extract. The mixture study did not measure cognition.",
            ha="center", fontsize=8.9)
    save(fig, "ao402_outcome_evidence_map_v2")


def figure_shared_matrix(ctd_cmp):
    genes = ["CYP2C9", "CYP2D6", "CYP2C19", "SHH", "SMO"]
    cols = ["DLT paired\nActive AID", "PBO paired\nActive AID", "CTD DLT\nrows", "CTD PBO\nrows", "CTD species\nmatch"]
    ctd = {r["gene_symbol"]: r for r in ctd_cmp}
    vals = {
        "CYP2C9": ["2284391", "2284391", "-", "-", "N/A"],
        "CYP2D6": ["2283107;\n2284394", "2283107;\n2284394", "-", "-", "N/A"],
        "CYP2C19": ["2284395", "2284395", "-", "-", "N/A"],
        "SHH": ["-", "-", f"{ctd.get('SHH', {}).get('deltamethrin_ctd_direct_rows', '1')} (mouse)",
                f"{ctd.get('SHH', {}).get('pbo_ctd_direct_rows', '2')} (human)", "No"],
        "SMO": ["-", "-", f"{ctd.get('SMO', {}).get('deltamethrin_ctd_direct_rows', '1')} (mouse)",
                f"{ctd.get('SMO', {}).get('pbo_ctd_direct_rows', '6')} (mouse)", "Yes*"],
    }
    fig, ax = plt.subplots(figsize=(8.5, 7))
    clean(ax)
    ax.set_title("Evidence type and species for shared candidate nodes", fontsize=15, weight="bold", pad=15)
    left, top, cw, rh = .20, .79, .155, .125
    for j, col in enumerate(cols):
        ax.text(left+j*cw+cw/2, top+.075, col, ha="center", va="bottom", fontsize=10.0, weight="bold")
    for i, gene in enumerate(genes):
        y = top-(i+1)*rh
        ax.text(left-.03, y+rh/2, gene, ha="right", va="center", fontsize=11, weight="bold")
        for j, value in enumerate(vals[gene]):
            active = j < 2 and value != "-"
            has_ctd = j in (2, 3) and value != "-"
            fc = "#E7EEF6" if active else ("#EEF2E8" if has_ctd or value in {"Yes*", "No"} else "#F4F4F4")
            ax.add_patch(FancyBboxPatch((left+j*cw, y), cw-.008, rh-.008, boxstyle="square,pad=0",
                                        facecolor=fc, edgecolor="white"))
            ax.text(left+j*cw+(cw-.008)/2, y+(rh-.008)/2, value, ha="center", va="center", fontsize=10.0)
    ax.text(.5, .095, "Paired Active AIDs are separate chemical assay records, not a direct interaction. '-' means no selected record.",
            ha="center", fontsize=9.0)
    ax.text(.5, .045, "SHH overlaps across species; SMO has records for both in mouse. *Species match does not mean same experiment.",
            ha="center", fontsize=9.0)
    save(fig, "ao402_shared_candidate_evidence_matrix_v1")


def write_comparison_table():
    rows = [
        {"node": "CYP2C9", "evidence_source": "PubChem BioAssay", "record_ids": "AID 2284391", "deltamethrin_evidence": "Active", "pbo_evidence": "Active", "same_assay_active_for_both": "yes", "same_species": "human assay metadata", "uncertainty": "AID 2283108: PBO result only; DLT no returned result", "interpretation": "Same AID has Active records for each compound; not chemical interaction evidence."},
        {"node": "CYP2D6", "evidence_source": "PubChem BioAssay", "record_ids": "AID 2283107; AID 2284394", "deltamethrin_evidence": "Active", "pbo_evidence": "Active", "same_assay_active_for_both": "yes, in each listed AID", "same_species": "human target; distinct assay systems", "uncertainty": "Assay/model details differ", "interpretation": "Assay overlap across compounds, not a shared biological experiment."},
        {"node": "CYP2C19", "evidence_source": "PubChem BioAssay", "record_ids": "AID 2284395", "deltamethrin_evidence": "Active", "pbo_evidence": "Active", "same_assay_active_for_both": "yes", "same_species": "human assay metadata", "uncertainty": "AID 2283113 ambiguous and excluded", "interpretation": "AID 2284395 supports same-assay active calls."},
        {"node": "SHH", "evidence_source": "CTD", "record_ids": "CTD chemical-gene rows", "deltamethrin_evidence": "recorded under C017180", "pbo_evidence": "recorded", "same_assay_active_for_both": "not applicable", "same_species": "no: mouse vs human", "uncertainty": "C017180 is decamethrin, qualified mapping", "interpretation": "Symbol-level CTD overlap only; species differ."},
        {"node": "SMO", "evidence_source": "CTD", "record_ids": "CTD chemical-gene rows", "deltamethrin_evidence": "recorded under C017180", "pbo_evidence": "recorded", "same_assay_active_for_both": "not applicable", "same_species": "mouse records for both", "uncertainty": "Not the same experiment; C017180 mapping qualified", "interpretation": "Species-matched symbol overlap, not same-study confirmation."},
    ]
    out = RESULTS / "ao402_common_node_comparison_v1.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    paths = [DATA / name for name in (
        "ao402_ctd_neuro_metabolism_records_2026-11-23.csv",
        "ao402_pubchem_assay_results_2026-11-23.csv",
        "ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv",
        "aopwiki_ao402_nodes_2026-11-23.csv",
        "aopwiki_ao442_aop489_ker_2026-11-23.csv",
        "kegg_pathway_genes_rest_2026-11-19.csv",
        "kegg_pathway_metadata_corrected_2026-11-19.csv")]
    paths += [RESULTS / "ao402_ctd_gene_comparison_2026-11-23.csv",
              RESULTS / "ao402_solid_edge_source_audit_2026-11-23.csv",
              ROOT / "experiment/config/ao402_network_analysis.json"]
    require_allowlisted(paths)
    tables = [read_csv(p) for p in paths]
    ctd, pubchem, cyp, nodes, kers, kegg, meta, ctd_cmp, solid_audit, config = tables
    assert sum(r["aop_id"] == "442" and r["record_status"] == "verified_registered" for r in kers) == 6
    assert sum(r["aop_id"] == "489" and r["record_status"] == "verified_registered" for r in kers) == 0
    assert any(r["AssayID"] == "2283108" and r["Chemical"] == "Deltamethrin" and r["Outcome"] == "not_returned_no_result" for r in cyp)
    assert all(r["audit_status"] not in {"mismatch", "no_source_match"} for r in solid_audit)
    write_comparison_table()
    focus = set(json.loads((ROOT / "experiment/config/ao402_network_analysis.json").read_text(encoding="utf-8"))["focus_pathways"])
    figure_aop(nodes, kers)
    figure_compound("Deltamethrin", ctd, pubchem, kegg, meta, focus)
    figure_compound("PBO", ctd, pubchem, kegg, meta, focus)
    figure_shared_network()
    figure_shared_matrix(ctd_cmp)
    figure_outcome()
    print("Created six figure concepts (PNG/PDF/SVG each) and the common-node comparison CSV.")


if __name__ == "__main__":
    main()
