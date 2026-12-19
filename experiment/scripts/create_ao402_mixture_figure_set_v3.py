#!/usr/bin/env python3
"""Create audited, readable AO402 figure updates from allowlisted project tables."""
from __future__ import annotations

import csv
import json
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch
from matplotlib.lines import Line2D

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
    save(fig, "ao402_aop442_aop489_structure_v3")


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
    save(fig, "ao402_" + ("deltamethrin" if compound == "Deltamethrin" else "pbo") + "_targets_pathways_v3")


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
    save(fig, "ao402_common_biological_associations_v3")


def figure_outcome():
    """High-contrast AO402 map with endpoints in compact, non-overlapping nodes."""
    fig,ax=plt.subplots(figsize=(11,8.8)); clean(ax)
    ax.set_title("AO402 evidence map: measured findings and untested links",fontsize=16,weight="bold",pad=14)
    # Compound nodes
    add_box(ax,(.025,.76),(.19,.10),"Deltamethrin",fc="#FFF0E2",ec=COLORS["Deltamethrin"],fs=11.5,lw=2)
    add_box(ax,(.025,.40),(.19,.10),"Piperonyl butoxide",fc="#E3F3EF",ec=COLORS["PBO"],fs=11.0,lw=2)
    # Observed study endpoints: short labels, details remain in the evidence table.
    nodes=[
        (.34,.79,.39,.12,"Animal learning / memory\nPMIDs 30850843; 39706027\nDeltamethrin alone","#FCE9DC"),
        (.34,.60,.39,.12,"Human Nav1.7 / Nav1.9 current findings\nPMID 34389319; engineered cells","#F1ECE7"),
        (.34,.39,.39,.14,"Prenatal PBO / child MDI association\nPMID 21300677\nobservational; DLT not measured","#E2F1EE"),
        (.34,.15,.39,.15,"Mouse DLT + PBO: oxidative products reduced;\nmetabolism delayed / sensitivity increased\nWHO/IPCS; exact conditions unavailable","#F9EBD9")]
    for x,y,w,h,label,fc in nodes: add_box(ax,(x,y),(w,h),label,fc=fc,fs=9.6,lw=1.4)
    add_box(ax,(.815,.61),(.165,.19),"AO402\nDecreased\ncognitive function",fc="#E9E5F7",ec="#514583",fs=10.8,lw=2)
    add_box(ax,(.80,.19),(.18,.15),"Mixture-to-cognition\nmechanism hypothesis\nNOT TESTED",fc="#FFF8E8",ec="#9A6A1A",fs=9.6,lw=1.6)
    # Solid arrows terminate at actual measured/source-recorded endpoint boxes.
    add_arrow(ax,(.215,.82),(.335,.85),COLORS["Deltamethrin"],lw=1.9)
    add_arrow(ax,(.215,.80),(.335,.66),COLORS["Deltamethrin"],lw=1.9)
    add_arrow(ax,(.215,.45),(.335,.46),COLORS["PBO"],lw=1.9)
    add_arrow(ax,(.215,.43),(.335,.22),COLORS["PBO"],lw=1.9)
    # High-contrast dashed concept mapping stops before the AO402 node border.
    dash=(0,(9,5))
    for a,b,rad in [((.73,.85),(.805,.75),-.08),((.73,.46),(.805,.66),.08)]:
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=16,linewidth=3.4,
            linestyle=dash,color="#39266F",connectionstyle=f"arc3,rad={rad}",zorder=2))
    ax.text(.772,.88,"concept map",ha="center",va="center",fontsize=9.2,color="#39266F",
            bbox={"boxstyle":"round,pad=.2","facecolor":"white","edgecolor":"#9A8CBD"})
    # Co-exposure metabolism is connected only to a stated, untested hypothesis box.
    ax.add_patch(FancyArrowPatch((.73,.20),(.795,.25),arrowstyle="-|>",mutation_scale=15,linewidth=3.4,
        linestyle=dash,color="#8D5A10",connectionstyle="arc3,rad=-.08",zorder=2))
    ax.text(.5,.96,"No measured co-exposure cognition outcome or CYP/SHH/SMO-to-AO402 causal path was identified.",
            ha="center",fontsize=10,color="#444444")
    ax.legend(handles=[Line2D([0],[0],color="#45515E",linewidth=2.3,linestyle="-",label="Solid: recorded result at stated endpoint"),
                       Line2D([0],[0],color="#39266F",linewidth=3.4,linestyle=dash,label="Dashed: conceptual mapping; not causal")],
              loc="lower center",bbox_to_anchor=(.5,.065),ncol=2,frameon=False,fontsize=8.7,handlelength=3.4)
    ax.text(.5,.012,"Observational association is not proof of causality. The 28-day rat mixture study reported no cognition test.",ha="center",fontsize=8.6,color="#555555")
    save(fig,"ao402_outcome_evidence_map_v3")


