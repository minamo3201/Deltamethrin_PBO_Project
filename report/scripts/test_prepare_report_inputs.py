"""Tests for provenance-linked report-input preparation; no manuscript outputs."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare_report_inputs as inputs  # noqa: E402


class EvidenceBriefTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2]
        cls.brief = inputs.render_brief(cls.root)

    def test_brief_is_deterministic_from_current_repository(self):
        self.assertEqual(self.brief, inputs.render_brief(self.root))

    def test_three_required_tables_are_generated_with_source_traces(self):
        for heading in (
            "### Paired PubChem CYP assay records",
            "### CTD SHH/SMO gene-record comparison",
            "### AO402-related outcome evidence comparison",
        ):
            self.assertIn(heading, self.brief)
        self.assertIn("AID 2284391", self.brief)
        self.assertIn("PMID:39706027", self.brief)
        self.assertIn("PMID:21300677", self.brief)
        self.assertIn("data/processed/ao402_pubchem_cyp_common_assay_audit_2026-11-23.csv", self.brief)
        self.assertIn("experiment/results/ao402_network_edge_ledger_2026-11-23.csv", self.brief)

    def test_aid_2283107_pair_and_primary_bibliographic_crosscheck_are_in_brief(self):
        for token in (
            "AID 2283107 (human cell-free NVS_ADME_hCYP2D6)",
            "SID 528252435", "2.27358", "SID 528257880", "3.87126",
            "PMID 39706027", "10.1016/j.jhazmat.2024.136893",
            "PMID 21518722", "10.1542/peds.2011-0523",
            "Identifier-conflict warning",
        ):
            self.assertIn(token, self.brief)

    def test_ambiguous_or_missing_assay_rows_are_not_promoted_to_paired_evidence(self):
        paired = self.brief.split("### CTD SHH/SMO gene-record comparison", 1)[0]
        self.assertNotIn("| CYP2C9 | Deltamethrin | AID 2283108 |", paired)
        self.assertNotIn("| CYP2C19 | Deltamethrin | AID 2283113 |", paired)
        self.assertIn("AID 2283108", paired)
        self.assertIn("AID 2283113", paired)
        self.assertIn("no dlt row returned", paired.casefold())

    def test_aop_counts_and_age_table_preserve_registered_scope(self):
        self.assertIn("AOP442 registered KER rows: 6; AOP489 registered KER rows: 0", self.brief)
        self.assertIn("Deltamethrin-alone rat liver-microsome records", self.brief)
        self.assertIn("CLint mean", self.brief)
        self.assertIn("Source-reported SD", self.brief)

    def test_brief_declares_noninterpretive_role_and_provenance_hashes(self):
        self.assertIn("does not make scientific interpretations or causal claims", self.brief)
        self.assertIn("SHA-256", self.brief)
        self.assertIn("Solar Pro 4 or Solar Mini 4.5 must write", self.brief)

    def test_brief_guides_latest_evidence_conclusion_and_exact_reproduction_paths(self):
        for required in (
            "mouse co-exposure metabolism finding (PMID 512227)",
            "rat-human CYP/CES differences (PMID 16855054)",
            "EPA rat Deltamethrin-alone age-specific CYP/CES means and SDs (MRID 49916405)",
            "do not establish an AO402 outcome or a human mixture-cognition effect",
            "experiment/results/pdf_table_extraction_audit_2026-11-24.md",
            "experiment/scripts/create_ao402_mixture_figure_set_v3.py",
            "experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py",
            "experiment/scripts/plot_epa_age_cyp_ces_metabolism.py",
            "experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py",
        ):
            self.assertIn(required, self.brief)

    def test_skill_uses_the_restored_native_opencode_workflow(self):
        skill = (self.root / "skill/evidence-report/SKILL.md").read_text(encoding="utf-8")
        prompt = unquote("skill%2F%20%ED%8F%B4%EB%8D%94%EC%9D%98%20%EC%A7%80%EC%B9%A8%EC%97%90%20%EB%94%B0%EB%9D%BC%20%EC%B5%9C%EC%A2%85%20%EB%B3%B4%EA%B3%A0%EC%84%9C%EB%A5%BC%20%EC%9E%91%EC%84%B1%ED%95%B4%20%EC%A4%98.")
        self.assertIn(prompt, skill)
        readme = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn(prompt, readme)
        for required in ("`read`", "`write`", "`edit`", "`bash`", "report/ao402_report_source.md", "--out-dir report/generated_solar_<unique-run-id>"):
            self.assertIn(required, skill)
        for obsolete in ("ao402_report_autocapture", "experimental.text.complete", "ao402_report_writer_save_completed_source"):
            self.assertNotIn(obsolete, skill)

    def test_skill_retains_required_figures_tables_scientific_boundaries_and_checklist(self):
        skill = (self.root / "skill/evidence-report/SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(skill.count("experiment/figures/ao402_"), 6)
        for token in ("AO402", "AID 2283108", "AID 2283113", "C017180", "AOP442", "AOP489", "non-causal", "individual-difference", "Carry the mouse finding", "rat-human distinction", "age pattern", "experiment/results/pdf_table_extraction_audit_2026-11-24.md", "exact four current script paths listed in the generated evidence brief"):
            self.assertIn(token.casefold(), skill.casefold())
        checklist = skill.split("Before completion, retain and answer every professor criterion:", 1)[1]
        self.assertEqual(sum(line[:2].rstrip(".").isdigit() for line in checklist.splitlines()), 10)


if __name__ == "__main__":
    unittest.main()
