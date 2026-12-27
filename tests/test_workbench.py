"""The committed results must be reproducible, and Excel must agree with Python."""

import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
SOFFICE = shutil.which("soffice") or shutil.which("libreoffice")


@pytest.fixture(scope="module")
def rebuilt(tmp_path_factory):
    """Run all three scripts in an empty folder."""
    folder = tmp_path_factory.mktemp("rebuilt")
    (folder / "data").mkdir()
    for script in ("generate_bom.py", "should_cost.py", "build_tracker.py"):
        subprocess.run([sys.executable, str(ROOT / script)], cwd=folder, check=True)
    return folder


@pytest.mark.parametrize(
    "name",
    [
        "data/bom.csv",
        "results/should_cost_by_part.csv",
        "results/commodity_waterfall.csv",
        "results/negotiation_pack.csv",
        "results/summary.md",
    ],
)
def test_committed_files_are_reproducible(rebuilt, name):
    assert (rebuilt / name).read_text(encoding="utf-8") == (ROOT / name).read_text(encoding="utf-8")


@pytest.mark.skipif(SOFFICE is None, reason="needs LibreOffice to calculate the formulas")
def test_excel_agrees_with_python(rebuilt):
    from openpyxl import load_workbook

    out = rebuilt / "calculated"
    subprocess.run(
        [
            SOFFICE,
            "--headless",
            "--convert-to",
            "xlsx",
            "--outdir",
            str(out),
            str(rebuilt / "target_cost_tracker.xlsx"),
        ],
        check=True,
        timeout=120,
    )
    book = load_workbook(out / "target_cost_tracker.xlsx", data_only=True)

    header, *rows = book["BOM"].iter_rows(values_only=True)
    excel = {row[0]: row[header.index("gap_jpy")] for row in rows}
    with open(rebuilt / "results/should_cost_by_part.csv", encoding="utf-8") as f:
        python = {row["part_no"]: float(row["gap_jpy"]) for row in csv.DictReader(f)}
    assert excel.keys() == python.keys() and len(python) == 26
    for part, gap in python.items():
        assert excel[part] == pytest.approx(gap, abs=0.11), part

    summary = {row[0]: row[1] for row in book["Summary"].iter_rows(values_only=True)}
    assert round(summary["Current assembly cost"]) == 5727
    assert round(summary["Should-cost (bottom-up + market benchmark)"]) == 5085
    assert round(summary["Target cost"]) == 5269
