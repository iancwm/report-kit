"""Release status, running title, and the release text gate (Sprint A, A1).

Covers docs/specs/2026-12-18-presentation-review-sprint-engine.md item A1:
the profile's status and running title in the slide footline (AA1), the
`release.forbid_text` gate (AA2), and their configuration checks.
"""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess

import pytest

from publication_pipeline.scripts.inspect_pdf import forbidden_text_diagnostics, inspect
from publication_pipeline.scripts.publication_build import write_profile_tex
from reportkit.cli import _release_diagnostics
from reportkit.config import load_publication_config, resolve_identity, resolve_release

REPO = Path(__file__).resolve().parents[1]
TEMPLATES = REPO / "latex_templates"


def _config(tmp_path: Path, text: str) -> dict:
    path = tmp_path / "publication.yaml"
    path.write_text(text, encoding="utf-8")
    return load_publication_config(path)


BASE = """publication:
  title: "Deck"
document:
  publication_type: "presentation"
  theme: "executive"
  source_mode: "tex"
  main: "report.tex"
"""


def test_profiles_carry_status_and_running_title(tmp_path: Path) -> None:
    config = _config(tmp_path, BASE + """profiles:
  draft:
    publication:
      status: "Draft"
      running_title: "Week 1"
  release:
    publication:
      status: ""
""")
    draft = resolve_identity(config, {}, tmp_path, profile="draft")
    release = resolve_identity(config, {}, tmp_path, profile="release")
    assert (draft["status"], draft["running_title"]) == ("Draft", "Week 1")
    # An empty status is a deliberate value, distinct from "not set".
    assert release["status"] == "" and "running_title" not in release
    assert "status" not in resolve_identity(_config(tmp_path, BASE), {}, tmp_path)


def test_bare_status_key_is_refused(tmp_path: Path) -> None:
    # `status:` with no value parses as an empty mapping in the YAML subset.
    config = _config(tmp_path, BASE.replace('  title: "Deck"\n', '  title: "Deck"\n  status:\n'))
    with pytest.raises(ValueError, match='status: ""'):
        resolve_identity(config, {}, tmp_path)


def test_release_gate_resolves_patterns_and_severity(tmp_path: Path) -> None:
    config = _config(tmp_path, BASE + """release:
  forbid_text:
    - "DRAFT"
    - '\\[T\\]'
""")
    assert resolve_release(config, "draft") == {"forbid_text": ["DRAFT", r"\[T\]"], "forbid_placeholders": False, "severity": "info"}
    assert resolve_release(config, "release")["severity"] == "error"
    assert resolve_release(config, "final")["severity"] == "error"
    assert resolve_release(_config(tmp_path, BASE), "release") == {"forbid_text": [], "forbid_placeholders": False, "severity": "error"}


def test_invalid_release_pattern_is_a_configuration_error(tmp_path: Path) -> None:
    config = _config(tmp_path, BASE + 'release:\n  forbid_text:\n    - "DRAFT("\n')
    with pytest.raises(ValueError, match="not a valid regular expression"):
        resolve_release(config, "release")
    codes = [item["code"] for item in _release_diagnostics(tmp_path, config, "release", {})]
    assert codes == ["RK_CONFIG_RELEASE"]


def test_draft_marker_in_tex_source_gets_an_advisory_until_a_profile_sets_status(tmp_path: Path) -> None:
    (tmp_path / "report.tex").write_text("\\setreportkitversion{DRAFT for human verification}\n", encoding="utf-8")
    document = {"source_mode": "tex", "main": "report.tex"}
    advisory = _release_diagnostics(tmp_path, _config(tmp_path, BASE), "draft", document)
    assert [(item["code"], item["severity"], item["line"]) for item in advisory] == [("RK_STATUS_IN_SOURCE", "info", 1)]
    with_status = _config(tmp_path, BASE + 'profiles:\n  draft:\n    publication:\n      status: "Draft"\n')
    assert _release_diagnostics(tmp_path, with_status, "draft", document) == []


def test_profile_tex_is_written_only_for_declared_keys(tmp_path: Path) -> None:
    target = tmp_path / "reportkit-profile.tex"
    assert write_profile_tex(target, {"title": "Deck"}) is False
    assert not target.exists()
    assert write_profile_tex(target, {"status": "", "running_title": "Week 1 & 2"}) is True
    text = target.read_text(encoding="utf-8")
    assert "\\setreportkitstatus{}" in text
    assert "\\setreportkitrunningtitle{Week 1 \\& 2}" in text


