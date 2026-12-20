"""Rendered checks for the slide table (docs/specs/2026-12-18-presentation-review-sprint-engine.md, A2).

Covers the shared table treatment (flush-left measure, Ink header band with
white bold head cells, right-aligned numeric columns, monospace identifier
columns, the table-font floor), \\RKKey (filled band plus bold), the run-in
"Table N." caption with \\RKKeyNote, and the two-pass overflow error that
names the rows that fit.
"""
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
INK = 0x17202A

KEY_TABLE = r"""
\begin{frame}\begin{evidenceslide}{The edited close moves one return}
\begin{slidetable}[caption={Closes by entity.},source={Synthetic record.},note={Highlighted: the edited close}]{i t n n}
Entity & Name & Run A & Run B \\
E0004 & Alpha Corp & 98.26 & \RKKey{99.26} \\
b0 & Beta & 1,204.10 & 1,204.10 \\
\end{slidetable}
\end{evidenceslide}\end{frame}
"""

PROSE_TABLE = r"""
\begin{frame}\begin{evidenceslide}{Two columns use the prose measure}
\begin{slidetable}[caption={Counts.}]{t n}
Metric & Value \\
Rows & 6 \\
\end{slidetable}
\end{evidenceslide}\end{frame}
"""


def _rows(count: int) -> str:
    return "".join(f"E{index} & {index} & {index * 2} \\\\\n" for index in range(1, count + 1))


def _long_table(count: int) -> str:
    return (
        "\\begin{frame}\\begin{evidenceslide}{A long table}\n"
        "\\begin{slidetable}[caption={Rows.}]{i n n}\nEntity & A & B \\\\\n"
        + _rows(count)
        + "\\end{slidetable}\n\\end{evidenceslide}\\end{frame}\n"
    )


def _compile(tmp_path: Path, body: str, *, theme: str = "executive", passes: int = 2) -> tuple[int, str, Path]:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    source = tmp_path / "tables.tex"
    source.write_text(
        f"\\documentclass[theme={theme},publication-type=presentation]{{reportkit-slides}}\n"
        "\\begin{document}\n" + body + "\n\\end{document}\n",
        encoding="utf-8",
    )
    env = dict(
        os.environ,
        LC_ALL="C",
        TEXINPUTS=f"{TEMPLATES}:{TEMPLATES / 'themes'}:{TEMPLATES / 'publication_types'}:",
    )
    proc = None
    for _ in range(passes):
        proc = subprocess.run(
            [engine, "-interaction=nonstopmode", "-halt-on-error", source.name],
            cwd=tmp_path, env=env, capture_output=True, text=True, timeout=240,
        )
        if proc.returncode != 0:
            break
    assert proc is not None
    return proc.returncode, proc.stdout, tmp_path / "tables.pdf"


def _spans(page):
    return [
        span
        for block in page.get_text("dict")["blocks"]
        for line in block.get("lines", [])
        for span in line["spans"]
        if span["text"].strip()
    ]


def _span(page, text: str):
    matches = [span for span in _spans(page) if span["text"].strip() == text]
    assert matches, f"{text!r} not on page: {[span['text'] for span in _spans(page)]}"
    return matches[0]


def _fills(page, rgb_hex: int):
    target = tuple(((rgb_hex >> shift) & 0xFF) / 255 for shift in (16, 8, 0))
    return [
        drawing["rect"]
        for drawing in page.get_drawings()
        if drawing.get("fill") and all(abs(a - b) < 0.01 for a, b in zip(drawing["fill"], target))
    ]


@pytest.fixture(scope="module")
def table_pdf(tmp_path_factory: pytest.TempPathFactory):
    workdir = tmp_path_factory.mktemp("slide-tables")
    code, log, pdf = _compile(workdir, KEY_TABLE + PROSE_TABLE)
    assert code == 0, log[-3000:]
    return pymupdf.open(pdf), log


def test_full_measure_table_is_flush_left_with_ink_header_band(table_pdf) -> None:
    doc, _ = table_pdf
    page = doc[0]
    bands = [rect for rect in _fills(page, INK) if rect.width > 100 * MM]
    assert len(bands) == 1, "one Ink header band"
    band = bands[0]
    assert band.x0 / MM == pytest.approx(8.0, abs=0.3)
    assert band.width / MM == pytest.approx(144.0, abs=0.3)
    head = _span(page, "Entity")
    assert head["color"] == 0xFFFFFF and "Bold" in head["font"]
    assert band.y0 <= head["bbox"][1] + 1 and band.y1 >= head["bbox"][3] - 1
    # The band covers the header only: the first body row sits below it.
    assert _span(page, "Alpha Corp")["bbox"][1] >= band.y1 - 1


