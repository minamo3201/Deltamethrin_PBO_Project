"""Verify deterministic regeneration and source-derived fields for the age plot."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GENERATOR = ROOT / "experiment/scripts/plot_epa_age_cyp_ces_metabolism.py"
INPUT = ROOT / "data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv"
OUTPUTS = [
    ROOT / "experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.png",
    ROOT / "experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.pdf",
    ROOT / "experiment/figures/ao402_rat_age_cyp_ces_metabolism_v1.svg",
]
REPORT = ROOT / "experiment/results/ao402_age_cyp_ces_plot_reproducibility_2026-11-24.json"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_once() -> dict[str, str]:
    subprocess.run([sys.executable, str(GENERATOR)], cwd=ROOT, check=True, capture_output=True, text=True)
    return {str(p.relative_to(ROOT)).replace("\\", "/"): digest(p) for p in OUTPUTS}


def main() -> None:
    input_hash = digest(INPUT)
    first = run_once()
    second = run_once()
    if first != second:
        raise SystemExit("FAIL: age/CYP/CES figure hashes differ across two runs")
    import csv
    with INPUT.open(encoding="utf-8-sig", newline="") as stream:
        data = list(csv.DictReader(stream))
    table = [r for r in data if r["source_table"] == "A.5"]
    if len(table) != 6 or any(not r["clint_sd"] for r in table):
        raise SystemExit("FAIL: expected six A.5 CYP/CES records with standard deviations")
    result = {
        "status": "PASS",
        "run_date": "2026-11-24",
        "python": sys.version.split()[0],
        "matplotlib": __import__("matplotlib").__version__,
        "input": str(INPUT.relative_to(ROOT)).replace("\\", "/"),
        "input_sha256": input_hash,
        "source_rows_plotted": len(table),
        "source_scope": "EPA 2019 FQPA/CAPHRA MRID 49916405 Table A.5; Rattus norvegicus liver microsomes; PND15/21/90; Deltamethrin alone",
        "error_bars": "reported standard deviations",
        "output_count": len(second),
        "byte_identical_across_two_runs": True,
        "outputs_sha256": second,
        "scope_limit": "Local deterministic reproduction; not human metabolism, PBO co-exposure, or AO402 evidence.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(second)} outputs byte-identical across two runs; six CYP/CES source rows checked")


if __name__ == "__main__":
    main()
