#!/usr/bin/env python3
"""Re-run the v3 AO402 figures twice, validate edge semantics, and archive hashes."""
from __future__ import annotations
import csv, hashlib, json, subprocess, sys
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SCRIPT=ROOT/"experiment/scripts/create_ao402_mixture_figure_set_v3.py"
FIG=ROOT/"experiment/figures"
RESULTS=ROOT/"experiment/results"
DATA=ROOT/"data/processed"
STEMS=("ao402_aop442_aop489_structure_v3","ao402_deltamethrin_targets_pathways_v3",
       "ao402_pbo_targets_pathways_v3","ao402_common_biological_associations_v3",
       "ao402_shared_candidate_evidence_matrix_v3","ao402_outcome_evidence_map_v3",
       "ao402_mixture_cyp_ao402_hypothesis_v1")
OUTPUTS=[FIG/f"{s}.{e}" for s in STEMS for e in ("png","pdf","svg")]
OUTPUTS += [RESULTS/"ao402_common_node_comparison_v2.csv",RESULTS/"ao402_mixture_network_edge_ledger_2026-11-24.csv"]
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def hashes():
 missing=[str(p.relative_to(ROOT)) for p in OUTPUTS if not p.is_file() or p.stat().st_size==0]
 if missing: raise FileNotFoundError("Missing/empty generated outputs: "+", ".join(missing))
 return {p.relative_to(ROOT).as_posix():sha(p) for p in OUTPUTS}
def validate_data():
 with (DATA/"ao402_cyp_mixture_metabolism_evidence_2026-11-24_v2.csv").open(encoding="utf-8-sig",newline="") as f:evidence=list(csv.DictReader(f))
 with (RESULTS/"ao402_mixture_network_edge_ledger_2026-11-24.csv").open(encoding="utf-8-sig",newline="") as f:edges=list(csv.DictReader(f))
 ids={r["evidence_id"] for r in evidence}
 required={"MIX-MOUSE-OX","MIX-MOUSE-SENS","MIX-MOUSE-INHIBITOR-RETENTION-ARCHIVE","DLT-RAT-CYP-CES","DLT-HUMAN-ISOFORM","DLT-HUMAN-RAT-MICROSOME-DIFFERENCE","DLT-HUMAN-RAT-PLASMA-ESTERASE","DLT-HUMAN-CYP2C9-NEG","RAT-CYP-MODIFIER-NEURO","PBO-HUMAN-ANTIPYRINE","DLT-AO402-SINGLE","PBO-AO402-EPID"}
 assert required<=ids, f"Evidence missing: {sorted(required-ids)}"
 assert all(r["line_style"] in {"solid","dashed","none"} for r in edges)
 assert all(r["source_url"] for r in edges), "An edge is missing source URL"
 assert all(r["line_style"]=="solid" for r in edges if r["relation"]=="PubChem assay Active call")
 assert all(r["assay_id"] and r["sid"] and r["value"] and r["unit"] for r in edges if r["relation"]=="PubChem assay Active call"), "Assay edge lacks AID/SID/value/unit"
 dashed=[r for r in edges if r["line_style"]=="dashed"]
 assert len(dashed)==1 and dashed[0]["relation"]=="analyst-proposed bridge"
 assert not any(r["target"]=="AO402 cognitive effect" and r["line_style"]=="solid" for r in edges)
 assert sum(r["evidence_id"]=="MIX-MOUSE-OX" for r in edges)==1
 assert any(r["evidence_id"]=="DLT-HUMAN-CYP2C9-NEG" for r in evidence)
 return len(evidence),len(edges),len(dashed)
def main():
 n_e,n_edges,n_dashed=validate_data(); runs=[]
 for i in range(2):
  subprocess.run([sys.executable,str(SCRIPT)],cwd=ROOT,check=True)
  runs.append(hashes()); print(f"Run {i+1}: {len(runs[-1])} outputs hashed")
 differing=[p for p in runs[0] if runs[0][p]!=runs[1][p]]
 if differing: raise SystemExit("REPRODUCIBILITY FAIL: "+", ".join(differing))
 payload={"status":"PASS","run_date":date.today().isoformat(),"python":sys.version.split()[0],
          "generator":"experiment/scripts/create_ao402_mixture_figure_set_v3.py",
          "output_count":len(OUTPUTS),"figure_concepts":len(STEMS),"evidence_rows":n_e,
          "edge_rows":n_edges,"dashed_inference_edges":n_dashed,"byte_identical_across_two_runs":True,
          "outputs_sha256":runs[1],"scope":"Deterministic local reproduction; not an independent environment test or a scientific re-review."}
 out=RESULTS/"ao402_mixture_figure_reproducibility_2026-11-24.json"
 out.write_text(json.dumps(payload,indent=2)+"\n",encoding="utf-8")
 print(f"REPRODUCIBILITY: PASS ({len(OUTPUTS)} outputs byte-identical; {n_edges} ledger edges; 1 dashed inference)")
 return 0
if __name__=="__main__":raise SystemExit(main())
