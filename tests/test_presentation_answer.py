"""In-frame answer reveal and handout mode (docs/specs/2026-12-18-presentation-review-sprint-engine.md, A4)."""
from __future__ import annotations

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
sys.path.insert(0, str(REPO / "publication_pipeline" / "scripts"))

from reportkit.config import resolve_presentation  # noqa: E402
from publication_build import write_class_options_tex  # noqa: E402

QUESTION = r"""
\begin{frame}\begin{evidenceslide}[role=question]{Which input changed?}
The case: two runs, one edited close.
\begin{answer}
Only the edited close for E0004.
\end{answer}
\end{evidenceslide}\end{frame}
\begin{frame}\begin{evidenceslide}{Next claim}
Body.
\end{evidenceslide}\end{frame}
"""


def _compile(tmp_path: Path, body: str, *, handout: bool = False) -> tuple[int, str, Path]:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    (tmp_path / "deck.tex").write_text(
        "\\documentclass[theme=executive,publication-type=presentation]{reportkit-slides}\n"
        "\\begin{document}\n" + body + "\n\\end{document}\n",
        encoding="utf-8",
    )
    if handout:
        write_class_options_tex(tmp_path / "reportkit-class-options.tex", {"mode": "handout"})
    env = dict(
        os.environ, LC_ALL="C",
        TEXINPUTS=f"{TEMPLATES}:{TEMPLATES / 'themes'}:{TEMPLATES / 'publication_types'}:",
    )
    proc = subprocess.run(
        [engine, "-interaction=nonstopmode", "-halt-on-error", "deck.tex"],
        cwd=tmp_path, env=env, capture_output=True, text=True, timeout=240,
    )
    return proc.returncode, proc.stdout, tmp_path / "deck.pdf"


def _texts(pdf: Path) -> list[str]:
    return [" ".join(page.get_text().split()) for page in pymupdf.open(pdf)]


def test_live_build_reveals_the_answer_on_the_second_page(tmp_path: Path) -> None:
    code, log, pdf = _compile(tmp_path, QUESTION)
    assert code == 0, log[-3000:]
    pages = _texts(pdf)
    assert len(pages) == 3
    assert "Only the edited close" not in pages[0]
    assert "ANSWER Only the edited close for E0004." in pages[1]
    # One frame, two overlay pages: the footer frame number does not change.
    assert pages[0].endswith(" 1") and pages[1].endswith(" 1") and pages[2].endswith(" 2")
    assert "PRESENTATION_QUESTION_UNANSWERED" not in log


def test_answer_space_is_reserved_so_nothing_moves(tmp_path: Path) -> None:
    code, log, pdf = _compile(tmp_path, QUESTION)
    assert code == 0, log[-3000:]
    doc = pymupdf.open(pdf)
    def case_y(page):
        return next(
            line["bbox"][1] for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])
            if "The case" in "".join(span["text"] for span in line["spans"])
        )
    assert case_y(doc[0]) == pytest.approx(case_y(doc[1]), abs=0.1)


def test_handout_build_prints_each_frame_once_with_its_answer(tmp_path: Path) -> None:
    code, log, pdf = _compile(tmp_path, QUESTION, handout=True)
    assert code == 0, log[-3000:]
    pages = _texts(pdf)
    assert len(pages) == 2
    assert "ANSWER Only the edited close for E0004." in pages[0]


def test_answer_outside_a_question_frame_is_an_error(tmp_path: Path) -> None:
    body = "\\begin{frame}\\begin{evidenceslide}{A claim}\nBody.\n\\begin{answer}\nNo.\n\\end{answer}\n\\end{evidenceslide}\\end{frame}\n"
    code, log, _ = _compile(tmp_path, body)
    assert code != 0
    assert "PRESENTATION_ANSWER_OUTSIDE_QUESTION" in log


def test_both_answer_mechanisms_are_an_error(tmp_path: Path) -> None:
    body = QUESTION.replace(
        "\\begin{evidenceslide}{Next claim}", "\\begin{evidenceslide}[role=answer]{The answer again}"
    )
    code, log, _ = _compile(tmp_path, body)
    assert code != 0
    assert "PRESENTATION_QUESTION_ANSWERED_TWICE" in log


def test_presentation_profile_options_resolve_and_validate(tmp_path: Path) -> None:
    config = {"presentation": {"require_notes": True}, "profiles": {"handout": {"presentation": {"mode": "handout"}}}}
    assert resolve_presentation(config) == {"mode": "slides", "require_notes": True}
    assert resolve_presentation(config, "handout") == {"mode": "handout", "require_notes": True}
    with pytest.raises(ValueError, match="presentation.mode"):
        resolve_presentation({"presentation": {"mode": "poster"}})
    with pytest.raises(ValueError, match="require_notes"):
        resolve_presentation({"presentation": {"require_notes": "yes"}})


def test_class_options_file_is_always_written(tmp_path: Path) -> None:
    path = tmp_path / "reportkit-class-options.tex"
    write_class_options_tex(path, {"mode": "handout"})
    assert "\\PassOptionsToClass{handout}{beamer}" in path.read_text(encoding="utf-8")
    write_class_options_tex(path, {"mode": "slides"})
    assert "PassOptionsToClass" not in path.read_text(encoding="utf-8")
