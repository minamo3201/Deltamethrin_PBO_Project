"""Extract and audit deltamethrin metabolism tables from the EPA FQPA PDF.

Unstructured is used locally (strategy='fast', no hosted API). Its PDF table
elements are retained as an extraction diagnostic, not treated as structured
measurements: Table A.4/A.5 lose row/column associations in this PDF. The CSV
rows below are a checked transcription from the rendered original page 22.
"""

from __future__ import annotations

import csv
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import pypdfium2 as pdfium
from pypdf import PdfReader
from unstructured.partition.pdf import partition_pdf


ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data/raw/source_snapshots_2026-11-24/mixture_metabolism"
EPA_PDF = RAW_DIR / "US_EPA_2019_Pyrethroid_FQPA_CAPHRA.pdf"
ARCHIVE_PDF = RAW_DIR / "US_EPA_Deltamethrin_Ruzo_archive_PC097805.pdf"
OUT_DIR = ROOT / "experiment/results/pdf_table_extraction_audit_2026-11-24"
PROCESSED = ROOT / "data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv"
SUMMARY_CSV = ROOT / "data/processed/epa_deltamethrin_metabolism_mrid_summaries_2026-11-24.csv"
SOURCE_MANIFEST_V2 = ROOT / "data/processed/ao402_mixture_metabolism_source_manifest_2026-11-24_v2.csv"
SOURCE_MANIFEST_V3 = ROOT / "data/processed/ao402_mixture_metabolism_source_manifest_2026-11-24_v3.csv"


# Exact values visually transcribed from EPA FQPA PDF p.22, Tables A.4 and A.5.
# Means and SDs remain separate to preserve the source's reported mean ± SD.
TABLE_ROWS = [
    # table, enzyme, age, Clint mean, SD, Km mean, SD, Vmax mean, SD
    ("A.4", "CYP+CES total", "PND15", "67.29", "15.73", "1.062", "0.249", "69.59", "14.34"),
    ("A.4", "CYP+CES total", "PND21", "225.55", "77.68", "1.089", "0.628", "214.27", "70.07"),
    ("A.4", "CYP+CES total", "PND90", "503.26", "109.75", "0.631", "0.340", "292.70", "99.35"),
    ("A.5", "CYP", "PND15", "59.96", "12.94", "0.932", "0.0130", "54.51", "7.14"),
    ("A.5", "CYP", "PND21", "185.30", "66.19", "1.334", "0.836", "211.15", "89.79"),
    ("A.5", "CYP", "PND90", "438.92", "90.58", "0.579", "0.363", "232.39", "101.12"),
    ("A.5", "CES", "PND15", "11.10", "1.89", "1.4381", "1.486", "15.83", "17.03"),
    ("A.5", "CES", "PND21", "43.10", "11.86", "0.411", "0.055", "17.65", "5.46"),
    ("A.5", "CES", "PND90", "68.75", "22.72", "0.937", "0.093", "64.14", "21.45"),
]

