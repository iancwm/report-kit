"""Speaker-notes sidecar: fold the slides class's per-page records into frames.

``reportkit-presentation.sty`` writes one JSON line per shipped page to
``<jobname>.rknotes.jsonl`` (frame number, title, role, surface role and the
frame's ``\\speakernote`` fields). Overlay pages of one frame repeat the same
record; this module folds them into one entry per frame, turns the TeX
strings into plain text, writes ``<slug>-notes.json`` beside the PDF, lists
content frames that have no note, and renders the sidecar as Markdown.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any

NOTE_FIELDS = ("text", "answer", "failure", "command", "handout")
SIDECAR_SCHEMA = "reportkit.speaker-notes/v1"
_ESCAPED = re.compile(r"\\([&%$#_{}])")
_COMMAND = re.compile(r"\\[A-Za-z@]+\*?\s*")


_PLACEHOLDER = 0xF0000  # Supplementary Private Use Area-A; ASCII maps into it.


def tex_to_text(value: str) -> str:
    """Plain text from a stringified TeX fragment (commands dropped, groups kept)."""
    # Escaped characters become private-use placeholders, so the command and
    # brace stripping below cannot touch them (``\\{a,b\\}`` stays ``{a,b}``).
    text = _ESCAPED.sub(lambda match: chr(_PLACEHOLDER + ord(match.group(1))), value)
    text = text.replace("\\\\", " ").replace("~", " ")
    text = _COMMAND.sub("", text)
    text = text.replace("{", "").replace("}", "")
    text = "".join(chr(ord(char) - _PLACEHOLDER) if _PLACEHOLDER <= ord(char) < _PLACEHOLDER + 128 else char
                   for char in text)
    return " ".join(text.split())


def fold_records(lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One entry per frame, in frame order, with the pages it spans."""
    frames: dict[int, dict[str, Any]] = {}
    for record in lines:
        number = int(record["frame"])
        entry = frames.get(number)
        if entry is None:
            entry = frames[number] = {
                "frame": number,
                "pages": [],
                "title": tex_to_text(str(record.get("title") or "")),
                "role": str(record.get("role") or "") or None,
                "surface": str(record.get("surface") or "content"),
                "note": None,
            }
        entry["pages"].append(int(record["page"]))
        note = record.get("note")
        if note and entry["note"] is None:
            entry["note"] = {key: tex_to_text(str(note[key])) for key in NOTE_FIELDS if note.get(key)}
    return [frames[number] for number in sorted(frames)]


def read_records(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_sidecar(records_path: Path, *, pdf_name: str) -> dict[str, Any]:
    frames = fold_records(read_records(records_path))
    return {"schema": SIDECAR_SCHEMA, "pdf": pdf_name, "frames": frames}


def missing_notes(sidecar: dict[str, Any]) -> list[dict[str, Any]]:
    """Content frames with no note (title, divider, closing and similar are exempt)."""
    return [frame for frame in sidecar.get("frames", []) if frame.get("surface") == "content" and not frame.get("note")]


def sidecar_path_for(pdf: Path) -> Path:
    return pdf.with_name(f"{pdf.stem}-notes.json")


def notes_markdown(sidecar: dict[str, Any]) -> str:
    """Presenter notes as Markdown: one section per frame."""
    labels = {"answer": "Answer", "failure": "Watch for", "command": "Run", "handout": "Handout"}
    lines = [f"# Speaker notes: {sidecar.get('pdf', '')}", ""]
    for frame in sidecar.get("frames", []):
        pages = frame.get("pages") or []
        span = f"page {pages[0]}" if len(pages) == 1 else f"pages {pages[0]}–{pages[-1]}" if pages else ""
        title = frame.get("title") or "(untitled)"
        role = f" · {frame['role']}" if frame.get("role") else ""
        lines.append(f"## Frame {frame['frame']}: {title}")
        lines.append("")
        lines.append(f"_{span}{role}_")
        lines.append("")
        note = frame.get("note")
        if not note:
            lines.append("_No note._" if frame.get("surface") == "content" else "_No note (not a content frame)._")
            lines.append("")
            continue
        if note.get("text"):
            lines.append(note["text"])
            lines.append("")
        for key, label in labels.items():
            if note.get(key):
                value = f"`{note[key]}`" if key == "command" else note[key]
                lines.append(f"- **{label}:** {value}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
