# Sprint A (engine): presentation review follow-up

**Status:** A1–A9 implemented (see Appendix B; the A2 Markdown filter is deferred)
**Date:** 2026-12-18
**Repository:** `iancwm/report-kit` (this repository)
**Companion:** Sprint B (content) in `iancwm/quant-finance-data-engineering-course`,
`docs/plans/2026-12-18-deck-review-remediation-sprint.md`
**Supersedes:** phases 4–7 of
`docs/specs/2026-12-10-presentation-layout-fill-and-evidence.md`. Those
phases are folded in below as A2, A5, A6 and A8. Phases 1–3 of that spec
shipped in #89 and are not reopened here.

## 1. Origin and method

Other agents reviewed the 12 course decks built with phases 1–2 (the
`course-decks-phase2.zip` PDFs). Their output was a release spec, "Slide Deck
Review, Remediation, and Release QA". It reconciles a Week 1–2 review, a
defect audit and a pedagogical defence, and it says its later-week examples
are leads to verify. Per `skills/review-triage`, every claim was checked
against the deck sources and those PDFs on 2026-12-18. **Appendix A**
records each one as engine work, content work, verified false, or a human
decision.

The review's items split cleanly:

- **This sprint (engine):** anything a second ReportKit deck would also need:
  - release gating and the running footer;
  - table typography and the overflow rule;
  - a takeaway/prompt bar;
  - an in-frame reveal;
  - speaker notes;
  - a code surface;
  - equal cards;
  - render-QA lints.
- **Sprint B (content):** anything that is true only of this course:
  - one figure with overlapping boxes;
  - generator drift;
  - slide merges and Week 1's length;
  - artifacts per week;
  - notes text;
  - draft-marker removal at release.

Several review items are **verified false** against the source. They need no
work:

- Greek confusables;
- a missing `≤`;
- `$…$` math-mode identifiers;
- a two-page Week 2 deck;
- shifted rows (`b0`, `r0` and `t0` are real IDs).

Appendix A has the evidence for each.

## 2. Measurements behind the decisions

These come from the 12 phase-2 PDFs: 229 pages, executive theme, 160 × 90 mm
canvas. A "10-inch equivalent" multiplies by 1.5875 (254 mm ÷ 160 mm), so
sizes can be compared with the review's PowerPoint-scale numbers.

| Role | Canvas size | 10-inch equivalent | Review's target |
|---|---|---|---|
| Assertion/claim title | 18.4 pt | 29 pt | 32–40 pt |
| Hero message | 22.9 pt | 36 pt | — |
| Body | 10.9 pt | 17 pt | 18–22 pt |
| Captions, dense card text | 8.0–8.5 pt | 13 pt | 12–14 pt (captions) |
| Smallest table cells (`\scriptsize`) | 7.0 pt | 11 pt | 14–16 pt minimum |
| Footer | 8 pt | 13 pt | 10–11 pt |

About 23% of non-footer text is set at 8.5 pt or less.

**Conclusion:** the title is not too small; the evidence is. With tables at
7 pt, the title is 2.6× the evidence. That breaks the review's own rule
(title at most about 2× evidence) without any change to titles. A2 fixes the
evidence end.

**Table fit.** On a claim/evidence frame the evidence canvas starts at about
39 mm. The body must end by 82 mm, and the run-in caption takes about 5 mm,
which leaves about 38 mm. The generated case tables have 10 data rows plus a
header. At a 9 pt floor (about 14 pt equivalent, 3.9 mm per row) they need
about 43 mm, so they cannot fit by any spacing tweak. A2 makes the engine
refuse to shrink. Sprint B reshapes those tables to one row per entity:
5 rows, about 23 mm.

**Sparsity.** 46 of 229 pages carry fewer than 30 words.

- Most are allowed: title (12), closing, reference and source slides.
- About 15 are prompt-only "Review the evidence"/"Predict…" message
  slides, or evidence slides with a small visual and an empty lower half
  (for example, Week 1 p. 13).

## 3. Decisions

- **DA1 — Keep the title scale; raise the evidence floor.** Titles stay at
  the phase-1 sizes. Slide tables get a 9 pt minimum (about 14 pt at
  10 inches) and are never shrunk below it. Content that does not fit is
  split or reshaped by the author, never shrunk by the engine. This meets
  the review's "no global shrinking" and "title ≤ about 2× evidence" rules
  together.
- **DA2 — Draft status is profile data, not deck text.** The running footer
  shows the status of the selected profile. The `release` profile shows none
  and refuses configured draft markers in the PDF text. Removing the marker
  becomes a deliberate release build, not a source edit.
- **DA3 — One answer mechanism per question, two ways to place it.** The
  phase-3 rule stands: a question's answer is withheld. It may now be given
  either on the next frame (phase 3) or in the same frame behind a reveal
  (A4). A handout build shows the revealed state. This is the feasible form
  of the review's "merge predict/reveal with reveal-on-click": the live deck
  still withholds the answer, and the handout has fewer pages.
- **DA4 — Prompts and takeaways are part of a working slide, not slides of
  their own.** An optional bottom bar carries one takeaway or one prompt.
  The engine provides it; the course decides where to use it (Sprint B).
- **DA5 — Notes leave the slide.** Speaker notes are authored beside the
  frame, never rendered on it, and exported as a sidecar file.
- **DA6 — QA findings are lints with codes.** Render-QA checks report
  through the existing diagnostics system. They block only under the
  `release` profile, and only where the check is reliable.

## 4. Work items

Each item is one session per AGENTS.md. Diagnostics are new
`PRESENTATION_*` (TeX) or `RK_*` (Python) codes. Every item updates the
contract JSON, runs `./reportkit docs --write`, adds a CHANGELOG entry, and
extends `tests/test_presentation_layout.py` or a Python test.

### A1 — Running footer and release gate (DA2)

Files:

- `latex_templates/themes/reportkit-theme-executive-slides.sty` and the
  venture adapter (footline);
- `python_scripts/reportkit/config.py` and `publication_validation.py`
  (profiles);
- `python_scripts/reportkit/inspect` or the build report (text gate).

Behaviour:

1. **Footline slots:**
   - left: `\setreportkitfooter` text and a short running title
     (`\insertshorttitle`, for example "Week 1 · Reproducible workflow");
   - right: the page number;
   - between them, only on profiles that set one: a status tag (for
     example "Draft").

   The footer stays one line at the footline token size. The executive
   footer size moves from 8 pt to 7 pt (11 pt at 10 inches), within the
   review's 10–11 pt.
2. **Status from config:** `publication.yaml` gains an optional `status`
   per profile (default: `draft` → "Draft"; `release` → empty). Direct-TeX
   decks keep working: `\setreportkitversion{…}` still overrides, but
   `reportkit check` logs the advisory `RK_STATUS_IN_SOURCE` when a direct-TeX
   source hard-codes a draft marker that the profile could supply.
