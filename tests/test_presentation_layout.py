"""Rendered-geometry checks for presentation working-frame layout.

Covers docs/specs/2026-12-10-presentation-layout-fill-and-evidence.md:
header origin and top anchoring (AC1, AC2), the run-in caption/source line
(AC5), reference/list hanging indents (AC8), and evidenceslide teaching
roles with question-answer pairing (AC12).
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
    assert len(doc) == 15
    assert "PRESENTATION_FRAMETITLE_TOO_LONG" in log
    assert "PRESENTATION_ASSERTION_TOO_LONG" not in log


def _lines(page):
    return [
        (line["bbox"], "".join(span["text"] for span in line["spans"]))
        for block in page.get_text("dict")["blocks"]
        for line in block.get("lines", [])
    ]


def test_caption_and_source_share_one_line_under_the_evidence(layout_pdf) -> None:
    doc, _ = layout_pdf
    lines = _lines(doc[2])
    caption = [bbox for bbox, text in lines if text.startswith("Figure 1.")]
    assert len(caption) == 1
    joined = next(text for _, text in lines if text.startswith("Figure 1."))
    assert "Source:" in joined
    assert not [text for _, text in lines if text.startswith("Source:")]
    evidence_bottom = max(bbox[3] for bbox, text in lines if text.startswith("Input reordered"))
    gap = (caption[0][1] - evidence_bottom) / MM
    # Baseline before the change: a separate source line 7 mm under the caption.
    assert 1.0 < gap < 4.0, f"evidence-to-caption gap {gap:.1f} mm"
    # Flush left with the text margin, never centred under the visual.
    assert abs(caption[0][0] / MM - 8.0) < 0.5


def test_evidence_follows_its_label_closely(layout_pdf) -> None:
    doc, _ = layout_pdf
    lines = _lines(doc[2])
    label_bottom = next(bbox[3] for bbox, text in lines if text == "EVIDENCE")
    table_top = min(bbox[1] for bbox, text in lines if text.startswith("Input sequence"))
    # Baseline before the change: 9.1-11.9 mm.
    assert (table_top - label_bottom) / MM < 4.0


def test_caption_without_source_is_still_typeset(layout_pdf) -> None:
    doc, _ = layout_pdf
    texts = [text for _, text in _lines(doc[8])]
    assert any(text.startswith("Figure 2.") and "Caption without a source." in text for text in texts)
    assert not any("Source:" in text for text in texts)


def test_wrapped_reference_item_hangs_under_its_first_line_text(layout_pdf) -> None:
    doc, _ = layout_pdf
    page = doc[4]
    first = _first(page, "Third source")
    second = _first(page, "hanging indent")
    assert abs(first["bbox"][0] - second["bbox"][0]) < 0.3 * MM


def test_bullets_are_visible_and_wrapped_items_hang_under_the_text(layout_pdf) -> None:
    doc, _ = layout_pdf
    page = doc[7]
    first = _first(page, "A long item")
    second = next(span for span in _spans(page) if span["bbox"][1] > first["bbox"][3] - 1 and not span["text"].startswith("A long"))
    assert abs(first["bbox"][0] - second["bbox"][0]) < 0.3 * MM
    markers = [
        drawing["rect"] for drawing in page.get_drawings()
        if drawing.get("fill") and drawing["rect"].width < 3 * MM and drawing["rect"].x1 < first["bbox"][0]
    ]
    # Baseline before the change: Beamer's default markers drew invisibly.
    assert len(markers) == 2
    assert all(rect.width > 0.5 * MM for rect in markers)


def test_numbered_list_compiles_with_visible_numbers(layout_pdf) -> None:
    doc, _ = layout_pdf
    texts = [text for _, text in _lines(doc[9])]
    # Baseline before the change: any enumerate stopped the build with
    # "TeX capacity exceeded" (\labelenumi expanded to itself).
    assert "1. First step." in texts or any(text.startswith("1.") for text in texts)
    assert any("Second step." in text for text in texts)


ROLE_FRAMES = {
    "claim": (2, "CLAIM", "EVIDENCE"),
    "question": (10, "QUESTION", "CASE"),
    "answer": (11, "ANSWER", "CHECK"),
    "worked": (12, "WORKED EXAMPLE", "STEPS"),
    "consequence": (14, "CONSEQUENCE", "EVIDENCE"),
}


@pytest.mark.parametrize("role", sorted(ROLE_FRAMES))
def test_evidence_role_sets_kicker_and_visual_label(layout_pdf, role: str) -> None:
    doc, _ = layout_pdf
    index, kicker, label = ROLE_FRAMES[role]
    texts = [text.strip() for _, text in _lines(doc[index])]
    assert kicker in texts, texts
    assert label in texts, texts
    if role != "claim":
        assert "CLAIM" not in texts, texts


def test_every_role_keeps_the_claim_geometry(layout_pdf) -> None:
    doc, _ = layout_pdf
    claim_kicker = _baseline_mm(_first(doc[2], "CLAIM"))
    claim_label = _baseline_mm(_first(doc[2], "EVIDENCE"))
    for index, kicker, label in ROLE_FRAMES.values():
        assert abs(_baseline_mm(_first(doc[index], kicker)) - claim_kicker) < 0.2
        # Every headline here is one line, as on frame 3.
        assert abs(_baseline_mm(_first(doc[index], label)) - claim_label) < 0.2


def test_claim_headline_ending_in_a_question_mark_warns(layout_pdf) -> None:
    _, log = layout_pdf
    # Frame 3 keeps the default claim role over a question headline.
    assert "PRESENTATION_CLAIM_IS_QUESTION" in log
    assert "PRESENTATION_QUESTION_NOT_PHRASED" not in log
    assert "PRESENTATION_QUESTION_UNANSWERED" not in log


def _compile(tmp_path: Path, body: str) -> tuple[int, str]:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    source = tmp_path / "roles.tex"
    source.write_text(
        "\\documentclass[theme=executive,publication-type=presentation]{reportkit-slides}\n"
        "\\begin{document}\n" + body + "\n\\end{document}\n",
        encoding="utf-8",
    )
    env = dict(
        os.environ,
        LC_ALL="C",
        TEXINPUTS=f"{TEMPLATES}:{TEMPLATES / 'themes'}:{TEMPLATES / 'publication_types'}:",
    )
    proc = subprocess.run(
        [engine, "-interaction=nonstopmode", "-halt-on-error", source.name],
        cwd=tmp_path, env=env, capture_output=True, text=True, timeout=240,
    )
    return proc.returncode, proc.stdout


def _evidence(role: str, headline: str) -> str:
    return (
        "\\begin{frame}\\begin{evidenceslide}[role=" + role + "]{" + headline + "}\n"
        "Body.\n\\end{evidenceslide}\\end{frame}\n"
    )


ASSERTION = "\\begin{frame}\\begin{assertionslide}{A statement}Body.\\end{assertionslide}\\end{frame}\n"


@pytest.mark.parametrize(
    ("case", "body", "code"),
    [
        ("question then assertion", _evidence("question", "Which?") + ASSERTION, "PRESENTATION_QUESTION_UNANSWERED"),
        ("question then plain frame", _evidence("question", "Which?") + "\\begin{frame}{Title}Body.\\end{frame}\n", "PRESENTATION_QUESTION_UNANSWERED"),
        ("question on the last frame", ASSERTION + _evidence("question", "Which?"), "PRESENTATION_QUESTION_UNANSWERED"),
        ("question then question", _evidence("question", "Which?") + _evidence("question", "And?") + _evidence("answer", "This"), "PRESENTATION_QUESTION_UNANSWERED"),
        ("answer after a claim", _evidence("claim", "A claim") + _evidence("answer", "This"), "PRESENTATION_ANSWER_WITHOUT_QUESTION"),
        ("answer on the first frame", _evidence("answer", "This"), "PRESENTATION_ANSWER_WITHOUT_QUESTION"),
        ("unknown role", _evidence("hint", "A hint"), "PRESENTATION_EVIDENCE_ROLE"),
    ],
)
def test_role_errors_stop_the_build(tmp_path: Path, case: str, body: str, code: str) -> None:
    returncode, output = _compile(tmp_path, body)
    assert returncode != 0, case
    assert code in output, output[-2000:]


def test_question_answered_by_consequence_builds_and_warns_on_wording(tmp_path: Path) -> None:
    body = _evidence("question", "A statement, not a question") + _evidence("consequence", "The cost")
    returncode, output = _compile(tmp_path, body)
    assert returncode == 0, output[-2000:]
    log = (tmp_path / "roles.log").read_text(encoding="utf-8", errors="replace")
    assert "PRESENTATION_QUESTION_NOT_PHRASED" in log
