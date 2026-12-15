"""The committed Power BI project is exactly what powerbi/build_pbip.py generates from the
committed Parquet files, so the report can never drift from its generator."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GENERATED = ("OlistDeliveries.pbip", "OlistDeliveries.SemanticModel", "OlistDeliveries.Report")


def files(base: Path) -> dict[str, bytes]:
    out = {}
    for name in GENERATED:
        path = base / name
        items = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())
        out.update({str(p.relative_to(base)): p.read_bytes() for p in items})
    return out


def test_the_committed_project_matches_a_fresh_build(tmp_path):
    env = {**os.environ, "OLIST_PBI_OUT": str(tmp_path)}
    subprocess.run([sys.executable, str(ROOT / "powerbi" / "build_pbip.py")], env=env,
                   check=True, capture_output=True)
    fresh, committed = files(tmp_path), files(ROOT / "powerbi")
    assert sorted(fresh) == sorted(committed)
    changed = [name for name in fresh if fresh[name] != committed[name]]
    assert changed == []
