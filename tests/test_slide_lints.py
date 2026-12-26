"""Render-QA lints for slide decks (sprint A8; 2026-12-10 spec AC7)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

pymupdf = pytest.importorskip("pymupdf")

REPO = Path(__file__).resolve().parents[1]
TEMPLATES = REPO / "latex_templates"
sys.path.insert(0, str(REPO / "python_scripts"))
sys.path.insert(0, str(REPO))

from reportkit.slide_lint import LintConfig, lint_page, read_lint_config  # noqa: E402

MM = 72 / 25.4
WIDTH, HEIGHT = 160 * MM, 90 * MM
BODY = (
    "Rows that arrive after the cut-off are held back until the next run so every report "
    "uses the same inputs. The check compares the row count with the manifest and stops "
    "the run when they differ, which keeps a late file from changing yesterday's numbers."
)


def _page(doc):
    return doc.new_page(width=WIDTH, height=HEIGHT)


def _text(page, x_mm, y_mm, text, size=11, width_mm=140):
    rect = pymupdf.Rect(x_mm * MM, y_mm * MM, (x_mm + width_mm) * MM, 80 * MM)
    page.insert_textbox(rect, text, fontsize=size, fontname="helv")


def _codes(findings):
    return {item["code"]: item for item in findings}


def _lint(page, config=None, release=False):
    return _codes(lint_page(page, 1, Path("deck.pdf"), config or LintConfig(), release=release))


def _clean_page(doc):
    page = _page(doc)
    _text(page, 8, 8, "A late file must not change yesterday's report", size=18)
    _text(page, 8, 22, BODY)
    page.draw_rect(pymupdf.Rect(8 * MM, 48 * MM, 70 * MM, 66 * MM), color=(0, 0, 0), width=0.6)
    _text(page, 10, 52, "Manifest", width_mm=50)
    return page


def test_clean_page_has_no_findings() -> None:
    doc = pymupdf.open()
    assert _lint(_clean_page(doc)) == {}


def test_crossing_boxes_warn_and_fail_on_release() -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    page.draw_rect(pymupdf.Rect(60 * MM, 60 * MM, 110 * MM, 75 * MM), color=(0, 0, 0), width=0.6)
    found = _lint(page)
    assert found["RK_SLIDE_BOX_OVERLAP"]["severity"] == "warning"
    assert found["RK_SLIDE_BOX_OVERLAP"]["details"]["overlaps"][0]["kind"] == "boxes"
    assert _lint(page, release=True)["RK_SLIDE_BOX_OVERLAP"]["severity"] == "error"


def test_nested_and_touching_boxes_are_not_overlaps() -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    page.draw_rect(pymupdf.Rect(10 * MM, 50 * MM, 30 * MM, 60 * MM), color=(0, 0, 0))  # inside
    page.draw_rect(pymupdf.Rect(70 * MM, 48 * MM, 100 * MM, 66 * MM), color=(0, 0, 0))  # shares an edge
    assert "RK_SLIDE_BOX_OVERLAP" not in _lint(page)


def test_label_crossing_a_box_edge_is_an_overlap() -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    page.draw_rect(pymupdf.Rect(100 * MM, 40 * MM, 120 * MM, 60 * MM), color=(0, 0, 0))
    page.insert_text(((115 * MM), 50 * MM), "Overhanging", fontsize=11, fontname="helv")
    overlap = _lint(page)["RK_SLIDE_BOX_OVERLAP"]["details"]["overlaps"]
    assert overlap[0]["kind"] == "text" and overlap[0]["text"] == "Overhanging"


def _with_tile(clipped: bool):
    """A clean page, a box, and a 12 mm fill tile that crosses the box.

    With ``clipped`` the tile is drawn under a 2 mm clip, as pgfplots draws
    hatch patterns, so only a sliver inside the box is visible.
    """
    doc = pymupdf.open()
    page = _clean_page(doc)
    page.draw_rect(pymupdf.Rect(100 * MM, 50 * MM, 130 * MM, 65 * MM), color=(0, 0, 0))
    page.clean_contents()
    xref = page.get_contents()[0]
    clip = f"{104 * MM:.2f} {HEIGHT - 63 * MM:.2f} {2 * MM:.2f} {6 * MM:.2f} re W n " if clipped else ""
    tile = f"q {clip}0.2 0.4 0.5 rg {95 * MM:.2f} {HEIGHT - 67 * MM:.2f} {12 * MM:.2f} {12 * MM:.2f} re f Q\n"
    doc.update_stream(xref, doc.xref_stream(xref) + b"\n" + tile.encode("latin-1"))
    return doc


def test_clipped_pattern_tiles_are_not_boxes() -> None:
    assert "RK_SLIDE_BOX_OVERLAP" in _lint(_with_tile(clipped=False)[0])
    assert "RK_SLIDE_BOX_OVERLAP" not in _lint(_with_tile(clipped=True)[0])


def test_text_past_the_margin_or_into_the_footer_is_an_error() -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    page.insert_text((140 * MM, 30 * MM), "overflowing words", fontsize=11, fontname="helv")
    found = _lint(page)["RK_SLIDE_TEXT_OUTSIDE"]
    assert found["severity"] == "error"
    assert "overflowing" in found["details"]["spans"][0]["text"]

    doc = pymupdf.open()
    page = _clean_page(doc)
    page.insert_text((8 * MM, 83.5 * MM), "Runs into the footer", fontsize=11, fontname="helv")
    assert "RK_SLIDE_TEXT_OUTSIDE" in _lint(page)


def test_hanging_punctuation_is_not_outside_the_margin() -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    # microtype hangs a closing full stop into the margin; the letters stop
    # 0.3 mm inside it.
    letters = pymupdf.get_text_length("items", fontname="helv", fontsize=24)
    x = WIDTH - 8 * MM - 0.3 * MM - letters
    page.insert_text((x, 60 * MM), "items.", fontsize=24, fontname="helv")
    assert "RK_SLIDE_TEXT_OUTSIDE" not in _lint(page)


def test_footer_text_below_the_body_is_chrome() -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    page.insert_text((8 * MM, 88 * MM), "Synthetic data", fontsize=6.8, fontname="helv")
    page.insert_text((150 * MM, 88 * MM), "4", fontsize=6.8, fontname="helv")
    found = _lint(page)
    assert "RK_SLIDE_TEXT_OUTSIDE" not in found and "RK_SLIDE_SMALL_TEXT" not in found


def test_repeated_sentence_is_reported_as_info() -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    _text(page, 8, 68, "Conceptual diagram; not to scale. Source: Conceptual diagram; not to scale.", size=9)
    found = _lint(page)["RK_SLIDE_DUPLICATE_TEXT"]
    assert found["severity"] == "info"
    assert found["details"]["sentences"] == ["conceptual diagram not to scale"]


def test_small_body_text_warns() -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    _text(page, 80, 50, "WHERE knowledge_date <= ?", size=7, width_mm=60)
    found = _lint(page)["RK_SLIDE_SMALL_TEXT"]
    assert found["severity"] == "warning" and found["details"]["sizes"] == [7.0]


def test_unreadable_body_text_is_an_error() -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    _text(page, 80, 50, "Second week: files missing", size=4.2, width_mm=60)
    _text(page, 80, 60, "Received late", size=7, width_mm=60)
    found = _lint(page)
    unreadable = found["RK_SLIDE_UNREADABLE_TEXT"]
    assert unreadable["severity"] == "error" and unreadable["details"]["sizes"] == [4.2]
    assert found["RK_SLIDE_SMALL_TEXT"]["details"]["sizes"] == [7.0], "each size is reported once"
    assert "RK_SLIDE_UNREADABLE_TEXT" not in _lint(page, LintConfig(unreadable_text=4.0))


def test_math_scripts_below_the_floor_only_warn() -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    _text(page, 80, 50, "t1", size=5, width_mm=60)
    found = _lint(page)
    assert "RK_SLIDE_UNREADABLE_TEXT" not in found
    assert found["RK_SLIDE_SMALL_TEXT"]["severity"] == "warning"


def test_small_text_inside_an_imported_figure_only_warns() -> None:
    figure = pymupdf.open()
    source = figure.new_page(width=300, height=150)
    source.insert_text((20, 50), "Freezer 2 breaches soon", fontsize=10, fontname="tiro")
    doc = pymupdf.open()
    page = _clean_page(doc)
    page.show_pdf_page(pymupdf.Rect(80 * MM, 48 * MM, 130 * MM, 73 * MM), figure, 0)
    found = _lint(page)
    assert "RK_SLIDE_UNREADABLE_TEXT" not in found
    assert found["RK_SLIDE_SMALL_TEXT"]["severity"] == "warning"

    _text(page, 80, 74, "Typeset on the slide", size=4.2, width_mm=60)
    assert _lint(page)["RK_SLIDE_UNREADABLE_TEXT"]["details"]["samples"] == ["Typeset on the slide"]


def test_sparse_page_warns_unless_a_bar_closes_it() -> None:
    doc = pymupdf.open()
    page = _page(doc)
    _text(page, 8, 8, "A short claim", size=18)
    _text(page, 8, 22, "Only a few words here.")
    found = _lint(page)["RK_SLIDE_SPARSE"]
    assert found["details"]["words"] < 30 and not found["details"]["bar"]
    assert "content ends" in found["message"] and "no visual" in found["message"]

    with_bar = LintConfig(bars={1: 72 * MM})
    found = _lint(page, with_bar)["RK_SLIDE_SPARSE"]
    assert "content ends" not in found["message"], "a bar fills the slide's bottom"

    section = LintConfig(surfaces={1: "section"})
    assert "RK_SLIDE_SPARSE" not in _lint(page, section)


def test_lint_config_reads_wrapped_log_records() -> None:
    record = ("REPORTKIT-PRESENTATION-LINT=margin-left 34.14322pt; margin-right 34.14322pt; "
              "body-bottom 233.3346pt; sparse-bottom 156.49014pt; sparse-words 25; min-text 8.0pt; unreadable-text 5.0pt")
    wrapped = "\n".join(record[index:index + 79] for index in range(0, len(record), 79))
    log = (
        wrapped + "\n"
        "REPORTKIT-PRESENTATION-PAGE=page 1; surface cover\n"
        "REPORTKIT-PRESENTATION-PAGE=page 2; surface content\n"
        "REPORTKIT-PRESENTATION-BAR=page 2; top 72.1mm; bottom 82.0mm\n"
    )
    config = read_lint_config(log)
    assert config.from_log
    assert config.margin_left == pytest.approx(12 * MM, abs=0.05)
    assert config.body_bottom == pytest.approx(82 * MM, abs=0.05)
    assert config.sparse_words == 25
    assert config.unreadable_text == pytest.approx(5.0, abs=0.05)
    assert config.surfaces == {1: "cover", 2: "content"}
    assert config.bars[2] == pytest.approx(72.1 * MM)


# --- built decks ------------------------------------------------------------

def _compile(tmp_path: Path, body: str, theme: str = "executive") -> Path:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    (tmp_path / "deck.tex").write_text(
        f"\\documentclass[theme={theme},publication-type=presentation]{{reportkit-slides}}\n"
        "\\begin{document}\n" + body + "\n\\end{document}\n",
        encoding="utf-8",
    )
    env = dict(
        os.environ, LC_ALL="C",
        TEXINPUTS=f"{TEMPLATES}:{TEMPLATES / 'themes'}:{TEMPLATES / 'publication_types'}:",
    )
    for _ in range(2):
        proc = subprocess.run(
            [engine, "-interaction=nonstopmode", "-halt-on-error", "deck.tex"],
            cwd=tmp_path, env=env, capture_output=True, text=True, timeout=240,
        )
        assert proc.returncode == 0, proc.stdout[-3000:]
    return tmp_path / "deck.pdf"


DECK = (
    "\\title{Late files}\\subtitle{Holding rows until the next run}\\author{Course team}\\date{Week 1}\n"
    "\\begin{frame}[plain]\\begin{titleslide}\\end{titleslide}\\end{frame}\n"
    "\\begin{frame}[plain]\\begin{sectiondivider}[Section 01]{Holding rows}\\end{sectiondivider}\\end{frame}\n"
    "\\begin{frame}\\begin{assertionslide}{A late file must not change yesterday's report}\n"
    "Rows that arrive after the cut-off wait for the next run, so every report uses the same "
    "inputs and a late file cannot change yesterday's numbers.\n"
    "\\begin{cardgrid}[columns=2]\n\\carditem{Hold}{Late rows wait for the next run.}\n"
    "\\carditem{Check}{The row count must match the manifest.}\n\\end{cardgrid}\n"
    "\\end{assertionslide}\\end{frame}\n"
    "\\begin{frame}\\begin{evidenceslide}[role=claim,takeaway={Only the late file moved.}]"
    "{A short claim}\nShort evidence.\n\\end{evidenceslide}\\end{frame}\n"
)


@pytest.mark.parametrize("theme", ["executive", "venture"])
def test_built_deck_lints_with_the_theme_geometry(tmp_path: Path, theme: str) -> None:
    from publication_pipeline.scripts.inspect_pdf import inspect

    pdf = _compile(tmp_path, DECK, theme)
    config = read_lint_config((tmp_path / "deck.log").read_text(encoding="utf-8", errors="replace"))
    assert config.from_log
    margin = 8 if theme == "executive" else 12
    assert config.margin_left == pytest.approx(margin * MM, abs=0.05)
    assert [config.surfaces.get(page) for page in (1, 2, 3, 4)] == ["opening", "divider", "content", "content"]
    assert 4 in config.bars

    result = inspect(pdf, slide_lints=True)
    codes = {item["code"]: item for item in result["diagnostics"] if item["code"].startswith("RK_SLIDE_")}
    assert result["slide_lints"]["checked"]
    assert set(codes) <= {"RK_SLIDE_SPARSE"}, codes
    assert result["passed"]
    # The opening and divider pages are not content. Page 4 is short, but
    # its bar fills the bottom: only the word count fires.
    sparse = codes.get("RK_SLIDE_SPARSE")
    if sparse:
        assert sparse["details"]["page"] == 4 and sparse["details"]["bar"]
        assert "content ends" not in sparse["message"]


def test_inspect_skips_slide_lints_without_a_presentation_marker(tmp_path: Path) -> None:
    from publication_pipeline.scripts.inspect_pdf import inspect

    doc = pymupdf.open()
    page = _clean_page(doc)
    page.draw_rect(pymupdf.Rect(60 * MM, 60 * MM, 110 * MM, 75 * MM), color=(0, 0, 0))
    doc.save(tmp_path / "plain.pdf")
    result = inspect(tmp_path / "plain.pdf")
    assert not result["slide_lints"]["checked"]
    assert not any(item["code"].startswith("RK_SLIDE_") for item in result["diagnostics"])


def test_inspector_release_flag_fails_on_overlap(tmp_path: Path) -> None:
    doc = pymupdf.open()
    page = _clean_page(doc)
    page.draw_rect(pymupdf.Rect(60 * MM, 60 * MM, 110 * MM, 75 * MM), color=(0, 0, 0))
    doc.save(tmp_path / "overlap.pdf")
    script = REPO / "publication_pipeline" / "scripts" / "inspect_pdf.py"
    draft = subprocess.run([sys.executable, str(script), str(tmp_path / "overlap.pdf"), "--slide-lints", "on"],
                           capture_output=True, text=True)
    assert draft.returncode == 0 and "WARNING: RK_SLIDE_BOX_OVERLAP" in draft.stdout
    release = subprocess.run([sys.executable, str(script), str(tmp_path / "overlap.pdf"), "--slide-lints", "on",
                              "--release", "--json", str(tmp_path / "r.json")], capture_output=True, text=True)
    assert release.returncode == 3 and "RK_SLIDE_BOX_OVERLAP" in release.stderr
    payload = json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))
    assert payload["slide_lints"] == {"checked": True, "release": True, "counts": {"RK_SLIDE_BOX_OVERLAP": 1}}


def test_contact_sheet_tiles_pages_at_half_scale(tmp_path: Path) -> None:
    from publication_pipeline.scripts.render_pdf_pages import render

    doc = pymupdf.open()
    for _ in range(5):
        _clean_page(doc)
    doc.save(tmp_path / "deck.pdf")
    manifest = render(tmp_path / "deck.pdf", tmp_path / "out", dpi=72, contact_sheet=True, scale=0.5)
    assert manifest["contact_sheet"] == "contact-sheet.png" and manifest["contact_sheet_scale"] == 0.5
    sheet = pymupdf.Pixmap(str(tmp_path / "out" / "contact-sheet.png"))
    # Four columns and two rows of 160 x 90 mm pages plus 12 pt gutters, at 36 dpi.
    assert abs(sheet.width - (4 * WIDTH + 5 * 12) * 0.5) <= 1
    assert abs(sheet.height - (2 * HEIGHT + 3 * 12) * 0.5) <= 1
    with pytest.raises(ValueError):
        render(tmp_path / "deck.pdf", tmp_path / "bad", contact_sheet=True, scale=0)


# --- E1: ink extents ------------------------------------------------------

def _bar_label(text: str, baseline_mm: float, x_mm: float = 102):
    """A clean page with a 3.6 mm bar (40.0-43.6 mm) and a 9 pt label."""
    doc = pymupdf.open()
    page = _clean_page(doc)
    page.draw_rect(pymupdf.Rect(100 * MM, 40 * MM, 140 * MM, 43.6 * MM), color=(0, 0, 0))
    page.insert_text((x_mm * MM, baseline_mm * MM), text, fontsize=9, fontname="helv")
    return doc


def test_label_inside_a_thin_bar_is_not_an_overlap() -> None:
    # The font's line box is 4.4 mm tall, so it is taller than the bar; the
    # letters are 2.3 mm tall and sit inside it.
    assert "RK_SLIDE_BOX_OVERLAP" not in _lint(_bar_label("Trades", 42.9)[0])


@pytest.mark.parametrize(("text", "baseline", "x"), [
    ("Trades", 41.5, 102),   # capitals cross the top edge
    ("Trades", 44.6, 102),   # letters cross the bottom edge
    ("gap", 43.4, 102),      # only the descenders cross the bottom edge
    ("Trades", 42.9, 134),   # the word crosses the right edge
])
def test_label_whose_letters_cross_an_edge_is_an_overlap(text: str, baseline: float, x: float) -> None:
    found = _lint(_bar_label(text, baseline, x)[0])
    assert [item["text"] for item in found["RK_SLIDE_BOX_OVERLAP"]["details"]["overlaps"]] == [text]


def test_an_operator_is_shorter_than_a_capital() -> None:
    assert "RK_SLIDE_BOX_OVERLAP" not in _lint(_bar_label("×", 42.0)[0])


def test_descender_depth_counts_only_for_descending_letters() -> None:
    assert "RK_SLIDE_BOX_OVERLAP" not in _lint(_bar_label("Trades", 43.4)[0])


# --- E4: contrast ---------------------------------------------------------

def _hex(value: str) -> tuple[float, float, float]:
    return tuple(int(value[index:index + 2], 16) / 255 for index in (1, 3, 5))


def _coloured(text_colour: str, fill: str | None = None, size: float = 11):
    doc = pymupdf.open()
    page = _clean_page(doc)
    if fill:
        page.draw_rect(pymupdf.Rect(90 * MM, 48 * MM, 150 * MM, 66 * MM), color=None, fill=_hex(fill))
    page.insert_text((94 * MM, 57 * MM), "Decision label", fontsize=size, fontname="helv", color=_hex(text_colour))
    return doc


@pytest.mark.parametrize(("colour", "fill", "size", "low"), [
    ("#C26A2D", None, 11, True),         # the old executive amber, 3.89:1
    ("#9C5420", None, 11, False),        # the current one, 5.67:1
    ("#9C5420", "#F2F5F8", 11, False),   # on Surface
    ("#FFFFFF", "#17202A", 11, False),   # white is judged against the box, not the page
    ("#FFFFFF", "#D8DEE7", 11, True),
    ("#FFFFFF", None, 11, True),         # invisible text
    ("#C26A2D", None, 18, False),        # large text needs 3:1
    ("#D8DEE7", None, 18, True),
])
def test_low_contrast_text(colour: str, fill: str | None, size: float, low: bool) -> None:
    page = _coloured(colour, fill, size)[0]
    assert ("RK_SLIDE_LOW_CONTRAST" in _lint(page)) is low


def test_low_contrast_severity_follows_the_profile() -> None:
    page = _coloured("#C26A2D")[0]
    finding = _lint(page)["RK_SLIDE_LOW_CONTRAST"]
    assert finding["severity"] == "warning"
    assert finding["details"]["runs"][0]["ratio"] == 3.89
    assert _lint(page, release=True)["RK_SLIDE_LOW_CONTRAST"]["severity"] == "error"


def test_contrast_token_is_read_from_the_log() -> None:
    config = read_lint_config("REPORTKIT-PRESENTATION-LINT=margin-left 22.0pt; min-contrast 7\n")
    assert config.min_contrast == 7.0
    assert read_lint_config("").min_contrast == 4.5


def test_low_contrast_skips_an_imported_figure(tmp_path: Path) -> None:
    figure = pymupdf.open()
    drawing = figure.new_page(width=120, height=40)
    drawing.insert_text((10, 25), "Vendor logo", fontsize=11, fontname="tiro", color=_hex("#D8DEE7"))
    doc = pymupdf.open()
    page = _clean_page(doc)
    page.show_pdf_page(pymupdf.Rect(100 * MM, 50 * MM, 140 * MM, 63 * MM), figure, 0)
    assert "Vendor logo" in page.get_text()
    assert "RK_SLIDE_LOW_CONTRAST" not in _lint(page)
