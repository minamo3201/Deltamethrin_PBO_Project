"""Plot EPA MRID 49916405 rat liver-microsomal Deltamethrin Clint by age."""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv"
OUTPUTS = [
    ROOT / "experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.png",
    ROOT / "experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.pdf",
    ROOT / "experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.svg",
]
AGES = ["PND15", "PND21", "PND90"]


def read_rows() -> dict[str, dict[str, dict[str, str]]]:
    with INPUT.open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream))
    rows = {
        age: {
            enzyme: next(
                row for row in records
                if row["source_table"] == "A.5"
                and row["age_group"] == age
                and row["enzyme_component"] == enzyme
            )
            for enzyme in ("CYP", "CES")
        }
        for age in AGES
    }
    if len(records) != 9 or any(not rows[age][enzyme]["clint_sd"] for age in AGES for enzyme in ("CYP", "CES")):
        raise ValueError("EPA kinetics CSV must contain the verified A.4/A.5 rows and reported SD values")
    units = {rows[age][enzyme]["clint_unit"] for age in AGES for enzyme in ("CYP", "CES")}
    if units != {"µl/min/mg protein"}:
        raise ValueError(f"Unexpected or mixed Clint units: {units}")
    return rows


def make_figure() -> None:
    rows = read_rows()
    # Fixed SVG element ids and omitted file timestamps keep vector outputs stable.
    plt.rcParams["svg.hashsalt"] = "ao402-age-cyp-ces-v1"
    x = np.arange(len(AGES), dtype=float)
    palette = {"CYP": "#315F8C", "CES": "#D17A22"}
    fig, ax = plt.subplots(figsize=(8.6, 5.3), layout="constrained")
    for enzyme, offset in (("CYP", -0.055), ("CES", 0.055)):
        means = np.array([float(rows[age][enzyme]["clint_mean"]) for age in AGES])
        sd = np.array([float(rows[age][enzyme]["clint_sd"]) for age in AGES])
        ax.errorbar(
            x + offset, means, yerr=sd, color=palette[enzyme], marker="o",
            markersize=8, linewidth=2.4, elinewidth=1.8, capsize=5,
            capthick=1.8, label=f"{enzyme} (mean ± SD)", zorder=3,
        )
        for index, (xx, mean, err) in enumerate(zip(x + offset, means, sd)):
            label_offset = (12, 8) if enzyme == "CYP" and index == 0 else (0, 7)
            label_align = "left" if enzyme == "CYP" and index == 0 else "center"
            ax.annotate(
                f"{mean:.2f} ± {err:.2f}", (xx, mean + err), xytext=label_offset,
                textcoords="offset points", xycoords="data", ha=label_align, va="bottom",
                fontsize=8.5, color=palette[enzyme],
            )
    ax.set_xticks(x, AGES)
    ax.set_xlabel("Rat postnatal age group", fontsize=11)
    ax.set_ylabel("Deltamethrin intrinsic clearance (µl/min/mg protein)", fontsize=10.5)
    ax.set_title("Age-specific CYP and CES metabolism in rat liver microsomes", fontsize=14, weight="bold", pad=12)
    ax.set_ylim(0, 590)
    ax.grid(axis="y", color="#DDE3E8", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left", fontsize=9.5)
    fig.text(
        0.5, -0.015,
        "EPA 2019 FQPA/CAPHRA assessment, MRID 49916405, Table A.5. Rat-only; Deltamethrin alone. "
        "Error bars are source-reported SD (not CI); n is not stated in this summary.",
        ha="center", va="top", fontsize=8.3, color="#3F4A54",
    )
    for path in OUTPUTS:
        path.parent.mkdir(parents=True, exist_ok=True)
        metadata = None
        if path.suffix == ".pdf":
            metadata = {"Creator": "Matplotlib", "CreationDate": None, "ModDate": None}
        elif path.suffix == ".svg":
            metadata = {"Creator": "Matplotlib", "Date": None}
        fig.savefig(path, dpi=300 if path.suffix == ".png" else None, bbox_inches="tight", metadata=metadata)
    plt.close(fig)
    print(f"PASS: generated {len(OUTPUTS)} age/CYP/CES figures from {INPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    make_figure()