EXPECTED_SOURCE_TOKENS = [
    "67.29±15.73", "1.062±0.249", "69.59±14.34",
    "225.55±77.68", "1.089±0.628", "214.27±70.07",
    "503.26±109.75", "0.631±0.340", "292.70±99.35",
    "59.96±12.94", "0.932±.0130", "54.51±7.14",
    "185.30±66.19", "1.334±0.836", "211.15±89.79",
    "438.92±90.58", "0.579±0.363", "232.39±101.12",
    "11.10±1.89", "1.4381±1.486", "15.83±17.03",
    "43.10±11.86", "0.411±0.055", "17.65±5.46",
    "68.75±22.72", "0.937±0.093", "64.14±21.45",
    # Both pypdf and Unstructured drop the leading zero before the PND15 CYP
    # Km SD; the rendered original table visibly reports 0.0130, preserved below.
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_processed_table(source_text: str) -> None:
    normalized = source_text.replace(" ", "").replace("\n", "")
    missing = [token for token in EXPECTED_SOURCE_TOKENS if token not in normalized]
    if missing:
        raise ValueError(f"EPA page 22 text no longer contains expected source tokens: {missing}")

    fields = [
        "source_record_id", "source_table", "species", "sex", "strain", "age_group",
        "material", "enzyme_component", "substrate_concentrations", "incubation_condition",
        "clint_mean", "clint_sd", "clint_unit", "km_mean", "km_sd", "km_unit",
        "vmax_mean", "vmax_sd", "vmax_unit", "source_page", "source_url",
        "verification_method", "caveat",
    ]
    rows = []
    for table, enzyme, age, clint, clint_sd, km, km_sd, vmax, vmax_sd in TABLE_ROWS:
        if table == "A.4":
            condition = "Liver microsomes; total metabolism (CYP+CES), NADPH-supported condition described in report"
        elif enzyme == "CYP":
            condition = "Liver microsomes; CYP component as tabulated; assay compares NADPH-present and -absent conditions"
        else:
            condition = "Liver microsomes; CES component; report describes NADPH-absent incubations as CES-only"
        rows.append({
            "source_record_id": "US EPA 2019 FQPA CAPHRA report; MRID 49916405",
            "source_table": table,
            "species": "Rattus norvegicus",
            "sex": "male",
            "strain": "Sprague-Dawley",
            "age_group": age,
            "material": "liver microsomes",
            "enzyme_component": enzyme,
            "substrate_concentrations": "0.1, 0.3, 1, 3, 10 µM deltamethrin",
            "incubation_condition": condition,
            "clint_mean": clint,
            "clint_sd": clint_sd,
            "clint_unit": "µl/min/mg protein",
            "km_mean": km,
            "km_sd": km_sd,
            "km_unit": "µM",
            "vmax_mean": vmax,
            "vmax_sd": vmax_sd,
            "vmax_unit": "pmol/min/mg protein",
            "source_page": "22 (printed and PDF page)",
            "source_url": "https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf",
            "verification_method": "Unstructured local fast extraction cross-checked against pypdf text and rendered original table image; table values manually transcribed",
            "caveat": "EPA summary of MRID 49916405; not a Deltamethrin+PBO co-exposure study; CYP/CES age-specific rat kinetics must not be extrapolated to humans",
        })
    PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    with PROCESSED.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_assessment_summaries(page_text: dict[int, str]) -> None:
    """Retain surrounding study conditions/qualitative findings from the EPA review."""
    fields = [
        "study_id", "species_or_population", "model_or_material", "conditions_as_reported",
        "endpoint", "reported_result", "quantitative_result", "source_pdf_page",
        "source_url", "evidence_status", "limitations",
    ]
    rows = [
        {
            "study_id": "MRID 49916404",
            "species_or_population": "Rattus norvegicus; male Sprague-Dawley, PND90",
            "model_or_material": "Hepatocytes, liver microsomes, and liver cytosol",
            "conditions_as_reported": "Deltamethrin 0.05, 0.1, 0.3, and 1 µM; substrate loss over incubation; microsomes +NADPH (CYP+CES); cytosol -NADPH (CES only)",
            "endpoint": "Unbound intrinsic clearance and hepatocyte/fraction metabolism rates",
            "reported_result": "Hepatocyte metabolism rate was similar to liver microsomes for both liver preparations; uptake was not considered a major determinant of overall rat in-vivo metabolism in this comparison.",
            "quantitative_result": "Unbound Clint 0.2045 ± 0.0399 mL/min/10^6 viable cells; affinity constant reported as 3.8597 ± 1.0544 Ka (unit/meaning not clarified in the summary)",
            "source_pdf_page": "23",
            "source_url": "https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf",
            "evidence_status": "EPA assessment summary of submitted MRID; not primary-study report",
            "limitations": "Do not translate rat hepatocyte result to humans or PBO co-exposure; ambiguous Ka notation retained as printed, not interpreted.",
        },
        {
            "study_id": "MRID 49916403",
            "species_or_population": "Human; liver preparations described as 150 donor pools",
            "model_or_material": "Human liver microsomes and cytosol",
            "conditions_as_reported": "Deltamethrin parent loss; microsomes incubated with and without NADPH; cytosol without NADPH; 37 °C; flat-bottom glass screw-cap 1.5 mL vials; separate incubation per time point",
            "endpoint": "Microassay development and apparent intrinsic clearance",
            "reported_result": "Apparent Clint decreased as protein concentration in incubation mixtures increased.",
            "quantitative_result": "No rate values reproduced in this EPA summary; no values imputed.",
            "source_pdf_page": "23",
            "source_url": "https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf",
            "evidence_status": "EPA assessment summary of submitted MRID; text extraction checked against original PDF page",
            "limitations": "The phrase '150 donor pools' is preserved as written and is not reinterpreted as 150 individual donors; concentration values and raw rates are not in this summary.",
        },
        {
            "study_id": "MRID 49916406",
            "species_or_population": "Human postnatal age groups, birth to 18 years; race/ethnicity comparisons summarized",
            "model_or_material": "Microsomal and cytosolic hepatic CES1/CES2 protein expression",
            "conditions_as_reported": "Age-group expression assessment; summary describes protein expression, not deltamethrin clearance or clinical outcomes",
            "endpoint": "CES1/CES2 age-related expression and variability",
            "reported_result": "CES1/CES2 were age-dependent in microsomal and cytosolic compartments. Both were lower in infants ≤3 weeks than older infant/child groups; microsomal CES2 and cytosolic CES1 were reported decreased in ages 3 weeks to 6 years. Microsomal CES1 and CES2 expression ranked Caucasian > African American > Hispanic; cytosolic CES1 was higher in Caucasian than African American groups, while cytosolic CES2 showed no difference.",
            "quantitative_result": "Reported expression variance: microsomal/cytosolic CES1 30-/70-fold; microsomal/cytosolic CES2 11-/8-fold.",
            "source_pdf_page": "24",
            "source_url": "https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf",
            "evidence_status": "EPA assessment summary of submitted MRID; checked against source text",
            "limitations": "Expression variability is not equivalent to enzyme activity, deltamethrin internal dose, adverse effects, or individual susceptibility; no causal clinical inference.",
        },
        {
            "study_id": "MRID 50600304",
            "species_or_population": "Human commercial tissue pools; male Sprague-Dawley rats PND15, PND21, and PND90",
            "model_or_material": "Plasma, liver microsomes, and liver cytosol",
            "conditions_as_reported": "Deltamethrin metabolism kinetics; CYP-only rate estimated by difference between +NADPH and -NADPH metabolic rates",
            "endpoint": "CYP/CES contribution by species and age",
            "reported_result": "Rat liver Deltamethrin metabolism was predominantly CYP-mediated at all three ages assessed; human liver microsome metabolism was predominantly CES-mediated, and the summary says human microsomal metabolism was entirely due to CES because a CYP rate could not be calculated.",
            "quantitative_result": "EPA summary provides no numerical MRID kinetics in this section; raw values not imputed.",
            "source_pdf_page": "28",
            "source_url": "https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf",
            "evidence_status": "EPA assessment summary of submitted MRID; directly checked against original PDF page",
            "limitations": "This is not a PBO co-exposure study; the uncalculable human CYP rate is not a measured zero.",
        },
    ]
    with SUMMARY_CSV.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_source_manifest() -> None:
    with SOURCE_MANIFEST_V2.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
        fields = list(rows[0].keys())
    record = {
        "source_record_id": "US EPA FQPA-CAPHRA 2019",
        "title_or_dataset": "USEPA Office of Pesticide Programs’ Re-Evaluation of the FQPA Safety Factor for Pyrethroids: Updated Literature and CAPHRA Program Data Review",
        "authors_or_agency": "US EPA Office of Pesticide Programs",
        "year": "2019",
        "source_url": "https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf",
        "local_raw_path": "data/raw/source_snapshots_2026-11-24/mixture_metabolism/US_EPA_2019_Pyrethroid_FQPA_CAPHRA.pdf",
        "raw_type": "Official EPA PDF assessment; 30 pages; 705545 bytes",
        "scope_used": "PDF pages 22-24 and 28: deltamethrin rat age-dependent kinetic tables; human assay conditions; CES expression variation; MRID 50600304 human/rat CYP-vs-CES qualitative comparison",
        "access_date": "2026-11-24",
        "verification_note": "Downloaded from EPA; Unstructured local fast parse, pypdf text, and rendered original table page were cross-checked. A.4/A.5 table rows were manually transcribed because automatic row/column associations were flattened. No PBO-specific or AO402 result in this assessment extract.",
    }
    rows = [row for row in rows if row.get("source_record_id") != record["source_record_id"]]
    rows.append(record)
    with SOURCE_MANIFEST_V3.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    if not EPA_PDF.exists() or not ARCHIVE_PDF.exists():
        raise FileNotFoundError("Expected official EPA PDFs are missing from the versioned raw snapshot directory")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    reader = PdfReader(str(EPA_PDF))
    if len(reader.pages) != 30:
        raise ValueError(f"Unexpected EPA FQPA PDF page count: {len(reader.pages)}")
    page_numbers = [22, 23, 24, 28]
    page_text = {n: reader.pages[n - 1].extract_text() or "" for n in page_numbers}
    if "Table A.4" not in page_text[22] or "Table A5" not in page_text[22]:
        raise ValueError("Expected metabolism tables not found on EPA PDF page 22")

    # Local, non-hosted Unstructured parse. Keep the parser's actual elements,
    # including its fragmented table text, so future reviewers can inspect the
    # extraction behavior rather than only the curated transcription.
    elements = partition_pdf(filename=str(EPA_PDF), strategy="fast", include_page_breaks=True)
    selected = []
    for element in elements:
        page = getattr(element.metadata, "page_number", None)
        if page in page_numbers:
            selected.append({
                "page": page,
                "element_type": type(element).__name__,
                "text": str(element),
            })
    (OUT_DIR / "epa_fqpa_unstructured_elements_pages_22_23_24_28.json").write_text(
        json.dumps(selected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT_DIR / "epa_fqpa_pypdf_text_pages_22_23_24_28.txt").write_text(
        "\n\n".join(f"===== PDF page {n} =====\n{page_text[n]}" for n in page_numbers),
        encoding="utf-8",
    )
    write_processed_table(page_text[22])
    write_assessment_summaries(page_text)
    write_source_manifest()

    # Render the exact original pages used for visual verification, including
    # the scanned 1983 EPA archive page containing the Ruzo figure.
    render_jobs = [
        (EPA_PDF, [22, 23, 24, 28], "epa_fqpa_page"),
        (ARCHIVE_PDF, [47], "epa_archive_page"),
    ]
    for source, pages, prefix in render_jobs:
        pdf = pdfium.PdfDocument(str(source))
        for page_no in pages:
            target = OUT_DIR / f"{prefix}_{page_no:02d}.png"
            pdf[page_no - 1].render(scale=2).to_pil().save(target)

    archive_reader = PdfReader(str(ARCHIVE_PDF))
    scanned_page_text = archive_reader.pages[46].extract_text() or ""
    audit = {
        "status": "PASS",
        "source_pdf": str(EPA_PDF.relative_to(ROOT)).replace("\\", "/"),
        "source_sha256": sha256(EPA_PDF),
        "archive_pdf_sha256": sha256(ARCHIVE_PDF),
        "source_page_count": len(reader.pages),
        "unstructured_version": version("unstructured"),
        "pypdf_version": version("pypdf"),
        "pypdfium2_version": version("pypdfium2"),
        "unstructured_strategy": "fast (local; no hosted API)",
        "tables_reviewed": ["EPA FQPA PDF p.22 Table A.4", "EPA FQPA PDF p.22 Table A.5"],
        "manually_verified_rows": len(TABLE_ROWS),
        "unstructured_page22_table_elements": [
            x for x in selected if x["page"] == 22 and x["element_type"] in {"Table", "Text", "Title"}
        ],
        "extraction_finding": "Unstructured retained numeric tokens but fragmented/flattened row and column associations in Tables A.4/A.5. Both Unstructured and pypdf text omitted the leading zero from the CYP PND15 Km SD (.0130); the rendered source table reads 0.0130. The 9-row processed table is a manually checked transcription of the rendered original PDF page, not an automatic table parse.",
        "archive_scan_finding": {
            "pdf_page": 47,
            "pypdf_text_characters": len(scanned_page_text),
            "status": "image-only scanned page; Ruzo et al. Figure 1 was visually reviewed, but no table-like values were transcribed because fast text extraction yielded no selectable text and PBO-specific meaning of figure values was not established",
        },
        "not_included": "No PBO co-exposure experiment or AO402 outcome is present in the EPA age-kinetics tables.",
    }
    (OUT_DIR / "epa_pdf_table_extraction_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"PASS: Unstructured elements={len(elements)}; transcribed rows={len(TABLE_ROWS)}; source sha256={audit['source_sha256']}")


if __name__ == "__main__":
    main()
