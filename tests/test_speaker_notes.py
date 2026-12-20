"""Speaker-notes sidecar (docs/specs/2026-12-18-presentation-review-sprint-engine.md, A7)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

REPO = Path(__file__).resolve().parents[1]
TEMPLATES = REPO / "latex_templates"
sys.path.insert(0, str(REPO / "python_scripts"))
sys.path.insert(0, str(REPO / "publication_pipeline" / "scripts"))

from reportkit.speaker_notes import (  # noqa: E402
    build_sidecar, fold_records, missing_notes, notes_markdown, sidecar_path_for, tex_to_text,
)
import publication_build  # noqa: E402

DECK = r"""
\begin{frame}\titleslide{A deck}{Subtitle}\end{frame}
\begin{frame}\begin{evidenceslide}[role=question]{Which input "changed"?}
%NOTE%
The case.
\begin{answer}
Only the edited close.
\end{answer}
\end{evidenceslide}\end{frame}
\begin{frame}\begin{evidenceslide}{A claim with \RKCode{code}}
Body.
\end{evidenceslide}\end{frame}
\begin{frame}{Plain frame}
Text.
\end{frame}
\begin{frame}\begin{referenceslide}{Sources}
\referenceitem{One.}
\end{referenceslide}\end{frame}
"""
NOTE = r"\speakernote[answer={Run B}, failure={Picks run A \& stops}, command={python check.py}]{Pause for predictions.}"


def _compile(tmp_path: Path, body: str) -> tuple[int, str]:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    (tmp_path / "deck.tex").write_text(
        "\\documentclass[theme=executive,publication-type=presentation]{reportkit-slides}\n"
        "\\begin{document}\n" + body + "\n\\end{document}\n",
        encoding="utf-8",
    )
    env = dict(
        os.environ, LC_ALL="C", SOURCE_DATE_EPOCH="1700000000", FORCE_SOURCE_DATE="1",
        TEXINPUTS=f"{TEMPLATES}:{TEMPLATES / 'themes'}:{TEMPLATES / 'publication_types'}:",
    )
    proc = subprocess.run(
        [engine, "-interaction=nonstopmode", "-halt-on-error", "deck.tex"],
        cwd=tmp_path, env=env, capture_output=True, text=True, timeout=240,
    )
    return proc.returncode, proc.stdout


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory):
    with_notes = tmp_path_factory.mktemp("notes-with")
    code, log = _compile(with_notes, DECK.replace("%NOTE%", NOTE))
    assert code == 0, log[-3000:]
    without = tmp_path_factory.mktemp("notes-without")
    code, log = _compile(without, DECK.replace("%NOTE%", ""))
    assert code == 0, log[-3000:]
    return with_notes, without


def test_sidecar_lists_frames_and_fields(built) -> None:
    with_notes, _ = built
    sidecar = build_sidecar(with_notes / "deck.rknotes.jsonl", pdf_name="deck.pdf")
    frames = sidecar["frames"]
    assert [frame["frame"] for frame in frames] == [1, 2, 3, 4, 5]
    question = frames[1]
    assert question["pages"] == [2, 3], "overlay pages fold into one frame"
    assert question["title"] == 'Which input "changed"?'
    assert question["role"] == "question" and question["surface"] == "content"
    assert question["note"] == {
        "text": "Pause for predictions.", "answer": "Run B",
        "failure": "Picks run A & stops", "command": "python check.py",
    }
    assert frames[2]["title"] == "A claim with code"
    assert frames[3]["title"] == "Plain frame" and frames[3]["role"] is None
    assert frames[0]["surface"] != "content"
    assert frames[4]["surface"] == "reference"


def test_frames_without_notes_are_reported(built) -> None:
    with_notes, _ = built
    sidecar = build_sidecar(with_notes / "deck.rknotes.jsonl", pdf_name="deck.pdf")
    assert [frame["frame"] for frame in missing_notes(sidecar)] == [3, 4]


def test_pdf_is_byte_identical_with_and_without_notes(built) -> None:
    # Dates are pinned (SOURCE_DATE_EPOCH); the trailer /ID is derived from the
    # file path, which differs between the two build directories.
    import re
    def normalise(path: Path) -> bytes:
        return re.sub(rb"/ID \[ <[0-9A-F]+> <[0-9A-F]+> \]", b"/ID []", path.read_bytes())
    with_notes, without = built
    assert normalise(with_notes / "deck.pdf") == normalise(without / "deck.pdf")


def test_markdown_rendering(built) -> None:
    with_notes, _ = built
    text = notes_markdown(build_sidecar(with_notes / "deck.rknotes.jsonl", pdf_name="deck.pdf"))
    assert "## Frame 2: Which input \"changed\"?" in text
    assert "_pages 2–3 · question_" in text
    assert "- **Answer:** Run B" in text and "- **Run:** `python check.py`" in text
    assert "## Frame 3: A claim with code\n\n_page 4 · claim_\n\n_No note._" in text


def test_tex_to_text_drops_commands_and_keeps_escaped_characters() -> None:
    assert tex_to_text(r"\textbf {Bold} 50\% \& more~here") == "Bold 50% & more here"
    assert tex_to_text(r"echo \{a,b\} \$HOME \#1 \_x") == "echo {a,b} $HOME #1 _x"


def test_one_note_on_an_overlay_frame_is_not_a_replacement(built, tmp_path: Path) -> None:
    with_notes, _ = built
    log = (with_notes / "deck.log").read_text(encoding="utf-8", errors="replace")
    assert "PRESENTATION_NOTE_REPLACED" not in log, "the question frame has two overlay pages and one note"
    code, stdout = _compile(tmp_path, r"\begin{frame}{Two notes}\speakernote{First.}\speakernote{Second.}Body.\end{frame}")
    assert code == 0
    assert "PRESENTATION_NOTE_REPLACED" in (tmp_path / "deck.log").read_text(encoding="utf-8", errors="replace")


def test_fold_records_keeps_the_first_note_across_pages() -> None:
    records = [
        {"page": 1, "frame": 1, "title": "T", "role": "", "surface": "content", "note": None},
        {"page": 2, "frame": 1, "title": "T", "role": "", "surface": "content", "note": {"text": "N"}},
    ]
    assert fold_records(records)[0]["note"] == {"text": "N"}


def _stage(tmp_path: Path, *, require: bool, profile: str) -> tuple[int | None, dict]:
    records = tmp_path / "publication.rknotes.jsonl"
    records.write_text(
        json.dumps({"page": 1, "frame": 1, "title": "Claim", "role": "claim", "surface": "content", "note": None}) + "\n"
        + json.dumps({"page": 2, "frame": 2, "title": "End", "role": "", "surface": "closing", "note": None}) + "\n",
        encoding="utf-8",
    )
    pdf = tmp_path / "deck.pdf"
    pdf.write_bytes(b"%PDF-1.5\n")
    report: dict = {"diagnostics": {"diagnostics": [], "passed": True}, "exit_codes": [], "commands": []}
    result = publication_build._speaker_notes_stage(
        output=tmp_path, pdf=pdf, presentation={"mode": "slides", "require_notes": require}, profile=profile,
        report=report, report_path=tmp_path / "build-report.json", history_root=tmp_path / "history",
    )
    return result, report


def test_build_writes_the_sidecar_beside_the_pdf(tmp_path: Path) -> None:
    result, report = _stage(tmp_path, require=False, profile="draft")
    assert result is None
    sidecar = json.loads(sidecar_path_for(tmp_path / "deck.pdf").read_text(encoding="utf-8"))
    assert report["speaker_notes"] == "deck-notes.json"
    assert [frame["frame"] for frame in sidecar["frames"]] == [1, 2]
    assert not report["diagnostics"]["diagnostics"]


def test_required_notes_warn_on_draft_and_fail_on_release(tmp_path: Path) -> None:
    draft_dir = tmp_path / "draft"
    draft_dir.mkdir()
    result, report = _stage(draft_dir, require=True, profile="draft")
    assert result is None
    codes = [(item["code"], item["severity"]) for item in report["diagnostics"]["diagnostics"]]
    assert codes == [("RK_NOTES_MISSING", "warning")], "the closing frame is exempt"
    release_dir = tmp_path / "release"
    release_dir.mkdir()
    result, report = _stage(release_dir, require=True, profile="release")
    assert result == 3
    assert [item["severity"] for item in report["diagnostics"]["diagnostics"]] == ["error"]
