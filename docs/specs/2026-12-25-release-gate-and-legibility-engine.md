# Release gate and legibility: engine follow-up to the ten-week review

**Status:** E1 to E6 implemented on branch; not released. Pinned-image build and human visual review remain
**Date:** 2026-12-25
**Last updated:** 2026-12-26
**Repository:** `iancwm/report-kit` (this repository)
**Companion:** `docs/mqf-course-docs/02-specs/SPEC-15-review-synthesis-and-release.md` in
`iancwm/quant-finance-data-engineering-course`

## 1. Origin

Three outside reviews covered PDFs built with `v1.11.0`. Per `skills/review-triage`, each
finding was reproduced against source and fresh builds of the 10 decks and 10 handouts. This
spec holds only what a second ReportKit project would also need. Content findings, and the
review claims that proved false, are in the companion.

## 2. Summary

| Unit | Problem | Priority | Size |
| --- | --- | --- | --- |
| E1 | The overlap lint fails release builds on text that does not overlap | P1 | S |
| E2 | `setup_tex.sh` reports success on a machine that cannot build pdfLaTeX handouts | P1 | S |
| E3 | Executive amber fails contrast at text sizes | P1 | S |
| E4 | No lint measures contrast | P2 | M |
| E5 | A release build passes with "TBC" and "[fill in]" on the page | P2 | S |
| E6 | The accessibility reference describes behaviour the code no longer has | P3 | S |

Ship as one minor release (`v1.12.0`). E1 to E3 are fixes. E4 and E5 add behaviour.

## 3. Units

### E1. `RK_SLIDE_BOX_OVERLAP`: measure letters, not line boxes

**Evidence.** `_overlap_findings` in `python_scripts/reportkit/slide_lint.py` compares each box
with PyMuPDF word rectangles, which include the font's full ascent and descent. A one-line label
inside a 3.6 mm bar then "crosses" the bar's edge. Across 10 decks this gave 59 findings on 10
pages. Because the lint is an error under `release`, five decks cannot be released. With an
approximate ink height, one finding remained. The rendered pages show the labels inside their boxes.

**Change.** For text against boxes, use the ink extent: baseline minus cap height to baseline, plus
descender depth only when the word has a descending character. Take the heights from the font
where available; otherwise use 0.72 and 0.22 of the size, the values used in the trial. Box
against box stays as it is.

**Accept when**
- a one-line label in a 3.6 mm bar gives no finding;
- a label whose capitals or descenders cross an edge still does;
- a label that crosses a side edge still does;
- the existing cases in `tests/test_slide_lints.py` pass unchanged.

### E2. `setup_tex.sh`: enable the font maps and test pdfLaTeX

**Evidence.** On a fresh Ubuntu 24.04 host the script printed success, then all 10 `technical`
handouts failed: "auto expansion is only possible with scalable fonts". The script unpacks the
Libertinus fonts and runs `mktexlsr`, but never enables their maps. `toolchain/Dockerfile` does.
Its smoke test compiles only two LuaLaTeX themes, so it cannot see the fault. After enabling both
maps, all 10 handouts built. `cm-super` had been installed first and did not fix the error;
confirm on a clean host that it is not needed.

**Change.** After `mktexlsr`, run the same command as the Dockerfile:

```bash
updmap-sys --enable Map=libertinus.map --enable Map=libertinust1math.map
```

Add a pdfLaTeX document with body text and inline math to the smoke test, and run it under `--check`.

**Accept when** a clean Ubuntu container builds a `technical` Markdown report straight after the
script, and `--check` fails if either map is missing.

### E3. Executive theme: darken `Decision`

**Evidence.** `Decision` (`#C26A2D`) measures 3.89:1 on white and 3.56:1 on `Surface`. White text on
it measures 3.89:1. Ordinary text needs 4.5:1. The other text colours in the theme reach at least
4.5:1 on white.

**Change.** Set `Decision` to `#9C5420` in `reportkit-theme-executive.sty`,
`python_scripts/reportkit/themes/executive.py` and `tests/test_executive_theme.py`. It measures
5.67:1 on white, 5.18:1 on `Surface` and 4.58:1 on an 18% tint of the old amber. Trial builds of
the ten decks with this value left no text below 4.5:1; before, 27 text runs on 16 slides were. The hue still reads as amber-brown beside `Accent`.

Change the one token rather than adding a text-only amber, so labels keep matching the lines they
name. Refresh the executive pixel baseline in the pinned image, with human review.

**Out of scope.** The experimental venture theme has the same weakness (`#D97706`, 3.19:1 on white).
Fix it in its own pending visual review.

### E4. New lint: `RK_SLIDE_LOW_CONTRAST`

