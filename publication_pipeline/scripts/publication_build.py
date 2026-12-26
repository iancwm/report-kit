#!/usr/bin/env python3
"""Build one section, or the canonical combined publication, from a project.

The publication being built lives outside this repository: pass --source-root
at the consumer project and --output-root wherever its build artefacts belong.
See references/repository-boundary.md.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any
try:
    import resource
except ImportError:  # pragma: no cover - ReportKit's pinned environment is Linux
    resource = None  # type: ignore[assignment]

try:
    from _bootstrap import ensure_reportkit_importable
except ImportError:  # imported as publication_pipeline.scripts.publication_build
    from ._bootstrap import ensure_reportkit_importable

ensure_reportkit_importable()

from reportkit.publication_validation import validate_publication

SCRIPT_DIR = Path(__file__).resolve().parent
PIPELINE_ROOT = SCRIPT_DIR.parent
REPO_ROOT = PIPELINE_ROOT.parent
TABLE_WIDTHS_FILTER = PIPELINE_ROOT / "filters" / "table-widths.lua"
# Phase A5: the entrypoint template is no longer a fixed module constant --
# build() resolves it per build from the publication registry's BuildTarget
# (publications.py's `template` field, selected by publication_type/theme)
# and stages/compiles it under a stable "publication.tex" name regardless of
# which entrypoint filename was selected. See build()'s `entrypoint` local.
LICENSE_FILE = REPO_ROOT / "metadata" / "licenses.yml"
# With no --source-root the pipeline builds its own generic example, so a bare
# invocation exercises the toolchain without assuming any real publication.
DEFAULT_SOURCE_ROOT = PIPELINE_ROOT / "example_publication"


def template_files() -> list[Path]:
    """Every ReportKit TeX input, flattened for TEXINPUTS by filename.

    Themes and publication types live in latex_templates/themes/ and
    latex_templates/publication_types/ respectively (see reportkit.cls's
    theme/publication-type architecture), one directory deeper than the rest
    of latex_templates/, so a plain top-level glob misses them. Flattening
    by filename here -- not preserving the subdirectory -- matches how
    reportkit.cls finds them: `\\RequirePackage{reportkit-theme-<name>}` /
    `\\RequirePackage{reportkit-<publication-type>}` both resolve by
    filename on TEXINPUTS, not by path.
    """
    templates = REPO_ROOT / "latex_templates"
    return (
        sorted(templates.glob("*.cls"))
        + sorted(templates.glob("*.def"))
        + sorted(templates.glob("reportkit-*.tex"))
        + sorted(templates.glob("*.sty"))
        + sorted(templates.glob("themes/*.sty"))
        + sorted(templates.glob("publication_types/*.sty"))
    )


from reportkit.authoring import AuthoringResult, render_links_tex, validate_authoring  # noqa: E402
from reportkit.authoring_ir import AuthoringValidationError  # noqa: E402
from reportkit.config import (  # noqa: E402
    CONFIG_NAME,
    load_publication_config,
    resolve_front_matter,
    resolve_license,
    resolve_document,
    resolve_effective_theme,
    resolve_identity,
    resolve_output,
    STRICT_PROFILES,
    resolve_presentation,
    resolve_release,
    resolve_theme,
    resolve_validation,
    theme_font_policy_conflict,
)
from reportkit.manifest import unique_build_id, write_report  # noqa: E402
from reportkit.speaker_notes import build_sidecar, missing_notes, sidecar_path_for  # noqa: E402
from reportkit.composition_audit import audit_source, find_brief  # noqa: E402
from reportkit.diagnostics import diagnostic_envelope, inspect_log, make_diagnostic, registered_exit_code  # noqa: E402
from reportkit.languages import language_diagnostics, normalize_language_tag, resolve_language  # noqa: E402
from reportkit.latex import tex_escape  # noqa: E402
from reportkit.markdown_directives import parse_markdown, replace_placeholders  # noqa: E402
from reportkit.tex_renderer import render_ir  # noqa: E402
from reportkit.theme_overrides import ThemeOverrideError, materialize_tex_overrides  # noqa: E402
from reportkit.publications import PUBLICATION_TYPES, PublicationRegistryError, resolve_build_target  # noqa: E402
from reportkit.bibliography import (  # noqa: E402
    CONFIG_FILENAME,
    BibliographySettings,
    aux_has_citations,
    bibliography_diagnostics,
    blg_diagnostics,
    count_bbl_entries,
    markdown_citation_keys,
    resolve_bibliography,
    write_bibliography_config,
)
from reportkit.review import compare_intent  # noqa: E402
from reportkit.target import TargetState, has_declared_source_mode, load_target, target_gate  # noqa: E402
from reportkit.tex_target import engine_gate, tex_gates  # noqa: E402
from reportkit.toolchain import toolchain_context  # noqa: E402
from reportkit.toolchain import version_line  # noqa: E402
from reportkit.version import BUILD_REPORT_SCHEMA_VERSION  # noqa: E402
from reportkit.license_metadata import load_license_metadata, validate_license_metadata  # noqa: E402
try:
    from image_rendering import image_field, image_state, replace_image_sentinel
except ImportError:  # imported as publication_pipeline.scripts.publication_build
    from .image_rendering import image_field, image_state, replace_image_sentinel


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def stage_project_assets(source_root: Path, output: Path) -> list[dict[str, str]]:
    """Copy consumer-owned figures/assets into the isolated TeX build tree."""
    staged: list[dict[str, str]] = []
    for directory_name in ("figures", "assets"):
        directory = source_root / directory_name
        if not directory.is_dir():
            continue
        for source in sorted(path for path in directory.rglob("*") if path.is_file()):
            relative = source.relative_to(source_root)
            destination = output / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            staged.append({"path": str(relative), "sha256": sha256(source)})
    return staged


def stage_entrypoint(entrypoint: Path, destination: Path, *, theme: str, publication_type: str, class_name: str) -> None:
    """Stage a registry-selected entrypoint with its three safe substitutions.

    Pipeline templates are intentionally not general format strings. Only
    these exact placeholders are replaced, and all replacement values have
    already passed ``resolve_build_target()``'s registry validation.
    """
    text = entrypoint.read_text(encoding="utf-8")
    replacements = {
        "%%REPORTKIT_THEME%%": theme,
        "%%REPORTKIT_PUBLICATION_TYPE%%": publication_type,
        "%%REPORTKIT_CLASS%%": class_name,
    }
    for placeholder, value in replacements.items():
        count = text.count(placeholder)
        if count != 1:
            raise ValueError(
                f"{entrypoint}: expected exactly one {placeholder} placeholder, found {count}"
            )
        text = text.replace(placeholder, value)
    destination.write_text(text, encoding="utf-8")


def order_entries(root: Path) -> list[str]:
    return [line.strip() for line in (root / "manuscript" / "order.txt").read_text(encoding="utf-8").splitlines() if line.strip() and not line.strip().startswith("#")]


def _resource_limiter(memory_limit_mb: int):
    if resource is None or not hasattr(resource, "RLIMIT_AS"):
        raise RuntimeError("this platform cannot enforce the required compile memory limit")
    limit = memory_limit_mb * 1024 * 1024

    def apply_limit() -> None:
        resource.setrlimit(resource.RLIMIT_AS, (limit, limit))

    return apply_limit


def run_limited(command: list[str], *, cwd: Path, timeout: int, memory_limit_mb: int, **kwargs):
    """Run an external build tool with ReportKit's mandatory resource limits."""
    forbidden = {"-shell-escape", "--shell-escape", "-enable-write18", "--enable-write18"}
    if any(part.split("=", 1)[0] in forbidden for part in command):
        raise ValueError("shell escape is forbidden by the ReportKit security contract")
    return subprocess.run(
        command, cwd=cwd, timeout=timeout, preexec_fn=_resource_limiter(memory_limit_mb), **kwargs,
    )


