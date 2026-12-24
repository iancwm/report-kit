"""Column widths that ``table-widths.lua`` gives Markdown tables."""
from __future__ import annotations

from pathlib import Path
import re
import shutil
import subprocess

import pytest

FILTER = Path(__file__).resolve().parents[1] / "publication_pipeline" / "filters" / "table-widths.lua"
LONG = "A dated history of board lots, the minimum number of shares in an order"


def _widths(rows: str) -> list[float]:
    if shutil.which("pandoc") is None:
        pytest.skip("pandoc not on PATH")
    proc = subprocess.run(
        ["pandoc", "-f", "markdown-raw_tex", "-t", "latex", "--lua-filter", str(FILTER)],
        input=rows, capture_output=True, text=True, timeout=60, check=True,
    )
    return [float(value) for value in re.findall(r"\\real\{([\d.]+)\}", proc.stdout)]


def _table(separator: str, text: str = LONG) -> str:
    return f"| Part | You build | This week? |\n{separator}\n| C | {text} | No |\n"


@pytest.mark.parametrize("separator", ["|---|---|---|", "|:---|:---|---:|", "| --- | --- | --- |"])
def test_equal_dashes_on_a_long_table_follow_the_content(separator: str) -> None:
    part, build, week = _widths(_table(separator))
    assert build > 0.6
    assert part < 0.2 and week < 0.2
    assert part + build + week == pytest.approx(1.0, abs=0.001)


def test_uneven_dashes_on_a_long_table_are_kept() -> None:
    assert _widths(_table("|--|----|--|")) == pytest.approx([0.25, 0.5, 0.25], abs=0.001)


def test_short_tables_still_follow_the_content() -> None:
    part, build, _ = _widths(_table("|---|---|---|", "A dated lookup of board lots"))
    assert build > part


def _latex(markdown: str) -> str:
    if shutil.which("pandoc") is None:
        pytest.skip("pandoc not on PATH")
    return subprocess.run(
        ["pandoc", "-f", "markdown-raw_tex", "-t", "latex", "--lua-filter", str(FILTER)],
        input=markdown, capture_output=True, text=True, timeout=60, check=True,
    ).stdout


def test_a_short_table_reserves_its_height() -> None:
    out = _latex("Text.\n\n" + _table("|---|---|---|"))
    assert out.index("Text.") < out.index(r"\RKReserveSpace{") < out.index(r"\begin{longtable}")


def test_the_reservation_goes_before_a_heading_above_the_table() -> None:
    out = _latex("Text.\n\n## Rules\n\n" + _table("|---|---|---|"))
    assert out.index(r"\RKReserveSpace{") < out.index(r"\subsection{Rules}")


def test_wrapped_cells_reserve_more_lines() -> None:
    def lines(text: str) -> int:
        return int(re.search(r"\\RKReserveSpace\{(\d+)", _latex(_table("|---|---|---|", text)))[1])
    assert lines(LONG * 4) > lines("Short")


def test_a_long_table_may_still_break() -> None:
    rows = "".join(f"| {n} | b | c |\n" for n in range(40))
    assert r"\RKReserveSpace" not in _latex("| Part | You build | Now |\n|---|---|---|\n" + rows)