def figure_mixture_mechanism(evidence):
    """Aligned evidence network separating assay overlap, metabolism, and AO402."""
    by_id={r["evidence_id"]:r for r in evidence}
    required={"MIX-MOUSE-OX","MIX-MOUSE-SENS","MIX-MOUSE-INHIBITOR-RETENTION-ARCHIVE",
              "DLT-RAT-CYP-CES","DLT-HUMAN-ISOFORM","DLT-HUMAN-RAT-MICROSOME-DIFFERENCE",
              "DLT-HUMAN-RAT-PLASMA-ESTERASE",
              "DLT-HUMAN-CYP2C9-NEG","RAT-CYP-MODIFIER-NEURO","PBO-HUMAN-ANTIPYRINE",
              "DLT-AO402-SINGLE","PBO-AO402-EPID"}
    if not required.issubset(by_id): raise ValueError(f"Missing evidence rows: {sorted(required-set(by_id))}")
    fig,ax=plt.subplots(figsize=(18,12)); clean(ax)
    ax.set_title("Shared CYP assay records, species-specific metabolism, and AO402",fontsize=15.5,weight="bold",pad=14)
    ax.text(.33,.94,"Same-AID Active assay records only; no proof of inhibition or turnover. Observational links are not causal.",
            ha="center",fontsize=9.6,color="#35445A")
    # Three aligned target rows; compound assay records connect only to their named CYP assay node.
    rows=[
        (.73,"CYP2C9","AID 2284391","Godin et al.: human CYP2C9 did not metabolize DLT in that assay."),
        (.51,"CYP2C19","AID 2284395","Human expressed-enzyme DLT turnover reported for CYP2C19."),
        (.29,"CYP2D6","AIDs 2283107 / 2284394","DLT substrate status is unresolved from these assay calls."),
    ]
    for y,target,aid,note in rows:
        add_box(ax,(.025,y+.075),(.16,.075),"Deltamethrin\nActive",fc="#FFF0E2",ec=COLORS["Deltamethrin"],fs=8.7,lw=1.4)
        add_box(ax,(.025,y-.015),(.16,.075),"PBO\nActive",fc="#E3F3EF",ec=COLORS["PBO"],fs=8.7,lw=1.4)
        add_box(ax,(.25,y+.005),(.18,.12),f"{target}\n{aid}",fc="#E9EEF8",fs=9.0,lw=1.4)
        add_arrow(ax,(.185,y+.112),(.245,y+.095),COLORS["Deltamethrin"],lw=1.5)
        add_arrow(ax,(.185,y+.022),(.245,y+.035),COLORS["PBO"],lw=1.5)
        ax.text(.45,y+.065,textwrap.fill(note, width=38),ha="left",va="center",fontsize=8.6,color="#3F4852")
    # AO402 panel is independent of the CYP rows; only endpoint observations map conceptually to AO402.
    ax.text(.875,.94,"AO402-related observations\n(no CYP-to-AO402 edge)",ha="center",fontsize=9.4,color="#514583")
    add_box(ax,(.79,.73),(.19,.12),"Deltamethrin alone\ndevelopmental learning / memory\nPMID 30850843",fc="#FCE9DC",fs=8.6)
    add_box(ax,(.79,.51),(.19,.12),"PBO prenatal MDI\nobservational association\nPMID 21300677",fc="#E2F1EE",fs=8.6)
    add_box(ax,(.82,.29),(.16,.15),"AO402\nDecreased\ncognitive function",fc="#E9E5F7",ec="#514583",fs=9.6,lw=2)
    dash=(0,(9,5))
    add_arrow(ax,(.885,.73),(.885,.445),"#39266F",style=dash,lw=3.4)
    add_arrow(ax,(.91,.51),(.91,.445),"#39266F",style=dash,lw=3.4,rad=.02)
    ax.text(.77,.65,"concept\nmap only",ha="center",fontsize=8.0,color="#39266F",
            bbox={"boxstyle":"round,pad=.16","facecolor":"white","edgecolor":"#9A8CBD"})
    # Evidence notes occupy a separate lower band; no text lies under an edge.
    add_box(ax,(.025,.07),(.29,.14),"Species / pathway caveat\nRat liver CYP and rat serum CE both contribute in tested systems.\nHuman liver CES1/2 dominate; human serum CE activity is very low/absent\nin the cited assay. One human scaling estimated ~2% CYP; a separate\nEPA MRID could not calculate a human CYP rate.",fc="#F5F1E8",fs=7.1)
    add_box(ax,(.345,.07),(.29,.14),"Direct mouse co-exposure observation\nWHO/IPCS reports less oxidation, delayed metabolism\nand increased sensitivity. EPA archive reports lower\nexcretion and ~0.5 ppm brain label after inhibitor\ntreatment; value is not PBO-specific.",fc="#F9EBD9",fs=7.8)
    add_box(ax,(.665,.07),(.31,.14),"Direction and human relevance unresolved\nCYP induction potentiated acute rat behavior (not PBO;\nPMID 12504175). PBO 0.71 mg/kg did not change\nantipyrine metabolism in 9 men (WHO/JMPR, 1992).",fc="#F2F5F7",fs=7.9)
    # The mixture bridge is shown as an untested proposition, not linked to AO402 as an observation.
    ax.text(.5,.245,"Untested hypothesis: PBO-related changes in parent/metabolite exposure could modify CNS effects; no co-exposure cognition study.",
            ha="center",fontsize=8.8,color="#80520E",
            bbox={"boxstyle":"round,pad=.25","facecolor":"#FFF8E8","edgecolor":"#C19552"})
    ax.legend(handles=[Line2D([0],[0],color="#45515E",linewidth=2.2,linestyle="-",label="Solid: observed result"),
                       Line2D([0],[0],color="#39266F",linewidth=3.4,linestyle=dash,label="Dashed: concept mapping only")],
              loc="lower center",bbox_to_anchor=(.5,.018),ncol=2,frameon=False,fontsize=8.5,handlelength=3.2)
    save(fig,"ao402_mixture_cyp_ao402_hypothesis_v1")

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
    save(fig, "ao402_shared_candidate_evidence_matrix_v3")


