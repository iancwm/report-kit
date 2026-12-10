"""Rendered-geometry checks for presentation working-frame layout.

Covers the header origin and top anchoring in
docs/specs/2026-12-10-presentation-layout-fill-and-evidence.md (AC1, AC2).
PyMuPDF reports text boxes from the font's ascender, which sits above the
TeX line box; the checks therefore compare baselines across frames and keep
absolute bounds loose enough for that difference.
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
FIXTURE = TEMPLATES / "examples" / "presentation_layout_acceptance_test.tex"
MM = 72 / 25.4


@pytest.fixture(scope="module")
def layout_pdf(tmp_path_factory: pytest.TempPathFactory):
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    workdir = tmp_path_factory.mktemp("presentation-layout")
    shutil.copy(FIXTURE, workdir / FIXTURE.name)
    env = dict(
        os.environ,
        LC_ALL="C",
        TEXINPUTS=f"{TEMPLATES}:{TEMPLATES / 'themes'}:{TEMPLATES / 'publication_types'}:",
    )
    proc = subprocess.run(
        [engine, "-file-line-error", "-interaction=nonstopmode", "-halt-on-error", FIXTURE.name],
        cwd=workdir, env=env, capture_output=True, text=True, timeout=240,
    )
    pdf = workdir / FIXTURE.with_suffix(".pdf").name
    if not pdf.exists():
        raise AssertionError(f"lualatex produced no PDF (exit {proc.returncode})\n{proc.stdout[-4000:]}")
    log = (workdir / FIXTURE.with_suffix(".log").name).read_text(encoding="utf-8", errors="replace")
    return pymupdf.open(pdf), log


def _spans(page):
    spans = [
        span
        for block in page.get_text("dict")["blocks"]
        for line in block.get("lines", [])
        for span in line["spans"]
        if span["text"].strip()
    ]
    return sorted(spans, key=lambda span: (span["bbox"][1], span["bbox"][0]))


def _first(page, text: str):
    for span in _spans(page):
        if span["text"].startswith(text):
            return span
    raise AssertionError(f"{text!r} not found on page {page.number + 1}")


def _baseline_mm(span) -> float:
    return span["origin"][1] / MM


def test_title_led_working_frames_share_one_header_baseline(layout_pdf) -> None:
    doc, _ = layout_pdf
    baselines = {
        "assertion": _baseline_mm(_first(doc[0], "Build a workflow")),
        "plain frame": _baseline_mm(_first(doc[3], "Plain frame title")),
        "references": _baseline_mm(_first(doc[4], "Sources and use")),
    }
    assert max(baselines.values()) - min(baselines.values()) < 0.2, baselines
    # Header origin 8 mm plus the first line's height (about 4.5 mm at 18.5 pt).
    assert all(11.0 < value < 14.0 for value in baselines.values()), baselines


def test_kicker_led_working_frames_share_one_kicker_baseline(layout_pdf) -> None:
    doc, _ = layout_pdf
    kicker = _baseline_mm(_first(doc[1], "KICKER"))
    claim = _baseline_mm(_first(doc[2], "CLAIM"))
    assert abs(kicker - claim) < 0.2
    assert 9.0 < claim < 11.5


def test_no_working_frame_text_rises_into_the_top_safe_margin(layout_pdf) -> None:
    doc, _ = layout_pdf
    for index in (0, 1, 2, 3, 4):
        top = min(span["bbox"][1] for span in _spans(doc[index])) / MM
        # Ascender boxes start about 1.3 mm above the 8 mm cap line.
        assert top > 6.0, f"page {index + 1} text starts at {top:.1f} mm"


def test_card_row_follows_a_one_line_title_closely(layout_pdf) -> None:
    doc, _ = layout_pdf
    page = doc[0]
    title_bottom = _first(page, "Build a workflow")["bbox"][3]
    cards = [
        drawing["rect"] for drawing in page.get_drawings()
        if drawing.get("fill") and 30 * MM < drawing["rect"].width < 70 * MM
    ]
    assert len(cards) == 3
    gap = (min(rect.y0 for rect in cards) - title_bottom) / MM
    # Baseline before the header change: 22.5-22.7 mm on every card slide.
    assert gap <= 6.0, f"title-to-card gap {gap:.1f} mm"


def test_claim_uses_the_working_assertion_size_not_the_hero_size(layout_pdf) -> None:
    doc, _ = layout_pdf
    claim = _first(doc[2], "Which inputs")
    assertion = _first(doc[0], "Build a workflow")
    assert abs(claim["size"] - assertion["size"]) < 0.1
    hero = _first(doc[5], "Review the evidence")
    assert hero["size"] > claim["size"] + 3


def test_evidence_label_follows_the_rule_at_a_fixed_distance(layout_pdf) -> None:
    doc, _ = layout_pdf
    page = doc[2]
    claim_bottom = _first(page, "Which inputs")["bbox"][3] / MM
    evidence_top = _first(page, "EVIDENCE")["bbox"][1] / MM
    assert 6.0 < evidence_top - claim_bottom < 11.0


def test_sparse_message_slide_stays_vertically_centred(layout_pdf) -> None:
    doc, _ = layout_pdf
    spans = _spans(doc[5])
    body = [span for span in spans if span["bbox"][1] < 84 * MM]
    middle = (body[0]["bbox"][1] + body[-1]["bbox"][3]) / 2 / MM
    assert 35.0 < middle < 52.0, f"message block centred at {middle:.1f} mm"


def test_overlong_plain_frame_title_warns_instead_of_failing(layout_pdf) -> None:
    doc, log = layout_pdf
    assert len(doc) == 7
    assert "PRESENTATION_FRAMETITLE_TOO_LONG" in log
    assert "PRESENTATION_ASSERTION_TOO_LONG" not in log
