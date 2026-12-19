#!/usr/bin/env python3
"""Run the AO402 figure generator twice and compare all expected output hashes."""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIGURES = ROOT / "experiment/figures"
GENERATOR = ROOT / "experiment/scripts/create_ao402_figure_set_v2.py"
STEMS = (
    "ao402_aop442_aop489_structure_v2",
    "ao402_deltamethrin_targets_pathways_v2",
    "ao402_pbo_targets_pathways_v2",
    "ao402_common_biological_associations_v1",
    "ao402_shared_candidate_evidence_matrix_v1",
    "ao402_outcome_evidence_map_v2",
)
OUTPUTS = [FIGURES / f"{stem}.{ext}" for stem in STEMS for ext in ("png", "pdf", "svg")]
OUTPUTS.append(ROOT / "experiment/results/ao402_common_node_comparison_v1.csv")


def output_hashes() -> dict[str, str]:
    missing = [str(path) for path in OUTPUTS if not path.is_file() or path.stat().st_size == 0]
    if missing:
        raise FileNotFoundError("Missing or empty outputs: " + ", ".join(missing))
    return {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in OUTPUTS}


def main() -> int:
    before = {}
    after = {}
    for index, target in enumerate((before, after), start=1):
        subprocess.run([sys.executable, str(GENERATOR)], cwd=ROOT, check=True)
        target.update(output_hashes())
        print(f"Run {index}: {len(target)} outputs hashed")
    differences = [path for path in before if before[path] != after[path]]
    if differences:
        print("REPRODUCIBILITY: FAIL")
        print("Changed outputs: " + ", ".join(differences))
        return 1
    print(f"REPRODUCIBILITY: PASS ({len(OUTPUTS)} outputs byte-identical across two runs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