def write_comparison_table():
    rows = [
        {"node": "CYP2C9", "evidence_source": "PubChem BioAssay", "record_ids": "AID 2284391", "deltamethrin_evidence": "Active", "pbo_evidence": "Active", "same_assay_active_for_both": "yes", "same_species": "human assay metadata", "uncertainty": "AID 2283108: PBO result only; DLT no returned result", "interpretation": "Same AID has Active records for each compound; not chemical interaction evidence."},
        {"node": "CYP2D6", "evidence_source": "PubChem BioAssay", "record_ids": "AID 2283107; AID 2284394", "deltamethrin_evidence": "Active", "pbo_evidence": "Active", "same_assay_active_for_both": "yes, in each listed AID", "same_species": "human target; distinct assay systems", "uncertainty": "Assay/model details differ", "interpretation": "Assay overlap across compounds, not a shared biological experiment."},
        {"node": "CYP2C19", "evidence_source": "PubChem BioAssay", "record_ids": "AID 2284395", "deltamethrin_evidence": "Active", "pbo_evidence": "Active", "same_assay_active_for_both": "yes", "same_species": "human assay metadata", "uncertainty": "AID 2283113 ambiguous and excluded", "interpretation": "AID 2284395 supports same-assay active calls."},
        {"node": "SHH", "evidence_source": "CTD", "record_ids": "CTD chemical-gene rows", "deltamethrin_evidence": "recorded under C017180", "pbo_evidence": "recorded", "same_assay_active_for_both": "not applicable", "same_species": "no: mouse vs human", "uncertainty": "C017180 is decamethrin, qualified mapping", "interpretation": "Symbol-level CTD overlap only; species differ."},
        {"node": "SMO", "evidence_source": "CTD", "record_ids": "CTD chemical-gene rows", "deltamethrin_evidence": "recorded under C017180", "pbo_evidence": "recorded", "same_assay_active_for_both": "not applicable", "same_species": "mouse records for both", "uncertainty": "Not the same experiment; C017180 mapping qualified", "interpretation": "Species-matched symbol overlap, not same-study confirmation."},
    ]
    out = RESULTS / "ao402_common_node_comparison_v2.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_mixture_edge_ledger(evidence, cyp_rows):
    """Create a sourced ledger; assay edges retain each AID/SID/value separately."""
    by_id={r["evidence_id"]:r for r in evidence}
    edges=[]
    fields=["source","target","relation","line_style","evidence_id","assay_id","sid","chemical_id",
            "gene_or_protein_id","species","model","conditions","measurement","value","unit",
            "reported_result","source_record_id","source_url","verification_status","edge_note"]
    def add(src,dst,rel,style,eid,detail):
        r=by_id[eid]
        edges.append({"source":src,"target":dst,"relation":rel,"line_style":style,"evidence_id":eid,
                      "assay_id":"","sid":"","chemical_id":"","gene_or_protein_id":"",
                      "species":r["species"],"model":r["model_or_material"],
                      "conditions":r["exposure_or_assay_conditions"],"measurement":r["endpoint"],
                      "value":r["value"],"unit":r["unit"],"reported_result":r["reported_result"],
                      "source_record_id":r["source_record_id"],"source_url":r["source_url"],
                      "verification_status":r["verification_status"],"edge_note":detail})
    # Source-recorded paired PubChem CYP assay calls; preserve AID, SID, value and missing model details.
    aid_targets={"2284391":"CYP2C9","2284395":"CYP2C19","2283107":"CYP2D6","2284394":"CYP2D6"}
    for row in cyp_rows:
        aid=row.get("AssayID","")
        if aid not in aid_targets or row.get("Outcome")!="Active" or row.get("Chemical") not in {"Deltamethrin","Piperonyl butoxide"}:
            continue
        edges.append({"source":row["Chemical"],"target":aid_targets[aid],"relation":"PubChem assay Active call",
                      "line_style":"solid","evidence_id":f"PubChem AID {aid}; SID {row.get('SID','')}",
                      "assay_id":aid,"sid":row.get("SID",""),"chemical_id":row.get("PubChemCID",""),
                      "gene_or_protein_id":row.get("NCBIGeneID","") ,"species":row.get("SpeciesOrModel",""),
                      "model":row.get("AssayName",""),"conditions":row.get("AssayConditions",""),
                      "measurement":"assay response","value":row.get("Value",""),"unit":row.get("Unit",""),
                      "reported_result":row.get("Outcome",""),"source_record_id":f"AID {aid}; SID {row.get('SID','')}",
                      "source_url":row.get("SourceURL",""),"verification_status":"verified source assay record",
                      "edge_note":"Assay call only; not proof of in-vivo inhibition, DLT substrate status, mixture interaction, or AO402 linkage."})
    add("Deltamethrin","Human CYP/CES metabolism","in vitro substrate turnover", "solid","DLT-HUMAN-ISOFORM",
        "Human expressed-enzyme/scaled estimate; CES1/2 dominate; CYP contribution about 2% in Hedges et al. scaled adult liver estimate.")
    add("Deltamethrin","Human vs rat CYP/CES metabolism","species-specific comparative metabolism", "solid","DLT-HUMAN-RAT-MICROSOME-DIFFERENCE",
          "Rat microsomes predominantly NADPH-dependent oxidative; human microsomes predominantly NADPH-independent hydrolytic in Godin et al. 2006. Kept distinct from other assay designs and estimates.")
    add("Deltamethrin","Rat serum CE vs human serum esterases","species-specific blood-compartment metabolism","solid","DLT-HUMAN-RAT-PLASMA-ESTERASE",
          "Rat serum and purified rat CE metabolized DLT; human serum and tested human serum esterases did not. This blood-compartment contrast is not human liver CES inactivity.")
    add("Deltamethrin","Rat CYP/CES metabolism","in vitro substrate turnover", "solid","DLT-RAT-CYP-CES",
        "Adult male rat in vitro; CYP kinetic capacity/affinity exceeded hepatic CES in this system; not extrapolated to humans.")
    add("Deltamethrin + PBO","Reduced oxidative metabolites / delayed DLT metabolism","co-exposure metabolism observation","solid","MIX-MOUSE-OX",
        "Mouse radiolabel study as summarized by WHO/IPCS; exact dose and quantitative values unavailable in checked accessible sources.")
    add("Deltamethrin + metabolic inhibitors (PBO and organophosphates tested)","Urinary excretion / brain radiolabel","archival co-treatment observation; PBO-specific attribution unresolved","solid","MIX-MOUSE-INHIBITOR-RETENTION-ARCHIVE",
          "EPA archive synopsis reports reduced urinary excretion and ~0.5 ppm brain Deltamethrin-equivalent after inhibitor treatment; it does not assign this value to the PBO arm alone.")
    add("Deltamethrin + PBO","Increased DLT sensitivity in mice","co-exposure toxicity observation","solid","MIX-MOUSE-SENS",
        "General sensitivity/toxicity report; not a cognitive endpoint and not a formal additivity analysis.")
    add("Deltamethrin + CYP modifiers","Acute neurobehavioral changes","single-agent + modifier animal observation","solid","RAT-CYP-MODIFIER-NEURO",
        "Inducers potentiated selected acute signs; supports possible bioactivation route; not PBO co-exposure.")
    add("Deltamethrin","Learning/memory outcome","single-agent cognition observation","solid","DLT-AO402-SINGLE",
        "Developmental rat study; no PBO or CYP modifier.")
    add("PBO","36-month MDI association","observational epidemiology","solid","PBO-AO402-EPID",
        "Association only; not causal and not a co-exposure study.")
    add("Deltamethrin + PBO metabolism evidence","AO402 cognitive effect","analyst-proposed bridge","dashed","MIX-MOUSE-SENS",
        "Unverified hypothesis: altered parent/metabolite exposure could alter CNS effects; no co-exposure cognition result establishes this link.")
    out=RESULTS/"ao402_mixture_network_edge_ledger_2026-11-24.csv"
    with out.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(edges)

def main():
    paths = [DATA / name for name in (
        "ao402_ctd_neuro_metabolism_records_2026-11-23.csv",
        "ao402_pubchem_assay_results_2026-11-23.csv",
        "ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv",
        "aopwiki_ao402_nodes_2026-11-23.csv",
        "aopwiki_ao442_aop489_ker_2026-11-23.csv",
        "kegg_pathway_genes_rest_2026-11-19.csv",
        "kegg_pathway_metadata_corrected_2026-11-19.csv",
          "ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv")]
    paths += [RESULTS / "ao402_ctd_gene_comparison_2026-11-23.csv",
              RESULTS / "ao402_solid_edge_source_audit_2026-11-23.csv",
              ROOT / "experiment/config/ao402_network_analysis.json"]
    require_allowlisted(paths)
    tables = [read_csv(p) for p in paths]
    ctd, pubchem, cyp, nodes, kers, kegg, meta, evidence, ctd_cmp, solid_audit, config = tables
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
    figure_mixture_mechanism(evidence)
    write_mixture_edge_ledger(evidence, cyp)
    print("Created seven v3 figure concepts (PNG/PDF/SVG each), a versioned comparison CSV, and a sourced edge ledger.")


if __name__ == "__main__":
    main()