def _pdf(tmp_path: Path, pages: list[str]) -> Path:
    fitz = pytest.importorskip("pymupdf", reason="requires PyMuPDF")
    pdf = tmp_path / "publication.pdf"
    document = fitz.open()
    for text in pages:
        document.new_page(width=455, height=255).insert_text((20, 40), text)
    document.save(pdf)
    document.close()
    return pdf


def test_forbidden_text_reports_every_page_once_per_pattern(tmp_path: Path) -> None:
    fitz = pytest.importorskip("pymupdf", reason="requires PyMuPDF")
    pdf = _pdf(tmp_path, ["DRAFT for human verification", "Clean page", "Footer DRAFT", "[T] recalled"])
    with fitz.open(pdf) as doc:
        found = forbidden_text_diagnostics(doc, pdf, ["DRAFT", r"\[T\]", "absent"], severity="error")
    assert [(item["details"]["pattern"], item["details"]["pages"]) for item in found] == [("DRAFT", [1, 3]), (r"\[T\]", [4])]
    assert all(item["code"] == "RK_RELEASE_FORBIDDEN_TEXT" and item["blocking"] for item in found)


def test_forbidden_text_blocks_only_at_error_severity(tmp_path: Path) -> None:
    pdf = _pdf(tmp_path, ["DRAFT"])
    assert inspect(pdf, forbid_text=["DRAFT"], forbid_text_severity="info")["passed"] is True
    blocked = inspect(pdf, forbid_text=["DRAFT"], forbid_text_severity="error")
    assert blocked["passed"] is False
    assert blocked["forbidden_text"][0]["pages"] == [1]
    assert inspect(pdf)["passed"] is True


@pytest.mark.parametrize("pattern", ["DRAFT", "--DRAFT"])
def test_inspect_cli_applies_the_profile_release_gate(tmp_path: Path, pattern: str) -> None:
    # A pattern that starts with a dash must reach inspect_pdf as a value,
    # not as an option.
    import json
    import sys

    pytest.importorskip("pymupdf", reason="requires PyMuPDF")
    pdf = _pdf(tmp_path, ["--DRAFT for human verification"])
    (tmp_path / "publication.yaml").write_text(
        f'publication:\n  title: "Deck"\nrelease:\n  forbid_text:\n    - "{pattern}"\n', encoding="utf-8")
    env = dict(os.environ, REPORTKIT_PDF_PYTHON=sys.executable)
    command = [sys.executable, str(REPO / "reportkit"), "inspect", str(pdf), "--source-root", str(tmp_path), "--json"]
    draft = subprocess.run(command, capture_output=True, text=True, env=env)
    assert draft.returncode == 0, draft.stderr
    release = subprocess.run([*command, "--profile", "release"], capture_output=True, text=True, env=env)
    assert release.returncode == 3, release.stdout[-2000:] + release.stderr[-2000:]
    payload = json.loads(release.stdout)
    assert [item["code"] for item in payload["diagnostics"] if item["severity"] == "error"] == ["RK_RELEASE_FORBIDDEN_TEXT"]


# --- placeholder gate -------------------------------------------------------

def test_placeholder_gate_is_opt_in_and_boolean(tmp_path: Path) -> None:
    on = _config(tmp_path, BASE + "release:\n  forbid_placeholders: true\n")
    assert resolve_release(on, "release")["forbid_placeholders"] is True
    bad = _config(tmp_path, BASE + "release:\n  forbid_placeholders: sometimes\n")
    with pytest.raises(ValueError, match="must be true or false"):
        resolve_release(bad, "release")


@pytest.mark.parametrize("text", [
    "Date: TBC", "Owner TBD", "TODO: chart", "FIXME", "Room to be confirmed", "Link To be added",
    "[fill in the date]", "[Fill-in]", "Lorem ipsum dolor",
])
def test_placeholders_block_a_release(tmp_path: Path, text: str) -> None:
    pdf = _pdf(tmp_path, ["Finished page", text])
    blocked = inspect(pdf, forbid_placeholders=True, forbid_text_severity="error")
    assert blocked["passed"] is False
    assert [(item["code"], item["details"]["pages"]) for item in blocked["diagnostics"]] == [("RK_RELEASE_PLACEHOLDER", [2])]
    assert inspect(pdf, forbid_placeholders=True, forbid_text_severity="info")["passed"] is True
    assert inspect(pdf, forbid_text_severity="error")["passed"] is True


def test_finished_prose_is_not_a_placeholder(tmp_path: Path) -> None:
    pdf = _pdf(tmp_path, ["Fill in the form. The rows added later are confirmed. Todos [1]."])
    assert inspect(pdf, forbid_placeholders=True, forbid_text_severity="error")["passed"] is True