3. **Release text gate:** `publication.yaml` gains `release.forbid_text: [regex,
   …]`. Under `--profile release`, after the build, the extracted PDF text is
   searched. Any match emits `RK_RELEASE_FORBIDDEN_TEXT` (error) with the page
   numbers. The default list is empty: the engine does not guess a project's
   markers. Draft profiles report matches as info only.

Tests:

- the footline shows title, status and page on a draft build;
- a release build shows no status;
- the forbidden pattern fails a release build and passes a draft build;
- the existing footer fixtures still pass.

### A2 — Slide tables with a typographic floor (was §5.4; DA1)

This is §5.4 of the 2026-12-10 spec (`slidetable`, Markdown filter, `\RKKey`)
with these changes:

- **Floor token:** `\RKTokPresentationTableFont` is at least 9 pt/11 pt
  (executive) and is never scaled by the engine. Add `\RKTokPresentationTableMinRowHeight`.
- **Overflow:** if the table's natural height exceeds the space left in the
  frame, raise `PRESENTATION_TABLE_OVERFLOW` (error). The message names the row
  count that fits. Do not shrink. Measure the height in the slides renderer,
  as `fitheader` does for headers.
- **Column roles:** `slidetable` column spec letters:
  - `t` text (left);
  - `n` numeric (right-aligned, tabular figures);
  - `i` identifier: monospace (Libertinus Mono, already embedded in the
    decks), left-aligned. IDs such as `b0`, `r0`, `E0004` and `2024-01-02`
    then read unambiguously (the review's confusable concern);
  - `u` units are carried in the header text by the author. No engine
    work.
- **Changed-cell mark:** `\RKKey{…}` (one per frame) gets a filled Accent
  band plus a bold weight, so it does not rely on colour alone. An optional
  `\RKKeyNote{…}` places a short annotation under the table on the caption
  line (run-in, before the caption).
- **Caption/source:** `slidetable` takes `caption`/`source` keys and uses the
  phase-2 run-in caption.

Tests:

- AC4 of the 2026-12-10 spec;
- the 9 pt floor (span size ≥ 9.0 on table cells);
- an 11-row fixture inside `evidenceslide` stops with
  `PRESENTATION_TABLE_OVERFLOW`, and a 6-row one fits;
- `i` columns render in the mono font;
- `\RKKey` has a fill and a bold span.

### A3 — Takeaway and prompt bar (DA4)

The `assertionslide` and `evidenceslide` options gain one of:

- `takeaway={…}`: a bottom bar labelled "Takeaway";
- `prompt={…}`: a bottom bar labelled by role, defaulting to "Your turn";
  `role=question` frames use "Predict".

Layout:

- The bar is one or two lines at the body-small size.
- It is anchored to the bottom of the body area (it ends at 82 mm). Content
  above it stays top-anchored (phase 1), so the bar uses the empty lower
  third that the review calls "floating in white space".
- A bar that would overlap content raises `PRESENTATION_BAR_COLLISION` (error).
- At most one bar per frame. Both keys together raise
  `PRESENTATION_BAR_CONFLICT`.

This is what Sprint B uses to merge the prompt-only message slides into
their evidence slides.

Tests:

- the bar's baseline is at a fixed y;
- a bar with a tall body raises the collision error;
- the bar is excluded from the AC7 fill computation (it is chrome, not
  evidence fill).

### A4 — In-frame reveal for questions (DA3)

- A new environment, `\begin{answer}…\end{answer}`, is valid only inside
  `\begin{evidenceslide}[role=question]`. It uses a Beamer overlay
  (`\onslide<2->`) so the live PDF shows the question page, then the page
  with the answer.
- The pairing rule from phase 3 is satisfied by either an in-frame `answer`
  or a next-frame `answer`/`consequence`. Having both raises
  `PRESENTATION_QUESTION_ANSWERED_TWICE`.
- **Handout:** a new profile key `presentation.mode: handout` passes Beamer's
  `handout` option. Overlays collapse, so each question frame prints once,
  with its answer. `reportkit build --profile handout` therefore gives the
  standalone revision copy the review asks for, without a second source.
- The answer block reserves its space on the question page (no reflow), so
  the page does not jump when the answer appears.
- The footer page number is the frame number, unchanged between overlay
  pages.
- **AC10 note:** under overlays, "page count unchanged" becomes "frame count
  unchanged". Update the invariant wording and the regression helper.

Tests:

- live build: 2 pages for a question with an in-frame answer, and the
  answer text appears only on page 2;
- handout build: 1 page with the answer;
- an `answer` outside a question frame raises an error;
- both answer mechanisms on one question raise the twice error.

### A5 — Code surface (was §5.7; DA1)

This is §5.7 of the 2026-12-10 spec, raised in priority. The decks have no
code today, but Sprint B adds 3–8-line artifacts (review §5). Additions:

- `PRESENTATION_CODE_TOO_LONG` (warning) above 8 lines, and an error when the
  block would overflow the frame. Never wrap, never shrink.
- An optional `command=` key prints a one-line "Run:" header in mono above
  the block. An optional `output=` key prints an expected-output line below
  it (for example, `exit 0`, or a row count).
- Inline `\RKCode{…}` gives monospace for paths, identifiers and SQL keywords
  in running text and TikZ nodes. It is a thin wrapper over `\texttt` with
  the theme's code colour. TikZ styles in decks can use it (Sprint B).

Tests: AC6, plus the line-count warning, the overflow error, and the
command/output lines.

### A6 — Equal-height card rows (was §5.3)

Unchanged from §5.3 / AC3 of the 2026-12-10 spec.

### A7 — Speaker notes sidecar (DA5)

- `\speakernote[answer={…}, failure={…}, command={…}, handout={…}]{free text}`
  inside a frame. Nothing is rendered on the slide.
- The engine writes `\jobname.notes.json`: one entry per frame with frame
  number, title, role and the fields. The build copies it to the output
  directory beside the PDF as `<slug>-notes.json`.
- `reportkit notes <pdf|project>` renders the sidecar as Markdown, and
  optionally as a notes PDF (a plain technical-report page per frame). That
  is a later item if wanted; JSON and Markdown suffice for this sprint.
- `presentation.require_notes: true` in `publication.yaml` makes
  `reportkit check` report each content frame without a note as
  `RK_NOTES_MISSING`: a warning on draft profiles, an error on `release`.
  Content frames are those with surface `content`; title, divider, closing
  and reference frames are exempt.
- No Beamer `\note` pages are used. They change page count and need a
  second build, and nothing in the current pipeline needs them.

Tests:

- the sidecar lists frames and fields;
- frames without notes are reported when required;
- the PDF is byte-identical with and without notes, after normalising its
  creation date.

### A8 — Render-QA lints and the fill audit (was phase 6/AC7; DA6)

These go in `reportkit inspect` (presentation profile), using the PyMuPDF
helpers in `tests/geometry.py` promoted into the package.

| Code | Check | Severity |
|---|---|---|
| `RK_SLIDE_SPARSE` | Content frame whose lowest content ends above 55 mm with no bar, or under 30 words with no visual (AC7) | warning |
| `RK_SLIDE_BOX_OVERLAP` | Two stroked or filled rectangles that intersect without one containing the other; or a text span crossing a rectangle edge | warning; error on `release` |
| `RK_SLIDE_TEXT_OUTSIDE` | A text span outside the body area (the existing media-box check, widened to the 8 mm safe margin) | error |
| `RK_SLIDE_DUPLICATE_TEXT` | The same sentence of 4 or more words appears twice on one page (for example, a caption baked into an image and repeated in the source line) | info |
| `RK_SLIDE_SMALL_TEXT` | A span below the theme's table floor (9 pt) outside chrome | warning |

- `reportkit render --contact-sheet --scale 0.5` writes one sheet per deck
  at half size, for the review's "50% zoom" check. The sheet is an aid, not
  a recorded visual review: `reportkit review` still records the human
  pass.
- The thresholds (55 mm, 30 words, 9 pt) are theme tokens, so another theme
  can tune them.

Tests: one fixture page per code, plus a clean fixture with no findings. On
the phase-2 course PDFs, `RK_SLIDE_BOX_OVERLAP` must fire on Week 4 p. 4.
That is the known overlap (see Appendix A), recorded as a regression sample;
do not commit course PDFs to this repository.

### A9 — Docs and closing audit (was phase 7)

- `references/presentation-authoring.md`:
  - table floor and column roles;
  - takeaway/prompt bar;
  - in-frame answer and handout profile;
  - code surface;
  - speaker notes;
  - release profile and forbidden text.
- AC9–AC11 of the 2026-12-10 spec, run on the fixture and one course deck.
  Visual review via `reportkit review`; if page images cannot be viewed,
  record `--visual-review unavailable`.

## 5. Acceptance criteria

The 2026-12-10 spec's AC3, AC4, AC6, AC7 and AC9–AC11 carry over, amended as
above. New:

- **AA1 Footer.** One line: running title, status (draft only) and page.
  No status on `release`.
- **AA2 Release gate.** A `forbid_text` match fails a release build with
  page numbers; draft builds pass.
- **AA3 Table floor.** No table cell below 9 pt; an overflowing table stops
  the build.
- **AA4 Bar.** The takeaway/prompt baseline is fixed at the same y on every
  frame. A collision stops the build.
- **AA5 Reveal.** A question with an in-frame answer gives 2 live pages and
  1 handout page.
- **AA6 Notes.** The sidecar is complete, the PDF is unaffected, and a
  missing note is reported when required.
- **AA7 Lints.** Each lint fires on its fixture and not on the clean
  fixture.

## 6. Order

1. A1 footer and release gate (unblocks Sprint B's draft-marker work)
2. A2 slide tables (unblocks Sprint B's table reshaping)
3. A3 takeaway/prompt bar (unblocks Sprint B's slide merges)
4. A5 code surface (unblocks Sprint B's artifacts)
5. A4 in-frame reveal and handout profile
6. A7 speaker notes
7. A6 equal cards
8. A8 render-QA lints and fill audit
9. A9 docs and closing audit

A1–A3 come first because Sprint B depends on them. A6 has no course
dependency and can move if a session is free.

## 7. Not adopted

- **Larger titles (32–40 pt equivalent).** Measured titles are 29 pt
  equivalent, and the hierarchy problem is at the evidence end (§2).
  Raising titles would worsen the review's own ratio rule and cost
  header-fit headroom.
- **A `$…$` identifier lint.** No deck uses math mode for identifiers: the
  only `$` uses in any deck are two `$\le$` and one signed number,
  `$-0.0035$`, all correct (Appendix A). The review's
  examples come from its text extraction.
- **A confusable-glyph lint.** No Greek or other look-alike characters
  occur in any deck. Monospace identifier columns (A2) remove the visual
  ambiguity that prompted it.
- **Engine-side figure padding (8–12%).** TikZ figure padding is authored
  per figure. The overlap lint (A8) catches the failure that matters.
- **Beamer `\note` pages** (see A7).

## 8. Open questions

1. Footer status wording for draft builds: "Draft" or the course's
   "DRAFT for human verification"? The engine takes any string per profile;
   the default is "Draft".
2. Should the handout profile (A4) also drop the bottom prompt bar (A3),
   since a reader cannot "predict" after the answer is shown? The proposal is
   yes: in handout mode, prompt bars become takeaway bars when a takeaway is
   given, and are hidden otherwise.

## Appendix A. Triage of the review (verified 2026-12-18)

Sources: the 12 phase-2 PDFs (text and rendered pages), deck sources at
course `main` `5597739`, and
`publications/figures/spec11-cases/render.py --check`.

| Review item | Finding | Disposition |
|---|---|---|
| §3 titles 32–40 pt; body 18–22 pt | Titles 29 pt, body 17 pt equivalent | Not adopted (§7); body stays |
| §3 table cells ≥ 14–16 pt; don't shrink | Smallest cells 11 pt equivalent (`\scriptsize`) | **A2** floor; Sprint B reshapes tables |
| §3 captions 12–14 pt | 13 pt equivalent | Already met |
| §3 footer one line, 10–11 pt, course/week/page | 13 pt equivalent; "Synthetic examples · DRAFT…" on 214 of 229 pages | **A1**; wording is Sprint B |
| §3 alt text for charts | Diagrams carry `description=` into the PDF | Already met; Sprint B checks the one chart |
| §3 verify at 50% zoom | No tool support | **A8** contact sheet |
| §4 claim + evidence + takeaway | No takeaway primitive | **A3** |
| §4 merge question-only slides | About 9 prompt-only message slides | **A3** (engine); merges in Sprint B |
| §4 merge predict/reveal with reveal-on-click | Phase 3 requires the next frame | **A4** |
| §4 speaker notes: answer, failure, command, handout | The engine has no notes support; the course's older HTML decks have notes | **A7**; text in Sprint B |
| §5 3–8-line code, monospace, expected output | The decks have no code blocks | **A5** |
| §6 regenerate tables from fixtures | Values match the generator, but `render.py --check` fails on 20 files because of hand-edited text | Sprint B (P0) |
| §6 Greek `ΒΟM`; `bo`/`ro`/`to` confusables | No Greek characters anywhere; `b0`, `r0` and `t0` are genuine receipt IDs | Verified false; **A2** `i` columns remove the ambiguity |
| §6 missing `≤` | `≤` renders in Week 3 (pp. 11, 13) | Verified false |
| §6 math-mode `$CLO…$`, `$year=…$`, `$QUALIFY…$` | No `$` around them in any source; the only `$` uses (Week 3) are `$\le$` twice and `$-0.0035$`. `QUALIFY` is set in the sans font | Verified false; mono via **A5** `\RKCode` (Sprint B) |
| §6 Week 3 Figure 2 clipped caption | Not clipped; "Conceptual diagram; not to scale" appears twice | Sprint B; **A8** duplicate-text lint |
| §6 Week 4 Figure 1 arrow collision | Confirmed: boxes overlap and arrows hit borders | Sprint B (P1); **A8** overlap lint |
| §6 Week 1 Figure 5 small | Confirmed: the diagram fills about a fifth of the frame | Sprint B |
| §7 Week 2 "only two pages" | 19 pages | Verified false (truncated attachment) |
| §7 Week 2 cents/BOM "defects" | These are the deliberate teaching case (columns `Envelope`, `Value field`) | Verified false |
| §8 remove DRAFT, `[T]`, `[A]` | Course policy: material is "DRAFT for human verification" until reviewed (course AGENTS.md); `[T]`/`[A]` on 5 and 3 pages | Human decision at release; **A1** makes it a profile switch |
| §9 automated checks | Missing-glyph detection already exists (`missing_glyph`) | **A8** adds the rest |
| §9–10 issue log, severity, release checklist | Process | Sprint B |

## Appendix B. Implementation record

### A1 — footer and release gate

**Shipped:**

- **Core** (`reportkit-core.sty`): `\setreportkitstatus` and
  `\setreportkitrunningtitle`, plus footline helpers. The core reads a
  staged `reportkit-profile.tex` at `\begin{document}`, so a profile
  overrides the preamble of a direct-TeX deck.
- **Footlines:**
  - executive: footer · running title · status (or the version when no
    profile sets a status) · page;
  - venture: the same without the version fallback, since it never showed
    the version.
- **Config** (`config.py`):
  - `status` and `running_title` identity keys;
  - a `release` section with `forbid_text`, resolved per profile by
    `resolve_release`. Patterns are validated as regular expressions.
    Severity is `error` under `release`/`final` and `info` otherwise.
- **Build:** `publication_build.py` writes `reportkit-profile.tex` from the
  profile's declared keys only, and passes the patterns to
  `inspect_pdf.py --forbid-text`. The inspector searches
  whitespace-normalised page text, reports `RK_RELEASE_FORBIDDEN_TEXT` once
  per pattern with every page, and fails only at error severity.
- **Check:** `reportkit check` reports `RK_CONFIG_RELEASE` for a bad
  pattern, and `RK_STATUS_IN_SOURCE` (info) for a draft marker in a
  direct-TeX `\setreportkitversion` when the profile has no status.

**Deviations from §4 A1:**

- **No default status.** An absent `status` keeps today's footline
  (version shown); no `"Draft"` default. Otherwise every existing deck's
  footer would change on upgrade.
- **Footer size unchanged** (8 pt, about 13 pt at 10 inches, against the
  review's 10–11 pt). The footline uses `\RKTokPresentationSourceFont`,
  which also sets reference items under the `readable_source` constraint.
  Shrinking it would shrink references. A separate footline token can come
  with A8 if wanted.
- **Venture with a brand logo:** the logo replaces the footer text, so
  neither the running title nor the status is shown there. Release safety
  does not depend on the footer: the text gate covers the whole PDF.
- **Quoting:** the YAML subset does not process escapes in double-quoted
  strings. Patterns that contain a backslash must be single-quoted (for
  example `'\[T\]'`). This is documented in `presentation-authoring.md`.

**Verification:**

- `tests/test_release_status.py`: 12 tests, all passing. They cover:
  - profile resolution, and refusal of a bare `status:`;
  - pattern and severity resolution, and the bad-pattern error;
  - the source advisory;
  - the staged file;
  - forbidden-text pages and blocking;
  - executive and venture footlines without a profile, with a draft
    profile, and with a release profile.
- **End to end** on a copy of the course's Week 1 project, with draft and
  release profiles added:
  - the draft build passes and reports the markers as info on pages 1–16
    and 18 (and `[T]` on 16);
  - `--profile release` fails with `RK_RELEASE_FORBIDDEN_TEXT` on pages 1
    and 16, where the title subtitle and licence slide still carry
    "DRAFT";
  - the longest footer ("Synthetic examples · Week 1 · Reproducible
    workflow · DRAFT for human verification") is one line ending at 92 mm.

### A2 — slide tables with a floor

**Shipped:**

- **`slidetable`** (`reportkit-presentation.sty`):
  `\begin{slidetable}[width=…,caption=…,source=…,note=…]{roles}`.
  - The first row is the header, bold white on an `Ink` band. Body rows have
    no rules or striping; a 0.5 pt `Hairline` closes the table.
  - Column roles: `t` text, `n` numeric (right), `i` identifier (monospace,
    regular weight in the body, sans in the header), `c` centred; `l`/`r`
    are accepted as `t`/`n`. Any other letter is `PRESENTATION_TABLE_COLUMN`.
  - `width=auto` gives the full measure (144 mm) for three or more columns
    and the prose measure (110 mm) for two. Tables are always flush left at
    the 8 mm margin.
  - Caption and source use the phase-2 run-in line, numbered `Table N.`
    (the slides caption hook now takes a counter and a name).
- **Floor tokens** in both slide adapters (sentinels in `reportkit-core.sty`):
  `\RKTokPresentationTableFont` 10/12 pt, `TableHeadFont` 9/11 pt,
  `TableRowStretch` 1.2, `TableColSep` 2 mm, `BodyBottom` 82 mm. No path
  scales a table.
- **Overflow:** `PRESENTATION_TABLE_OVERFLOW` (error), in two forms:
  - Width, on the first pass: the natural width at the table font is
    compared with the measure.
  - Height, on the second pass: each table writes its bottom (after the
    caption line) to the aux file with `\savepos`. The next pass compares it
    with the body bottom, and only when the row count and table height still
    match, so a stale aux file never raises a false error. The message gives
    the overflow in mm and the rows that fit: rows − ⌈overflow / row
    height⌉.
- **`\RKKey{…}`:** a filled `Accent` band (0.6 mm padding, kerned so the
  value keeps its column edge), white text, bold unless the current family
  is mono. A second key on the same page logs `PRESENTATION_KEY_MULTIPLE`
  (warning). Keys are not counted while the table is being measured.
- **`\RKKeyNote{…}` / `note=`:** a run-in prefix on the next caption line
  (`Highlighted: … · Table 1. …`). With no caption it stands alone.
- **Contract:** `slidetable` (composition) and `RKKey`/`RKKeyNote`
  (commands) are registered for `presentation`, `since` 1.11.0,
  `experimental`. The contract parser now reads `+b` as the collected
  environment body, not an argument.

**Deviations from §4 A2:**

- **No `TableMinRowHeight` token.** Row height follows from the table font
  and `TableRowStretch` (array struts are 0.7/0.3 of the stretched
  baseline, about 5.1 mm per row). A separate minimum adds nothing.
- **`tabular*`, not `tabularx`.** Columns are natural width, with extra
  space spread between them. This keeps numeric right edges exact (AC4,
  ± 0.3 pt) and avoids wrapping cells.
- **Tabular figures:** Libertinus Sans figures are already tabular, so no
  font feature is set.
- **Mono size:** `i` cells render at 8.8 pt, because Libertinus Mono is
  loaded scaled to match the sans x-height. The 9 pt floor test covers
  text, numeric and header cells.
- **AC4 key colour:** the key is white bold on an `Accent` fill, not bold
  `Accent` text, so that it survives greyscale (the review's
  colour-alone concern).
- **Markdown filter deferred.** `slide-tables.lua` (pipe table to
  `slidetable`, with `.key` spans to `\RKKey`) is not in this change. The
  course decks are direct TeX, so they can adopt `slidetable` now. The
  filter can follow with A9.

**Verification:**

- `tests/test_slide_tables.py`: 13 tests, all passing. They cover:
  - the flush-left Ink band covering the header only;
  - the 144/110 mm measures;
  - shared numeric right edges (± 0.3 pt);
  - mono `i` cells and the size floor;
  - key fill and bold;
  - the run-in caption with the key note, and without one;
  - 11 rows failing with "at most 7 fit";
  - 6 rows fitting in both themes;
  - the width overflow, the unknown role, and the second-key warning.
- `tests/test_agent_contract.py`: a new test for `+b` parsing.
- `reportkit docs --check` passes.
- A rendered check of the executive frame shows the table, key and caption
  line as specified.
- **Full suite:** the first run found one new failure. The layout caption
  test caught a stray leading "·" on captions without a key note: the empty
  prefix was defined `\long`, so the `\ifx` test against `\@empty` never
  matched. After the fix the presentation suites (layout, tables,
  compositions, authoring) pass: 47 tests. The other 23 failures and errors
  are the pre-existing baseline set.

### A3 — takeaway and prompt bar

**Shipped:**

- **Keys:** `takeaway={…}` and `prompt={…}` on `assertionslide` and
  `evidenceslide`. The prompt label is "Predict" on `role=question` frames
  and "Your turn" otherwise (always "Your turn" on `assertionslide`).
- **Look:** a Surface band across the measure, with the bold Accent label
  run in before the text. It uses the new tokens `\RKTokPresentationBarFont`
  (10/12 pt, the body-small size), `BarPadding` (2 mm) and `BarGap` (2 mm),
  set in both adapters. The text ends with a strut, so the band's height
  does not depend on descenders.
- **Placement:** the bar is built at the end of the environment and placed
  at shipout (`shipout/foreground`) with its bottom on
  `\RKTokPresentationBodyBottom` (82 mm), at the frame's left margin. It is
  outside the frame's vertical list, so top anchoring is unchanged and two
  lines grow upward.
- **Errors:**
  - `PRESENTATION_BAR_CONFLICT`: both keys on one frame.
  - `PRESENTATION_BAR_TOO_LONG`: more than two lines, counted with
    `\prevgraf`.
  - `PRESENTATION_BAR_COLLISION`: content reaches the bar or the gap above
    it. The content bottom is written to the aux file with `\savepos`
    (the A2 pattern) and checked on the next pass, only while the stored
    bar height still matches. The message gives the overlap in mm.
- **Fill audits:** each bar logs `REPORTKIT-PRESENTATION-BAR=page N; top
  …mm; bottom 82mm`.

**Deviations from §4 A3:**

- **Fill exclusion is a log record.** There is no fill computation yet (it
  arrives with A8's `RK_SLIDE_SPARSE`). The bar is placed outside the
  frame's content and logs its page and extent, and A8 should read that
  record.
- **Two-line limit is an error.** The spec gives one or two lines; the
  limit is enforced (`PRESENTATION_BAR_TOO_LONG`) rather than left to
  review.

**Verification:**

- `tests/test_presentation_bar.py`: 14 tests, all passing; the fixture
  tests run in both themes. They cover:
  - the bar bottom at 82 mm, and no bar without a key;
  - one-line baselines equal across frames (± 0.3 pt);
  - a two-line bar growing upward;
  - labels by role;
  - the log record;
  - a collision with eight body lines, and three lines passing;
  - the conflict and too-long errors.
- Rendered executive question frame ("Predict") and venture two-line
  assertion frame checked visually.
- The presentation, table, bar, contract and release suites were run
  (`test_agent_contract.py` included). The only failures are the three
  baseline `test_agent_contract.py` tests. One of them,
  `test_registry_is_complete_and_preserves_legacy_inventory`, already
  expected 139 commands and 53 compositions against 140/54 on main before
  this sprint; it now reads 142/55 with the A2 primitives. It is left
  failing rather than re-baselined without an audit of the earlier drift.

**Fix to A2:** `\RKKey` and `\RKKeyNote` were defined with `\newcommand`,
which the contract registry does not scan, so they were missing from the
generated contract. They are now `\NewDocumentCommand`s, with their
contract blocks adjacent, and appear in `primitive-contract.md`.

### A5 — code surface

**Shipped:**

- **`slidecode`** (`reportkit-presentation.sty`), a verbatim environment.
  - It needs a `[fragile]` frame. The body is captured with fancyvrb's
    scanner to `\jobname-slidecode-N.tmp`, as `codeblock`'s keep=auto path
    does, then set with `\lstinputlisting` in the `rkslides` listings style.
  - **Options:** `language`, `command` ("Run:" line above the code),
    `output` ("Expected:" line below), and `caption`/`source` (run-in
    `Listing N.`).
  - The options are read by the environment with the line end active, not
    by xparse. xparse's look-ahead for a missing `[` read the first code
    line onto the `\begin` line. Its contract therefore lists no arguments
    and documents the options in the description.
- **Surface:** the `rk/slides/code` tcolorbox style. It has a white fill, a
  `Hairline` frame at `CardRuleWidth`, a 2 pt `Muted` west rail, card
  padding left and right, and 2 mm top and bottom (new token
  `CodePaddingY`).
- **Font tokens:** `\RKTokPresentationCodeFont` (11/12 pt nominal; glyphs
  render at 9.7 pt because Libertinus Mono is scaled) and `CodeColor`
  (`Ink`), in both adapters.
- **Palette:** keywords `Accent`, comments `Muted`, everything else `Ink`.
- **Checks:**
  - `PRESENTATION_CODE_TOO_LONG` (warning) above eight lines.
  - `PRESENTATION_CODE_OVERFLOW` (error) for a line wider than the box. The
    check counts characters (tabs as 4) times the measured mono advance,
    against the box's text width, and names the line and the characters
    that fit (66 on the executive measure).
  - `PRESENTATION_CODE_OVERFLOW` for a block below the body area, on the
    second pass, using the aux-file pattern from A2.
- **`\RKCode{…}`:** `\ttfamily` in `CodeColor`, at the surrounding size.
- **Pandoc and `codeblock` on slides:**
  - `Shaded` becomes the same surface, and `Highlighting` uses the code
    font.
  - The keyword, control-flow, import and number tokens become `Accent`,
    and comment and documentation tokens become `Muted`. Alert and error
    tokens are unchanged.
  - The `reportkit` listings style becomes `rkslides`, so `codeblock`
    takes the code font, the palette and no wrapping.

**Deviations from §4 A5 / 2026-12-10 §5.7:**

- **No bold keywords, no italic comments:** Libertinus Mono has neither
  weight nor italic, and font substitution would only log warnings.
- **`codeblock` keeps its own box** (Surface fill with a language badge) on
  slides. Only its font, palette and wrapping change. Authors who want the
  slide surface use `slidecode`.
- **No log scan for Pandoc overflow:** a long line in a Markdown code
  block is still only an overfull hbox in the log. Reporting it as
  `PRESENTATION_CODE_OVERFLOW` belongs with A8's render-QA lints.

**Verification:**

- `tests/test_slide_code.py`: 13 tests, all passing; the fixture tests run
  in both themes. They cover:
  - AC6: the box spans the measure from the text margin, mono at ≥ 9.5 pt,
    keywords in the theme Accent, no wrapped lines;
  - the Run and Expected lines and the Listing caption;
  - inline `\RKCode`;
  - the eight-line warning;
  - the wide-line error (98 characters, 66 fit);
  - the second-pass height error;
  - Pandoc `Shaded` restyled;
  - `codeblock` with the slide code font and Accent keywords.
- A rendered executive frame was checked visually.
- **Bug found on the way:** `2\RKTokPresentationCardPadding` expands to
  `23.5mm`, not twice 3.5 mm. The width check now subtracts each length
  separately.

### A4 — in-frame reveal and handout

**Shipped:**

- **`answer` environment** (`reportkit-presentation.sty`), valid only
  inside `evidenceslide[role=question]` (a local flag set by
  `evidenceslide`). Its content sits in Beamer's `uncoverenv<2->`, so the
  space is reserved on page 1 and the answer appears on page 2. Both pages
  carry the same frame number. It is headed by an Accent "ANSWER" kicker.
- **Pairing:** the environment clears the pending question and records the
  frame. An `answer` or `consequence` frame directly after it raises
  `PRESENTATION_QUESTION_ANSWERED_TWICE`. `answer` elsewhere raises
  `PRESENTATION_ANSWER_OUTSIDE_QUESTION`.
- **Handout:** a new `presentation` section in `publication.yaml` (and in
  profiles) with `mode: slides|handout` and `require_notes` (used by A7),
  resolved by `resolve_presentation`. The build always writes
  `reportkit-class-options.tex`; for handout it holds
  `\PassOptionsToClass{handout}{beamer}`. `reportkit-slides.cls` inputs it
  before loading Beamer.
- **AC10** in the 2026-12-10 spec now reads "frame count unchanged".

**Deviations:**

- **Options file, not a command-line option.** Beamer reads `handout` only
  as a class option. A file next to the build keeps the staged
  `publication.tex` unchanged and works for direct-TeX and Markdown decks
  alike.
- **Same output name.** A handout build writes the same PDF name as the
  live build. The docs tell authors to give the handout profile its own
  `output.directory`.
- **No regression helper changed:** none compared page counts.

**Verification:**

- `tests/test_presentation_answer.py`: 7 tests, all passing. They cover:
  - live: 3 pages for question plus claim, the answer only on page 2, the
    same footer number, and no layout shift;
  - handout: 2 pages, with the answer;
  - the outside and twice errors;
  - profile resolution and validation;
  - the options file.
- **End to end** on the scratch copy of course Week 1 with a `handout`
  profile: `reportkit build --profile handout` exits 0, the staged options
  file holds the handout option, and the PDF has 18 pages. This deck has
  no overlays.

### A7 — speaker notes sidecar

**Shipped:**

- **`\speakernote[answer,failure,command,handout]{text}`**
  (`reportkit-presentation.sty`) stores its fields in globals and draws
  nothing.
  - The fields are cleared at `env/frame/before`, so a note belongs to one
    frame and survives that frame's overlay pages.
  - A second note in a frame warns `PRESENTATION_NOTE_REPLACED`.
- **Records:** at each shipout (`shipout/before`), an `\immediate` write
  adds one JSON line per page to `\jobname.rknotes.jsonl`. Each line holds
  page, frame number, title, evidence role, surface role and the note.
  - Strings are escaped for JSON in expl3.
  - Titles are captured in `\rkpresentation@placeheader` with
    `\protected@xdef`, so plain frames record their real title.
  - Surface roles come from wrapping `\RKTokPresentationSurface` at begin
    document. `referenceslide` records `reference`, so it is exempt.
- **`reportkit.speaker_notes`:** folds pages into frames, turns the TeX
  strings into plain text, lists content frames without a note, and renders
  Markdown.
- **Build:** a new stage after inspection writes `<slug>-notes.json` beside
  the PDF and records `speaker_notes` in the build report. With
  `presentation.require_notes` it adds `RK_NOTES_MISSING`: a warning, or an
  error that fails the build under `release`/`final`.
- **CLI:**
  - `reportkit notes [pdf] [--out FILE] [--json]` is in the command
    contract, and the OpenAI tool bundle is regenerated.
  - `reportkit check` reads the last build's sidecar for
    `RK_NOTES_MISSING`. With no build it reports `RK_NOTES_UNCHECKED`
    (info), and a bad `presentation` section gives
    `RK_CONFIG_PRESENTATION`.

**Deviations:**

- **Notes are checked in the build as well as in `check`.** Frames exist
  only after TeX runs, so `check` can judge only the last build's sidecar;
  the build judges the deck it just made.
- **Metric frames are exempt** along with title, divider, closing and
  reference frames: they use a non-content surface role.
- **No notes PDF** (the spec leaves it as a later item).

**Verification:**

- `tests/test_speaker_notes.py`: 8 tests, all passing. They cover:
  - sidecar frames, fields and folded overlay pages;
  - titles with quotes and commands;
  - surfaces (title, reference);
  - missing-note frames;
  - a byte-identical PDF with and without notes, with dates pinned by
    `SOURCE_DATE_EPOCH` and the path-derived trailer `/ID` normalised;
  - the Markdown;
  - the build stage writing the sidecar, warning on draft and failing on
    release.
- **End to end** on the scratch copy of course Week 1 with one note and
  `require_notes` in the draft profile:
  - the build passes, writes the sidecar, and reports 11 `RK_NOTES_MISSING`
    warnings;
  - `reportkit notes` prints the Markdown;
  - `reportkit check` reports the same 11.

### A6 — equal-height card rows

**Shipped:**

- `\carditem` measures each card's natural inner height and keeps the
  running maximum for its row. At each row end, and for a partial last
  row, the maximum is written to the aux file as
  `\rkpresentation@cardrowrecord{grid}{row}{sp}`.
- On the next pass every card in the row is set in
  `\parbox[t][<h>][t]`, where `<h>` is the largest of the previous pass's
  row maximum, the card's own height, and the theme minimum. Text stays
  top-aligned.
- `PRESENTATION_CARDGRID_OVERFLOW` (warning): the grid bottom is written
  with `\savepos` and checked on the next pass.
- **Bug fix found by the new tests:** two-column grids stacked one card per
  line. `\dimexpr` rounds the card-width division to the nearest sp, so
  two cards plus the gutter could come out 1 sp wider than `\linewidth`.
  The width is now 1 sp less per card.

**Deviations from 2026-12-10 §5.3:**

- **Second-pass record, not an in-body measure pass.** Running the body
  twice inside one pass would duplicate any side effects in card bodies.
  The aux record reuses the A2/A3 pattern, and card bodies run once per
  pass.
- **No `CardMinHeightWide` or `CardHeadingFont` tokens.** All column
  counts keep `CardMinHeight` (22 mm), and the heading keeps its current
  font. The review's issue was unequal rows, not the minimum.

**Verification:**

- `tests/test_cardgrid_rows.py`: 6 tests, all passing. They cover:
  - AC3 (equal row heights within 0.5 pt, none below the minimum) in both
    themes;
  - rows sized independently;
  - two-column rows staying on one line;
  - numbered ordinals not doubled;
  - the overflow warning.
- The composition, density-fixture and venture suites pass.

### A8 — render-QA lints and contact sheet

**Shipped:**

- `python_scripts/reportkit/slide_lint.py` holds the five lints from the
  table above, built on PyMuPDF.
  - `inspect_pdf.py` runs them when the build log's `REPORTKIT-SELECTED`
    marker names the presentation type (`--slide-lints auto|on|off`).
  - `--release` raises `RK_SLIDE_BOX_OVERLAP` to an error. The build
    passes `--release` for strict profiles. `reportkit inspect` takes
    `--slide-lints` and `--release`, and a strict `--profile` implies
    `--release`.
- **The theme logs its geometry.**
  - At the start of the document, `REPORTKIT-PRESENTATION-LINT` records
    the Beamer text margins, the body bottom and the three new tokens:
    `LintSparseBottom` (55 mm), `LintSparseWords` (30) and
    `LintMinTextSize` (8 pt).
  - Each page logs `REPORTKIT-PRESENTATION-PAGE=page N; surface S`.
  - The lints read these, and the A3 bar records, from the log. TeX's
    79-column wrapping is undone first.
- **Exclusions:**
  - Text that starts below the body bottom is the footer.
  - Only `content` surfaces are checked for sparseness.
  - A bar counts as filling the bottom of the page.
  - Open paths (arrows, rules) are not boxes.
  - Drawings cut by a clip path, such as pgfplots hatch tiles, are
    dropped.
- `reportkit render --contact-sheet --scale 0.5` composes the selected
  pages on one PDF page, renders it at `scale × dpi` to
  `contact-sheet.png`, and records it in `pages.json`.

**Deviations from §4 A8:**

- **`RK_SLIDE_SMALL_TEXT` uses 8 pt, not 9 pt.**
  - Captions (8.4–8.5 pt) and annotations (8 pt) are theme roles. Most of
    them would fire at 9 pt.
  - The 9 pt floor still applies to slide tables, where A2 enforces it
    when TeX runs. The render lint catches type smaller than any theme
    role: the review's 7 pt `\scriptsize` cells, small code and diagram
    labels.
  - Both values are tokens.
- **The margin check measures letters and digits.**
  - It runs from the first letter or digit of a span to the last, with
    1 mm tolerance.
  - microtype hangs a closing full stop into the margin on purpose. Large
    type overshoots its advance box by a fraction of a millimetre: venture
    titles start 0.4 mm left of the margin.
  - The first version used the span box. It flagged two titles with no
    Overfull box: Week 4 p. 10, and the venture example's p. 2. Both stop
    with a hanging full stop.
- **The bottom check uses the baseline.** It tests the baseline, not the
  font box. A descender may reach into the bottom margin; a baseline
  below the body bottom (plus 1 mm) is an error.
- **Duplicate text counts only whole sentences**, split at sentence ends
  and line breaks. Contained sentences count too. A line fragment ("What
  changes when you") recurring inside a longer sentence is not reported.
- **The Pandoc code-overflow log scan** deferred from A5 is still not
  done. `RK_SLIDE_TEXT_OUTSIDE` catches the visible result: code past the
  margin.

**Verification:**

- `tests/test_slide_lints.py`: 17 tests, all passing. They cover:
  - a clean page, and one page per code;
  - nested and touching boxes, which are not overlaps;
  - hanging punctuation, which is not outside the margin;
  - clipped pattern tiles;
  - footer chrome;
  - sparseness with a bar and on a divider;
  - parsing a wrapped log;
  - built decks in both themes, with log geometry and surfaces;
  - no lints without a presentation marker;
  - `--release` failing on an overlap;
  - the contact-sheet size.
- **The phase-2 course PDFs** (229 pages, executive, run without logs, so
  default geometry):
  - `RK_SLIDE_BOX_OVERLAP` fires only on Week 4 p. 4, the known overlap.
  - `RK_SLIDE_TEXT_OUTSIDE` does not fire.
  - `RK_SLIDE_DUPLICATE_TEXT` fires on Week 3 p. 5 ("Conceptual diagram;
    not to scale." twice, as the review noted) and on Week 8 p. 2, where
    the title is repeated in the dialogue.
  - `RK_SLIDE_SMALL_TEXT` fires 4 times: 7 pt SQL on Week 3 p. 12, and
    7.9 pt diagram labels.
  - `RK_SLIDE_SPARSE` fires 119 times. These decks predate A3's bars, and
    this is the review's sparse-slide finding.
- **The venture example** builds and passes, with these warnings:
  - `RK_SLIDE_SMALL_TEXT` on the matplotlib chart labels (4.3–5.6 pt) and
    on the 4.8 pt word in the Lumiquay logo mark. The lint measures text
    inside included graphics too, so a logo with live text is reported.
    That is a known false positive, and the warning is the only
    consequence.
- **End to end:**
  - `reportkit build` on a scratch copy of Week 1 passed with 6
    `RK_SLIDE_SPARSE` warnings in `build-report.json`
    (`pdf_inspection.slide_lints`).
  - `reportkit inspect --profile release` reported `release: true`.
  - `reportkit render --contact-sheet` wrote an 18-page sheet. The sheet
    was viewed only to check that the rendering worked; it is not a
    recorded visual review of the deck.

### A9 — docs and closing audit

**Docs audit.** `references/presentation-authoring.md` now has a section
for each item §4 A9 lists:

- table floor and column roles ("Slide tables");
- the bar ("Takeaway and prompt bar");
- answer and handout ("In-frame answers and handouts");
- code surface ("Code on slides");
- "Speaker notes";
- release profile and forbidden text ("Footer, draft status, and
  release").

It also adds "Card rows" (A6) and "Render-QA lints" (A8).

**AC9 (contracts and examples):**

- Both adapters define every new token: the
  `\RKTokPresentation*` sentinels raise an error if a theme omits one, and
  both themes build.
- `pytest` gives 946 passed, with the 17 failures and 4 errors that were
  already on main before the sprint (bibliography, book, contract-count
  and pipeline-selection tests). No new failure. The 3 failures in
  `publication_pipeline/tests` are unchanged.
- **Neither example built on main before this sprint.** This was not
  caused by Sprint A: the pre-#89 engine fails the same way. The causes:
  - `executive-presentation`:
    - its Markdown `evidenceslide` used `claim:` after the argument was
      renamed `headline`;
    - `fig-recommendation.tex` used `\vspace`, an `RK_LOCAL_STYLE` error.
  - `executive-presentation-density`:
    - a kicker, a two-line compact assertion and a deck line measure
      68.50 pt against the 68.29 pt (24 mm) envelope. That combination
      cannot fit the executive tokens, which date from September (#55).
    - The "Two-line assertion" frame now shows the compact state without
      a deck. The "Process" assertion is shorter.
  - Both examples now build. There are no new warnings, and no change in
    warnings between the pre-sprint engine and this branch for the same
    sources.

**AC10 (content invariants).** The fixed example sources were built on the
pre-sprint engine (`38cdf65~1`) and on this branch. For both examples, the
frame count, the page count (10 and 10), the `pdftotext` word sequence,
the font list and the warning list are identical.

**Defects found and fixed during the audit.** Both predate the sprint and
appear identically on the pre-sprint engine.

- **Column compositions rode into the header.**
  - `comparison` and `threepart` used Beamer `[T]` columns. They raise
    their content by 1ex and rely on interline glue, which the bounded
    headers suppress (`\nointerlineskip`). A box added in vertical mode
    also gets no `\parskip`.
  - The first column heading sat 3.2 mm above where a paragraph starts.
    On an `evidenceslide` it printed over the EVIDENCE label (executive
    example p. 2).
  - The two environments now use `[t]` columns, after `\par\vskip\parskip`.
    `visualtext` keeps `[T]`: it aligns a figure with a text column.
  - `tests/test_column_compositions.py` has 3 tests. In both themes, the
    column heading's baseline equals a plain paragraph's, in assertion
    and evidence slides. The heading clears the label.
- **Full visuals started at the canvas edge.**
  - #89 anchored `fullvisual` and `architectureslide` to the top of the
    text area. With no header, the visual began about 2 mm from the top
    (example pp. 3, 4, 8 and 9).
  - The visual now starts at the theme's header origin, through
    `\rkpresentation@toorigin`, shared with `\rkpresentation@placeheader`.

**AC11 (visual review).** Contact sheets were rendered and viewed for:

- the layout acceptance fixture;
- both examples;
- a scratch copy of the course's Week 1 deck, built on this branch.

The Week 1 copy's review is recorded with `reportkit review
--visual-review done`. The review was made at contact-sheet scale, with
full-size pages opened where the lints pointed. It found:

- the two defects above, now fixed;
- no overlap, clipping or footer problem in the Week 1 copy. Its 8 pt
  practice table on p. 7 is content for Sprint B.

**Follow-ups (not done here):**

- **Executive example figures.** The overlap lint finds four real defects
  that predate the sprint:
  - the loop's boxes overlap by 1.4 mm (p. 4);
  - "Forecasting" crosses a quadrant (p. 5);
  - the matplotlib y-axis label is clipped and crosses the frame (p. 6);
  - "decision gate" collides with "Build" (p. 8).

  Each needs a figure fix in the example (or in `reportflow`'s node
  spacing). They are warnings, not errors.
- **Density example bodies.** The Markdown manuscript gives the
  process, capability, rule and comparison frames only headers. The
  bodies exist only in `report.tex`.
- **`RK_SLIDE_SMALL_TEXT` and logos.** The lint reports live text inside
  included logos (venture example).
- **The A2 Markdown filter** (`slide-tables.lua`) is still deferred.

**Code review of the sprint diff** (`b3ef208..HEAD`; five findings, all
fixed, each with a test):

- `check` crashed on an invalid config. The notes check resolved the
  output root unguarded. It now resolves it only when notes are required,
  and catches `ValueError`.
- `PRESENTATION_NOTE_REPLACED` fired falsely on overlay frames. The warning
  now compares Beamer's `\beamer@slideinframe` with the pass that set the
  note.
- `tex_to_text` dropped escaped braces. Escaped characters now become
  private-use placeholders before braces are stripped.
- `reportkit inspect --profile release` skipped `release.forbid_text`. It
  now applies `resolve_release` on both the subprocess path and the
  in-process path.
- Venture footlines with a logo lost the running title and status (A1).
  `\rk@footlineextra` now follows the logo.

Second review pass:

- Fixed: a `forbid_text` pattern that starts with `-` was parsed by
  argparse as an option. Both the build and `reportkit inspect` now pass
  `--forbid-text=<pattern>`.
- Fixed: slidecode tabs. fancyvrb's capture wrote each tab as eight
  spaces, while listings declared `tabsize=4`. The capture now writes the
  tab itself; listings sets it to the next stop of four, and the width
  scan counts to the same stop. A test checks that the rendered position
  matches.
- No change: the card-row positions are not stale after row heights are
  equalised. Every combined build starts from a fresh aux, and the grid
  bottom recorded on pass 2 matched pass 3 to the scaled point.
- No change: `RK_SLIDE_TEXT_OUTSIDE` is an error in draft builds as well
  as release builds. That is what AC8 specifies: text off the slide is a
  defect at any stage.

Review of the course draft built on this engine (12 decks, 229 pages,
`8c22d1d`):

- The slide checks reproduce the draft's manifest: no text outside the
  page, no box overlaps, small text on Week 3 pp. 5 and 12, Week 4 p. 5 and
  Week 6 p. 21, and one repeated sentence on Week 8 p. 2.
- Fixed (engine): visual + text frames were centred vertically, so their
  starting height varied with the visual. On Week 3, p. 13 sat about
  10 mm lower than p. 4. `visualtext`, `chartslide`, `tableslide` and
  `agendaslide` now start at the header origin; a test pins all four to
  the assertion header's cap height in both themes.
- Content, for the course: single-row card grids leave most of the slide
  empty (Week 1 pp. 3–4 and 10–12, and most weeks); message slides that
  carry dialogue or several paragraphs centre vertically, so their
  headings move from slide to slide (Week 4 pp. 2–16); Week 1 p. 7 sets a
  ten-row table at 7.97 pt.

Review of the Sprint B part 2 build (`b2efe57`, 2026-12-22):

- Pivoted case tables set the dates only in the caption ("Left:
  2024-01-01. Right: 2024-01-02.") and repeat the column names; two-block
  tables say "Read down the left block, then the right". Added:
  `slidetable` `groups=`, a labelled group row in the band and hairlines
  between groups.
- Code excerpts quoted from inside functions kept their source
  indentation; Week 1 p. 12 started 8 to 12 columns in. Added: `slidecode`
  strips the common indentation. listings ignores `gobble` for
  `\lstinputlisting`, so the capture is rewritten to a second file.

