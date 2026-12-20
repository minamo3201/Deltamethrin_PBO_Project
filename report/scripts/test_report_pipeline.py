"""Structural-only tests. All generated files and synthetic test rows stay temporary."""
from __future__ import annotations

import json
import hashlib
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


FIGURES = [
    "ao402_aop442_aop489_structure_v3.png",
    "ao402_common_biological_associations_v3.png",
    "ao402_shared_candidate_evidence_matrix_v3.png",
    "ao402_outcome_evidence_map_v3.png",
    "ao402_mixture_cyp_ao402_hypothesis_v1.png",
    "ao402_rat_age_cyp_ces_metabolism_v1.png",
]


def valid_fixture_source() -> str:
    lines = [
        "# Pipeline structural fixture", "",
        "A temporary English paragraph cites [PubMed](https://pubmed.ncbi.nlm.nih.gov/21300677/) and https://aopwiki.org/aops/442.",
        "Current evidence (2026-11-24) includes mouse PBO co-exposure evidence that reduced oxidative metabolism (PMID 512227), distinct rat and human CYP/CES findings (PMID 16169030; PMID 16855054; PMID 29779438), the CYP2C9 non-metabolism counterevidence (PMID 17576809), and competing CYP bioactivation evidence (PMID 12504175), as well as the small human PBO antipyrine null finding (PMID 5007655). PubChem AID 2283107 recorded paired human cell-free CYP2D6 assay responses for both chemicals; this is not in-vivo metabolism evidence. EPA MRID 49916405 reports rat PND15, PND21, and PND90 CYP and CES mean plus or minus SD data. The Unstructured extraction error dropped the leading zero; original-page review verified 0.0130 (experiment/results/pdf_table_extraction_audit_2026-11-24.md). Reproduction uses experiment/scripts/create_ao402_mixture_figure_set_v3.py, experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py, experiment/scripts/plot_epa_age_cyp_ces_metabolism.py, and experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py.",
        "Conclusion: Mouse metabolism evidence [3], species differences (PMID 16855054), and rat age data (MRID 49916405) inform the comparison, but their link to AO402 remains unverified.",
        "The command is `report/scripts/build_report.py`; underscores_in_inline_code are preserved.", "",
        "```text",
        "python report/scripts/build_report.py --source report/ao402_report_source.md",
        "```", "",
        "| Database | Extracted information / identifier | Actual use |",
        "|---|---|---|",
        "| CTD | SHH and SMO curated records | Selected gene comparison context |", "",
        "| Target gene | Chemical | Assay ID | SID | Species/model | Assay conditions | Measured value | Unit | Outcome |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for gene, aid in (("CYP2C9", "2284391"), ("CYP2C19", "2284395"), ("CYP2D6", "2284394")):
        lines.extend([
            f"| {gene} | Deltamethrin | AID {aid} | SID 123456789 | human recombinant enzyme | substrate turnover, 30 min | 1.2 | uM | Active |",
            f"| {gene} | PBO | AID {aid} | SID 123456790 | human recombinant enzyme | substrate turnover, 30 min | 2.3 | uM | Active |",
        ])
    lines.extend([
        "| CYP2D6 | Deltamethrin | AID 2283107 | SID 528252435 | human | biochemical cell-free enzyme activity | 2.27358 | uM | Active |",
        "| CYP2D6 | Piperonyl butoxide | AID 2283107 | SID 528257880 | human | biochemical cell-free enzyme activity | 3.87126 | uM | Active |",
    ])
    lines.extend([
        "", "| Gene symbol | NCBI Gene ID | CTD chemical accession | Species | PMID |",
        "|---|---|---|---|---|",
        "| SHH | 6469 | C017180 | mouse | 37019170 |",
        "| SHH | 6469 | D010882 | human | 22552772 |",
        "| SMO | 6608 | C017180 | mouse | 37019170 |",
        "| SMO | 6608 | D010882 | mouse | 31642701 |", "",
        "| Chemical | Study / model | Exposure / conditions | Endpoint / result | Evidence class | Limitation | PMID/DOI |",
        "|---|---|---|---|---|---|---|",
        "| Deltamethrin | mouse developmental study | 1 mg/kg/day | social memory and LTP | animal observation | not a human diagnosis | 39706027 |",
        "| PBO | human cohort | prenatal air | MDI association | observational association | not causal proof | 21300677 |", "",
        "## References",
        "[1] Example authoritative record. PMID 21300677; DOI 10.1542/peds.2010-0133. Retrieved 2026-11-24. https://pubmed.ncbi.nlm.nih.gov/21300677/",
        "[2] Another record from the same source. Retrieved 2026-11-24. https://pubmed.ncbi.nlm.nih.gov/21300677/", "",
        "[3] Ruzo et al. DOI 10.1021/jf60224a070; PMID 512227. https://pubmed.ncbi.nlm.nih.gov/512227/; WHO EHC 97. https://www.inchem.org/documents/ehc/ehc/ehc97.htm",
        "[4] Rat CYP/CES study. PMID 16169030. https://pubmed.ncbi.nlm.nih.gov/16169030/",
        "[5] Human-rat comparison. PMID 16855054. https://pubmed.ncbi.nlm.nih.gov/16855054/",
        "[6] Human CYP/CES study. PMID 29779438. https://pubmed.ncbi.nlm.nih.gov/29779438/",
        "[7] CYP2C9 counterevidence. PMID 17576809. https://pubmed.ncbi.nlm.nih.gov/17576809/",
        "[8] CYP bioactivation evidence. PMID 12504175. https://pubmed.ncbi.nlm.nih.gov/12504175/",
        "[10] Human antipyrine study. PMID 5007655. https://pubmed.ncbi.nlm.nih.gov/5007655/",
        "[9] EPA FQPA assessment. https://www.epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf",
        "",
    ])
    for n, name in enumerate(FIGURES, 1):
        if "mixture_cyp_ao402" in name:
            caption = "Mouse metabolism observation with an unverified AO402 bridge."
        elif "rat_age_cyp_ces" in name:
            caption = "Rat EPA MRID 49916405 age-specific CYP and CES mean ± SD."
        else:
            caption = "Temporary layout fixture."
        lines.extend([
            f"Figure {n}. {caption}",
            f"![Figure {n}. {caption} Extra context [1, 2].](experiment/figures/{name})", "",
        ])
    lines.extend([
        "## Data Availability and Reproducibility", "",
        "Current figure reproduction paths:",
        "- `experiment/scripts/create_ao402_mixture_figure_set_v3.py`",
        "- `experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py`",
        "- `experiment/scripts/plot_epa_age_cyp_ces_metabolism.py`",
        "- `experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py`",
    ])
    return "\n".join(lines)


class ReportPipelineStructuralTest(unittest.TestCase):
    def run_build(self, repo: Path, source: Path, output: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(repo / "report/scripts/build_report.py"), "--source", str(source), "--out-dir", str(output), "--allow-noncanonical-source"],
            cwd=repo, text=True, capture_output=True,
        )

    def test_invalid_source_preflight_fails_without_touching_outputs(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-invalid-source-preflight-") as tmp:
            temp = Path(tmp)
            source = temp / "invalid.md"
            out = temp / "must-not-be-created"
            invalid = valid_fixture_source().replace("| Target gene | Chemical | Assay ID | SID |", "| Target gene | Chemical | Assay ID | Substance accession |")
            invalid = invalid.replace(
                "[1] Example authoritative record. PMID 21300677; DOI 10.1542/peds.2010-0133. Retrieved 2026-11-24. https://pubmed.ncbi.nlm.nih.gov/21300677/",
                "[1] Example authoritative record. PMID 21300677; DOI 10.1542/peds.2010-0133. Retrieved 2026-11-24. https://pubmed.ncbi.nlm.nih.gov/21300677/\n\n[data/processed/not-a-real-file.csv] Internal project reference.",
            )
            source.write_text(invalid, encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertFalse(out.exists(), "Preflight failure must not create output files or directories")
            payload = json.loads(result.stderr[result.stderr.index("{"):])
            self.assertEqual(payload["phase"], "source_preflight")
            joined = "\n".join(payload["errors"])
            self.assertIn("paired CYP comparison table", joined)
            self.assertIn("Internal repository files", joined)

    def test_archived_or_temporary_source_is_rejected_by_production_build(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-noncanonical-source-") as tmp:
            source = Path(tmp) / "old-report.md"; output = Path(tmp) / "must-not-render"
            source.write_text("old manuscript", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(repo / "report/scripts/build_report.py"), "--source", str(source), "--out-dir", str(output)],
                cwd=repo, text=True, capture_output=True,
            )
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertIn("current canonical source", result.stderr)
            self.assertFalse(output.exists())

    def test_missing_required_figure_fails_before_output_creation(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-missing-figure-") as tmp:
            temp = Path(tmp)
            source = temp / "broken.md"
            out = temp / "must-not-be-created"
            broken = valid_fixture_source().replace(FIGURES[0], "missing_required_figure.png")
            source.write_text(broken, encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertFalse(out.exists())
            payload = json.loads(result.stderr[result.stderr.index("{"):])
            joined = "\n".join(payload["errors"])
            self.assertIn("Required figure references missing", joined)
            self.assertIn("Missing image files", joined)

    def test_missing_age_metabolism_figure_fails_before_output_creation(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-missing-age-figure-") as tmp:
            temp = Path(tmp)
            source = temp / "missing-age-figure.md"
            out = temp / "must-not-be-created"
            broken = valid_fixture_source().replace(FIGURES[-1], "missing_age_metabolism_figure.png")
            source.write_text(broken, encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertFalse(out.exists())
            payload = json.loads(result.stderr[result.stderr.index("{"):])
            joined = "\n".join(payload["errors"])
            self.assertIn("Required current-evidence figure references missing", joined)

    def test_age_metabolism_figure_caption_must_state_model_source_and_sd(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-age-caption-qa-") as tmp:
            temp = Path(tmp)
            source = temp / "bad-age-caption.md"
            out = temp / "must-not-be-created"
            broken = valid_fixture_source().replace(
                "Rat EPA MRID 49916405 age-specific CYP and CES mean ± SD.",
                "Age-related metabolism.",
            )
            source.write_text(broken, encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertFalse(out.exists())
            self.assertIn("caption must identify model/source and limits", result.stderr)

    def test_dangling_citation_authoring_instruction_and_spelling_fail_preflight(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-report-content-qa-") as tmp:
            temp = Path(tmp)
            source = temp / "content-errors.md"
            out = temp / "must-not-be-created"
            bad = valid_fixture_source().replace(
                "A temporary English paragraph cites",
                "State one falsifiable candidate mechanism. Delatamethrin. Citation [15]. A temporary English paragraph cites",
            )
            source.write_text(bad, encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertFalse(out.exists())
            payload = json.loads(result.stderr[result.stderr.index("{"):])
            joined = "\n".join(payload["errors"])
            self.assertIn("missing from References: [15]", joined)
            self.assertIn("Authoring instruction text detected", joined)
            self.assertIn("chemical-name misspelling", joined)

    def test_qa_insertion_explanation_is_flagged_as_authoring_instruction(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-report-instruction-qa-") as tmp:
            temp = Path(tmp)
            source = temp / "qa-instruction.md"
            out = temp / "must-not-be-created"
            fixture = valid_fixture_source().replace(
                "## References",
                "Table 4 is included because the QA requires these rows.\n\n## References",
            )
            source.write_text(fixture, encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertFalse(out.exists())
            self.assertIn("Authoring instruction text detected", result.stderr)

    def test_pbo_epidemiology_skill_instruction_is_rejected(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-report-pbo-directive-") as tmp:
            temp = Path(tmp); source = temp / "directive.md"; out = temp / "rendered"
            source.write_text(valid_fixture_source().replace("## References", "Keep PBO epidemiology observational and non-causal.\n\n## References"), encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertIn("Authoring instruction text detected", result.stderr)

    def test_bracketed_pmids_are_not_misreported_as_missing_reference_numbers(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-report-pmid-citation-qa-") as tmp:
            source = Path(tmp) / "pmid-brackets.md"
            fixture = valid_fixture_source().replace("Conclusion: Mouse", "Conclusion: The PMID identifiers [5007655; 12504175] are record IDs. Mouse")
            source.write_text(fixture, encoding="utf-8")
            from report.scripts.build_report import parse_markdown, validate_source
            validation = validate_source(parse_markdown(fixture), source, repo)
            errors = "\n".join(validation["reference_errors"])
            self.assertNotIn("In-text citation numbers missing from References: [5007655", errors)
            self.assertIn("Bracketed record IDs are not numbered in-text citations", errors)

    def test_duplicate_cyp_comparison_table_fails_preflight(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-duplicate-cyp-table-") as tmp:
            source = Path(tmp) / "duplicate-cyp.md"; output = Path(tmp) / "rendered"
            fixture = valid_fixture_source()
            start = fixture.index("| Target gene | Chemical | Assay ID | SID |")
            end = fixture.index("\n\n| Gene symbol |", start)
            cyp_table = fixture[start:end]
            fixture = fixture.replace("## References", cyp_table + "\n\n## References")
            source.write_text(fixture, encoding="utf-8")
            result = self.run_build(repo, source, output)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertIn("expected exactly one paired CYP comparison table, found 2", result.stderr)

    def test_mice_is_accepted_as_mouse_model_caption(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-caption-mice-") as tmp:
            source = Path(tmp) / "mice-caption.md"; output = Path(tmp) / "rendered"
            fixture = valid_fixture_source().replace("Mouse metabolism observation", "Mice metabolism observation")
            source.write_text(fixture, encoding="utf-8")
            result = self.run_build(repo, source, output)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_outcome_table_doi_must_match_reference_for_its_pmid(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-report-doi-mismatch-") as tmp:
            temp = Path(tmp); source = temp / "doi-mismatch.md"; out = temp / "rendered"
            fixture = valid_fixture_source().replace("| Deltamethrin | mouse developmental study", "| Deltamethrin | mouse developmental study")
            fixture = fixture.replace("| PBO | human cohort | prenatal air | MDI association | observational association | not causal proof | 21300677 |", "| PBO | human cohort | prenatal air | MDI association | observational association | not causal proof | 21300677; 10.1289/ehp.1104471 |")
            source.write_text(fixture, encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertIn("conflicts with References DOI", result.stderr)

    def test_reference_pmids_in_pubmed_link_targets_are_recognized(self):
        from report.scripts.build_report import parse_markdown, validate_latest_evidence_coverage

        fixture = valid_fixture_source()
        body, references = fixture.split("## References", 1)
        references = re.sub(
            r"PMID\s+(\d+)\.\s+https://pubmed\.ncbi\.nlm\.nih\.gov/\1/",
            lambda m: f"[PubMed](https://pubmed.ncbi.nlm.nih.gov/{m.group(1)}/)",
            references,
        )
        result = validate_latest_evidence_coverage(parse_markdown(body + "## References" + references))
        self.assertFalse(any(name.endswith("in References") for name in result["missing"]), result["missing"])
        self.assertNotIn("mouse primary/assessment sources in References", result["missing"])

    def test_conclusion_accepts_equivalent_ao402_limitation_but_requires_age_evidence(self):
        from report.scripts.build_report import parse_markdown, validate_latest_evidence_coverage

        fixture = valid_fixture_source().replace(
            "their link to AO402 remains unverified.",
            "a shared AO402 mechanism has not been demonstrated.",
        )
        result = validate_latest_evidence_coverage(parse_markdown(fixture))
        self.assertNotIn("conclusion states the AO402 linkage limitation", result["missing"])
        without_age_in_conclusion = fixture.replace(
            "rat age data (MRID 49916405) inform the comparison",
            "rat age data inform the comparison",
        )
        result = validate_latest_evidence_coverage(parse_markdown(without_age_in_conclusion))
        self.assertIn("conclusion integrates EPA age-specific evidence", result["missing"])

    def test_conclusion_accepts_do_not_establish_wording_but_still_requires_limit(self):
        from report.scripts.build_report import parse_markdown, validate_latest_evidence_coverage

        fixture = valid_fixture_source().replace(
            "their link to AO402 remains unverified.",
            "these records do not establish an AO402 outcome.",
        )
        result = validate_latest_evidence_coverage(parse_markdown(fixture))
        self.assertNotIn("conclusion states the AO402 linkage limitation", result["missing"])
        no_limit = fixture.replace("do not establish an AO402 outcome", "are relevant to AO402")
        result = validate_latest_evidence_coverage(parse_markdown(no_limit))
        self.assertIn("conclusion states the AO402 linkage limitation", result["missing"])

    def test_piperonyl_butoxide_exposure_name_is_linked_to_pbo_pmid_row(self):
        from report.scripts.build_report import parse_markdown, validate_required_tables

        fixture = valid_fixture_source().replace(
            "| PBO | human cohort | prenatal air | MDI association | observational association | not causal proof | 21300677 |",
            "| Piperonyl butoxide exposure | human cohort | prenatal air | MDI association | observational association | not causal proof | 21300677 |",
        )
        outcome = validate_required_tables(parse_markdown(fixture))["AO402 outcome comparison"]
        self.assertTrue(outcome["found"], outcome["missing"])
        self.assertNotIn("PMID 21300677 in the pbo row", outcome["missing"])

    def test_current_source_pbo_row_and_pmid_are_parsed_as_present(self):
        from report.scripts.build_report import parse_markdown, validate_required_tables

        repo = Path(__file__).resolve().parents[2]
        source = (repo / "report/ao402_report_source.md").read_text(encoding="utf-8-sig")
        outcome = validate_required_tables(parse_markdown(source))["AO402 outcome comparison"]
        self.assertTrue(outcome["found"], outcome["missing"])

    def test_markdown_doi_links_with_parentheses_parse_without_corruption(self):
        from report.scripts.build_report import pdf_inline, plain

        source = "DOI: [10.1016/S0278-6915(02)00249-1](https://doi.org/10.1016/S0278-6915(02)00249-1)."
        self.assertEqual(plain(source), "DOI: 10.1016/S0278-6915(02)00249-1.")
        self.assertIn(
            'href="https://doi.org/10.1016/S0278-6915(02)00249-1"',
            pdf_inline(source),
        )

    def test_actual_caption_paragraph_is_used_once_and_alt_is_not_a_caption(self):
        from report.scripts.build_report import parse_markdown

        text = "![Figure 1. accessibility-only duplicate](experiment/figures/example.png)\n\nFigure 1. Actual caption from its own paragraph with assay context.\n\nBody text."
        blocks = parse_markdown(text)
        images = [block for block in blocks if block.kind == "image"]
        paragraphs = [block.value for block in blocks if block.kind == "paragraph"]
        self.assertEqual(len(images), 1)
        self.assertEqual(images[0].extra, "Figure 1. Actual caption from its own paragraph with assay context.")
        self.assertEqual(sum("Figure 1." in str(block.extra or "") for block in images), 1)
        self.assertFalse(any("accessibility-only duplicate" in paragraph for paragraph in paragraphs))
        self.assertFalse(any("Actual caption" in paragraph for paragraph in paragraphs))

    def test_alt_text_without_a_real_caption_remains_uncaptioned(self):
        from report.scripts.build_report import parse_markdown

        blocks = parse_markdown("![Figure 1. This alt text must not pass caption QA](experiment/figures/example.png)")
        image = next(block for block in blocks if block.kind == "image")
        self.assertEqual(image.extra, "")

    def test_caption_normalizer_materializes_existing_figure_alt_text(self):
        from report.scripts.build_report import normalize_figure_captions, parse_markdown

        source = "\n\n".join(
            f"![Figure {n}. Figure caption {n}.](experiment/figures/{name})"
            for n, name in enumerate(FIGURES, 1)
        )
        normalized, added = normalize_figure_captions(source)
        self.assertEqual(added, list(range(1, 7)))
        images = [block for block in parse_markdown(normalized) if block.kind == "image"]
        self.assertEqual(len(images), 6)
        self.assertTrue(all(block.extra.strip().startswith(f"Figure {n}.") for n, block in enumerate(images, 1)))

    def test_caption_normalizer_is_idempotent_and_preserves_explicit_captions(self):
        from report.scripts.build_report import normalize_figure_captions

        source = "Figure 1. Existing caption.\n\n![Figure 1. Alt text.](figure.png)\n"
        once, added_once = normalize_figure_captions(source)
        twice, added_twice = normalize_figure_captions(once)
        self.assertEqual(added_once, [])
        self.assertEqual(added_twice, [])
        self.assertEqual(once, source)
        self.assertEqual(twice, source)

    def test_caption_normalizer_does_not_promote_generic_alt_text(self):
        from report.scripts.build_report import normalize_figure_captions

        source = "![An image without a caption.](figure.png)\n"
        normalized, added = normalize_figure_captions(source)
        self.assertEqual(added, [])
        self.assertEqual(normalized, source)

    def test_source_record_links_keep_targets_with_short_display_labels(self):
        from report.scripts.build_report import table_display_value

        url = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/2283107/CSV?cid=40585,5794"
        self.assertEqual(table_display_value(url, "Source record"), f"[PubChem]({url})")
        self.assertEqual(table_display_value("Active", "Outcome"), "Active")

    def test_wide_table_weights_reserve_space_for_chemical_and_condition_fields(self):
        from report.scripts.build_report import table_column_weights

        weights = table_column_weights(["Target gene", "Chemical", "AID", "SID", "Species/model", "Assay conditions", "Measured value", "Unit", "Outcome", "Source record"])
        self.assertEqual(len(weights), 10)
        self.assertGreater(weights[1], weights[2])
        self.assertGreater(weights[5], weights[-1])

    def test_reproduction_paths_are_checked_in_data_availability_after_references(self):
        from report.scripts.build_report import parse_markdown, validate_latest_evidence_coverage

        paths = [
            "experiment/scripts/create_ao402_mixture_figure_set_v3.py",
            "experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py",
            "experiment/scripts/plot_epa_age_cyp_ces_metabolism.py",
            "experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py",
        ]
        source = (
            "## References\n\n[1] Example. https://example.org/\n\n"
            "## Data Availability and Reproducibility\n\n"
            + "\n".join(f"- `{path}`" for path in paths)
        )
        result = validate_latest_evidence_coverage(parse_markdown(source))
        self.assertFalse(any(name.startswith("current reproduction path ") for name in result["missing"]))

        source_without_one = source.replace(paths[-1], "removed.py")
        result = validate_latest_evidence_coverage(parse_markdown(source_without_one))
        self.assertIn(f"current reproduction path {paths[-1]}", result["missing"])

    def test_aid_2283107_requires_both_chemical_specific_cyp2d6_records(self):
        from report.scripts.build_report import parse_markdown, validate_required_tables

        fixture = valid_fixture_source()
        result = validate_required_tables(parse_markdown(fixture))["CYP assay comparison"]
        self.assertTrue(result["found"])
        self.assertEqual(result["missing"], [])
        without_pair = fixture.replace(
            "| CYP2D6 | Deltamethrin | AID 2283107 | SID 528252435 | human | biochemical cell-free enzyme activity | 2.27358 | uM | Active |\n",
            "",
        ).replace(
            "| CYP2D6 | Piperonyl butoxide | AID 2283107 | SID 528257880 | human | biochemical cell-free enzyme activity | 3.87126 | uM | Active |\n",
            "",
        )
        failed = validate_required_tables(parse_markdown(without_pair))["CYP assay comparison"]
        self.assertIn("AID 2283107 Deltamethrin CYP2D6 row", failed["missing"])
        self.assertIn("AID 2283107 PBO CYP2D6 row", failed["missing"])
        wrong_value = fixture.replace("| CYP2D6 | Deltamethrin | AID 2283107 | SID 528252435 | human | biochemical cell-free enzyme activity | 2.27358 |", "| CYP2D6 | Deltamethrin | AID 2283107 | SID 528252435 | human | biochemical cell-free enzyme activity | 99.0 |")
        value_failure = validate_required_tables(parse_markdown(wrong_value))["CYP assay comparison"]
        self.assertTrue(any("Deltamethrin SID/species/conditions/value" in item for item in value_failure["missing"]))

    def test_qa_treats_micro_units_as_scientific_symbols_and_keeps_balanced_doi_url(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import qa_report

        unit_text = "CLint 0.0130 µl/min/mg protein; concentration 3.2 μM"
        self.assertEqual(qa_report.non_english_letters(unit_text), [])
        self.assertTrue(qa_report.non_english_letters("Korean 한글") )
        doi = "https://doi.org/10.1016/S0278-6915(02)00249-1"
        markdown = f"Reference: [DOI]({doi})."
        self.assertEqual(qa_report.markdown_link_urls(markdown), [doi])

    def test_latest_evidence_omission_fails_before_render(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-report-current-evidence-") as tmp:
            temp = Path(tmp); source = temp / "outdated.md"; out = temp / "rendered"
            fixture = valid_fixture_source()
            body, refs = fixture.split("## References", 1)
            fixture = body.replace("512227", "999999") + "## References" + refs
            source.write_text(fixture, encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertIn("Latest evidence coverage failed", result.stderr)
            self.assertFalse(out.exists())

    def test_duplicate_outcome_comparison_tables_fail_preflight(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-duplicate-outcome-table-") as tmp:
            temp = Path(tmp)
            source = temp / "duplicate-outcome-table.md"
            out = temp / "must-not-be-created"
            fixture = valid_fixture_source()
            duplicate = (
                "| Chemical | Study / model | Exposure / conditions | Endpoint / result | Evidence class | Limitation | PMID/DOI |\n"
                "|---|---|---|---|---|---|---|\n"
                "| Deltamethrin | mouse developmental study | 1 mg/kg/day | social memory and LTP | animal observation | not a human diagnosis | 39706027 |\n"
                "| PBO | human cohort | prenatal air | MDI association | observational association | not causal proof | 21300677 |\n\n"
            )
            fixture = fixture.replace("## References", duplicate + "## References")
            source.write_text(fixture, encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertFalse(out.exists())
            self.assertIn("expected exactly one outcome comparison table, found 2", result.stderr)

    def test_caption_renderer_adds_one_stable_number_to_plain_caption(self):
        from report.scripts.build_report import numbered_figure_caption

        self.assertEqual(numbered_figure_caption("Outcome evidence map.", 3), "Figure 3. Outcome evidence map.")
        self.assertEqual(numbered_figure_caption("Figure 3", 3), "Figure 3.")

    def test_repeated_pair_selection_rationale_fails_preflight(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-report-rationale-qa-") as tmp:
            temp = Path(tmp)
            source = temp / "repeated-rationale.md"
            out = temp / "must-not-be-created"
            fixture = valid_fixture_source().replace(
                "## References",
                "Deltamethrin + PBO is the prespecified comparison pair.\n\n"
                "Deltamethrin + PBO is the prespecified comparison pair.\n\n## References",
            )
            source.write_text(fixture, encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 2, msg=result.stdout + result.stderr)
            self.assertFalse(out.exists())
            self.assertIn("rationale lead sentence is repeated", result.stderr)

    def test_post_render_qa_failure_discards_staged_files(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-post-render-qa-fail-") as tmp:
            temp = Path(tmp)
            source = temp / "duplicate.md"
            out = temp / "must-not-be-created"
            fixture = valid_fixture_source()
            duplicate = "A temporary English paragraph cites [PubMed](https://pubmed.ncbi.nlm.nih.gov/21300677/) and https://aopwiki.org/aops/442."
            source.write_text(fixture.replace(duplicate, duplicate + "\n\n" + duplicate), encoding="utf-8")
            result = self.run_build(repo, source, out)
            self.assertNotEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertFalse(out.exists(), "QA-failed DOCX/PDF/JSON must remain staged and be discarded")
            self.assertIn("staged files were discarded", result.stderr)

    def test_valid_fixture_renders_figures_links_code_and_passes_qa(self):
        repo = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ao402-report-pipeline-") as tmp:
            temp = Path(tmp)
            source = temp / "fixture.md"
            out = temp / "rendered-fixture"
            source.write_bytes(b"\xef\xbb\xbf" + valid_fixture_source().encode("utf-8"))
            result = self.run_build(repo, source, out)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            qa = json.loads((out / "ao402_report_qa.json").read_text(encoding="utf-8"))
            self.assertEqual(qa["status"], "PASS", msg=json.dumps(qa, indent=2))
            self.assertEqual(qa["tables"], {"source": 4, "docx": 4})
            self.assertEqual(qa["figures"]["source"], len(FIGURES))
            self.assertEqual(qa["figures"]["docx"], len(FIGURES))
            self.assertEqual(qa["figures"]["pdf"], len(FIGURES))
            self.assertEqual(qa["figures"]["additional_required_missing"], [])
            self.assertGreaterEqual(qa["pages"], 1)
            archived_source = out / "ao402_report_source.md"
            self.assertTrue(archived_source.is_file())
            self.assertEqual(qa["source_snapshot"]["sha256"], qa["source_sha256"])
            self.assertTrue(qa["source_snapshot"]["byte_identical_to_source"])
            self.assertEqual(qa["source_sha256"], hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertNotEqual(qa["source_sha256"], qa["source_content_sha256"])
            from docx import Document
            doc = Document(out / "ao402_comparative_evidence_report.docx")
            sid_cells = [cell for table in doc.tables for row in table.rows for cell in row.cells if "123456789" in cell.text]
            self.assertTrue(sid_cells)
            self.assertIn("\u00a0", sid_cells[0].text)
            self.assertIn(b"noWrap", sid_cells[0]._tc.tcPr.xml.encode("utf-8"))
            self.assertTrue(qa["docx_links"])
            self.assertTrue(qa["pdf_links"])
            self.assertEqual(qa["code_blocks"], 1)
            self.assertFalse(any(qa["markdown_artifacts_in_output"].values()))
            print("Structural fixture QA:", json.dumps({
                "pages": qa["pages"], "tables": qa["tables"], "figures": qa["figures"],
                "links_docx": len(qa["docx_links"]), "links_pdf": len(qa["pdf_links"]),
                "status": qa["status"],
            }, ensure_ascii=False))


if __name__ == "__main__":
    unittest.main(verbosity=2)