def render_markdown(
    root: Path,
    manuscript: Path,
    output: Path,
    map_path: Path | None = None,
    *,
    writer: str = "latex",
    publication_type: str | None = None,
    theme: str | None = None,
    renderer: str | None = None,
    links: list[str] | None = None,
    image_slots: dict[str, object] | None = None,
    timeout: int = 120,
    memory_limit_mb: int = 2048,
    natbib: bool = False,
) -> None:
    # --slide-level=1 (Beamer writer only): without it, Pandoc's own
    # heuristic ("the highest header level immediately followed by content")
    # can make a level-1 heading a section-navigation slide instead of a
    # frame, depending on whether any level-2 headings exist anywhere in the
    # document -- ambiguous and content-dependent. Forcing level 1 makes
    # every top-level heading an unambiguous \begin{frame}{...}, matching
    # B1's "plain Markdown frames" authoring path (reportkit-presentation.sty
    # compositions are the separate directive/fragment-based path -- see
    # that file's own header). Meaningless for the latex writer, so only
    # added for beamer.
    slide_level = ["--slide-level=1"] if writer == "beamer" else []
    source = manuscript.read_text(encoding="utf-8")
    parsed = parse_markdown(source, source_file=str(manuscript.relative_to(root)))
    if parsed.diagnostics:
        raise AuthoringValidationError(parsed.diagnostics)
    # Directive TeX is generated and inserted after Pandoc.  Consequently it
    # never becomes a raw-TeX extension in the Markdown reader, while ordinary
    # Markdown continues through the existing markdown-raw_tex restriction.
    replacements = render_ir(
        parsed.ir,
        fragment_root=root,
        publication_type=publication_type,
        theme=theme,
        renderer=renderer,
        links=set(links or ()),
    )
    def run_pandoc(input_path: Path):
        # Raw TeX is deliberately disabled in Markdown. Trusted TeX belongs in
        # a validated fragment or a direct .tex document, never a content field.
        # `writer` comes from the resolved BuildTarget's pandoc_writer (Phase
        # A5, decision D3: Python is canonical) -- "latex" for the paged
        # renderer (unchanged), "beamer" for slides.
        # Every ReportKit manuscript writes ordinary full-sentence table
        # cells, but Pandoc leaves a table's column widths at "auto" unless
        # the Markdown source itself encodes them (grid tables, or a pipe
        # table's explicit `:---:` width syntax) -- which no ReportKit
        # manuscript does. An "auto"-width table becomes a plain,
        # non-wrapping `l`/`c`/`r` longtable column, so a normal prose cell
        # reliably overflows the page once printed at its natural,
        # unbroken width. This filter assigns proportional width fractions
        # to any table Pandoc left unsized, which is what makes the LaTeX
        # writer emit wrapping `p{width}` columns instead.
        return run_limited(
            [
                "pandoc", "-f", "markdown-raw_tex", "-t", writer,
                *(["--natbib"] if natbib else []),
                f"--lua-filter={TABLE_WIDTHS_FILTER}", *slide_level, str(input_path),
            ],
            cwd=root.parent, timeout=timeout, memory_limit_mb=memory_limit_mb, capture_output=True, text=True,
        )

    pandoc_output: list[str] = []
    if writer == "beamer" and parsed.directives:
        # Beamer's frame environment scans the literal Pandoc output.  A
        # directive marker inside one Pandoc invocation would therefore land
        # inside the preceding Markdown frame.  Separate ordinary Markdown
        # segments ensure every generated composition is inserted between
        # complete frame batches.  This also permits a directive-only deck to
        # render without an unnecessary Pandoc call.
        markers = sorted(parsed.placeholders, key=len, reverse=True)
        marker_pattern = re.compile(rf"(?m)^({'|'.join(re.escape(marker) for marker in markers)})[ \t]*\n?")
        cursor = 0
        for match in marker_pattern.finditer(parsed.markdown):
            segment = parsed.markdown[cursor:match.start()]
            if segment.strip():
                with tempfile.NamedTemporaryFile(
                    mode="w", encoding="utf-8", suffix=".md", prefix=".reportkit-", dir=output.parent, delete=False,
                ) as stream:
                    stream.write(segment)
                    segment_path = Path(stream.name)
                try:
                    proc = run_pandoc(segment_path)
                finally:
                    segment_path.unlink(missing_ok=True)
                if proc.returncode:
                    raise RuntimeError(proc.stderr or f"Pandoc failed for {manuscript}")
                pandoc_output.append(proc.stdout)
            pandoc_output.append(match.group(1) + "\n")
            cursor = match.end()
        tail = parsed.markdown[cursor:]
        if tail.strip():
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", suffix=".md", prefix=".reportkit-", dir=output.parent, delete=False,
            ) as stream:
                stream.write(tail)
                tail_path = Path(stream.name)
            try:
                proc = run_pandoc(tail_path)
            finally:
                tail_path.unlink(missing_ok=True)
            if proc.returncode:
                raise RuntimeError(proc.stderr or f"Pandoc failed for {manuscript}")
            pandoc_output.append(proc.stdout)
        pandoc_text = "\n".join(pandoc_output)
    else:
        pandoc_input = manuscript
        temporary_input: Path | None = None
        if parsed.directives:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", suffix=".md", prefix=".reportkit-", dir=output.parent, delete=False,
            ) as stream:
                stream.write(parsed.markdown)
                temporary_input = Path(stream.name)
            pandoc_input = temporary_input
        try:
            proc = run_pandoc(pandoc_input)
        finally:
            if temporary_input is not None:
                temporary_input.unlink(missing_ok=True)
        if proc.returncode:
            raise RuntimeError(proc.stderr or f"Pandoc failed for {manuscript}")
        pandoc_text = proc.stdout
    source_lines = source.splitlines()
    source_locations = {
        match.group(1): line_number
        for line_number, raw in enumerate(source_lines, 1)
        if (match := re.search(r"REPORTKIT-VISUAL:fig:([a-z0-9]+(?:-[a-z0-9]+)*)", raw))
    }
    lines: list[str] = []
    fragments: list[dict[str, object]] = []
    directives: list[dict[str, object]] = []
    images: list[dict[str, object]] = []
    for line in pandoc_text.splitlines():
        directive_marker = next((marker for marker in replacements if marker in line), None)
        if directive_marker is not None:
            generated_start = len(lines) + 1
            replacement = replacements[directive_marker]
            if line.strip() == directive_marker:
                lines.extend(replacement.splitlines())
            else:
                lines.extend(replace_placeholders(line, replacements).splitlines())
            generated_end = generated_start + max(0, len(replacement.splitlines()) - 1)
            node = parsed.placeholders[directive_marker]
            directives.append({
                "start": generated_start,
                "end": generated_end,
                "generated_start": generated_start,
                "generated_end": generated_end,
                "source_start": node.source.line,
                "source_end": node.source.line_end,
                "primitive": node.primitive,
                "path": node.fragment,
                "trusted_fragment": bool(node.fragment),
            })
            continue
        image_match = replace_image_sentinel(line, image_slots or {}, root)
        if image_match is not None:
            slug, replacement = image_match
            generated_start = len(lines) + 1
            replacement_lines = replacement.splitlines()
            lines.extend(replacement_lines)
            generated_end = generated_start + max(0, len(replacement_lines) - 1)
            slot = (image_slots or {})[slug]
            source_file = image_field(slot, "manuscript_file", None)
            source_line = image_field(slot, "manuscript_line", None)
            images.append({
                "start": generated_start,
                "end": generated_end,
                "generated_start": generated_start,
                "generated_end": generated_end,
                "source_file": source_file,
                "source_start": source_line,
                "source_end": source_line,
                "slug": slug,
                "path": image_field(slot, "path", ""),
                "state": image_state(slot, root),
            })
            continue
        match = re.fullmatch(
            r"\s*(?:\[\[|\{\[\}\{\[\})REPORTKIT-VISUAL:fig:"
            r"([a-z0-9]+(?:-[a-z0-9]+)*)"
            r"(?:\]\]|\{\]\}\{\]\})\s*",
            line,
        )
        if match:
            fragment = root / "fragments" / f"fig-{match.group(1)}.tex"
            if not fragment.is_file():
                raise RuntimeError(f"missing fragment: {fragment}")
            generated_start = len(lines) + 1
            fragment_lines = fragment.read_text(encoding="utf-8").splitlines()
            lines.extend(fragment_lines)
            generated_end = generated_start + max(0, len(fragment_lines) - 1)
            fragments.append({
                "start": generated_start,
                "end": generated_end,
                "generated_start": generated_start,
                "generated_end": generated_end,
                "source_start": source_locations.get(match.group(1)),
                "source_end": source_locations.get(match.group(1)),
                "slug": match.group(1),
                "path": str(fragment.relative_to(root)),
            })
        else:
            lines.append(line)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sidecar = map_path or output.with_name(f"{output.stem}.map.json")
    sidecar.write_text(json.dumps({
        "source": str(manuscript.relative_to(root)),
        "fragments": fragments,
        "directives": directives,
        "images": images,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _resolve_publication_date(value: str, *, now: datetime | None = None) -> str:
    """Resolve a configured publication date, including the dynamic build date."""
    if value != "build":
        return value
    current = now if now is not None else datetime.now().astimezone()
    return f"{current.day} {current.strftime('%B %Y')}"


def write_metadata(
    path: Path, *, identity: dict[str, str], combined: bool, license_values: dict[str, str],
    cover_name: str | None, uses_tables: bool, uses_code: bool,
    font_policy: str = "fallback", language: str | None = None, front_matter: str = "full",
) -> None:
    """Emit the publication's identity as LaTeX macros.

    Every value here comes from the consumer project's publication.yaml or the
    CLI. Nothing about a specific publication is hard-coded in this engine.
    ``font_policy`` and a declared ``language`` are written as the core's
    setter calls so the TeX layer applies the same language/script contract
    the pre-compile check already enforced (agent-contract spec section 13).
    """
    publication_date = _resolve_publication_date(identity.get("date", ""))
    lines = [
        "% Generated by publication_build.py; do not edit.",
        "\\newif\\ifRKPubUsesTables",
        "\\RKPubUsesTablestrue" if uses_tables else "\\RKPubUsesTablesfalse",
        "\\newif\\ifRKPubUsesCode",
        "\\RKPubUsesCodetrue" if uses_code else "\\RKPubUsesCodefalse",
        "\\newif\\ifRKPubIsCombined",
        "\\newif\\ifRKPubHasCover",
        "\\newif\\ifRKPubCompactFront",
        "\\RKPubCompactFronttrue" if front_matter == "compact" else "\\RKPubCompactFrontfalse",
        "\\RKPubIsCombinedtrue" if combined else "\\RKPubIsCombinedfalse",
        "\\RKPubHasCovertrue" if cover_name else "\\RKPubHasCoverfalse",
        f"\\newcommand{{\\RKPubTitle}}{{{tex_escape(identity['title'])}}}",
        f"\\newcommand{{\\RKPubSubtitle}}{{{tex_escape(identity['subtitle'])}}}",
        f"\\newcommand{{\\RKPubAuthor}}{{{tex_escape(identity['author'])}}}",
        f"\\newcommand{{\\RKPubVersion}}{{{tex_escape(identity['version'])}}}",
        f"\\newcommand{{\\RKPubDate}}{{{tex_escape(publication_date)}}}",
        f"\\newcommand{{\\RKPubLeftHeader}}{{{tex_escape(identity['left_header'])}}}",
        f"\\newcommand{{\\RKPubFooter}}{{{tex_escape(identity['footer'])}}}",
        f"\\newcommand{{\\RKPubSubject}}{{{tex_escape(identity['subject'])}}}",
        f"\\newcommand{{\\RKPubKeywords}}{{{tex_escape(identity['keywords'])}}}",
        # These macros are consumed by \RKPath/\href after expansion, so
        # escape configured URLs at definition time just like other metadata.
        f"\\newcommand{{\\RKPubProjectURL}}{{{tex_escape(identity['project_url'])}}}",
        f"\\newcommand{{\\RKPubContentLicense}}{{{tex_escape(license_values['content_license'])}}}",
        f"\\newcommand{{\\RKPubContentLicenseURL}}{{{tex_escape(license_values['content_license_url'])}}}",
        f"\\newcommand{{\\RKPubClassification}}{{{tex_escape(license_values.get('classification', ''))}}}",
        f"\\newcommand{{\\RKPubCoverPath}}{{{cover_name or ''}}}",
        f"\\newcommand{{\\RKPubDisclaimer}}{{{tex_escape(identity['disclaimer'])}}}",
        # Validated against the {strict, fallback} set before this runs.
        f"\\setreportkitfontpolicy{{{tex_escape(font_policy)}}}",
    ]
    if language:
        # A normalized BCP 47 tag contains only ASCII letters, digits, and
        # hyphens, so it cannot carry TeX syntax.
        lines.append(f"\\setreportkitlanguage{{{normalize_language_tag(language)}}}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_profile_tex(path: Path, identity: dict[str, str]) -> bool:
    """Write the profile's slide-footline values for the core to read.

    reportkit-core.sty inputs ``reportkit-profile.tex`` at begin-document,
    after any preamble setters, so a profile's status overrides a version a
    direct-TeX deck hard-codes. Only keys the profile actually declares are
    written: an absent status keeps the historical version footline.
    Returns whether a file was written.
    """
    lines = ["% Generated by publication_build.py from the selected profile; do not edit."]
    if "status" in identity:
        lines.append(f"\\setreportkitstatus{{{tex_escape(identity['status'])}}}")
    if "running_title" in identity:
        lines.append(f"\\setreportkitrunningtitle{{{tex_escape(identity['running_title'])}}}")
    if len(lines) == 1:
        return False
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return True


def write_class_options_tex(path: Path, presentation: dict[str, Any]) -> None:
    """Write the class options the slides class reads before loading Beamer.

    Always written, so a handout build never leaves a stale option behind for
    the next slides build in the same directory.
    """
    lines = ["% Generated by publication_build.py from the selected profile; do not edit."]
    if presentation.get("mode") == "handout":
        lines.append("\\PassOptionsToClass{handout}{beamer}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def git_value(args: list[str]) -> str:
    """Describe the engine checkout, degrading to 'unknown' outside git."""
    try:
        proc = subprocess.run(["git", "-C", str(REPO_ROOT), *args], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    return proc.stdout.strip() if proc.returncode == 0 and proc.stdout.strip() else "unknown"


def engine_commit() -> str:
    """Engine commit from the checkout, else the image's baked build arg."""
    value = git_value(["rev-parse", "HEAD"])
    return value if value != "unknown" else os.environ.get("REPORTKIT_COMMIT", "unknown") or "unknown"


def engine_ref() -> str:
    """Engine ref from the checkout, else the image's baked build arg."""
    value = git_value(["describe", "--tags", "--always"])
    return value if value != "unknown" else os.environ.get("REPORTKIT_REF", "unknown") or "unknown"


def write_lock(path: Path, *, engine: str, tool_versions: dict[str, str], toolchain: dict) -> None:
    """Pin the engine and toolchain the publication was built against."""
    lock = {
        "schema_version": 2,
        "reportkit_ref": engine_ref(),
        "reportkit_commit": engine_commit(),
        "tex_engine": engine,
        "pandoc": tool_versions.get("pandoc", "unknown"),
        "python": tool_versions.get("python", "unknown"),
        "toolchain_fingerprint": toolchain["fingerprint"],
        "toolchain": toolchain,
    }
    path.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _fail(
    report: dict[str, object], diagnostics: dict[str, object], code: int,
    *, report_path: Path | None = None, history_root: Path | None = None,
) -> int:
    """Finalize a failed build and optionally persist its report.

    Keeping this transition in one place makes every compile, gate, render,
    and inspection failure produce the same terminal report shape. The path
    arguments stay optional so stage-level callers and unit tests can use the
    state transition without touching the filesystem.
    """
    report["status"] = "failed"
    report["diagnostics"] = _merge_diagnostic_envelopes(diagnostics, report.get("diagnostics"))
    report["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if report_path is not None:
        write_report(report, report_path, history_root)
    return code


def _diagnostic_records(value: Any) -> list[dict[str, Any]]:
    """Extract diagnostics from a list or a nested diagnostic envelope."""
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    if not isinstance(value, dict):
        return []
    nested = value.get("diagnostics", value.get("issues", []))
    if isinstance(nested, dict):
        return _diagnostic_records(nested)
    return [item for item in nested if isinstance(item, dict)] if isinstance(nested, list) else []


def _merge_diagnostic_envelopes(primary: Any, additional: Any) -> dict[str, Any]:
    """Keep distinct gate and build diagnostics in one stable envelope."""
    result = dict(primary) if isinstance(primary, dict) else {}
    records: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    for item in [*_diagnostic_records(primary), *_diagnostic_records(additional)]:
        source = item.get("source") if isinstance(item.get("source"), dict) else {}
        key = (item.get("code"), item.get("message"), source.get("file"), source.get("line"))
        if key not in seen:
            seen.add(key)
            records.append(item)
    errors = [item["message"] for item in records if item.get("severity") == "error"]
    result["diagnostics"] = records
    result["issues"] = records
    result["errors"] = errors
    result["passed"] = bool(result.get("passed", True)) and not errors
    return result


def run(command: list[str], cwd: Path, log: Path, *, timeout: int = 120, memory_limit_mb: int = 2048) -> int:
    with log.open("a", encoding="utf-8") as stream:
        stream.write("$ " + " ".join(command) + "\n")
        proc = run_limited(command, cwd=cwd, timeout=timeout, memory_limit_mb=memory_limit_mb, stdout=stream, stderr=subprocess.STDOUT, text=True)
    return proc.returncode


def resolve_roots(args: argparse.Namespace) -> tuple[Path, Path]:
    """Locate the publication and where its artefacts go.

    Both default into the consumer project, never into this repository, so a
    build cannot silently write publication output back into the engine.
    """
    source_root = Path(args.source_root).resolve() if args.source_root else DEFAULT_SOURCE_ROOT
    if args.output_root:
        output_root = Path(args.output_root).resolve()
    else:
        config = load_publication_config(source_root / CONFIG_NAME)
        output_root = resolve_output(config, source_root, getattr(args, "profile", None)) or source_root / "build"
    return source_root, output_root


@dataclass
class _PreflightResult:
    """Everything the compile stage needs once validation, config loading,
    and multi-format target resolution have all succeeded.

    Building this object (as opposed to returning an ``int`` failure code) is
    the dividing line between ``build()``'s preflight stage and its compile
    stage: every value here is fully resolved, and every stage after this
    point only runs pandoc, TeX, the diagnostic gate, and the PDF page
    renderer/inspector on top of it -- no further target-, theme-, or
    config-branching failures remain.
    """

    source_root: Path
    output_root: Path
    profile: str | None
    timeout: int
    memory_limit_mb: int
    authoring: Any
    config: dict[str, Any]
    identity: dict[str, str]
    license_values: dict[str, str]
    engine: str
    target: Any
    entrypoint: Path
    selection_marker: str
    font_policy: str
    declared_language: str | None
    effective_theme: Any
    manuscripts: list[Path]
    used_image_slots: dict[str, Any]
    unresolved_used_slots: list[Any]
    target_state: TargetState | None = None
    source_mode: str = "markdown"
    source_main: Path | None = None
    bibliography: BibliographySettings | None = None


def _target_gates(
    args: argparse.Namespace, source_root: Path, requested_engine: str | None,
    *, source_main: Path | None = None, document: dict[str, Any] | None = None,
) -> tuple[TargetState, int | None]:
    """The reasoning loop's CHECK gates, run before any TeX (spec §4.1, §4.3).

    Target lock, direct-TeX class options, the target's composition audit
    (direct TeX only: Markdown output does not exist yet), then the engine.
    Blocking findings are printed and appended to ``args.gate_diagnostics``
    (when the JSON facade provides it) so the envelope keeps their codes.
    Returns the target state and, on a blocking finding, the exit code.
    """
    state = load_target(source_root)
    if document is not None:
        publication_type = str(document.get("publication_type") or state.publication_type)
        profile = getattr(args, "profile", None)
        source_mode_declared = state.source_mode_declared
        require_declared = state.require_declared
        try:
            config = load_publication_config(source_root / CONFIG_NAME)
            source_mode_declared = has_declared_source_mode(config, profile)
            require_declared = bool(
                resolve_validation(config, profile).get("require_declared_target", require_declared)
            )
        except (OSError, ValueError):
            pass
        state = replace(
            state,
            publication_type=publication_type,
            theme=str(document.get("theme") or state.theme),
            renderer=str((PUBLICATION_TYPES.get(publication_type) or {}).get("renderer", state.renderer)),
            source_mode=str(document.get("source_mode") or "markdown"),
            main=str(document.get("main") or state.main),
            declared_by=str(document.get("declared_by") or state.declared_by),
            source_mode_declared=source_mode_declared,
            require_declared=require_declared,
        )
    diagnostics = list(target_gate(state))
    if state.source_mode == "tex":
        tex = source_main or source_root / state.main
        diagnostics.extend(tex_gates(state, tex))
        brief = find_brief(source_root, state)
        if brief is not None and tex.is_file():
            diagnostics.extend(audit_source(tex, brief, state).get("diagnostics", []))
    diagnostics.extend(engine_gate(state, requested_engine))
    blocking = [item for item in diagnostics if item.get("severity") == "error"]
    for item in diagnostics:
        prefix = "publication target" if item in blocking else "publication target warning"
        print(f"{prefix}: [{item['code']}] {item['message']}", file=sys.stderr)
    collected = getattr(args, "gate_diagnostics", None)
    if isinstance(collected, list):
        collected.extend(item for item in diagnostics if item not in collected)
    if blocking:
        return state, registered_exit_code(blocking) or 3
    return state, None


def _preflight(args: argparse.Namespace) -> _PreflightResult | int:
    """Validate the request, load config, and resolve the multi-format build
    target -- every failure ``build()`` used to report before touching the
    output directory or spawning pandoc/TeX.

    Returns a :class:`_PreflightResult` on success, or the process exit code
    to return (after already printing its diagnostic to stderr) on failure.
    This never writes to ``output_root`` and never spawns a subprocess, so
    every branch here is directly callable from a test without a working
    Pandoc/TeX toolchain.
    """
    source_root, output_root = resolve_roots(args)
    profile = getattr(args, "profile", None)
    timeout = int(getattr(args, "compile_timeout_seconds", 120))
    memory_limit_mb = int(getattr(args, "memory_limit_mb", 2048))
    if timeout <= 0 or memory_limit_mb <= 0:
        print("compile timeout and memory limit must be positive", file=sys.stderr)
        return 2
    if resource is None or not hasattr(resource, "RLIMIT_AS"):
        print("environment: this platform cannot enforce the required compile memory limit", file=sys.stderr)
        return 5
    # Read the source-mode declaration before validating Markdown-only
    # manuscript files. Keep config failures deferred until their historical
    # position below so the Markdown path retains its existing diagnostics.
    config: dict[str, Any] | None
    try:
        config = load_publication_config(source_root / CONFIG_NAME)
    except (OSError, ValueError):
        config = None
    document_hint = resolve_document(config, profile) if config is not None else {}
    source_mode = str(document_hint.get("source_mode") or "markdown")
    source_main: Path | None = None
    image_slots: dict[str, Any] = {}
    unresolved_image_slots: list[Any] = []
    if source_mode == "tex":
        authoring = AuthoringResult()
        raw_main = Path(str(document_hint.get("main") or "report.tex"))
        if raw_main.is_absolute() or ".." in raw_main.parts:
            print("publication config: document.main must name a TeX file inside the publication root", file=sys.stderr)
            return 2
        if raw_main.suffix.lower() != ".tex":
            print("publication config: document.main must be a .tex file when source_mode is tex", file=sys.stderr)
            return 2
        source_main = (source_root / raw_main).resolve()
        try:
            source_main.relative_to(source_root.resolve())
        except ValueError:
            print("publication config: document.main must remain inside the publication root", file=sys.stderr)
            return 2
    else:
        validation = validate_publication(source_root, profile=profile or "draft")
        for diagnostic in validation.diagnostics:
            if diagnostic.get("severity") == "warning":
                print(f"publication validation warning: {diagnostic['message']}", file=sys.stderr)
        if not validation.ok:
            for error in validation.errors:
                print(f"publication validation: {error}", file=sys.stderr)
            return 3
        authoring = validate_authoring(source_root)
        if not authoring.ok:
            for error in authoring.errors:
                print(f"authoring validation: {error}", file=sys.stderr)
            return 3
        image_slots = validation.image_slots
        unresolved_image_slots = validation.unresolved_image_slots
    try:
        license_defaults = load_license_metadata(LICENSE_FILE)
    except (OSError, ValueError) as exc:
        print(f"licensing: {exc}", file=sys.stderr)
        return 2
    try:
        if config is None:
            config = load_publication_config(source_root / CONFIG_NAME)
        identity = resolve_identity(
            config,
            {"title": getattr(args, "title", None), "author": getattr(args, "author", None), "version": getattr(args, "version", None)},
            source_root,
            profile=profile,
        )
    except (OSError, ValueError) as exc:
        print(f"publication config: {exc}", file=sys.stderr)
        return 2
    try:
        resolve_front_matter(config, profile)
    except ValueError as exc:
        print(f"publication config: {exc}", file=sys.stderr)
        return 2
    try:
        license_values = resolve_license(config, license_defaults, profile=profile)
        validate_license_metadata(license_values, source_root / CONFIG_NAME)
    except (OSError, ValueError) as exc:
        print(f"licensing: {exc}", file=sys.stderr)
        return 2
    document = resolve_document(config, profile)
    bibliography_errors = [
        item for item in bibliography_diagnostics(source_root, config, profile, document)
        if item["severity"] == "error"
    ]
    for item in bibliography_errors:
        print(f"bibliography: [{item['code']}] {item['message']}", file=sys.stderr)
    if bibliography_errors:
        return 2 if any(item["type"] == "configuration_error" for item in bibliography_errors) else 3
    bibliography = resolve_bibliography(config, profile, str(document.get("publication_type") or "technical-report"), source_root)
    requested_engine = getattr(args, "engine", None) or os.environ.get("REPORTKIT_TEX_ENGINE")
    resolved_engine = str(requested_engine or document.get("engine", "pdflatex"))
    target_state, gate_exit = _target_gates(
        args, source_root, resolved_engine, source_main=source_main, document=document,
    )
    if gate_exit is not None:
        return gate_exit
    engine = str(requested_engine or document.get("engine", "pdflatex"))
    try:
        target = resolve_build_target(
            str(document.get("publication_type")),
            str(document.get("theme")),
            explicit_paper=document.get("paper"),
            engine=engine,
            repo_root=REPO_ROOT,
        )
    except PublicationRegistryError as exc:
        print(f"publication config: {exc}", file=sys.stderr)
        return 2
    # Phase A5: the resolved BuildTarget is canonical (decision D3) --
    # `engine` above is the same value once resolve_build_target accepts it
    # (it never falls back to the theme's required engine here, since
    # `engine` is never empty), but target.engine is used from this point on
    # so the compiled command and the reported selection can never diverge.
    engine = target.engine
    entrypoint = PIPELINE_ROOT / "templates" / target.template
    if not entrypoint.is_file():
        print(f"publication config: resolved template does not exist: {entrypoint}", file=sys.stderr)
        return 2
    # Machine-readable and log-visible resolved-selection marker (A5): PDF
    # inspection / a human reviewing the compile log can use this line to
    # catch default-theme leakage -- a build that silently fell back to
    # "default"/"technical-report" when something else was requested.
    selection_marker = (
        f"REPORTKIT-SELECTED publication_type={target.publication_type} "
        f"requested_theme={target.requested_theme} theme={target.theme} "
        f"renderer={target.renderer} class={target.class_name} "
        f"template={target.template} writer={target.pandoc_writer} "
        f"engine={target.engine} "
        f"paper={target.paper if target.paper else '-'} "
        f"canvas={target.canvas if target.canvas else '-'}"
    )
    print(selection_marker)
    theme_config = resolve_theme(config, profile)
    font_policy_conflict = theme_font_policy_conflict(theme_config)
    if font_policy_conflict:
        print(f"publication config: {font_policy_conflict}", file=sys.stderr)
        return 2
    font_policy = str(theme_config.get("font_policy", "fallback"))
    declared_language = identity.get("language") or None
    language_issues = language_diagnostics(declared_language, target.requested_theme, font_policy=font_policy)
    for issue in language_issues:
        prefix = "publication config" if issue["severity"] == "error" else "publication config warning"
        print(f"{prefix}: [{issue['code']}] {issue['message']}", file=sys.stderr)
    if any(issue["severity"] == "error" for issue in language_issues):
        return 2
    try:
        effective_theme = resolve_effective_theme(
            config,
            source_root=source_root,
            profile=profile,
            theme=target.requested_theme,
        )
    except (OSError, ThemeOverrideError, ValueError) as exc:
        print(f"publication config: theme/brand overrides: {exc}", file=sys.stderr)
        return 2
    entries = order_entries(source_root) if source_mode != "tex" else []
    if source_mode == "tex":
        if args.mode != "combined":
            print("direct TeX source mode builds the complete document; use --mode combined", file=sys.stderr)
            return 2
        manuscripts = []
    elif args.mode == "section":
        chosen = getattr(args, "section", None)
        if not chosen:
            print("--section is required in section mode", file=sys.stderr)
            return 2
        chosen_path = Path(chosen)
        if chosen_path.is_absolute() or ".." in chosen_path.parts or chosen_path.suffix != ".md":
            print(f"--section must name a Markdown file inside manuscript/: {chosen!r}", file=sys.stderr)
            return 2
        manuscripts = [chosen_path]
    else:
        manuscripts = [Path(entry) for entry in entries]
    for manuscript in manuscripts:
        if not (source_root / "manuscript" / manuscript).is_file():
            print(f"missing manuscript: {manuscript}", file=sys.stderr)
            return 3
    selected_manuscript_files = {f"manuscript/{path.as_posix()}" for path in manuscripts}
    used_image_slots = {
        slug: slot for slug, slot in image_slots.items()
        if image_field(slot, "manuscript_file", None) in selected_manuscript_files
    }
    unresolved_used_slots = [
        slot for slot in unresolved_image_slots
        if image_field(slot, "manuscript_file", None) in selected_manuscript_files
    ]
    return _PreflightResult(
        source_root=source_root, output_root=output_root, profile=profile,
        timeout=timeout, memory_limit_mb=memory_limit_mb, authoring=authoring,
        config=config, identity=identity, license_values=license_values,
        engine=engine, target=target, entrypoint=entrypoint, selection_marker=selection_marker,
        font_policy=font_policy, declared_language=declared_language, effective_theme=effective_theme,
        manuscripts=manuscripts, used_image_slots=used_image_slots, unresolved_used_slots=unresolved_used_slots,
        target_state=target_state, source_mode=source_mode, source_main=source_main,
        bibliography=bibliography,
    )


def _stage_build_directory(
    *, output: Path, source_root: Path, entrypoint: Path, effective_theme: Any, target: Any, args: argparse.Namespace,
    source_mode: str = "markdown", source_main: Path | None = None,
    bibliography: BibliographySettings | None = None,
) -> tuple[list[dict[str, str]], str | None] | int:
    """Create the isolated build directory and stage its inputs: templates,
    the resolved entrypoint, project assets, an optional brand logo, theme
    overrides, and an optional cover PDF.

    Returns ``(staged_assets, cover_name)`` on success, or a failure exit
    code (already printed to stderr) exactly as build() reported inline.
    """
    output.mkdir(parents=True, exist_ok=True)
    for path in template_files():
        shutil.copy2(path, output / path.name)
    # Stable staged filename (A5), independent of which entrypoint source
    # template was selected -- the document is always compiled from
    # "publication.tex" and the result is renamed to the slug PDF.
    if source_mode == "tex":
        if source_main is None or not source_main.is_file():
            print(f"publication config: direct TeX source is missing: {source_main}", file=sys.stderr)
            return 3
        try:
            shutil.copy2(source_main, output / "publication.tex")
        except OSError as exc:
            print(f"publication config: could not stage document.main: {exc}", file=sys.stderr)
            return 2
    else:
        try:
            stage_entrypoint(
                entrypoint,
                output / "publication.tex",
                theme=target.requested_theme,
                publication_type=target.publication_type,
                class_name=target.class_name,
            )
        except (OSError, ValueError) as exc:
            print(f"publication config: could not stage resolved entrypoint: {exc}", file=sys.stderr)
            return 2
    # Per-renderer shared base files an entrypoint may \input{} (D7) -- e.g.
    # slides-base.tex for presentation.tex. publication-template.tex is
    # still self-contained (no *-base.tex dependency), so this is a no-op
    # for the paged renderer today; staged unconditionally (cheap, and every
    # renderer eventually gets one) rather than special-cased per renderer.
    for base_file in (PIPELINE_ROOT / "templates").glob("*-base.tex"):
        shutil.copy2(base_file, output / base_file.name)
    staged_assets = stage_project_assets(source_root, output)
    if effective_theme.brand.logo:
        try:
            logo_relative = effective_theme.brand.logo.relative_to(source_root).as_posix()
        except ValueError as exc:
            print(f"publication config: brand.logo escaped the publication root: {exc}", file=sys.stderr)
            return 2
        if not any(item["path"] == logo_relative for item in staged_assets):
            logo_destination = output / logo_relative
            logo_destination.parent.mkdir(parents=True, exist_ok=True)
            try:
                shutil.copy2(effective_theme.brand.logo, logo_destination)
            except OSError as exc:
                print(f"publication config: could not stage brand.logo: {exc}", file=sys.stderr)
                return 2
            staged_assets.append({"path": logo_relative, "sha256": sha256(effective_theme.brand.logo)})
    if effective_theme.configured:
        try:
            materialize_tex_overrides(effective_theme, output / "reportkit-theme-overrides.tex")
        except (OSError, ThemeOverrideError, ValueError) as exc:
            print(f"publication config: could not materialize theme overrides: {exc}", file=sys.stderr)
            return 2
    cover_name = None
    if args.cover:
        cover = Path(args.cover).resolve()
        try:
            cover.relative_to(source_root)
        except ValueError:
            print(f"cover must be inside the publication root: {cover}", file=sys.stderr)
            return 2
        if not cover.is_file() or cover.suffix.lower() != ".pdf":
            print(f"cover must be an existing PDF inside the publication root: {cover}", file=sys.stderr)
            return 2
        cover_name = "reportkit-cover.pdf"
        shutil.copy2(cover, output / cover_name)
    if bibliography is not None:
        destination = output / bibliography.file
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(bibliography.path, destination)
        staged_assets.append({"path": bibliography.file, "sha256": sha256(bibliography.path)})
        write_bibliography_config(output / CONFIG_FILENAME, bibliography)
    return staged_assets, cover_name


def _render_manuscript_bodies(
    *, source_root: Path, output: Path, manuscripts: list[Path], target: Any, authoring: Any,
    used_image_slots: dict[str, Any], timeout: int, memory_limit_mb: int,
    bibliography: BibliographySettings | None = None,
    report_bibliography: dict | None = None,
) -> tuple[list[Path], bool] | int:
    """Run Pandoc (via render_markdown) over every selected manuscript file.

    Returns the list of rendered body-NN.tex paths in manuscript order plus
    whether the reference list was auto-placed, or a failure exit code
    (already printed to stderr).
    """
    body_files: list[Path] = []
    for index, manuscript in enumerate(manuscripts):
        rendered = output / f"body-{index:02d}.tex"
        try:
            render_markdown(
                source_root, source_root / "manuscript" / manuscript, rendered,
                writer=target.pandoc_writer,
                publication_type=target.publication_type,
                theme=target.requested_theme,
                renderer=target.renderer,
                links=authoring.links,
                image_slots=used_image_slots,
                timeout=timeout,
                memory_limit_mb=memory_limit_mb,
                natbib=bibliography is not None,
            )
        except subprocess.TimeoutExpired:
            print(f"compile timeout: pandoc exceeded {timeout} seconds", file=sys.stderr)
            return 4
        except FileNotFoundError:
            print("environment: pandoc is not installed", file=sys.stderr)
            return 5
        except AuthoringValidationError as exc:
            for diagnostic in exc.diagnostics:
                print(f"authoring validation: {diagnostic['message']}", file=sys.stderr)
            return 3
        except RuntimeError as exc:
            print(f"compile failure: {exc}", file=sys.stderr)
            return 4
        body_files.append(rendered)
    auto_placed = False
    if bibliography is not None:
        texts = [(source_root / "manuscript" / name).read_text(encoding="utf-8") for name in manuscripts]
        cites = any(markdown_citation_keys(text) for text in texts)
        placed = any(re.search(r"reportkit[\s:/]+(?:references|RKBibliography)\b", text) for text in texts)
        if cites and not placed:
            auto = output / "reportkit-auto-bibliography.tex"
            auto.write_text("\\RKBibliography\n", encoding="utf-8")
            body_files.append(auto)
            auto_placed = True
            if report_bibliography is not None:
                report_bibliography["auto_placed"] = True
    return body_files, auto_placed


def _compile_tex_passes(
    *, engine: str, tex: Path, log: Path, output: Path, texinputs: str, timeout: int, memory_limit_mb: int,
    selection_marker: str, report: dict[str, Any], report_path: Path, history_root: Path,
    bibliography: BibliographySettings | None = None,
) -> int | None:
    """Run the required TeX passes (two, or three with a bibtex pass when a configured bibliography is cited).

    Returns ``None`` on success (every pass exited 0, and the final log is
    staged with the selection marker appended). On failure, finalizes and
    persists ``report`` via ``_fail`` and returns the process exit code.
    """
    env = dict(
        os.environ,
        TEXINPUTS=texinputs,
        # luaotfload reads the installed Unicode ScriptExtensions.txt and
        # Scripts.txt through Lua's file API during LuaLaTeX startup. The
        # pinned TeX Live toolchain cannot resolve those absolute
        # kpathsea paths under paranoid input mode; the visual-QA
        # LuaLaTeX runners use the same setting. Markdown and fragment
        # validation still constrain all user-controlled inputs, and
        # output writes remain restricted below.
        openin_any="a" if engine == "lualatex" else "p",
        openout_any="p",
        # The pinned luaotfload build can fail while loading its
        # multiscript module under the runner's C.UTF-8 locale.  Keep
        # every normal-pipeline TeX invocation on the same stable C
        # locale as the renderer and acceptance-test subprocesses.
        LC_ALL="C",
        SOURCE_DATE_EPOCH="1",
        FORCE_SOURCE_DATE="1",
        TZ="UTC",
    )

    def tex_pass(pass_number: int, final: bool) -> int | None:
        command = [engine, "-file-line-error", "-interaction=nonstopmode", "-halt-on-error", tex.name]
        report["commands"].append(" ".join(command))
        pass_log = output / f"publication-pass-{pass_number}.log"
        with pass_log.open("w", encoding="utf-8") as stream:
            stream.write("$ " + " ".join(command) + "\n")
            try:
                proc = run_limited(
                    command, cwd=output, timeout=timeout, memory_limit_mb=memory_limit_mb,
                    env=env, stdout=stream, stderr=subprocess.STDOUT, text=True,
                )
            except subprocess.TimeoutExpired:
                return _fail(report, diagnostic_envelope([
                    make_diagnostic("compile_timeout", f"{engine} pass {pass_number} exceeded {timeout} seconds", code="RK_COMPILE_TIMEOUT")
                ], passed=False), 4, report_path=report_path, history_root=history_root)
            except FileNotFoundError:
                return _fail(report, diagnostic_envelope([
                    make_diagnostic("environment_error", f"TeX engine {engine!r} is not installed", code="RK_TEX_ENGINE_MISSING")
                ], passed=False), 5, report_path=report_path, history_root=history_root)
        report["exit_codes"].append({"command": " ".join(command), "code": proc.returncode})
        if proc.returncode:
            diagnostics = inspect_log(pass_log.read_text(encoding="utf-8", errors="replace"))
            if not diagnostics["diagnostics"]:
                memory_failure = proc.returncode < 0 or proc.returncode in {134, 137}
                diagnostics = diagnostic_envelope([
                    make_diagnostic(
                        "compile_memory" if memory_failure else "compile_failure",
                        f"{engine} exited with status {proc.returncode}",
                        code="RK_COMPILE_MEMORY" if memory_failure else "RK_COMPILE_FAILURE",
                    )
                ], passed=False)
            return _fail(report, diagnostics, 4, report_path=report_path, history_root=history_root)
        if final:
            shutil.copy2(pass_log, log)
            # Log-visible half of the resolved-selection marker (the other
            # half is the stdout print() above, which --json mode's stdout
            # capture does not surface in the payload). Appended after the
            # copy, not written into pass_log, so it cannot affect
            # inspect_log()'s/check_build_log.py's diagnostic parsing.
            with log.open("a", encoding="utf-8") as stream:
                stream.write("\n" + selection_marker + "\n")
        return None

    failure = tex_pass(1, final=False)
    if failure is not None:
        return failure
    aux = output / tex.with_suffix(".aux").name
    aux_text = aux.read_text(encoding="utf-8", errors="replace") if aux.is_file() else ""
    if bibliography is not None and aux_has_citations(aux_text):
        command = ["bibtex", tex.stem]
        report["commands"].append(" ".join(command))
        bib_env = dict(env, BIBINPUTS=f"{output}:", BSTINPUTS="")
        bib_log = output / "publication-bibtex.log"
        with bib_log.open("w", encoding="utf-8") as stream:
            try:
                proc = run_limited(
                    command, cwd=output, timeout=timeout, memory_limit_mb=memory_limit_mb,
                    env=bib_env, stdout=stream, stderr=subprocess.STDOUT, text=True,
                )
            except subprocess.TimeoutExpired:
                return _fail(report, diagnostic_envelope([
                    make_diagnostic("compile_timeout", f"bibtex exceeded {timeout} seconds", code="RK_COMPILE_TIMEOUT")
                ], passed=False), 4, report_path=report_path, history_root=history_root)
            except FileNotFoundError:
                return _fail(report, diagnostic_envelope([
                    make_diagnostic("environment_error", "bibtex is not installed", code="RK_BIBTEX_MISSING")
                ], passed=False), 5, report_path=report_path, history_root=history_root)
        report["exit_codes"].append({"command": " ".join(command), "code": proc.returncode})
        blg = output / tex.with_suffix(".blg").name
        blg_text = blg.read_text(encoding="utf-8", errors="replace") if blg.is_file() else ""
        bbl = output / tex.with_suffix(".bbl").name
        record = report.setdefault("bibliography", {})
        record["bibtex_exit"] = proc.returncode
        record["diagnostics"] = blg_diagnostics(blg_text)
        record["entries_cited"] = count_bbl_entries(bbl.read_text(encoding="utf-8", errors="replace")) if bbl.is_file() else 0
        # bibtex exits 1 for warnings only, 2+ for errors.
        if proc.returncode > 1:
            return _fail(report, diagnostic_envelope([
                make_diagnostic("compile_failure", f"bibtex exited with status {proc.returncode}: {blg_text[-500:]}", code="RK_BIBTEX_FAILURE"),
                *record["diagnostics"],
            ], passed=False), 4, report_path=report_path, history_root=history_root)
        for item in record["diagnostics"]:
            print(f"bibliography warning: {item['message']}", file=sys.stderr)
        for pass_number, final in ((2, False), (3, True)):
            failure = tex_pass(pass_number, final=final)
            if failure is not None:
                return failure
        return None
    return tex_pass(2, final=True)


def _run_log_gate(
    *, log: Path, output: Path, source_root: Path, validation_config: dict[str, Any], identity: dict[str, str],
    args: argparse.Namespace, timeout: int, memory_limit_mb: int,
    report: dict[str, Any], report_path: Path, history_root: Path,
) -> tuple[Path, Path] | int:
    """Run check_build_log.py's diagnostic gate and locate the compiled PDF.

    Returns ``(compiled_pdf, pdf)`` on a passing gate with a PDF on disk, or
    a failure exit code (report already finalized via ``_fail``).
    """
    gate = SCRIPT_DIR / "check_build_log.py"
    gate_command = [sys.executable, str(gate), str(log), "--json", str(output / "diagnostics.json"), "--map-dir", str(output), "--source-root", str(source_root)]
    threshold = validation_config.get("underfull_badness_threshold")
    if threshold is not None:
        gate_command += ["--underfull-badness", str(int(threshold))]
    # Which diagnostics a publication has reviewed and accepted is that
    # publication's call, not this engine's -- so prefer an allowlist that
    # lives with the project. Falls back to the engine's own (empty) default
    # when the project has not defined one.
    project_allowlist = source_root / "build-log-allowlist.json"
    if project_allowlist.is_file():
        gate_command += ["--allowlist", str(project_allowlist)]
    try:
        gate_result = run_limited(
            gate_command, cwd=output, timeout=timeout, memory_limit_mb=memory_limit_mb,
            capture_output=True, text=True,
        )
    except subprocess.TimeoutExpired:
        return _fail(report, diagnostic_envelope([
            make_diagnostic("compile_timeout", "diagnostic gate timed out", code="RK_DIAGNOSTIC_TIMEOUT")
        ], passed=False), 4, report_path=report_path, history_root=history_root)
    report["exit_codes"].append({"command": f"{sys.executable} {gate} {log}", "code": gate_result.returncode})
    report["diagnostics"] = _merge_diagnostic_envelopes(
        json.loads((output / "diagnostics.json").read_text(encoding="utf-8")),
        report.get("diagnostics"),
    )
    report["gate"] = "passed" if gate_result.returncode == 0 else "failed"
    compiled_pdf = output / "publication.pdf"
    pdf = output / (f"{identity['slug']}.pdf" if args.mode == "combined" else "section.pdf")
    if compiled_pdf.is_file() and compiled_pdf != pdf:
        # Rename, do not copy, so exactly one PDF remains in the output
        # directory (the intermediate "publication.pdf" is not a deliverable).
        shutil.move(str(compiled_pdf), str(pdf))
    if gate_result.returncode or not pdf.is_file():
        return _fail(report, report["diagnostics"], 3, report_path=report_path, history_root=history_root)  # type: ignore[arg-type]
    report["pdf"] = pdf.name
    report["pdf_sha256"] = sha256(pdf)
    return compiled_pdf, pdf


def _render_pdf_pages_stage(
    *, renderer: Path, pdf: Path, output: Path, timeout: int, memory_limit_mb: int,
    report: dict[str, Any], report_path: Path, history_root: Path,
) -> int | None:
    """Render every PDF page to an image via render_pdf_pages.py.

    Returns ``None`` on success (``report["page_count"]`` is set), or a
    failure exit code (report already finalized via ``_fail``).
    """
    pages = output / "pages"
    render_command = [str(renderer), str(SCRIPT_DIR / "render_pdf_pages.py"), str(pdf), str(pages), "--manifest", str(output / "page-manifest.json")]
    try:
        render = run_limited(
            render_command, cwd=output, timeout=timeout, memory_limit_mb=memory_limit_mb,
            capture_output=True, text=True,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
        kind = "compile_timeout" if isinstance(exc, subprocess.TimeoutExpired) else "environment_error"
        return _fail(report, diagnostic_envelope([
            make_diagnostic(kind, f"page rendering failed: {exc}", code="RK_RENDER_FAILED")
        ], passed=False), 4 if isinstance(exc, subprocess.TimeoutExpired) else 5, report_path=report_path, history_root=history_root)
    report["exit_codes"].append({"command": f"{renderer} {SCRIPT_DIR / 'render_pdf_pages.py'} {pdf}", "code": render.returncode})
    if render.returncode:
        return _fail(report, diagnostic_envelope([
            make_diagnostic(
                "pdf_geometry", f"page renderer exited with status {render.returncode}",
                code="RK_RENDER_FAILED", details={"stderr": (render.stderr or "")[-4000:]},
            )
        ], passed=False), 3, report_path=report_path, history_root=history_root)
    report["page_count"] = json.loads((output / "page-manifest.json").read_text(encoding="utf-8")).get("page_count")
    return None


def _inspect_pdf_stage(
    *, renderer: Path, pdf: Path, output: Path, timeout: int, memory_limit_mb: int,
    report: dict[str, Any], report_path: Path, history_root: Path,
    release_gate: dict[str, Any] | None = None,
) -> int | None:
    """Run inspect_pdf.py's structural/geometry inspection over the built PDF.

    Returns ``None`` on success (``report["commands"]`` records the call), or
    a failure exit code (report already finalized via ``_fail``).
    """
    inspection_command = [str(renderer), str(SCRIPT_DIR / "inspect_pdf.py"), str(pdf), "--json", str(output / "pdf-inspection.json")]
    if release_gate and (release_gate.get("forbid_text") or release_gate.get("forbid_placeholders")):
        for pattern in release_gate.get("forbid_text") or []:
            inspection_command.append(f"--forbid-text={pattern}")
        if release_gate.get("forbid_placeholders"):
            inspection_command.append("--forbid-placeholders")
        inspection_command += ["--forbid-text-severity", str(release_gate.get("severity", "info"))]
    if release_gate and release_gate.get("severity") == "error":
        # Strict (release) profiles: slide box overlaps become errors.
        inspection_command.append("--release")
    try:
        inspection = run_limited(
            inspection_command, cwd=output, timeout=timeout, memory_limit_mb=memory_limit_mb,
            capture_output=True, text=True,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
        kind = "compile_timeout" if isinstance(exc, subprocess.TimeoutExpired) else "environment_error"
        return _fail(report, diagnostic_envelope([
            make_diagnostic(kind, f"PDF inspection failed: {exc}", code="RK_INSPECTION_FAILED")
        ], passed=False), 4 if isinstance(exc, subprocess.TimeoutExpired) else 5, report_path=report_path, history_root=history_root)
    report["exit_codes"].append({"command": f"{renderer} {SCRIPT_DIR / 'inspect_pdf.py'} {pdf}", "code": inspection.returncode})
    if (output / "pdf-inspection.json").is_file():
        report["pdf_inspection"] = json.loads((output / "pdf-inspection.json").read_text(encoding="utf-8"))
    if inspection.returncode:
        nested = report.get("pdf_inspection", {})
        diagnostics = nested if isinstance(nested, dict) and nested.get("diagnostics") else diagnostic_envelope([
            make_diagnostic(
                "pdf_geometry", f"PDF inspector exited with status {inspection.returncode}",
                code="RK_INSPECTION_FAILED", details={"stderr": (inspection.stderr or "")[-4000:]},
            )
        ], passed=False)
        return _fail(report, diagnostics, 5 if inspection.returncode == 5 else 3, report_path=report_path, history_root=history_root)
    report["commands"].append(f"{renderer} {SCRIPT_DIR / 'inspect_pdf.py'} {pdf}")
    return None


def _speaker_notes_stage(
    *, output: Path, pdf: Path, presentation: dict[str, Any], profile: str | None,
    report: dict[str, Any], report_path: Path, history_root: Path,
) -> int | None:
    """Write ``<slug>-notes.json`` beside the PDF from the slides class's records.

    Only slide builds write ``publication.rknotes.jsonl``; other builds skip
    this stage. With ``presentation.require_notes`` each content frame without
    a note is ``RK_NOTES_MISSING``: a warning, or an error that fails the
    build under the release and final profiles.
    """
    records = output / "publication.rknotes.jsonl"
    if not records.is_file():
        return None
    sidecar = build_sidecar(records, pdf_name=pdf.name)
    destination = sidecar_path_for(pdf)
    destination.write_text(json.dumps(sidecar, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report["speaker_notes"] = destination.name
    if not presentation.get("require_notes"):
        return None
    strict = (profile or "draft").casefold() in STRICT_PROFILES
    missing = missing_notes(sidecar)
    if not missing:
        return None
    severity = "error" if strict else "warning"
    findings = [
        make_diagnostic(
            "publication_validation",
            f"frame {frame['frame']} ({frame['title'] or 'untitled'}) has no \\speakernote",
            code="RK_NOTES_MISSING", severity=severity,
            details={"frame": frame["frame"], "pages": frame["pages"], "title": frame["title"]},
        )
        for frame in missing
    ]
    report["diagnostics"] = _merge_diagnostic_envelopes(
        report.get("diagnostics"), diagnostic_envelope(findings, passed=not strict),
    )
    if strict:
        return _fail(report, report["diagnostics"], 3, report_path=report_path, history_root=history_root)
    return None


def build(args: argparse.Namespace) -> int:
    preflight = _preflight(args)
    if isinstance(preflight, int):
        return preflight
    source_root = preflight.source_root
    output_root = preflight.output_root
    profile = preflight.profile
    timeout = preflight.timeout
    memory_limit_mb = preflight.memory_limit_mb
    authoring = preflight.authoring
    config = preflight.config
    identity = preflight.identity
    license_values = preflight.license_values
    engine = preflight.engine
    target = preflight.target
    entrypoint = preflight.entrypoint
    selection_marker = preflight.selection_marker
    font_policy = preflight.font_policy
    declared_language = preflight.declared_language
    effective_theme = preflight.effective_theme
    manuscripts = preflight.manuscripts
    used_image_slots = preflight.used_image_slots
    unresolved_used_slots = preflight.unresolved_used_slots

    stamp = time.strftime("%Y%m%d-%H%M%S")
    history_root = output_root / "history"
    # F2 bounded parallelism: two sections built concurrently can resolve the
    # same mode+stamp before either has written its history file, so a
    # build-id keyed on mode alone ("section-<stamp>") is a check-then-act
    # race under --workers > 1. Keying on the manuscript stem too makes
    # concurrent sections' candidates distinct from the start; the
    # pre-existing collision index in unique_build_id still covers the rare
    # case of the same section built twice within one second.
    build_id_mode = f"section-{Path(manuscripts[0]).stem}" if args.mode == "section" else args.mode
    build_id = unique_build_id(build_id_mode, stamp, history_root)
    output = output_root / ("combined" if args.mode == "combined" else f"section-{Path(manuscripts[0]).stem}-{stamp}")
    if args.mode == "combined":
        # Combined mode reuses one directory; drop the previous run's stale
        # artefacts so a single PDF and a single staged file set remain.
        if output.exists():
            shutil.rmtree(output)
    elif output.exists():
        output = output_root / build_id

    staged = _stage_build_directory(
        output=output, source_root=source_root, entrypoint=entrypoint,
        effective_theme=effective_theme, target=target, args=args,
        source_mode=preflight.source_mode, source_main=preflight.source_main,
        bibliography=preflight.bibliography,
    )
    if isinstance(staged, int):
        return staged
    staged_assets, cover_name = staged
    try:
        release_gate = resolve_release(config or {}, profile)
        presentation = resolve_presentation(config or {}, profile)
    except ValueError as exc:
        print(f"publication config: {exc}", file=sys.stderr)
        return 2
    write_profile_tex(output / "reportkit-profile.tex", identity)
    write_class_options_tex(output / "reportkit-class-options.tex", presentation)

    bibliography_auto_placed = False
    if preflight.source_mode == "tex":
        manuscript_text = ""
    else:
        rendered_bodies = _render_manuscript_bodies(
            source_root=source_root, output=output, manuscripts=manuscripts, target=target,
            authoring=authoring, used_image_slots=used_image_slots, timeout=timeout, memory_limit_mb=memory_limit_mb,
            bibliography=preflight.bibliography,
        )
        if isinstance(rendered_bodies, int):
            return rendered_bodies
        body_files, bibliography_auto_placed = rendered_bodies

        body = output / "body.tex"
        body.write_text("\n".join(f"\\input{{{path.stem}}}" for path in body_files) + "\n", encoding="utf-8")
        manuscript_text = "\n".join((source_root / "manuscript" / path).read_text(encoding="utf-8") for path in manuscripts)
    # Pandoc's other table form, the "simple table" (no pipes: a header row
    # followed by two or more space-separated runs of dashes), is at least
    # as common in hand-written Markdown as the pipe form and also lowers to
    # a `longtable` environment, so it must be detected too.
    simple_table_separator = re.compile(r"^[ \t]*-{2,}(?:[ \t]+-{2,})+[ \t]*$")
    uses_tables = any(
        ("|" in line and "---" in line) or simple_table_separator.match(line)
        for line in manuscript_text.splitlines()
    )
    uses_code = "```" in manuscript_text or "~~~" in manuscript_text
    if preflight.source_mode != "tex":
        write_metadata(
            output / "metadata.tex", identity=identity, combined=args.mode == "combined",
            license_values=license_values, cover_name=cover_name, uses_tables=uses_tables, uses_code=uses_code,
            font_policy=font_policy, language=declared_language,
            front_matter=resolve_front_matter(preflight.config, preflight.profile),
        )
        links_file = source_root / "links.yaml"
        if links_file.is_file():
            try:
                render_links_tex(links_file, output / "links.tex")
            except (OSError, ValueError) as exc:
                print(f"link registry: {exc}", file=sys.stderr)
                return 2
    tex = output / "publication.tex"
    log = output / "publication.log"
    validation_config = resolve_validation(config, profile)
    figure_count = sum(len(re.findall(r"REPORTKIT-VISUAL:fig:[a-z0-9]+(?:-[a-z0-9]+)*", text)) for text in ((source_root / "manuscript" / path).read_text(encoding="utf-8") for path in manuscripts))
    image_report_items = []
    for slug, slot in sorted(used_image_slots.items()):
        asset_state = image_state(slot, source_root)
        source_file = image_field(slot, "manuscript_file", None)
        source_line = image_field(slot, "manuscript_line", None)
        unresolved_reason = image_field(slot, "unresolved_reason", None)
        image_report_items.append({
            "slug": slug,
            "declaration_path": "image-slots.yaml",
            "asset_state": asset_state,
            "replacement_path": image_field(slot, "path", ""),
            "source_location": {"file": source_file, "line": source_line},
            "purpose": image_field(slot, "purpose", ""),
            "caption": image_field(slot, "caption", ""),
            "alt": image_field(slot, "alt", ""),
            "aspect_ratio": image_field(slot, "aspect_ratio", ""),
            "source": image_field(slot, "source", ""),
            "creator": image_field(slot, "creator", ""),
            "license": image_field(slot, "license", ""),
            "attribution": image_field(slot, "attribution", ""),
            "restrictions": image_field(slot, "restrictions", ""),
            "unresolved": bool(unresolved_reason),
            "unresolved_reason": unresolved_reason,
        })
    unresolved_image_report_items = [
        {
            "slug": image_field(slot, "slug", ""),
            "asset_state": image_state(slot, source_root),
            "replacement_path": image_field(slot, "path", ""),
            "source_location": {
                "file": image_field(slot, "manuscript_file", None),
                "line": image_field(slot, "manuscript_line", None),
            },
            "reason": image_field(slot, "unresolved_reason", ""),
        }
    for slot in unresolved_used_slots
    ]
    table_count = len(re.findall(r"(?m)^\s*\|.*\n\s*\|?\s*:?-{3,}", manuscript_text))
    if preflight.source_mode == "tex":
        report_inputs = [{
            "path": str(preflight.source_main.relative_to(source_root)),
            "sha256": sha256(preflight.source_main),
        }] if preflight.source_main is not None else []
    else:
        report_inputs = [
            {"path": str(path), "sha256": sha256(source_root / "manuscript" / path)}
            for path in manuscripts
        ]
    image_manifest = source_root / "image-slots.yaml"
    if used_image_slots and image_manifest.is_file():
        report_inputs.append({"path": image_manifest.name, "sha256": sha256(image_manifest)})
    matches_intent, _ = (
        compare_intent(
            {**target.as_dict(), "source_mode": preflight.target_state.source_mode}, preflight.target_state,
        ) if preflight.target_state is not None else (None, [])
    )
    report = {
        "schema_version": BUILD_REPORT_SCHEMA_VERSION,
        "build_id": build_id,
        "mode": args.mode,
        "profile": profile or "draft",
        "version": identity["version"],
        "commit": engine_commit(),
        "status": "running",
        "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "inputs": report_inputs,
        "templates": [{"path": str(path.relative_to(REPO_ROOT)), "sha256": sha256(path)} for path in (template_files() + [entrypoint, LICENSE_FILE])],
        "assets": staged_assets,
        "tool_versions": {"python": sys.version.split()[0], "pandoc": version_line("pandoc") or "not found", "tex": version_line(engine) or "not found"},
        "toolchain": toolchain_context(REPO_ROOT),
        # Phase A5: the resolved build target, so a build report is self-
        # describing about which renderer/theme/template/writer actually
        # produced it (requested vs. canonical theme distinguishes an alias
        # like "technical" from what actually rendered).
        # Agent reasoning loop spec §4.2/§4.8: where the target was declared
        # and whether it matches .reportkit/intent.json (null until recorded).
        "selection": {
            **target.as_dict(),
            "declared_by": preflight.target_state.declared_by if preflight.target_state else None,
            "source_mode": preflight.target_state.source_mode if preflight.target_state else None,
            "matches_intent": matches_intent,
        },
        "effective_theme": effective_theme.as_dict(),
        # Agent-contract spec section 13: how the declared language resolved
        # (null when publication.yaml declares none and en-US applies).
        "language": resolve_language(declared_language, target.requested_theme).as_dict() if declared_language else None,
        "font_policy": font_policy,
        "commands": [], "exit_codes": [],
        "diagnostics": diagnostic_envelope(getattr(args, "gate_diagnostics", []), passed=True),
        "figures": figure_count,
        "images": image_report_items,
        "unresolved_image_count": len(unresolved_image_report_items),
        "unresolved_image_slots": unresolved_image_report_items,
        "tables": table_count, "pdf_sha256": None,
        "bibliography": None if preflight.bibliography is None else {
            "file": preflight.bibliography.file, "style": preflight.bibliography.style,
            "entries_cited": 0, "bibtex_exit": None, "auto_placed": bibliography_auto_placed, "diagnostics": [],
        },
    }
    report_path = output / "build-report.json"
    # Targets whose Markdown path is "fragments" use the generic paged
    # entrypoint (their opening and role structure live in the direct-TeX
    # witness), so the role brief cannot apply to the staged Markdown output.
    markdown_support = (
        PUBLICATION_TYPES.get(target.publication_type, {}).get("source_modes", {}).get("markdown")
    )
    if preflight.source_mode == "markdown" and markdown_support != "fragments" and preflight.target_state is not None:
        brief = find_brief(source_root, preflight.target_state)
        if brief is not None and tex.is_file():
            composition = audit_source(tex, brief, preflight.target_state)
            composition_diagnostics = composition.get("diagnostics", [])
            if isinstance(composition_diagnostics, list):
                report["diagnostics"] = _merge_diagnostic_envelopes(
                    report["diagnostics"], composition_diagnostics,
                )
                collected = getattr(args, "gate_diagnostics", None)
                if isinstance(collected, list):
                    collected.extend(item for item in composition_diagnostics if item not in collected)
                for item in composition_diagnostics:
                    prefix = "publication composition" if item.get("severity") == "error" else "publication composition warning"
                    print(f"{prefix}: [{item['code']}] {item['message']}", file=sys.stderr)
                blocking_composition = [
                    item for item in composition_diagnostics
                    if isinstance(item, dict) and item.get("severity") == "error"
                ]
                if blocking_composition:
                    return _fail(
                        report, composition, 3, report_path=report_path, history_root=history_root,
                    )
    templates_root = REPO_ROOT / "latex_templates"
    # Keep the TeX search path explicit: the staged output plus the known
    # class/theme/publication roots are the complete ReportKit input surface.
    # Direct-TeX sources may reference project-owned fragments; include the
    # main source directory and consumer root alongside the staged build and
    # pinned ReportKit templates.
    source_directories = [output]
    if preflight.source_main is not None:
        source_directories.append(preflight.source_main.parent)
    if source_root not in source_directories:
        source_directories.append(source_root)
    source_directories.extend((templates_root, templates_root / "themes", templates_root / "publication_types"))
    texinputs = ":".join(str(path) for path in source_directories) + ":"

    tex_failure = _compile_tex_passes(
        engine=engine, tex=tex, log=log, output=output, texinputs=texinputs, timeout=timeout, memory_limit_mb=memory_limit_mb,
        selection_marker=selection_marker, report=report, report_path=report_path, history_root=history_root,
        bibliography=preflight.bibliography,
    )
    if tex_failure is not None:
        return tex_failure

    gate_outcome = _run_log_gate(
        log=log, output=output, source_root=source_root, validation_config=validation_config, identity=identity,
        args=args, timeout=timeout, memory_limit_mb=memory_limit_mb,
        report=report, report_path=report_path, history_root=history_root,
    )
    if isinstance(gate_outcome, int):
        return gate_outcome
    _compiled_pdf, pdf = gate_outcome

    renderer = Path(os.environ["REPORTKIT_PDF_PYTHON"]).expanduser() if os.environ.get("REPORTKIT_PDF_PYTHON") else output_root / ".venv" / "bin" / "python"
    if not renderer.is_absolute():
        renderer = (Path.cwd() / renderer).absolute()
    if not renderer.is_file():
        renderer = Path(sys.executable)

    render_failure = _render_pdf_pages_stage(
        renderer=renderer, pdf=pdf, output=output, timeout=timeout, memory_limit_mb=memory_limit_mb,
        report=report, report_path=report_path, history_root=history_root,
    )
    if render_failure is not None:
        return render_failure

    inspect_failure = _inspect_pdf_stage(
        renderer=renderer, pdf=pdf, output=output, timeout=timeout, memory_limit_mb=memory_limit_mb,
        report=report, report_path=report_path, history_root=history_root, release_gate=release_gate,
    )
    if inspect_failure is not None:
        return inspect_failure

    notes_failure = _speaker_notes_stage(
        output=output, pdf=pdf, presentation=presentation, profile=profile,
        report=report, report_path=report_path, history_root=history_root,
    )
    if notes_failure is not None:
        return notes_failure

    report["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    # Both stages above already returned a failure code on a nonzero
    # renderer/inspector exit, so reaching here means both succeeded.
    report["status"] = "passed"
    write_report(report, output / "build-report.json", history_root)
    if report["status"] == "passed":
        write_lock(source_root / "reportkit.lock", engine=engine, tool_versions=report["tool_versions"], toolchain=report["toolchain"])
    return 0 if report["status"] == "passed" else 3


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("section", "combined", "sections"), required=True)
    parser.add_argument("--section")
    parser.add_argument("--workers", type=int, default=1, help="bounded parallel section builds in --mode sections (F2)")
    parser.add_argument("--source-root", help=f"consumer publication project (default: {DEFAULT_SOURCE_ROOT})")
    parser.add_argument("--output-root", help="where build artefacts go (default: <source-root>/build)")
    parser.add_argument("--profile", default=os.environ.get("REPORTKIT_PROFILE"), help="publication config profile")
    parser.add_argument("--engine", default=os.environ.get("REPORTKIT_TEX_ENGINE"), help="TeX engine (default: publication config or pdflatex)")
    parser.add_argument("--version", default=os.environ.get("REPORTKIT_VERSION"), help=f"overrides version in {CONFIG_NAME}")
    parser.add_argument("--title", default=os.environ.get("REPORTKIT_TITLE"), help=f"overrides title in {CONFIG_NAME}")
    parser.add_argument("--author", default=os.environ.get("REPORTKIT_AUTHOR"), help=f"overrides author in {CONFIG_NAME}")
    parser.add_argument("--cover", help="reserved for a future cover-PDF prepend")
    parser.add_argument("--compile-timeout-seconds", type=int, default=os.environ.get("REPORTKIT_COMPILE_TIMEOUT_SECONDS", "120"))
    parser.add_argument("--memory-limit-mb", type=int, default=os.environ.get("REPORTKIT_MEMORY_LIMIT_MB", "2048"))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.workers < 1:
        print("--workers must be at least 1", file=sys.stderr)
        return 2

    _, initial_output_root = resolve_roots(args)
    prior_reports = {
        path.resolve(): (path.stat().st_mtime_ns, path.stat().st_size)
        for path in initial_output_root.glob("**/build-report.json")
        if path.is_file()
    }

    def execute() -> int:
        if args.mode == "sections":
            root, _ = resolve_roots(args)
            result = validate_publication(root)
            if not result.ok:
                for error in result.errors:
                    print(error, file=sys.stderr)
                return 3
            pending = [entry for entry in order_entries(root) if not entry.startswith("00-")]
            section_args_list = []
            for entry in pending:
                section_args = argparse.Namespace(**vars(args))
                section_args.mode, section_args.section = "section", entry
                section_args_list.append(section_args)
            if args.workers == 1 or len(pending) <= 1:
                codes = [build(section_args) for section_args in section_args_list]
            else:
                # F2: each section's build() call is dominated by external
                # subprocess time (pandoc, TeX compiled twice, the PDF
                # renderer, the PDF inspector), which releases the GIL while
                # it waits -- threads, not processes, already parallelise
                # the real bottleneck without paying an extra interpreter
                # import per section. Bounded by --workers, and capped at
                # len(pending) so an oversized --workers never spins up
                # idle threads. ThreadPoolExecutor.map preserves input
                # order in its results regardless of completion order, so
                # the aggregate below stays deterministic under concurrency.
                with ThreadPoolExecutor(max_workers=min(args.workers, len(pending))) as pool:
                    codes = list(pool.map(build, section_args_list))
            # Deterministic aggregate reporting (F2): the summary below
            # lists sections in manuscript order and ORs their exit codes,
            # so both the printed report and the aggregate exit code are the
            # same on every run regardless of which worker finished first.
            failure = 0
            for entry, code in zip(pending, codes):
                failure = failure or code
                print(f"REPORTKIT-SECTION {entry}: exit {code}")
            return failure
        return build(args)

    # Keep structured target and composition findings in both the manifest and
    # the JSON facade, including non-blocking warnings on successful builds.
    args.gate_diagnostics = []
    if not args.json:
        return execute()
    stdout, stderr = io.StringIO(), io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        try:
            code = execute()
        except Exception as exc:  # structured last-resort boundary for the script facade
            code = 70
            print(str(exc), file=sys.stderr)
    _, output_root = resolve_roots(args)
    candidates = [output_root / "combined" / "build-report.json"]
    candidates.extend(sorted(output_root.glob("section-*/build-report.json"), reverse=True))
    report_path = next((
        path for path in candidates
        if path.is_file()
        and prior_reports.get(path.resolve()) != (path.stat().st_mtime_ns, path.stat().st_size)
    ), None)
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path else None
    nested = report.get("diagnostics", {}) if isinstance(report, dict) else {}
    diagnostics = _diagnostic_records(nested)
    diagnostics = _diagnostic_records(_merge_diagnostic_envelopes(
        {"diagnostics": diagnostics, "passed": code == 0}, args.gate_diagnostics,
    ))
    message = stderr.getvalue().strip() or stdout.getvalue().strip()
    # Non-blocking findings (for example an implicit-target warning) must not
    # mask the failure itself: synthesize one unless an error is already present.
    if code and not any(item.get("severity") == "error" for item in diagnostics):
        kind = {2: "configuration_error", 3: "publication_validation", 4: "compile_failure", 5: "environment_error"}.get(code, "internal_error")
        diagnostics = [make_diagnostic(kind, message or "publication build failed", code={
            2: "RK_BUILD_CONFIG", 3: "RK_BUILD_VALIDATION", 4: "RK_BUILD_COMPILE", 5: "RK_BUILD_ENVIRONMENT",
        }.get(code, "RK_BUILD_INTERNAL")), *diagnostics]
    payload = diagnostic_envelope(
        diagnostics, passed=code == 0, exit_code=code, report=report,
        report_path=str(report_path) if report_path else None,
    )
    print(json.dumps(payload, indent=2, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