def test_two_column_table_uses_the_prose_measure(table_pdf) -> None:
    doc, _ = table_pdf
    page = doc[1]
    band = [rect for rect in _fills(page, INK) if rect.width > 50 * MM][0]
    assert band.x0 / MM == pytest.approx(8.0, abs=0.3)
    assert band.width / MM == pytest.approx(110.0, abs=0.3)


def test_numeric_columns_share_a_right_edge(table_pdf) -> None:
    doc, _ = table_pdf
    page = doc[0]
    edges = [_span(page, text)["bbox"][2] for text in ("Run A", "98.26")]
    beta = [span for span in _spans(page) if span["text"].strip() == "1,204.10"]
    edges.append(min(span["bbox"][2] for span in beta))
    assert max(edges) - min(edges) <= 0.3  # AC4: ± 0.3 pt


def test_identifier_columns_use_monospace_and_body_cells_respect_the_floor(table_pdf) -> None:
    doc, _ = table_pdf
    page = doc[0]
    assert "Mono" in _span(page, "E0004")["font"]
    assert "Mono" in _span(page, "b0")["font"]
    assert "Mono" not in _span(page, "Entity")["font"], "header cells stay in the sans"
    for text in ("Alpha Corp", "98.26", "Entity", "Run B"):
        assert _span(page, text)["size"] >= 9.0 - 0.05


def test_key_is_a_filled_band_with_bold_text(table_pdf) -> None:
    doc, log = table_pdf
    page = doc[0]
    key = _span(page, "99.26")
    assert "Bold" in key["font"] and key["color"] == 0xFFFFFF
    accent_boxes = [rect for rect in page.get_drawings() if rect.get("fill")]
    covering = [
        drawing["rect"] for drawing in accent_boxes
        if drawing["rect"].x0 <= key["bbox"][0] and drawing["rect"].x1 >= key["bbox"][2]
        and drawing["rect"].width < 20 * MM
    ]
    assert covering, "the key sits on its own fill"
    assert "PRESENTATION_KEY_MULTIPLE" not in log


def test_caption_runs_in_with_key_note_and_table_number(table_pdf) -> None:
    doc, _ = table_pdf
    text = " ".join(doc[0].get_text().split())
    assert "Highlighted: the edited close · Table 1. Closes by entity. · Source: Synthetic record." in text


def test_caption_without_a_note_has_no_leading_separator(table_pdf) -> None:
    doc, _ = table_pdf
    lines = [line.strip() for line in doc[1].get_text().splitlines()]
    assert "Table 2. Counts." in lines


def test_eleven_rows_fail_naming_the_rows_that_fit(tmp_path: Path) -> None:
    code, log, _ = _compile(tmp_path, _long_table(11))
    assert code != 0
    flat = " ".join(log.split())
    assert "PRESENTATION_TABLE_OVERFLOW" in flat
    assert "11 body rows" in flat
    assert "at most 7 fit" in flat


@pytest.mark.parametrize("theme", ["executive", "venture"])
def test_six_rows_fit_in_an_evidence_slide(tmp_path: Path, theme: str) -> None:
    code, log, _ = _compile(tmp_path, _long_table(6), theme=theme)
    assert code == 0, log[-3000:]
    assert "PRESENTATION_TABLE_OVERFLOW" not in log


def test_too_wide_table_fails_on_the_first_pass(tmp_path: Path) -> None:
    wide = " & ".join(["A very long column heading"] * 8)
    body = (
        "\\begin{frame}\\begin{slidetable}{tttttttt}\n" + wide + " \\\\\n"
        + " & ".join(["x"] * 8) + "\n\\end{slidetable}\\end{frame}\n"
    )
    code, log, _ = _compile(tmp_path, body, passes=1)
    assert code != 0
    assert "PRESENTATION_TABLE_OVERFLOW" in " ".join(log.split())


def test_unknown_column_role_is_an_error(tmp_path: Path) -> None:
    body = "\\begin{frame}\\begin{slidetable}{t x}\nA & B \\\\\n1 & 2\n\\end{slidetable}\\end{frame}\n"
    code, log, _ = _compile(tmp_path, body, passes=1)
    assert code != 0
    assert "PRESENTATION_TABLE_COLUMN" in log


def test_second_key_on_a_page_warns(tmp_path: Path) -> None:
    body = (
        "\\begin{frame}\\begin{slidetable}{t n}\nA & B \\\\\n"
        "x & \\RKKey{1} \\\\\ny & \\RKKey{2}\n\\end{slidetable}\\end{frame}\n"
    )
    code, log, _ = _compile(tmp_path, body, passes=1)
    assert code == 0, log[-3000:]
    assert "PRESENTATION_KEY_MULTIPLE" in log
