"""Code surface on slides (docs/specs/2026-12-18-presentation-review-sprint-engine.md, A5).

AC6 of the 2026-12-10 spec (the surface spans the measure from the text
margin, mono glyphs at least 9.5 pt, keywords in Accent, no wrapped lines),
the eight-line warning, the width and height overflow errors, the Run and
Expected lines, inline \\RKCode, and the same surface for Pandoc's Shaded
blocks and the TeX codeblock primitive.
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
ACCENT = 0x0B7285
MUTED = 0x566273


def _compile(
    tmp_path: Path, body: str, *, theme: str = "executive", passes: int = 2, preamble: str = "",
) -> tuple[int, str, Path]:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    source = tmp_path / "code.tex"
    source.write_text(
        f"\\documentclass[theme={theme},publication-type=presentation]{{reportkit-slides}}\n"
        + preamble + "\\begin{document}\n" + body + "\n\\end{document}\n",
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
    return proc.returncode, proc.stdout, tmp_path / "code.pdf"


def _frame(code: str, options: str = "", *, wrapper: str = "evidenceslide") -> str:
    opening = f"\\begin{{slidecode}}[{options}]" if options else "\\begin{slidecode}"
    return (
        "\\begin{frame}[fragile]\n"
        f"\\begin{{{wrapper}}}{{A code frame}}\n"
        f"{opening}\n{code}\n\\end{{slidecode}}\n"
        f"\\end{{{wrapper}}}\n"
        "\\end{frame}\n"
    )


PYTHON = """import duckdb
# compare the two runs
for entity, close in rows:
    assert close == expected[entity], entity"""

INLINE = (
    "\\begin{frame}\\begin{evidenceslide}{Inline code}\n"
    "Run \\RKCode{make check} and read \\RKCode{build/report.json}.\n"
    "\\end{evidenceslide}\\end{frame}\n"
)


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


@pytest.fixture(scope="module", params=["executive", "venture"])
def code_pdf(request, tmp_path_factory: pytest.TempPathFactory):
    workdir = tmp_path_factory.mktemp(f"slide-code-{request.param}")
    body = _frame(
        PYTHON, "language=Python,command={python check.py --run B},output={exit 1},caption={The check.}"
    ) + INLINE
    code, log, pdf = _compile(workdir, body, theme=request.param)
    assert code == 0, log[-3000:]
    return pymupdf.open(pdf), log, request.param


def test_ac6_surface_spans_the_measure_from_the_text_margin(code_pdf) -> None:
    doc, _, theme = code_pdf
    margin = 8.0 if theme == "executive" else 12.0
    page = doc[0]
    boxes = [d["rect"] for d in page.get_drawings() if d.get("fill") and d["rect"].height > 20 * MM]
    frame = [rect for rect in boxes if rect.width < 150 * MM]
    assert frame, "code box drawn"
    box = frame[0]
    assert box.x0 / MM == pytest.approx(margin, abs=0.3)
    assert box.x1 / MM == pytest.approx(160 - margin, abs=0.3)


def test_ac6_mono_glyphs_keywords_and_no_wrapping(code_pdf) -> None:
    doc, _, theme = code_pdf
    page = doc[0]
    mono = [span for span in _spans(page) if "Mono" in span["font"]]
    assert mono and min(span["size"] for span in mono) >= 9.5
    # Keywords share the theme Accent; identifiers stay Ink.
    keyword = _span(page, "import")["color"]
    assert keyword == _span(page, "for")["color"] == _span(page, "in")["color"]
    assert keyword != _span(page, "duckdb")["color"]
    if theme == "executive":
        assert keyword == ACCENT
    assert _span(page, "compare")["color"] == _span(page, "#")["color"]
    # Four code lines, four distinct baselines: nothing wrapped.
    code_lines = {round(span["origin"][1], 1) for span in mono if span["text"].strip() not in {"python", "check.py", "--run", "B", "exit", "1"}}
    assert len(code_lines) == 4


def test_command_and_expected_lines_frame_the_code(code_pdf) -> None:
    doc, _, _ = code_pdf
    page = doc[0]
    run = _span(page, "Run:")
    expected = _span(page, "Expected:")
    first = _span(page, "import")
    assert run["bbox"][3] < first["bbox"][1] < expected["bbox"][1]
    assert "Mono" in _span(page, "check.py")["font"]
    text = " ".join(page.get_text().split())
    assert "Listing 1. The check." in text


def test_inline_code_is_monospace(code_pdf) -> None:
    doc, _, _ = code_pdf
    span = _span(doc[1], "build/report.json.") if any(
        s["text"].strip() == "build/report.json." for s in _spans(doc[1])
    ) else next(s for s in _spans(doc[1]) if "build/report.json" in s["text"])
    assert "Mono" in span["font"]


def test_more_than_eight_lines_warns(tmp_path: Path) -> None:
    code = "\n".join(f"x{index} = {index}" for index in range(9))
    rc, log, _ = _compile(tmp_path, _frame(code, wrapper="assertionslide"), passes=1)
    assert rc == 0, log[-3000:]
    assert "PRESENTATION_CODE_TOO_LONG" in log


def test_a_line_wider_than_the_box_is_an_error(tmp_path: Path) -> None:
    code = "short = 1\nvalue = " + "a" * 90
    rc, log, _ = _compile(tmp_path, _frame(code), passes=1)
    assert rc != 0
    flat = " ".join(log.split())
    assert "PRESENTATION_CODE_OVERFLOW" in flat
    assert "line 2 of slidecode 1 is 98 characters" in log.replace("\n", "")


def test_a_tab_advances_to_the_next_stop_of_four(tmp_path: Path) -> None:
    # "abc" then a tab is four columns, not seven: the width check expands
    # tabs as listings sets them (tabsize=4).
    code = "short = 1\nabc\t" + "a" * 90
    rc, log, _ = _compile(tmp_path, _frame(code), passes=1)
    assert rc != 0
    assert "line 2 of slidecode 1 is 94 characters" in log.replace("\n", "")


def test_a_tab_renders_at_the_stop_it_is_measured_to(tmp_path: Path) -> None:
    import fitz

    rc, log, pdf = _compile(tmp_path, _frame("ab\tTABBED\nabcdSPACED"), passes=1)
    assert rc == 0, log[-3000:]
    with fitz.open(pdf) as document:
        words = {word[4]: word for word in document[0].get_text("words")}
    char = (words["abcdSPACED"][2] - words["abcdSPACED"][0]) / 10
    # TABBED starts at column 4, where abcdSPACED's S does.
    assert abs(words["TABBED"][0] - (words["abcdSPACED"][0] + 4 * char)) < 0.5


def test_common_indentation_is_stripped(tmp_path: Path) -> None:
    import fitz

    # An excerpt from inside a function: 8 and 12 spaces in, a blank line.
    code = "            inner_one = 1\n\n        outer = 2"
    body = _frame(code) + _frame("        kept = 3", "dedent=false")
    rc, log, pdf = _compile(tmp_path, body, passes=1)
    assert rc == 0, log[-3000:]
    with fitz.open(pdf) as document:
        first = {word[4]: word for word in document[0].get_text("words")}
        second = {word[4]: word for word in document[1].get_text("words")}
    # The deeper line keeps its four extra columns (one advance each, about
    # a fifth of "outer"); dedent=false keeps all eight.
    char = (first["inner_one"][0] - first["outer"][0]) / 4
    assert char == pytest.approx((first["outer"][2] - first["outer"][0]) / 5, rel=0.15)
    assert abs(second["kept"][0] - (first["outer"][0] + 8 * char)) < 0.5


def test_the_width_check_counts_the_stripped_width(tmp_path: Path) -> None:
    # 30 columns of indent plus 60 of code would not fit; 60 does.
    code = " " * 30 + "a" * 60 + "\n" + " " * 30 + "b = 1"
    rc, log, _ = _compile(tmp_path, _frame(code), passes=1)
    assert rc == 0, log[-3000:]
    assert "PRESENTATION_CODE_OVERFLOW" not in log


def test_a_block_below_the_body_area_is_an_error(tmp_path: Path) -> None:
    code = "\n".join(f"x{index} = {index}" for index in range(14))
    rc, log, _ = _compile(tmp_path, _frame(code, "command={run}"))
    assert rc != 0
    flat = " ".join(log.split())
    assert "PRESENTATION_CODE_OVERFLOW" in flat and "below the body area" in flat


def test_pandoc_shaded_blocks_take_the_slide_surface(tmp_path: Path) -> None:
    body = (
        "\\begin{frame}[fragile]\n\\begin{evidenceslide}{Pandoc code}\n"
        "\\begin{Shaded}\n\\begin{Highlighting}[]\n"
        "\\ImportTok{import}\\NormalTok{ duckdb}\n"
        "\\end{Highlighting}\n\\end{Shaded}\n"
        "\\end{evidenceslide}\n\\end{frame}\n"
    )
    rc, log, pdf = _compile(tmp_path, body, passes=1, preamble="\\usepackage{reportkit-pandoc}\n")
    assert rc == 0, log[-3000:]
    page = pymupdf.open(pdf)[0]
    keyword = _span(page, "import")
    assert "Mono" in keyword["font"] and keyword["size"] >= 9.5
    assert keyword["color"] == ACCENT
    assert any(d.get("fill") and d["rect"].width > 140 * MM and d["rect"].height > 5 * MM for d in page.get_drawings())


def test_codeblock_uses_the_slide_code_font(tmp_path: Path) -> None:
    body = (
        "\\begin{frame}[fragile]\n"
        "\\begin{codeblock}{Python}\nimport duckdb\n\\end{codeblock}\n"
        "\\end{frame}\n"
    )
    rc, log, pdf = _compile(tmp_path, body, passes=1)
    assert rc == 0, log[-3000:]
    keyword = _span(pymupdf.open(pdf)[0], "import")
    assert keyword["size"] >= 9.5 and keyword["color"] == ACCENT


@pytest.mark.parametrize("theme", ["executive", "venture"])
def test_inline_code_is_white_on_a_filled_band_only(tmp_path: Path, theme: str) -> None:
    body = (
        "\\begin{frame}\\begin{evidenceslide}{Code on a band}\n"
        "\\begin{slidetable}{t t}\n"
        "In \\RKCode{headcode} & Value \\\\\n"
        "\\RKCode{bodycode} & \\RKKey{\\RKCode{keycode}} \\\\\n"
        "\\end{slidetable}\n"
        "Then \\RKCode{textcode}.\n"
        "\\end{evidenceslide}\\end{frame}\n"
    )
    code, log, pdf = _compile(tmp_path, body, theme=theme)
    assert code == 0, log[-3000:]
    with pymupdf.open(pdf) as doc:
        colours = {name: _span(doc[0], name)["color"] for name in ("headcode", "keycode", "bodycode", "textcode")}
    assert colours["headcode"] == colours["keycode"] == 0xFFFFFF
    assert colours["bodycode"] == colours["textcode"] != 0xFFFFFF
