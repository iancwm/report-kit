"""Render-QA lints for presentation PDFs (``reportkit inspect``).

The checks read the built PDF with PyMuPDF and the build log's
``REPORTKIT-PRESENTATION-*`` records. The theme logs its geometry and
thresholds at the start of the document (``REPORTKIT-PRESENTATION-LINT``).
Each page logs its surface role (``REPORTKIT-PRESENTATION-PAGE``), and each
takeaway or prompt bar logs its extent (``REPORTKIT-PRESENTATION-BAR``).

=========================  ==========================================  ========
Code                       Check                                       Severity
=========================  ==========================================  ========
``RK_SLIDE_SPARSE``        content page whose lowest content ends      warning
                           above the sparse line with no bar, or with
                           fewer words than the threshold and no visual
``RK_SLIDE_BOX_OVERLAP``   two boxes that cross without one            warning
                           containing the other, or a word crossing a  (error
                           box edge                                    on
                                                                       release)
``RK_SLIDE_TEXT_OUTSIDE``  text past the side margins, or text that    error
                           starts in the body with its baseline below
                           the body bottom (text below it is footer)
``RK_SLIDE_DUPLICATE_TEXT``  a sentence of 4+ words repeated on a page  info
``RK_SLIDE_SMALL_TEXT``    body text below the theme's minimum size    warning
``RK_SLIDE_UNREADABLE_TEXT``  body text below the theme's hard floor   error
                           (usually a scaled-down slide body); text
                           inside an imported figure only warns
``RK_SLIDE_LOW_CONTRAST``  text whose fill is too close to the colour  warning
                           behind it (4.5:1, or 3:1 from 14 pt); text  (error
                           inside an imported figure is skipped        on
                                                                       release)
=========================  ==========================================  ========

The module needs only a PyMuPDF document; it does not import PyMuPDF itself.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
import re
import sys
from typing import Any, Iterable

from .diagnostics import make_diagnostic

MM = 72.0 / 25.4
TOLERANCE = 0.5  # pt: PDF coordinates carry rounding from TeX's sp grid.
# Large type overshoots its box by a fraction of a millimetre (side
# bearings), so the margin check allows 1 mm.
MARGIN_TOLERANCE = 1.0 * MM
# Ink heights as a share of the type size. A word rectangle from the PDF spans
# the font's full ascent and descent, which is taller than any letter.
CAP_HEIGHT = 0.72
DESCENDER_DEPTH = 0.22
FULL_HEIGHT = 0.88  # CJK and other full-body glyphs
SYMBOL_HEIGHT = 0.50  # operators and dashes, which stop well below the capitals
_SYMBOLS = frozenset("×÷+−=<>~·•–—-←→*")
_DESCENDERS = frozenset("gjpqyQJ,;()[]{}|/\\_$@§¶ß")
# WCAG 2.2 SC 1.4.3 asks for 3:1 instead of 4.5:1 on large text.
LARGE_TEXT = 14.0
LARGE_TEXT_CONTRAST = 3.0
CONTRAST_DPI = 100
_LINT_RECORD = re.compile(r"REPORTKIT-PRESENTATION-LINT=(?P<body>.*)")
_PAGE_RECORD = re.compile(r"REPORTKIT-PRESENTATION-PAGE=page (?P<page>\d+); surface (?P<surface>[A-Za-z-]+)")
_BAR_RECORD = re.compile(r"REPORTKIT-PRESENTATION-BAR=page (?P<page>\d+);\s*top (?P<top>[\d.]+)mm")
_DIMEN = re.compile(r"(?P<value>-?[\d.]+)pt")
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|\n")
_WORD = re.compile(r"[\w'’-]+")


@dataclass
class LintConfig:
    """Theme geometry and thresholds, in PDF points unless noted."""

    margin_left: float = 8 * MM
    margin_right: float = 8 * MM
    body_bottom: float = 82 * MM
    sparse_bottom: float = 55 * MM
    sparse_words: int = 30
    min_text: float = 8.0
    unreadable_text: float = 6.0
    min_contrast: float = 4.5
    surfaces: dict[int, str] = field(default_factory=dict)
    bars: dict[int, float] = field(default_factory=dict)
    from_log: bool = False


def _tex_pt(value: str) -> float:
    """Convert a TeX ``pt`` (1/72.27 in) to a PDF point (1/72 in)."""
    return float(value) * 72.0 / 72.27


def _unwrap_log(text: str, width: int = 79) -> str:
    """Rejoin ``REPORTKIT-PRESENTATION-`` records that TeX wrapped at
    ``max_print_line`` (79 columns by default)."""
    lines = text.splitlines()
    joined: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if line.startswith("REPORTKIT-PRESENTATION-"):
            while len(lines[index]) >= width and index + 1 < len(lines):
                index += 1
                line += lines[index]
        joined.append(line)
        index += 1
    return "\n".join(joined)


def read_lint_config(log_text: str | None) -> LintConfig:
    """Parse the presentation lint records from a build log."""
    config = LintConfig()
    if not log_text:
        return config
    text = _unwrap_log(log_text)
    for match in _LINT_RECORD.finditer(text):
        config.from_log = True
        for part in match.group("body").split(";"):
            key, _, value = part.strip().partition(" ")
            value = value.strip()
            dimen = _DIMEN.search(value)
            if key in {"margin-left", "margin-right", "body-bottom", "sparse-bottom", "min-text", "unreadable-text"} and dimen:
                setattr(config, key.replace("-", "_"), _tex_pt(dimen.group("value")))
            elif key == "sparse-words" and value.isdigit():
                config.sparse_words = int(value)
            elif key == "min-contrast" and re.fullmatch(r"\d+(?:\.\d+)?", value):
                config.min_contrast = float(value)
    for match in _PAGE_RECORD.finditer(text):
        config.surfaces[int(match.group("page"))] = match.group("surface")
    for match in _BAR_RECORD.finditer(text):
        config.bars[int(match.group("page"))] = float(match.group("top")) * MM
    return config


def _spans(page: Any) -> list[dict[str, Any]]:
    """Text spans with ``text`` rebuilt from their characters and an
    ``ink`` x-range from the first to the last letter or digit.

    microtype hangs punctuation (a closing full stop, quotes, hyphens) into
    the margin on purpose; the margin check measures ``ink`` instead.
    """
    spans = []
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                chars = span.get("chars", [])
                text = "".join(char["c"] for char in chars)
                if not text.strip():
                    continue
                core = [char for char in chars if char["c"].isalnum()] or chars
                span = dict(span, text=text, ink=(core[0]["bbox"][0], core[-1]["bbox"][2]))
                spans.append(span)
    return spans


def _figure_text_origins(page: Any) -> set[tuple[float, float]]:
    """Origins of the spans drawn by imported PDF figures (logos, charts,
    screenshots) rather than typeset on the slide.

    ``get_fonts`` names the form XObject that refers to each font. Font
    names carry their subset tag here, so a figure set in the deck's own
    typeface is still told apart from the slide.
    """
    direct, imported = set(), set()
    for font in page.get_fonts(full=True):
        (imported if font[-1] else direct).add(font[3])
    if not imported - direct:
        return set()
    tools = sys.modules[type(page).__module__].TOOLS
    before = tools.set_subset_fontnames()
    tools.set_subset_fontnames(True)
    try:
        blocks = page.get_text("rawdict")["blocks"]
    finally:
        tools.set_subset_fontnames(before)
    # MuPDF may cut long font names, so compare by prefix.
    return {
        tuple(span["origin"])
        for block in blocks for line in block.get("lines", []) for span in line["spans"]
        if any(name.startswith(span["font"]) for name in imported - direct)
        and not any(name.startswith(span["font"]) for name in direct)
    }


def _visible_drawings(page: Any) -> list[dict[str, Any]]:
    """Drawings whose box is not cut by a clip path.

    Chart hatching and pattern tiles are drawn larger than their clip;
    their bounding box is not what the reader sees, so they are dropped.
    """
    clips: dict[int, Any] = {}
    visible = []
    for drawing in page.get_drawings(extended=True):
        level = int(drawing.get("level") or 0)
        for deeper in [key for key in clips if key >= level]:
            del clips[deeper]
        if drawing["type"] == "clip":
            clips[level] = drawing.get("scissor")
            continue
        if drawing["type"] == "group" or "rect" not in drawing:
            continue
        rect = drawing["rect"]
        if all(scissor is None or _contains(scissor, rect) for scissor in clips.values()):
            visible.append(drawing)
    return visible


def _boxes(page: Any) -> list[Any]:
    """Closed rectangles and rounded boxes at least 3 mm on each side.

    Open paths (arrows, connectors, rules) are skipped: their bounding box
    is not a box on the slide. The page background is skipped too.
    """
    area = page.rect.width * page.rect.height
    boxes = []
    for drawing in _visible_drawings(page):
        rect = drawing["rect"]
        if rect.width < 3 * MM or rect.height < 3 * MM or rect.width * rect.height > 0.9 * area:
            continue
        kinds = [item[0] for item in drawing["items"]]
        closed = bool(drawing.get("closePath")) or all(kind in {"re", "qu"} for kind in kinds)
        if not closed and not (len(kinds) >= 4 and _path_closes(drawing["items"])):
            continue
        boxes.append(rect)
    return boxes


def _path_closes(items: list[Any]) -> bool:
    first = items[0][1]
    last = items[-1][-1]
    try:
        return abs(first.x - last.x) < TOLERANCE and abs(first.y - last.y) < TOLERANCE
    except AttributeError:
        return False


def _contains(outer: Any, inner: Any) -> bool:
    return (outer.x0 - TOLERANCE <= inner.x0 and outer.y0 - TOLERANCE <= inner.y0
            and inner.x1 <= outer.x1 + TOLERANCE and inner.y1 <= outer.y1 + TOLERANCE)


def _crosses(a: Any, b: Any) -> bool:
    width = min(a.x1, b.x1) - max(a.x0, b.x0)
    height = min(a.y1, b.y1) - max(a.y0, b.y0)
    return width > TOLERANCE and height > TOLERANCE and not _contains(a, b) and not _contains(b, a)


def _mm(value: float) -> float:
    return round(value / MM, 1)


def _rect_mm(rect: Any) -> list[float]:
    return [_mm(rect.x0), _mm(rect.y0), _mm(rect.x1), _mm(rect.y1)]


def _diagnostic(code: str, message: str, severity: str, path: Path, page: int, remediation: str, **details: Any) -> dict[str, Any]:
    return make_diagnostic(
        "pdf_geometry", message, code=code, severity=severity,
        source={"file": str(path)}, remediation=remediation, details={"page": page, **details},
    )


def _ink_words(page: Any) -> list[tuple[Any, str]]:
    """Words with the rectangle their letters cover: cap height to baseline,
    plus the descender depth when a letter descends.

    Lines that are not horizontal keep their full character boxes.
    """
    rect_type = type(page.rect)
    found: list[tuple[Any, str]] = []

    def flush(chars: list[tuple[dict[str, Any], float]], horizontal: bool) -> None:
        if not chars:
            return
        text = "".join(char["c"] for char, _ in chars)
        x0 = min(char["bbox"][0] for char, _ in chars)
        x1 = max(char["bbox"][2] for char, _ in chars)
        if horizontal:
            tops, bottoms = [], []
            for char, size in chars:
                full = ord(char["c"][0]) >= 0x2E80
                baseline = char["origin"][1]
                height = FULL_HEIGHT if full else SYMBOL_HEIGHT if char["c"] in _SYMBOLS else CAP_HEIGHT
                tops.append(baseline - height * size)
                bottoms.append(baseline + (DESCENDER_DEPTH * size if full or char["c"] in _DESCENDERS else 0.0))
            y0, y1 = min(tops), max(bottoms)
        else:
            y0 = min(char["bbox"][1] for char, _ in chars)
            y1 = max(char["bbox"][3] for char, _ in chars)
        found.append((rect_type(x0, y0, x1, y1), text))

    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            cosine, sine = line.get("dir", (1.0, 0.0))
            horizontal = cosine > 0.999 and abs(sine) < 0.02
            word: list[tuple[dict[str, Any], float]] = []
            for span in line["spans"]:
                for char in span.get("chars", []):
                    if char["c"].isspace() or not char["c"]:
                        flush(word, horizontal)
                        word = []
                    else:
                        word.append((char, span["size"]))
            flush(word, horizontal)
    return found


def _luminance(rgb: tuple[int, int, int]) -> float:
    channels = [value / 255 for value in rgb]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(first: tuple[int, int, int], second: tuple[int, int, int]) -> float:
    """WCAG contrast ratio between two sRGB colours."""
    light, dark = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def _background(pixmap: Any, bbox: Any, fill: tuple[int, int, int]) -> tuple[int, int, int] | None:
    """The most common pixel in a span's box, as the colour behind the text.

    Heavy large type can cover more of its box than the background does.
    When the most common pixel is the text's own fill, another colour that
    covers a fifth of the box is taken instead; with no such colour the text
    really is invisible.
    """
    zoom, width, step = CONTRAST_DPI / 72, pixmap.width, pixmap.n
    x0, x1 = max(0, int(bbox[0] * zoom)), min(width, int(bbox[2] * zoom) + 1)
    y0, y1 = max(0, int(bbox[1] * zoom)), min(pixmap.height, int(bbox[3] * zoom) + 1)
    if x1 <= x0 or y1 <= y0:
        return None
    samples, stride = pixmap.samples_mv, pixmap.stride
    counts: Counter[tuple[int, int, int]] = Counter()
    for y in range(y0, y1):
        row = bytes(samples[y * stride + x0 * step:y * stride + x1 * step])
        counts.update(zip(row[0::step], row[1::step], row[2::step]))
    ranked = counts.most_common(4)
    total = sum(counts.values())
    for colour, count in ranked:
        if max(abs(a - b) for a, b in zip(colour, fill)) > 8 and count >= total / 5:
            return colour
    return ranked[0][0]


def _low_contrast(page: Any, spans: list[dict[str, Any]], config: LintConfig) -> list[dict[str, Any]]:
    candidates = [span for span in spans
                  if len(span["text"].strip()) >= 2 and any(char.isalnum() for char in span["text"])
                  and span.get("alpha", 255) > 0]
    if not candidates:
        return []
    in_figures = _figure_text_origins(page)
    pixmap = page.get_pixmap(dpi=CONTRAST_DPI, alpha=False)
    if pixmap.n != 3:
        return []
    low = []
    for span in candidates:
        if tuple(span["origin"]) in in_figures:
            continue
        colour = int(span["color"])
        fill = ((colour >> 16) & 255, (colour >> 8) & 255, colour & 255)
        behind = _background(pixmap, span["bbox"], fill)
        if behind is None:
            continue
        opacity = span.get("alpha", 255) / 255
        seen = tuple(round(a * opacity + b * (1 - opacity)) for a, b in zip(fill, behind))
        ratio = contrast_ratio(seen, behind)
        needed = min(LARGE_TEXT_CONTRAST, config.min_contrast) if span["size"] >= LARGE_TEXT else config.min_contrast
        if ratio < needed:
            low.append({
                "text": span["text"].strip()[:40], "ratio": int(ratio * 100) / 100, "needed": needed,
                "colour": "#%02X%02X%02X" % seen, "background": "#%02X%02X%02X" % behind,
            })
    return low


def _overlap_findings(page: Any, boxes: list[Any], words: list[tuple[Any, str]]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for index, first in enumerate(boxes):
        for second in boxes[index + 1:]:
            if _crosses(first, second):
                findings.append({"kind": "boxes", "boxes": [_rect_mm(first), _rect_mm(second)]})
    for word, text in words:
        for box in boxes:
            if _crosses(word, box):
                findings.append({"kind": "text", "text": text, "box": _rect_mm(box)})
                break
    return findings


def _duplicate_sentences(text: str) -> list[str]:
    """Sentences of 4+ words that occur twice, alone or inside another
    sentence (``Source: Conceptual diagram; not to scale.`` repeats the
    caption ``Conceptual diagram; not to scale.``).

    Text is split at sentence ends and at line breaks, so a caption line
    does not run into the next one; only units that end a sentence count.
    """
    sentences = []
    for raw in _SENTENCE_SPLIT.split(text):
        words = _WORD.findall(raw.casefold())
        # Only whole sentences: a line fragment ("What changes when you")
        # recurs inside longer sentences without being a repeat.
        if len(words) >= 4 and raw.rstrip().endswith((".", "!", "?")):
            sentences.append(" " + " ".join(words) + " ")
    repeated: list[str] = []
    for index, sentence in enumerate(sentences):
        for other_index, other in enumerate(sentences):
            if other_index != index and sentence in other and (len(sentence) < len(other) or other_index > index):
                if sentence.strip() not in repeated:
                    repeated.append(sentence.strip())
                break
    return repeated


def lint_document(doc: Any, path: Path, config: LintConfig, *, release: bool = False) -> list[dict[str, Any]]:
    """Return render-QA diagnostics for every page of a presentation PDF."""
    diagnostics: list[dict[str, Any]] = []
    for number, page in enumerate(doc, 1):
        diagnostics.extend(lint_page(page, number, path, config, release=release))
    return diagnostics


def lint_page(page: Any, number: int, path: Path, config: LintConfig, *, release: bool = False) -> list[dict[str, Any]]:
    media = page.rect
    spans = _spans(page)
    words = _ink_words(page)
    boxes = _boxes(page)
    found: list[dict[str, Any]] = []
    surface = config.surfaces.get(number, "content")

    # RK_SLIDE_TEXT_OUTSIDE: text past the side margins, or text that starts
    # in the body and sets its baseline below the body bottom. Text that
    # starts below the body bottom is the footer.
    outside = []
    for span in spans:
        x0, y0, x1, y1 = span["bbox"]
        ink_x0, ink_x1 = span["ink"]
        baseline = span["origin"][1]
        sideways = ink_x0 < config.margin_left - MARGIN_TOLERANCE or ink_x1 > media.width - config.margin_right + MARGIN_TOLERANCE
        below = y0 < config.body_bottom - TOLERANCE and baseline > config.body_bottom + MARGIN_TOLERANCE
        if sideways or below:
            outside.append({"text": span["text"].strip()[:60], "bbox": [_mm(x0), _mm(y0), _mm(x1), _mm(y1)]})
    if outside:
        shown = ", ".join(repr(item["text"]) for item in outside[:4])
        found.append(_diagnostic(
            "RK_SLIDE_TEXT_OUTSIDE", f"page {number}: {len(outside)} text span(s) outside the body area ({shown})",
            "error", path, number, "Shorten or rewrap the text so it stays inside the side margins and above the footer.",
            spans=outside[:12],
        ))

    # RK_SLIDE_BOX_OVERLAP
    overlaps = _overlap_findings(page, boxes, words)
    if overlaps:
        found.append(_diagnostic(
            "RK_SLIDE_BOX_OVERLAP",
            f"page {number}: {len(overlaps)} box overlap(s) or label(s) crossing a box edge",
            "error" if release else "warning", path, number,
            "Move or resize the boxes so they do not cross, and keep each label inside its box.",
            overlaps=overlaps[:12],
        ))

    # RK_SLIDE_SMALL_TEXT: body text only; the footer and the area below the
    # body are chrome.
    body_small = [span for span in spans if span["size"] < config.min_text - 0.05
                  and span["bbox"][3] <= config.body_bottom + TOLERANCE]
    # RK_SLIDE_UNREADABLE_TEXT: the same text below the hard floor. Spans of
    # one or two characters (math scripts, footnote marks) and lettering
    # inside an imported figure (a logo, a screenshot) only warn.
    unreadable = [span for span in body_small if span["size"] < config.unreadable_text - 0.05
                  and sum(char.isalnum() for char in span["text"]) > 2]
    if unreadable:
        in_figures = _figure_text_origins(page)
        unreadable = [span for span in unreadable if tuple(span["origin"]) not in in_figures]
    if unreadable:
        sizes = sorted({round(span["size"], 1) for span in unreadable})
        found.append(_diagnostic(
            "RK_SLIDE_UNREADABLE_TEXT",
            f"page {number}: text at {', '.join(f'{size:g}' for size in sizes)} pt is below the "
            f"{round(config.unreadable_text, 1):g} pt floor and cannot be read when projected",
            "error", path, number,
            "Remove any scaling around the slide body (\\resizebox, \\scalebox, adjustbox), then cut the text or split the slide.",
            sizes=sizes, minimum_pt=round(config.unreadable_text, 2),
            samples=[span["text"].strip()[:40] for span in unreadable][:4],
        ))
    small_spans = [span for span in body_small if span not in unreadable]
    small = sorted({round(span["size"], 1) for span in small_spans})
    if small:
        samples = [span["text"].strip()[:40] for span in small_spans][:4]
        found.append(_diagnostic(
            "RK_SLIDE_SMALL_TEXT",
            f"page {number}: text at {', '.join(f'{size:g}' for size in small)} pt is below the {round(config.min_text, 1):g} pt minimum",
            "warning", path, number, "Cut the text or split the slide instead of reducing the type size.",
            sizes=small, minimum_pt=round(config.min_text, 2), samples=samples,
        ))

    # RK_SLIDE_LOW_CONTRAST
    low = _low_contrast(page, spans, config)
    if low:
        worst = min(low, key=lambda item: item["ratio"])
        found.append(_diagnostic(
            "RK_SLIDE_LOW_CONTRAST",
            f"page {number}: {len(low)} text run(s) below the contrast minimum "
            f"(worst {worst['ratio']:g}:1 for {worst['text']!r}, needs {worst['needed']:g}:1)",
            "error" if release else "warning", path, number,
            "Use a darker text colour, or a lighter fill behind the text.",
            runs=low[:12],
        ))

    # RK_SLIDE_DUPLICATE_TEXT
    body_text = page.get_text("text", clip=type(media)(0, 0, media.width, config.body_bottom + TOLERANCE))
    duplicates = _duplicate_sentences(body_text)
    if duplicates:
        found.append(_diagnostic(
            "RK_SLIDE_DUPLICATE_TEXT", f"page {number}: repeated text {duplicates[0]!r}",
            "info", path, number, "Keep the sentence once (for example, drop a caption baked into the figure).",
            sentences=duplicates[:6],
        ))

    # RK_SLIDE_SPARSE: content pages only.
    if surface == "content":
        bar_top = config.bars.get(number)
        body_spans = [span for span in spans if span["bbox"][3] <= config.body_bottom + TOLERANCE
                      and (bar_top is None or span["bbox"][1] < bar_top - TOLERANCE)]
        visual_boxes = [box for box in _visuals(page) if box.y1 <= config.body_bottom + TOLERANCE
                        and (bar_top is None or box.y0 < bar_top - TOLERANCE)]
        bottoms = [span["bbox"][3] for span in body_spans] + [box.y1 for box in visual_boxes]
        lowest = max(bottoms, default=0.0)
        word_count = sum(len(_WORD.findall(span["text"])) for span in body_spans if span["size"] < 14)
        reasons = []
        if bar_top is None and lowest < config.sparse_bottom:
            reasons.append(f"content ends at {_mm(lowest)} mm (sparse line {_mm(config.sparse_bottom)} mm)")
        if word_count < config.sparse_words and not visual_boxes:
            reasons.append(f"{word_count} words and no visual (threshold {config.sparse_words})")
        if reasons:
            found.append(_diagnostic(
                "RK_SLIDE_SPARSE", f"page {number}: sparse slide: {'; '.join(reasons)}",
                "warning", path, number,
                "Add the evidence the claim needs, add a takeaway bar, or merge the slide with its neighbour.",
                lowest_mm=_mm(lowest), words=word_count, bar=bar_top is not None,
            ))
    return found


def _visuals(page: Any) -> list[Any]:
    """Images, and drawings at least 10 mm wide and 3 mm tall (figures,
    cards, table header bands); thin rules and the page background do not
    count."""
    area = page.rect.width * page.rect.height
    rects = []
    for image in page.get_image_info():
        rects.append(type(page.rect)(image["bbox"]))
    for drawing in _visible_drawings(page):
        rect = drawing["rect"]
        if rect.width >= 10 * MM and rect.height >= 3 * MM and rect.width * rect.height <= 0.9 * area:
            rects.append(rect)
    return rects


def summarize(diagnostics: Iterable[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in diagnostics:
        counts[item["code"]] = counts.get(item["code"], 0) + 1
    return dict(sorted(counts.items()))
