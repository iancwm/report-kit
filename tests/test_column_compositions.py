"""comparison and threepart start where a paragraph would (sprint A9 audit).

Beamer's [T] columns rode 3.2 mm up into the header: on an evidenceslide
the first column heading printed over the EVIDENCE label.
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

REF = r"{\sffamily\RKTokPresentationColumnHeadingFont\bfseries\color{Accent}Demand signal\par}"
THREEPART = (r"\begin{threepart}\threepartcolumn{Demand signal}{Body.}\threepartcolumn{Value pool}{Body.}"
             r"\threepartcolumn{Binding}{Body.}\end{threepart}")
COMPARISON = r"\begin{comparison}\comparisoncolumn{Demand signal}{Body.}\comparisoncolumn{Right}{Body.}\end{comparison}"


def _baselines(tmp_path: Path, theme: str) -> list[float]:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    frames = []
    for slide in ("assertionslide", "evidenceslide"):
        for body in (REF, THREEPART, COMPARISON):
            frames.append(f"\\begin{{frame}}\\begin{{{slide}}}{{Governance unlocks leverage.}}{body}\\end{{{slide}}}\\end{{frame}}")
    (tmp_path / "cols.tex").write_text(
        f"\\documentclass[theme={theme},publication-type=presentation]{{reportkit-slides}}\n"
        "\\begin{document}\n\\makeatletter\n" + "\n".join(frames) + "\n\\end{document}\n",
        encoding="utf-8",
    )
    env = dict(os.environ, LC_ALL="C",
               TEXINPUTS=f"{TEMPLATES}:{TEMPLATES / 'themes'}:{TEMPLATES / 'publication_types'}:")
    for _ in range(2):
        proc = subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", "cols.tex"],
                              cwd=tmp_path, env=env, capture_output=True, text=True, timeout=240)
        assert proc.returncode == 0, proc.stdout[-3000:]
    baselines = []
    for page in pymupdf.open(tmp_path / "cols.pdf"):
        found = [span["origin"][1] for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])
                 for span in line["spans"] if span["text"].startswith("Demand")]
        baselines.append(found[0])
    return baselines


@pytest.mark.parametrize("theme", ["executive", "venture"])
def test_column_compositions_start_like_a_paragraph(tmp_path: Path, theme: str) -> None:
    baselines = _baselines(tmp_path, theme)
    assertion, evidence = baselines[:3], baselines[3:]
    for group in (assertion, evidence):
        assert max(group) - min(group) < 0.2, [round(value / MM, 2) for value in group]


def test_first_column_heading_clears_the_evidence_label(tmp_path: Path) -> None:
    _baselines(tmp_path, "executive")
    page = pymupdf.open(tmp_path / "cols.pdf")[4]  # evidenceslide + threepart
    spans = {span["text"].split()[0]: span for block in page.get_text("dict")["blocks"]
             for line in block.get("lines", []) for span in line["spans"] if span["text"].strip()}
    label, heading = spans["EVIDENCE"], spans["Demand"]
    # The heading's capitals (about 70% of its size) start at least 1 mm
    # below the label's baseline.
    cap_top = heading["origin"][1] - 0.7 * heading["size"]
    assert cap_top - label["origin"][1] > 1 * MM


# --- visualtext / chartslide / tableslide / agendaslide -----------------------
# These have no header of their own. Beamer centres a frame vertically, so a
# short visual used to drop the text column down the slide; they now start at
# the header origin, where a working frame's title does, whatever the visual's
# height.

UNHEADED = r"""\documentclass[theme=%s,publication-type=presentation]{reportkit-slides}
\begin{document}
\section{One}
\begin{frame}\begin{assertionslide}{Reference header}Body.\end{assertionslide}\end{frame}
\begin{frame}\begin{visualtext}[right]{Short visual}{Body.}\rule{3cm}{1cm}\end{visualtext}\end{frame}
\begin{frame}\begin{visualtext}[left]{Tall visual}{Body.}\rule{3cm}{5cm}\end{visualtext}\end{frame}
\begin{frame}\begin{tableslide}[right]{Table visual}{Body.}\begin{tabular}{ll}a&b\end{tabular}\end{tableslide}\end{frame}
\begin{frame}\begin{agendaslide}\end{agendaslide}\end{frame}
\begin{frame}\begin{evidenceslide}{Under a header}
\begin{visualtext}[right]{Columnhead visual}{Body.}\rule{2cm}{1cm}\end{visualtext}
\end{evidenceslide}\end{frame}
\end{document}
"""


def _first_cap_tops(tmp_path: Path, theme: str) -> list[dict]:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    (tmp_path / "vt.tex").write_text(UNHEADED % theme, encoding="utf-8")
    env = dict(os.environ, LC_ALL="C",
               TEXINPUTS=f"{TEMPLATES}:{TEMPLATES / 'themes'}:{TEMPLATES / 'publication_types'}:")
    for _ in range(2):
        proc = subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", "vt.tex"],
                              cwd=tmp_path, env=env, capture_output=True, text=True, timeout=240)
        assert proc.returncode == 0, proc.stdout[-3000:]
    pages = []
    for page in pymupdf.open(tmp_path / "vt.pdf"):
        spans = sorted((span for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])
                        for span in line["spans"] if span["text"].strip() and span["origin"][1] < 70 * MM),
                       key=lambda span: span["origin"][1])
        pages.append({span["text"].split()[0]: span["origin"][1] - 0.65 * span["size"] for span in reversed(spans)})
    return pages


@pytest.mark.parametrize("theme", ["executive", "venture"])
def test_unheaded_compositions_start_at_the_header_origin(tmp_path: Path, theme: str) -> None:
    pages = _first_cap_tops(tmp_path, theme)
    origin = pages[0]["Reference"]
    for page, word in zip(pages[1:5], ("Short", "Tall", "Table", "Agenda")):
        assert abs(page[word] - origin) < 0.6 * MM, (word, round(page[word] / MM, 2), round(origin / MM, 2))


def test_visualtext_under_a_header_clears_the_evidence_label(tmp_path: Path) -> None:
    _first_cap_tops(tmp_path, "executive")
    page = pymupdf.open(tmp_path / "vt.pdf")[5]
    spans = {span["text"].split()[0]: span for block in page.get_text("dict")["blocks"]
             for line in block.get("lines", []) for span in line["spans"] if span["text"].strip()}
    label, heading = spans["EVIDENCE"], spans["Columnhead"]
    cap_top = heading["origin"][1] - 0.7 * heading["size"]
    assert cap_top - label["origin"][1] > 1 * MM
