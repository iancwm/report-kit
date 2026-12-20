#!/usr/bin/env python3
"""Render a PDF (or selected pages) into a fresh page directory and contact-sheet index."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import html
import json
from pathlib import Path
import os
import shutil
import sys
import tempfile
from typing import Any

try:
    from _bootstrap import ensure_reportkit_importable
except ImportError:  # imported as publication_pipeline.scripts.render_pdf_pages
    from ._bootstrap import ensure_reportkit_importable

ensure_reportkit_importable()

REPO_ROOT = Path(__file__).resolve().parents[2]

from reportkit.toolchain import toolchain_context  # noqa: E402
from reportkit.diagnostics import diagnostic_envelope, make_diagnostic  # noqa: E402

try:
    import pymupdf as fitz
except ImportError:  # PyMuPDF < 1.26
    try:
        import fitz  # type: ignore
    except ImportError:
        fitz = None  # type: ignore[assignment]

EXIT_OK = 0
EXIT_CONFIG = 2
EXIT_VALIDATION = 3
EXIT_ENVIRONMENT = 5


def parse_page_selection(spec: str, page_count: int) -> list[int]:
    """Return sorted, unique 1-based pages from a comma/range selection."""
    if page_count < 1:
        raise ValueError("PDF contains no pages")
    pages: set[int] = set()
    for raw_token in spec.split(","):
        token = raw_token.strip()
        if not token:
            raise ValueError(f"invalid page selection: {spec!r}")
        if "-" in token:
            start_text, separator, end_text = token.partition("-")
            if not separator or not start_text or not end_text:
                raise ValueError(f"invalid page range: {token!r}")
            try:
                start, end = int(start_text), int(end_text)
            except ValueError:
                raise ValueError(f"invalid page range: {token!r}") from None
            if start < 1 or end < start or end > page_count:
                raise ValueError(f"invalid page range: {token!r}")
            pages.update(range(start, end + 1))
        else:
            try:
                page = int(token)
            except ValueError:
                raise ValueError(f"invalid page number: {token!r}") from None
            if page < 1 or page > page_count:
                raise ValueError(f"page {page} exceeds page count {page_count}")
            pages.add(page)
    return sorted(pages)


def _replace_output(temp_dir: Path, out_dir: Path) -> None:
    """Install a completed render while retaining the old output on failure."""
    backup: Path | None = None
    try:
        if out_dir.exists() or out_dir.is_symlink():
            backup = Path(tempfile.mkdtemp(prefix=f".{out_dir.name}.old-", dir=out_dir.parent))
            backup.rmdir()
            os.replace(out_dir, backup)
        os.replace(temp_dir, out_dir)
    except BaseException:
        if backup is not None and not out_dir.exists() and not out_dir.is_symlink():
            os.replace(backup, out_dir)
        raise
    else:
        if backup is not None:
            if backup.is_dir() and not backup.is_symlink():
                shutil.rmtree(backup)
            else:
                backup.unlink(missing_ok=True)


CONTACT_SHEET_COLUMNS = 4
CONTACT_SHEET_GUTTER = 12.0  # pt, at full size


def _contact_sheet(doc: Any, selected: list[int], destination: Path, *, dpi: int, scale: float) -> None:
    """Tile the selected pages on one sheet rendered at ``scale`` of ``dpi``.

    The sheet is an aid for the "read it at 50% zoom" check, not a recorded
    visual review.
    """
    first = doc[selected[0] - 1].rect
    columns = min(CONTACT_SHEET_COLUMNS, len(selected))
    rows = -(-len(selected) // columns)
    gutter = CONTACT_SHEET_GUTTER
    sheet = fitz.open()
    page = sheet.new_page(width=columns * first.width + (columns + 1) * gutter,
                          height=rows * first.height + (rows + 1) * gutter)
    page.draw_rect(page.rect, color=None, fill=(0.93, 0.93, 0.93))
    for index, number in enumerate(selected):
        row, column = divmod(index, columns)
        x0 = gutter + column * (first.width + gutter)
        y0 = gutter + row * (first.height + gutter)
        tile = fitz.Rect(x0, y0, x0 + first.width, y0 + first.height)
        page.show_pdf_page(tile, doc, number - 1)
        page.draw_rect(tile, color=(0.6, 0.6, 0.6), width=0.5)
    zoom = dpi * scale / 72.0
    page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False).save(destination)
    sheet.close()


def render(
    pdf: Path, out_dir: Path, *, dpi: int = 150, pages: str | None = None,
    contact_sheet: bool = False, scale: float = 0.5,
) -> dict:
    """Render selected PDF pages into ``out_dir`` and return its JSON manifest.

    With ``contact_sheet`` the selected pages are also tiled on
    ``contact-sheet.png`` at ``scale`` of the page resolution.
    """
    if fitz is None:
        raise ModuleNotFoundError("PyMuPDF is not installed")
    if dpi <= 0:
        raise ValueError("--dpi must be positive")
    if not 0 < scale <= 1:
        raise ValueError("--scale must be greater than 0 and at most 1")
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix=f".{out_dir.name}.", dir=out_dir.parent))
    try:
        doc = fitz.open(pdf)
        try:
            total_pages = doc.page_count
            if total_pages < 1:
                raise RuntimeError("PDF contains no pages")
            selected = (
                parse_page_selection(pages, total_pages)
                if pages is not None
                else list(range(1, total_pages + 1))
            )
            files: list[str] = []
            matrix = fitz.Matrix(dpi / 72.0, dpi / 72.0)
            for number in selected:
                filename = f"page-{number:02d}.png"
                doc[number - 1].get_pixmap(matrix=matrix, alpha=False).save(temp_dir / filename)
                files.append(filename)
            if contact_sheet:
                _contact_sheet(doc, selected, temp_dir / "contact-sheet.png", dpi=dpi, scale=scale)
        finally:
            doc.close()
        links = "\n".join(
            f'<li><a href="{html.escape(name)}"><img src="{html.escape(name)}" alt="Page {number}"></a></li>'
            for number, name in zip(selected, files)
        )
        (temp_dir / "index.html").write_text(
            '<!doctype html><meta charset="utf-8"><title>ReportKit pages</title>'
            '<style>body{font:14px system-ui;margin:2rem}ol{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem;padding:0}li{border:1px solid #ddd;padding:.5rem}img{max-width:100%}</style>'
            f"<h1>Pages ({len(files)} of {total_pages})</h1><ol>{links}</ol>\n",
            encoding="utf-8",
        )
        manifest = {
            "page_count": total_pages,
            "rendered_pages": selected,
            "dpi": dpi,
            "pdf": pdf.name,
            "files": files,
            "index": "index.html",
            "rendered_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "toolchain_fingerprint": toolchain_context(REPO_ROOT)["fingerprint"],
        }
        if contact_sheet:
            manifest["contact_sheet"] = "contact-sheet.png"
            manifest["contact_sheet_scale"] = scale
        (temp_dir / "pages.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        _replace_output(temp_dir, out_dir)
    except BaseException:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--dpi", type=int, default=150)
    parser.add_argument("--pages", help="page selection, e.g. '1,3,5-7' (default: every page)")
    parser.add_argument("--contact-sheet", action="store_true", help="also tile the pages on contact-sheet.png")
    parser.add_argument("--scale", type=float, default=0.5, help="contact-sheet scale relative to --dpi (default 0.5)")
    parser.add_argument("--manifest", type=Path, help="also write the manifest to this path")
    parser.add_argument("--json", dest="json_path", type=Path, help="write a diagnostic envelope to this path")
    args = parser.parse_args()

    def write_json(result: dict) -> None:
        if args.json_path:
            args.json_path.parent.mkdir(parents=True, exist_ok=True)
            args.json_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    if not args.pdf.is_file():
        message = f"missing PDF: {args.pdf}"
        write_json(diagnostic_envelope([make_diagnostic("configuration_error", message, code="RK_RENDER_PDF_MISSING")], passed=False))
        print(message, file=sys.stderr)
        return EXIT_CONFIG

    try:
        manifest = render(args.pdf, args.out_dir, dpi=args.dpi, pages=args.pages, contact_sheet=args.contact_sheet, scale=args.scale)
    except ModuleNotFoundError as exc:
        message = f"PDF rendering requires PyMuPDF: {exc}"
        write_json(diagnostic_envelope([make_diagnostic("environment_error", message, code="RK_PYMUPDF_MISSING")], passed=False))
        print(f"render_pdf_pages.py: {message}", file=sys.stderr)
        return EXIT_ENVIRONMENT
    except ValueError as exc:
        payload = diagnostic_envelope([make_diagnostic("configuration_error", str(exc), code="RK_RENDER_PAGES_INVALID")], passed=False)
        write_json(payload)
        print(f"render_pdf_pages.py: {exc}", file=sys.stderr)
        return EXIT_CONFIG
    except Exception as exc:
        payload = diagnostic_envelope([make_diagnostic("pdf_geometry", str(exc), code="RK_RENDER_FAILED")], passed=False)
        write_json(payload)
        print(f"render_pdf_pages.py: {exc}", file=sys.stderr)
        return EXIT_VALIDATION

    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_json(diagnostic_envelope([], passed=True, out_dir=str(args.out_dir), **manifest))
    print(f"PASS: rendered {len(manifest['files'])} of {manifest['page_count']} page(s) to {args.out_dir} (dpi={args.dpi})")
    if args.contact_sheet:
        print(f"contact sheet: {args.out_dir / 'contact-sheet.png'} (scale {args.scale:g}); an aid, not a recorded visual review")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