def test_text_gate_reads_diagram_descriptions_and_metadata(tmp_path: Path) -> None:
    fitz = pytest.importorskip("pymupdf", reason="requires PyMuPDF")
    pdf = tmp_path / "publication.pdf"
    document = fitz.open()
    document.new_page().insert_text((20, 40), "Clean page")
    page = document.new_page()
    page.insert_text((20, 40), "Visible label")
    page.clean_contents()
    xref = page.get_contents()[0]
    marker = b"\n/Span << /ActualText (Flow chart, owner TBC) >> BDC EMC\n"
    document.update_stream(xref, document.xref_stream(xref) + marker)
    document.set_metadata({"title": "DRAFT deck"})
    document.save(pdf)
    document.close()
    result = inspect(pdf, forbid_text=["DRAFT"], forbid_placeholders=True, forbid_text_severity="error")
    draft, placeholder = result["forbidden_text"]
    assert draft["pages"] == [] and draft["metadata_fields"] == ["title"]
    assert placeholder["pages"] == [2] and placeholder["description_pages"] == [2]
    assert result["passed"] is False


# --- footline (TeX) -------------------------------------------------------

DECK = r"""\documentclass[theme=%s,publication-type=presentation]{reportkit-slides}
\setreportkitfooter{Synthetic data}
\setreportkitversion{DRAFT for human verification}
\title{Deck}
\begin{document}
\begin{frame}\begin{assertionslide}{A statement}Body.\end{assertionslide}\end{frame}
\end{document}
"""


def _footer(tmp_path: Path, theme: str, profile: str | None) -> str:
    engine = shutil.which("lualatex")
    if engine is None:
        pytest.skip("lualatex not on PATH")
    fitz = pytest.importorskip("pymupdf", reason="requires PyMuPDF")
    (tmp_path / "deck.tex").write_text(DECK % theme, encoding="utf-8")
    profile_file = tmp_path / "reportkit-profile.tex"
    if profile is None:
        profile_file.unlink(missing_ok=True)
    else:
        profile_file.write_text(profile, encoding="utf-8")
    env = dict(os.environ, LC_ALL="C",
               TEXINPUTS=f".:{TEMPLATES}:{TEMPLATES / 'themes'}:{TEMPLATES / 'publication_types'}:")
    proc = subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", "deck.tex"],
                          cwd=tmp_path, env=env, capture_output=True, text=True, timeout=240)
    assert proc.returncode == 0, proc.stdout[-2000:]
    with fitz.open(tmp_path / "deck.pdf") as doc:
        page = doc[0]
        lines = ["".join(span["text"] for span in line["spans"])
                 for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])
                 if line["bbox"][1] > page.rect.height - 6 * 72 / 25.4]
    return " | ".join(lines)


def test_executive_footline_without_a_profile_keeps_the_version(tmp_path: Path) -> None:
    assert _footer(tmp_path, "executive", None).startswith("Synthetic data · DRAFT for human verification")


def test_executive_footline_shows_running_title_and_profile_status(tmp_path: Path) -> None:
    profile = "\\setreportkitstatus{Draft}\n\\setreportkitrunningtitle{Week 1 · Workflow}\n"
    footer = _footer(tmp_path, "executive", profile)
    assert footer.startswith("Synthetic data · Week 1 · Workflow · Draft")
    # The profile status replaces the version the preamble set.
    assert "DRAFT for human verification" not in footer


def test_executive_footline_on_release_shows_no_status_or_version(tmp_path: Path) -> None:
    footer = _footer(tmp_path, "executive", "\\setreportkitstatus{}\n")
    assert footer.startswith("Synthetic data")
    assert "DRAFT" not in footer and "·" not in footer


def test_venture_footline_with_a_logo_keeps_running_title_and_status(tmp_path: Path) -> None:
    logo = REPO / "latex_templates" / "examples" / "venture-presentation" / "assets" / "lumiquay-mark.pdf"
    if not logo.is_file():
        pytest.skip("venture example logo not present")
    profile = (f"\\newcommand{{\\RKBrandLogo}}{{{logo}}}\n"
               "\\setreportkitstatus{Draft}\n\\setreportkitrunningtitle{Week 1}\n")
    footer = _footer(tmp_path, "venture", profile)
    assert "Synthetic data" not in footer, "the logo stands in for the footer text"
    assert "Week 1 · Draft" in footer


def test_venture_footline_gains_status_without_the_version(tmp_path: Path) -> None:
    assert "DRAFT" not in _footer(tmp_path, "venture", None)
    assert "Synthetic data · Week 1 · Draft" in _footer(
        tmp_path, "venture", "\\setreportkitstatus{Draft}\n\\setreportkitrunningtitle{Week 1}\n")