**Change.** For each text span of two or more characters, compare its fill with the colour behind
it. Take that colour from a low-resolution page render, as the most common pixel in the span's box. Report
below 4.5:1, or below 3:1 for title-size text. Warn in draft; fail under `release` and `final`. Skip
text inside an imported figure, as `RK_SLIDE_UNREADABLE_TEXT` does. Make the threshold a theme token.

The trial version took about 3 seconds for 174 slides.

**Accept when**
- the old amber fails and the new one passes;
- white text on a filled box is judged against the box;
- the executive canonical example passes under `release`;
- the venture theme's results are listed in the pull request. If its canonical example fails, the
  lint stays a warning for experimental themes.

### E5. Opt-in placeholder gate

**Evidence.** `release.forbid_text` has no defaults, by design. A project that lists only its own tags
gets a clean release build with "TBC", "[fill in]" and "link to be added" on the page. This happened.

**Change.** Add `release.forbid_placeholders: true`. It searches the PDF text, the diagram
descriptions and the document metadata for a short, documented list: `TBC`, `TBD`, `TODO`, `FIXME`, `to be
confirmed`, `to be added`, `[fill in …]` and `lorem ipsum`. Report `RK_RELEASE_PLACEHOLDER` with pages:
an error under `release` and `final`, information otherwise. `reportkit init` writes it as `true` for
new projects. Existing projects do not change.

Extend `forbid_text` to descriptions and metadata too. At present a marker in a diagram's
`description=` is not seen, because the page-text search does not return it.

**Accept when** a deck with "TBC" only in a diagram description fails a release build, and a project
without the key behaves as before.

### E6. Correct the accessibility record

`references/accessibility-tagging.md` says the `/ActualText` span "intentionally replaces extraction
of labels inside the figure". It no longer does: `reportkit-diagrams.sty` writes a zero-width
marker and leaves the visible labels alone. Fix the text, and say plainly that a description in an
untagged PDF may not reach a screen reader.

Tagged PDF stays a no-go. Rerun the spike when the pinned TeX image next changes, not before.

## 4. Considered and declined

| Idea | Why not |
| --- | --- |
| Dim or highlight table rows | Dimmed text fails E4. The slide that prompted this is better with fewer rows |
| A `scope=` key for "lab rule" notes | The takeaway bar and one body line already do it. Reconsider if a second project needs it |
| A higher minimum text size | The 6 pt error and 8 pt warning are working. Dense slides are a content problem |
| A lint for generic titles | This is editorial judgement |
| Fewer font families in code-heavy handouts | Serif, sans and mono have distinct jobs |

## 5. Verification

- Run Ruff, pytest and `scripts/acceptance_check.sh`.
- Build the executive canonical and density fixtures in the pinned image and review the pages.
- Rebuild the ten course decks under `release` with their own `forbid_text` list. Expect no
  `RK_SLIDE_BOX_OVERLAP` except, at most, Week 7 slide 8, which needs a look.

**Limits of the evidence.** Builds used TeX Live 2023 on Ubuntu 24.04, not the pinned image. The E1 and
E3 trials ran outside the repository, before any engine file was changed. Section 6 records what
was built and checked afterwards.

## 6. Implementation record, 2026-12-26

- **E1.** Letter heights are fixed ratios of the size: 0.72 for capitals and 0.22 for descenders. Full-body
  glyphs such as CJK use 0.88. Operators and dashes use 0.50, because a "×" on Week 7 slide 8 was reported in error.
- **E2.** `--check` passes with both maps and exits 1 with either one disabled. It also passes with
  `cm-super` removed, so that package is not needed. This ran on Ubuntu 24.04. No clean container
  was tried, because Docker was not available.
- **E3, E4.** No contrast finding remains in the ten course decks, the executive examples or the
  venture example. The venture example passes, so the lint has no exemption for experimental themes.
- **E5, E6.** Implemented as written.

- **Checks.** Ruff is clean. The full test suite, run in parallel, gives 1131 passed and 3 failed. All three come
  from how the run was set up, and each passes when run alone: two match text that TeX wraps under
  a long temporary path, and one simulates a missing PyMuPDF that `REPORTKIT_PDF_PYTHON` overrides.
  The missing-PyMuPDF failure is the same on `v1.11.0`. Every other part of
  `scripts/acceptance_check.sh --require-tex` passes.

**Found on the way, not caused by these units.** The executive canonical and density examples fail a
release build on real `RK_SLIDE_BOX_OVERLAP` findings: canonical slides 4, 5, 6 and 8, and density
slide 8. In the reportflow, boxes overlap and arrows point backwards. A quadrant label crosses its cell.
Fix them before the visual baselines are refreshed.

**Still open.** The build in the pinned image, the refreshed executive baseline, a clean-container run
of `setup_tex.sh`, and human review.
