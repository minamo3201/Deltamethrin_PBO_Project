# Solar Pro 4 report finalization and reproduction record — 2026-12-20

## Run identity and scope

- Repository: `https://github.com/minamo3201/Deltamethrin_PBO_Project`.
- Authoring environment: a clean local clone created from the GitHub `main` state; the completed candidate was then copied into the working project for official build and submission preparation.
- Report model: Solar Pro 4. Reasoning variant: `max` for the 2026-12-19 new-report run and the single authorized 2026-12-20 targeted revision. Older 2026-12-05 and 2026-12-07 sessions do not record a reasoning variant.
- Initial new-report prompt: “skill/ 폴더의 지침에 따라 최종 보고서를 작성해 줘.”
- Additional Solar call: one call, explicitly authorized for only (1) adding prose on the paired AID 2283107 CYP2D6 records, (2) removing repeated candidate-selection rationale, and (3) linking the PMID 37019170 result to its numbered in-text citation. No further Solar API call was made.
- No new database collection or scientific network analysis was performed for this finalization.

## Draft, corrections, and failed checks

1. The first independent draft/build attempt was not treated as a successful report: its initial checks did not yet produce a passing final artifact. The available run history records a source-preflight failure and a later staged-render QA failure; the complete initial diagnostic transcript was not retained as a separate file, so no more specific cause is asserted here.
2. Existing figure descriptions were normalized into explicit Markdown caption paragraphs using the builder's formatting-only `--normalize-figure-captions` mode. The routine is idempotent and copies existing `Figure N.` alt text; it does not generate scientific prose. A small number of repeated sentences were removed while retaining the corresponding evidence in the primary result text or figure caption. The AOP figure, source data, and analysis figures were not edited in this step.
3. Solar Pro 4 made the single targeted revision described above; the manuscript was not rewritten.
4. During original-project finalization, replacing the test-clone absolute path with a repository URL initially caused QA to flag the backtick-wrapped URL as an unresolved source link. This was a real formatting/link-target failure, not an ignored QA warning. The sentence was changed to a Markdown hyperlink, and the official build passed on the next new output directory. QA criteria were unchanged.

## Build and QA

The official build was run from the repository root after the 43-test regression suite and evidence-brief check passed:

```powershell
py -3.12 report/scripts/build_report.py --source report/ao402_report_source.md --normalize-figure-captions
py -3.12 report/scripts/build_report.py --source report/ao402_report_source.md --out-dir report/generated_solar_20261220_04
```

The first root build attempt (output directory `generated_solar_20261220_03`) was correctly rejected because its source link did not parse; staged outputs were discarded. The successful clean build is `report/generated_solar_20261220_04/`.

- QA: `PASS`; 18 pages (maximum 20), 7 tables, 6 figures, all 6 captions, no QA errors.
- Source-to-DOCX text similarity: 1.0; source-to-PDF and DOCX-to-PDF text similarity: 0.9949627527492019.
- The checked QA JSON records identical source SHA-256 values in the canonical source, source snapshot, DOCX metadata, and PDF metadata.
- A visual PDF review from the clean-clone output checked the dense assay/CTD/outcome tables and Figures 1–6. The tables fit within their page boundaries; the node labels and captions were present. The DOCX passed structural/content QA; this record does not claim a separate page-by-page visual inspection of the DOCX after the original-project build.

## Final artifact checksums

| File | Bytes | SHA-256 |
|---|---:|---|
| `report/ao402_report_source.md` | 53,725 | `0355758f4b0d3fdd39a7eadb6553ee4f26c07e7feafedc49452a0f25e70b7ce1` |
| `report/generated_solar_20261220_04/ao402_report_source.md` | 53,725 | `0355758f4b0d3fdd39a7eadb6553ee4f26c07e7feafedc49452a0f25e70b7ce1` |
| `report/generated_solar_20261220_04/ao402_comparative_evidence_report.pdf` | 2,295,007 | `b52befd37ce1f0121fb70b4a5262aba97e60183ea6469f0f1d588e88b82792e4` |
| `report/generated_solar_20261220_04/ao402_comparative_evidence_report.docx` | 2,042,452 | `b8b99947b1837ec7981636185d01391e9db0c66e3aefcc185cdb5247c870781e` |
| `report/generated_solar_20261220_04/ao402_report_qa.json` | 17,848 | `38e0aaba85633238ba0f74151cbfa6d548f1fb70ee91f3557182dbe9a4766ac0` |

## Preservation and remaining reproduction scope

- The 2026-12-07 successful report remains unchanged in `report/generated_solar_20261207_02/`. Before applying updates, the original README, submission manifest, canonical manuscript, 2026-12-07 report files, Skill, builder, QA code, and regression tests were copied to an external pre-apply backup; its inventory includes SHA-256 values. The local backup path is intentionally not published.
- Research data and the existing analysis figures were not changed. The updated source and outputs are limited to the final report run; report-generation code and the controlling Skill contain the verified caption and validation fixes.
- After commit `f4d6055` was pushed, a new clone of GitHub `main` was created with Python 3.12.10 and a fresh virtual environment installed from `requirements.txt`. Its checked-in evidence brief initially failed `--check` because Windows checkout converted two Markdown inputs from LF to CRLF, changing their raw-byte hashes. Running the documented `prepare_report_inputs.py` generation step updated only the derived brief in the clone; the subsequent `--check` passed. No project source data was changed.
- In that fresh clone, all 43 regression tests passed, `validate_ao402_submission.ps1` passed, and the official build/QA passed (18 pages, 7 tables, 6 figures, no errors). The clone's raw source SHA-256 was `bce03446efbc5118d90f2e01edb23fcd7203c31ac49307bf5e911e78c1d123b7`; after normalizing Windows CRLF to LF it matched the committed source SHA-256 `0355758f4b0d3fdd39a7eadb6553ee4f26c07e7feafedc49452a0f25e70b7ce1`. Clone-generated PDF/DOCX bytes differ from the committed build, but the clone's source snapshot, output metadata, hyperlinks, tables, figures, and QA all passed. This confirms local script/build reproducibility from the pushed clone; Solar API report-authoring was not repeated.
