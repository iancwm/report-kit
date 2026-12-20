"""Equal-height card rows (2026-12-10 spec §5.3 / AC3; sprint A6)."""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess

import pytest

pymupdf = pytest.importorskip("pymupdf")

REPO = Path(__file__).resolve().parents[1]
TEMPLATES = REPO / "latex_templates"
MM = 72 / 25.4
TALL = (
    "This card has a lot more text so that it runs over several lines and becomes the "
    "tallest card in its row by a clear margin, more than the theme minimum."
)


def _compile(tmp_path: Path, body: str, theme: str = "executive") -> tuple[int, str, Path]:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    (tmp_path / "cards.tex").write_text(
        f"\\documentclass[theme={theme},publication-type=presentation]{{reportkit-slides}}\n"
        "\\begin{document}\n" + body + "\n\\end{document}\n",
        encoding="utf-8",
    )
    env = dict(
        os.environ, LC_ALL="C",
        TEXINPUTS=f"{TEMPLATES}:{TEMPLATES / 'themes'}:{TEMPLATES / 'publication_types'}:",
    )
    proc = None
    for _ in range(2):
        proc = subprocess.run(
            [engine, "-interaction=nonstopmode", "-halt-on-error", "cards.tex"],
            cwd=tmp_path, env=env, capture_output=True, text=True, timeout=240,
        )
        if proc.returncode:
            break
    assert proc is not None
    return proc.returncode, proc.stdout, tmp_path / "cards.pdf"


def _cards(page):
    rects = [d["rect"] for d in page.get_drawings() if d.get("fill") and 30 * MM < d["rect"].width < 100 * MM]
    rows: dict[float, list] = {}
    for rect in rects:
        rows.setdefault(round(rect.y0, 0), []).append(rect)
    return [sorted(row, key=lambda r: r.x0) for _, row in sorted(rows.items())]


GRID = (
    "\\begin{frame}\\begin{assertionslide}{Cards}\n"
    "\\begin{cardgrid}[columns=3,variant=surface]\n"
    "\\carditem[numbered]{Short}{One line.}\n"
    f"\\carditem[numbered]{{Tall}}{{{TALL}}}\n"
    "\\carditem[accent-rail]{Medium}{Two lines of text here, probably wrapping once.}\n"
    "\\end{cardgrid}\n\\end{assertionslide}\\end{frame}\n"
)


@pytest.mark.parametrize("theme", ["executive", "venture"])
def test_ac3_cards_in_a_row_share_one_height(tmp_path: Path, theme: str) -> None:
    code, log, pdf = _compile(tmp_path, GRID, theme)
    assert code == 0, log[-3000:]
    rows = _cards(pymupdf.open(pdf)[0])
    assert len(rows) == 1 and len(rows[0]) == 3
    heights = [rect.height for rect in rows[0]]
    assert max(heights) - min(heights) < 0.5
    # The fill sits inside the frame rules (2 x 0.45 pt) of the 22 mm card.
    assert min(heights) >= 22 * MM - 0.9 - 0.3, "no card is shorter than the theme minimum"


def test_rows_are_sized_independently_and_short_rows_keep_the_minimum(tmp_path: Path) -> None:
    body = (
        "\\begin{frame}\\begin{assertionslide}{Cards}\n"
        "\\begin{cardgrid}[columns=2]\n"
        f"\\carditem{{A}}{{{TALL}}}\n\\carditem{{B}}{{Short.}}\n"
        "\\carditem{C}{Short.}\n\\carditem{D}{Short.}\n"
        "\\end{cardgrid}\n\\end{assertionslide}\\end{frame}\n"
    )
    code, log, pdf = _compile(tmp_path, body)
    assert code == 0, log[-3000:]
    first, second = _cards(pymupdf.open(pdf)[0])
    assert abs(first[0].height - first[1].height) < 0.5
    assert abs(second[0].height - second[1].height) < 0.5
    assert first[0].height > second[0].height + 5 * MM
    assert second[0].height == pytest.approx(22 * MM - 0.9, abs=0.3)


def test_two_column_rows_stay_on_one_line(tmp_path: Path) -> None:
    body = (
        "\\begin{frame}\\begin{assertionslide}{Cards}\n\\begin{cardgrid}[columns=2]\n"
        "\\carditem{A}{One.}\n\\carditem{B}{Two.}\n\\end{cardgrid}\n\\end{assertionslide}\\end{frame}\n"
    )
    code, log, pdf = _compile(tmp_path, body)
    assert code == 0, log[-3000:]
    rows = _cards(pymupdf.open(pdf)[0])
    assert len(rows) == 1 and len(rows[0]) == 2, "a full row is exactly the measure, not 1sp over"


def test_numbered_ordinals_are_not_advanced_twice(tmp_path: Path) -> None:
    code, log, pdf = _compile(tmp_path, GRID)
    assert code == 0, log[-3000:]
    text = pymupdf.open(pdf)[0].get_text()
    assert "1" in text.split() and "2" in text.split()
    assert "3" not in text.split() and "4" not in text.split()


def test_grid_below_the_body_area_warns(tmp_path: Path) -> None:
    cards = "".join(f"\\carditem{{Card {index}}}{{{TALL}}}\n" for index in range(4))
    body = (
        "\\begin{frame}\\begin{assertionslide}{Too many cards}\n"
        f"\\begin{{cardgrid}}[columns=2]\n{cards}\\end{{cardgrid}}\n"
        "\\end{assertionslide}\\end{frame}\n"
    )
    code, log, _ = _compile(tmp_path, body)
    assert code == 0, "a warning, not an error"
    assert "PRESENTATION_CARDGRID_OVERFLOW" in log
