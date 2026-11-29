"""Run the root corpus audit utility for backwards-compatible output paths."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts" / "audit_corpus.py"), run_name="__main__")
