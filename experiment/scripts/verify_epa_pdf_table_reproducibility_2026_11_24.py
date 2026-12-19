"""Run the local EPA PDF table extraction twice and compare output hashes."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from importlib.metadata import version
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "experiment/scripts/extract_epa_pdf_tables_2026_11_24.py"
OUT_DIR = ROOT / "experiment/results/pdf_table_extraction_audit_2026-11-24"
REPORT = OUT_DIR / "epa_pdf_table_reproducibility_2026-11-24.json"
ARTIFACTS = [
    ROOT / "data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv",
    ROOT / "data/processed/epa_deltamethrin_metabolism_mrid_summaries_2026-11-24.csv",
    ROOT / "data/processed/ao402_mixture_metabolism_source_manifest_2026-11-24_v3.csv",
    OUT_DIR / "epa_fqpa_unstructured_elements_pages_22_23_24_28.json",
    OUT_DIR / "epa_fqpa_pypdf_text_pages_22_23_24_28.txt",
    OUT_DIR / "epa_pdf_table_extraction_audit.json",
    OUT_DIR / "epa_fqpa_page_22.png",
    OUT_DIR / "epa_fqpa_page_23.png",
    OUT_DIR / "epa_fqpa_page_24.png",
    OUT_DIR / "epa_fqpa_page_28.png",
    OUT_DIR / "epa_archive_page_47.png",
]


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_generator() -> None:
    spec = importlib.util.spec_from_file_location("epa_pdf_extract", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load extraction script")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    module.main()


def main() -> None:
    run_generator()
    first = {str(p.relative_to(ROOT)).replace("\\", "/"): digest(p) for p in ARTIFACTS}
    run_generator()
    second = {str(p.relative_to(ROOT)).replace("\\", "/"): digest(p) for p in ARTIFACTS}
    if first != second:
        mismatches = [name for name in first if first[name] != second.get(name)]
        raise SystemExit(f"FAIL: nondeterministic outputs: {mismatches}")

    import csv

    data_path = ROOT / "data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv"
    with data_path.open(encoding="utf-8-sig", newline="") as stream:
        table = list(csv.DictReader(stream))
    if len(table) != 9:
        raise SystemExit(f"FAIL: expected 9 manually verified rows, got {len(table)}")
    pnd90_cyp = next(r for r in table if r["source_table"] == "A.5" and r["enzyme_component"] == "CYP" and r["age_group"] == "PND90")
    pnd90_ces = next(r for r in table if r["source_table"] == "A.5" and r["enzyme_component"] == "CES" and r["age_group"] == "PND90")
    if float(pnd90_cyp["clint_mean"]) <= float(pnd90_ces["clint_mean"]):
        raise SystemExit("FAIL: source-reported PND90 rat CYP/CES CLint ordering failed")
    pnd15_cyp = next(r for r in table if r["source_table"] == "A.5" and r["enzyme_component"] == "CYP" and r["age_group"] == "PND15")
    if pnd15_cyp["km_sd"] != "0.0130":
        raise SystemExit("FAIL: original table precision for the PND15 CYP Km SD was not preserved")

    payload = {
        "status": "PASS",
        "run_date": "2026-11-24",
        "python": sys.version.split()[0],
        "unstructured": version("unstructured"),
        "unstructured_inference": version("unstructured-inference"),
        "pypdf": version("pypdf"),
        "pypdfium2": version("pypdfium2"),
        "runs": 2,
        "artifact_count": len(first),
        "byte_identical_across_runs": True,
        "manually_verified_kinetic_rows": len(table),
        "source_page_table_review": "EPA FQPA PDF page 22, Tables A.4/A.5; visually compared to rendered original",
        "unstructured_scope": "local fast parser only; no hosted API; table row/column associations required manual visual verification",
        "outputs_sha256": second,
        "scope_limit": "Deterministic local reproduction and source-page transcription checks; not independent-environment reproduction or primary MRID raw-data validation.",
    }
    REPORT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {payload['artifact_count']} artifacts byte-identical across two runs; {len(table)} table rows checked")


if __name__ == "__main__":
    main()
