"""Takeaway and prompt bar (docs/specs/2026-12-18-presentation-review-sprint-engine.md, A3).

The bar's bottom sits on the body bottom on every frame, its label follows
the frame's role, content that reaches into it is an error on the second
pass, and it announces itself in the log so fill audits can treat it as
chrome rather than evidence.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess

import pytest

pymupdf = pytest.importorskip("pymupdf")

REPO = Path(__file__).resolve().parents[1]
TEMPLATES = REPO / "latex_templates"
MM = 72 / 25.4
SURFACE = (0xF2 / 255, 0xF5 / 255, 0xF8 / 255)


def _compile(tmp_path: Path, body: str, *, theme: str = "executive", passes: int = 2) -> tuple[int, str, Path]:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    source = tmp_path / "bar.tex"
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
    return proc.returncode, proc.stdout, tmp_path / "bar.pdf"


FRAMES = r"""
\begin{frame}\begin{evidenceslide}[takeaway={Only the edited close moved.}]{The edited close moves one return}
Short evidence.
\end{evidenceslide}\end{frame}
\begin{frame}\begin{evidenceslide}[role=question,prompt={Which run uses the edited close?}]{Which input changed?}
Case.
\end{evidenceslide}\end{frame}
\begin{frame}\begin{evidenceslide}[role=answer,prompt={Check your prediction against run B.}]{Only the edited close changed the output}
Answer.
\end{evidenceslide}\end{frame}
\begin{frame}\begin{assertionslide}[takeaway={Two lines of takeaway text are allowed when the point needs them, so this one wraps onto a second line of the bar.}]{An assertion}
Body.
\end{assertionslide}\end{frame}
\begin{frame}\begin{evidenceslide}{No bar here}
Body.
\end{evidenceslide}\end{frame}
"""


@pytest.fixture(scope="module", params=["executive", "venture"])
def bar_pdf(request, tmp_path_factory: pytest.TempPathFactory):
    workdir = tmp_path_factory.mktemp(f"bar-{request.param}")
    code, log, pdf = _compile(workdir, FRAMES, theme=request.param)
    assert code == 0, log[-3000:]
    return pymupdf.open(pdf), log


def _bar(page):
    bars = [
        drawing["rect"] for drawing in page.get_drawings()
        if drawing.get("fill") and drawing["rect"].width > 100 * MM and 3 * MM < drawing["rect"].height < 20 * MM
    ]
    return bars


def test_bar_bottom_is_fixed_on_the_body_bottom(bar_pdf) -> None:
    doc, _ = bar_pdf
    for index in range(4):
        bars = _bar(doc[index])
        assert len(bars) == 1, f"page {index + 1}"
        assert bars[0].y1 / MM == pytest.approx(82.0, abs=0.2)
    assert not _bar(doc[4])


def test_one_line_bars_share_a_baseline(bar_pdf) -> None:
    doc, _ = bar_pdf
    baselines = []
    for index in range(3):
        bar = _bar(doc[index])[0]
        lines = [
            line for block in doc[index].get_text("dict")["blocks"] for line in block.get("lines", [])
            if line["bbox"][1] >= bar.y0 - 1 and line["bbox"][3] <= bar.y1 + 1
        ]
        assert len(lines) == 1
        baselines.append(lines[0]["spans"][0]["origin"][1])
    assert max(baselines) - min(baselines) < 0.3


def test_two_line_bar_grows_upward(bar_pdf) -> None:
    doc, _ = bar_pdf
    one = _bar(doc[0])[0]
    two = _bar(doc[3])[0]
    assert two.y1 == pytest.approx(one.y1, abs=0.2)
    assert two.height > one.height + 3 * MM


def test_label_follows_the_role(bar_pdf) -> None:
    doc, _ = bar_pdf
    assert "Takeaway Only the edited close moved." in " ".join(doc[0].get_text().split())
    assert "Predict Which run uses the edited close?" in " ".join(doc[1].get_text().split())
    assert "Your turn Check your prediction" in " ".join(doc[2].get_text().split())


def test_bar_is_logged_as_chrome_for_fill_audits(bar_pdf) -> None:
    _, log = bar_pdf
    pages = re.findall(r"REPORTKIT-PRESENTATION-BAR=page (\d+); top [\d.]+mm; bottom 82mm", log)
    assert sorted(set(pages)) == ["1", "2", "3", "4"]


def test_tall_content_collides_with_the_bar(tmp_path: Path) -> None:
    lines = "\\par ".join(f"Line {index} of evidence." for index in range(1, 9))
    body = (
        "\\begin{frame}\\begin{evidenceslide}[takeaway={A takeaway.}]{Too much content}\n"
        + lines + "\n\\end{evidenceslide}\\end{frame}\n"
    )
    code, log, _ = _compile(tmp_path, body)
    assert code != 0
    assert "PRESENTATION_BAR_COLLISION" in " ".join(log.split())


def test_content_that_stops_above_the_bar_passes(tmp_path: Path) -> None:
    lines = "\\par ".join(f"Line {index} of evidence." for index in range(1, 4))
    body = (
        "\\begin{frame}\\begin{evidenceslide}[takeaway={A takeaway.}]{Enough room}\n"
        + lines + "\n\\end{evidenceslide}\\end{frame}\n"
    )
    code, log, _ = _compile(tmp_path, body)
    assert code == 0, log[-3000:]


def test_both_bars_conflict(tmp_path: Path) -> None:
    body = (
        "\\begin{frame}\\begin{evidenceslide}[takeaway={A.},prompt={B?}]{Two bars}\n"
        "Body.\n\\end{evidenceslide}\\end{frame}\n"
    )
    code, log, _ = _compile(tmp_path, body, passes=1)
    assert code != 0
    assert "PRESENTATION_BAR_CONFLICT" in log


def test_three_line_bar_is_too_long(tmp_path: Path) -> None:
    text = " ".join(["This takeaway keeps going well past what a bar can hold."] * 6)
    body = (
        "\\begin{frame}\\begin{evidenceslide}[takeaway={" + text + "}]{Long bar}\n"
        "Body.\n\\end{evidenceslide}\\end{frame}\n"
    )
    code, log, _ = _compile(tmp_path, body, passes=1)
    assert code != 0
    assert "PRESENTATION_BAR_TOO_LONG" in log
