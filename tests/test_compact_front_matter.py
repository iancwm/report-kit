"""``document.front_matter: compact``: a short handout starts on page 1."""
from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from reportkit.config import resolve_front_matter

REPO = Path(__file__).resolve().parents[1]


def _config(**document: str) -> dict:
    return {"publication": {"title": "T"}, "document": document}


def test_full_front_matter_is_the_default() -> None:
    assert resolve_front_matter(_config()) == "full"


def test_a_profile_can_choose_compact() -> None:
    config = _config() | {"profiles": {"draft": {"document": {"front_matter": "compact"}}}}
    assert resolve_front_matter(config, "draft") == "compact"
    assert resolve_front_matter(config, "release") == "full"


@pytest.mark.parametrize("document", [
    {"front_matter": "short"},
    {"front_matter": "compact", "publication_type": "book"},
    {"front_matter": "compact", "source_mode": "tex"},
])
def test_unsupported_choices_are_refused(document: dict) -> None:
    with pytest.raises(ValueError, match="front_matter"):
        resolve_front_matter(_config(**document))


def test_compact_handout_puts_title_and_sections_on_page_one(tmp_path: Path) -> None:
    pymupdf = pytest.importorskip("pymupdf")
    if shutil.which("pdflatex") is None or shutil.which("pandoc") is None:
        pytest.skip("pdflatex and pandoc are required")
    for folder in ("manuscript", "fragments", "figures", "assets"):
        (tmp_path / folder).mkdir()
    (tmp_path / "manuscript" / "order.txt").write_text("01-notes.md\n")
    (tmp_path / "manuscript" / "01-notes.md").write_text("# First part\n\nOne.\n\n# Second part\n\nTwo.\n")
    (tmp_path / "publication.yaml").write_text(
        'publication:\n  title: "Short handout"\n  subtitle: "Week 9"\n  disclaimer: "Synthetic data."\n'
        "document:\n  publication_type: technical-report\n  theme: technical\n"
        "  source_mode: markdown\n  front_matter: compact\n")
    result = subprocess.run(
        [sys.executable, str(REPO / "publication_pipeline/scripts/publication_build.py"),
         "--mode", "combined", "--source-root", str(tmp_path)],
        capture_output=True, text=True, timeout=240)
    pdfs = list(tmp_path.glob("build/**/*.pdf"))
    assert pdfs, result.stdout[-2000:] + result.stderr[-2000:]
    with pymupdf.open(pdfs[0]) as doc:
        assert len(doc) == 1
        text = doc[0].get_text()
    for part in ("Short handout", "Week 9", "Synthetic data.", "First part", "Second part", "licensed under"):
        assert part in text
    assert "Contents" not in text
