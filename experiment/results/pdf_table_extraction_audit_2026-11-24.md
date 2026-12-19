# EPA PDF table extraction audit (2026-11-24)

## Scope and sources

The audit covered the locally retained 2019 US EPA pyrethroid FQPA/CAPHRA assessment PDF and the older EPA Deltamethrin archive PDF that contains a scanned Ruzo et al. mouse-metabolism figure. The 2019 assessment was downloaded from the official EPA site and is retained at `data/raw/source_snapshots_2026-11-24/mixture_metabolism/US_EPA_2019_Pyrethroid_FQPA_CAPHRA.pdf`. Its SHA-256 is recorded in `pdf_table_extraction_audit_2026-11-24/epa_pdf_table_extraction_audit.json`.

The 1979 Ruzo et al. journal paper itself remains unavailable in the repository; its publisher page offers paid full-text access. No purchase or paid API was used. Existing WHO/IPCS and EPA assessment summaries were checked instead. The EPA archive scan contains a figure image but its relevant page has no selectable text; we visually inspected the page and did not transcribe values whose treatment group and PBO attribution could not be established.

## Extraction findings

- EPA FQPA PDF page 22 contains Table A.4 (total rat liver-microsomal metabolism) and Table A.5 (CYP and CES components) for MRID 49916405. Unstructured `partition_pdf(strategy="fast")` found the relevant text and all principal numeric tokens, but flattened the table cells into separate fragments. It did not reliably retain row/column associations. Treating that output as a data table would risk assigning a value to the wrong age or enzyme.
- Both the Unstructured and independent `pypdf` text outputs have a transcription defect: the CYP PND15 Km standard deviation appears as `.0130`, while the rendered original table visibly reads `0.0130`. The processed CSV preserves the visually verified source value. The CES PND15 Km entry `1.4381 ± 1.486` looks unusual but is exactly what the original page shows; it was not normalized or “corrected.”
- The nine rows in `data/processed/epa_deltamethrin_age_kinetics_mrid49916405_2026-11-24.csv` are a manually checked transcription of the rendered original, cross-referenced to the Unstructured and pypdf extracts. Table A.4 reports mean ± SD total Clint values of 67.29 ± 15.73, 225.55 ± 77.68, and 503.26 ± 109.75 µl/min/mg protein at PND15, PND21, and PND90. Table A.5 separately reports CYP and CES values; the source states CYP-mediated rates exceeded CES-mediated rates in these rat liver microsomes. Kinetic parameters are preserved by age and enzyme in the CSV.
- Pages 23, 24, and 28 were checked for assay context and limitations and retained as extracted text/elements. The EPA summary describes PND90 rat hepatocyte conditions and reports unbound Clint 0.2045 ± 0.0399 mL/min/10^6 viable cells (MRID 49916404); human microassay conditions and protein-concentration sensitivity (MRID 49916403); age-associated hepatic CES1/CES2 expression variability (MRID 49916406); and a rat-versus-human CYP/CES comparison (MRID 50600304). MRID 49916406 also summarizes age and race/ethnicity differences in CES protein expression; these are expression findings, not individual clinical outcome data. Those details and limits are in `data/processed/epa_deltamethrin_metabolism_mrid_summaries_2026-11-24.csv`.
- The EPA 2019 summary says rat liver metabolism was CYP-predominant at PND15, PND21, and PND90. In its human liver-microsome results, CES predominated; it says a human CYP rate could not be calculated. “Not calculable” is not treated as a measured zero. Its method details and lack of numeric MRID kinetics in the summary are retained explicitly.

## Interpretation limits

The EPA age-kinetics tables concern Deltamethrin alone. They add age-specific rat kinetic data and human assay limitations, but do not test PBO co-exposure, human PBO inhibition of Deltamethrin turnover, cognition, or AO402. The PND-age findings must not be pooled with human CES/CYP results or interpreted as an estimate of individual adverse-effect risk. No missing numeric result was imputed.

The local Unstructured parse uses the open-source Python package and `strategy="fast"`; no hosted API was called. This strategy does not OCR the image-only 1983 EPA scan. That scan and the inaccessible publisher article remain extraction gaps rather than negative experimental results.

## Reproduction

From the project root, install the optional PDF-audit packages and the Unstructured inference package without its unnecessary model stack, then run:

```powershell
python -m pip install -r experiment/requirements_pdf_table_audit.txt
python -m pip install --no-deps unstructured-inference==1.6.17
python experiment/scripts/verify_epa_pdf_table_reproducibility_2026_11_24.py
```

The verifier runs the extraction twice and hashes the processed tables, source manifest, retained Unstructured/pypdf extracts, audit JSON, and rendered source pages. The recorded run is local deterministic reproduction only, not independent-environment validation or access to the underlying MRID raw data.
