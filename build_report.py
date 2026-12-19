"""Compatibility entry point; all report export goes through the canonical Markdown pipeline."""
from pathlib import Path
import runpy
import sys

pipeline_dir = Path(__file__).resolve().parent / "report" / "scripts"
sys.path.insert(0, str(pipeline_dir))
runpy.run_path(str(pipeline_dir / "build_report.py"), run_name="__main__")