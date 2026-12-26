# Changelog

All notable changes to ReportKit are documented here. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/en/1.0.0/); versions are git
tags on this repository, not a published package registry.

## [Unreleased]

## [1.12.0] - 2026-12-26

### Added
- `RK_SLIDE_LOW_CONTRAST`: slide text below 4.5:1 against the colour behind
  it, or below 3:1 from 14 pt up. A warning; an error on `release`/`final`.
  Themes set the minimum with `\RKTokPresentationLintMinContrast`.
- `release.forbid_placeholders: true` fails a release build on unfinished
  text such as "TBC" or "[fill in]" (`RK_RELEASE_PLACEHOLDER`).
  `reportkit init` turns it on; existing projects do not change.

### Changed
- The executive theme's `Decision` amber is darker, `#9C5420` instead of
  `#C26A2D`, so it can be read at text sizes (5.67:1 on white, was 3.89:1).
- `release.forbid_text` also searches diagram descriptions and the document
  metadata. A project whose title or description holds a listed marker now
  fails its release build.

### Fixed
- `RK_SLIDE_BOX_OVERLAP` measures letters instead of the font's full line
  box, so a label that fits inside a thin bar no longer fails a release.
- `scripts/setup_tex.sh` enables the Libertinus font maps. pdfLaTeX reports
  failed on a fresh machine without them. The script and its `--check` now
  also compile a pdfLaTeX document.
- `references/accessibility-tagging.md` describes how diagram descriptions
  work today, and what they do not do in an untagged PDF.

## [1.11.0] - 2026-12-25

1.10.0 was never tagged. Some entries below were already in the commit tagged
`v1.9.3`, which this file listed as unreleased.

### Added
- `document.front_matter: compact` for Markdown technical reports, meant for
  short handouts.
  - The text starts on page 1 under a title block, with no title, licence or
    contents pages.
  - Sections no longer open a new page. The licence closes the document.
  - The default, `full`, is unchanged.
- `RK_SLIDE_UNREADABLE_TEXT` (error): slide body text below a 6 pt floor
  now fails the build and `reportkit inspect` under every profile.
  - It catches slide bodies scaled down to fit. Text between 6 pt and 8 pt
    still gets the `RK_SLIDE_SMALL_TEXT` warning.
  - Runs of one or two characters, such as math scripts, and text inside an
    imported figure, such as a logo or screenshot, only warn.
  - Themes set the floor with `\RKTokPresentationLintUnreadableTextSize`.
- `slidetable` column groups: `groups={1, 3=2024-01-01, 3=2024-01-02}`.
  - Labels form a row above the header, inside the band.
  - A hairline separates the groups through every row.
  - Unlabelled spans (`groups={3,3}`) mark the two blocks of one series.
  - Spans that miss a column stop the build with
    `PRESENTATION_TABLE_GROUPS`.
  - Pivoted tables no longer need the dates in the caption.
- `slidecode` strips the indentation its lines share, so an excerpt
  quoted from inside a function starts at the box's edge.
  - The width check counts the stripped lines.
  - Only whole tab stops are stripped when the block has tabs.
  - `dedent=false` keeps the indentation as written.
- Render-QA lints for slide decks in `reportkit inspect` and every build:
  `RK_SLIDE_TEXT_OUTSIDE` (error), `RK_SLIDE_BOX_OVERLAP` (warning; error
  on `release`/`final`), `RK_SLIDE_SPARSE`, `RK_SLIDE_SMALL_TEXT`
  (warnings) and `RK_SLIDE_DUPLICATE_TEXT` (info).
  - The thresholds are theme tokens, and the theme logs them with its
    margins.
  - New flags: `inspect --slide-lints auto|on|off` and `--release`.
- `reportkit render --contact-sheet --scale 0.5` writes one tiled
  `contact-sheet.png` for the 50% zoom check.
- Equal-height card rows: every card in a `cardgrid` row takes the height
  of the row's tallest card (settled on the second TeX pass), and a grid
  below the body area logs `PRESENTATION_CARDGRID_OVERFLOW`.
- Speaker notes: `\speakernote[answer=…,failure=…,command=…,handout=…]{text}`
  in a frame draws nothing; the build writes `<slug>-notes.json` beside the
  PDF (one entry per frame, overlay pages folded), and `reportkit notes`
  prints it as Markdown. `presentation.require_notes: true` reports content
  frames without a note as `RK_NOTES_MISSING` in the build and in
  `reportkit check` (warning; error under release/final).
- In-frame answers: `\begin{answer}…\end{answer}` inside
  `evidenceslide[role=question]` reveals the answer on the frame's second
  overlay page, with its space reserved. It satisfies the question–answer
  rule; a following answer/consequence frame is
  `PRESENTATION_QUESTION_ANSWERED_TWICE`, and `answer` elsewhere is
  `PRESENTATION_ANSWER_OUTSIDE_QUESTION`. A new `presentation` section in
  `publication.yaml` takes `mode: handout` (Beamer's handout option: one
  page per frame, answers shown) and `require_notes`.
- Code on slides: `slidecode[language=…,command=…,output=…,caption=…,source=…]`
  sets verbatim code in a white, hairline-framed box with a Muted left rail,
  mono at the theme's code size (glyphs about 9.7 pt), keywords in Accent.
  `command` and `output` add "Run:" and "Expected:" lines. Code never wraps
  or shrinks: a line too wide (naming the characters that fit) or a block too
  tall for the frame is `PRESENTATION_CODE_OVERFLOW`; more than eight lines
  is the `PRESENTATION_CODE_TOO_LONG` warning. `\RKCode{…}` is inline mono.
  Pandoc `Shaded` blocks and `codeblock` take the same font and palette on
  slides.
- Takeaway and prompt bar for `assertionslide` and `evidenceslide`:
  `takeaway={…}` or `prompt={…}` adds a one- or two-line bar whose bottom
  sits on the body bottom of every frame. The prompt label is "Predict" on
  question frames and "Your turn" elsewhere. `PRESENTATION_BAR_CONFLICT`
  (both keys), `PRESENTATION_BAR_TOO_LONG` (over two lines) and
  `PRESENTATION_BAR_COLLISION` (content reaching the bar, second pass) are
  errors. Each bar is logged as `REPORTKIT-PRESENTATION-BAR` for fill
  audits.
- `slidetable` for presentation slides: one table treatment for both slide
  themes (bold white header on an Ink band, no body rules, a closing
  hairline, flush left on the full or prose measure). Columns are roles:
  `t` text, `n` numeric (right), `i` identifier (monospace), `c` centred.
  The table font (10 pt body, 9 pt header) is a floor: a table too wide or
  too tall for its frame stops the build with `PRESENTATION_TABLE_OVERFLOW`,
  which names the rows that fit. `\RKKey` marks the one key cell with a
  filled Accent band and bold text; `\RKKeyNote` (or `note=`) prefixes the
  run-in caption line, which reads `Table N.` for tables. The contract
  parser now accepts a collected environment body (`+b`).
- Release status and the release text gate. A profile in `publication.yaml`
  can set `status` (an empty string shows none) and `running_title`; the
  slide footline then reads footer · running title · status · page.
  `release.forbid_text` lists regular expressions that must not appear in
  the built PDF's text: a match (`RK_RELEASE_FORBIDDEN_TEXT`) fails the build
  under the `release` and `final` profiles and is reported as information
  otherwise. `reportkit check` flags a bad pattern (`RK_CONFIG_RELEASE`) and a
  draft marker hard-coded in a direct-TeX `\setreportkitversion` while the
  profile sets no status (`RK_STATUS_IN_SOURCE`, info). Decks without a
  profile status keep their current footline.
- `evidenceslide` takes a teaching role:
  `\begin{evidenceslide}[role=question]{…}`. The roles are `claim` (the
  default, unchanged), `question`, `answer`, `worked` and `consequence`.
  The role sets the header kicker and the label above the visual; the
  layout is the same for every role.
  - A `question` frame must be followed directly by an `answer` or
    `consequence` frame, or the build stops with
    `PRESENTATION_QUESTION_UNANSWERED`. An `answer` frame that does not
    follow a question stops with `PRESENTATION_ANSWER_WITHOUT_QUESTION`.
  - A `claim` headline ending in `?` logs the advisory
    `PRESENTATION_CLAIM_IS_QUESTION`. Existing decks still build; pick a
    role for each such slide to clear it.
- Quiz primitives (`latex_templates/reportkit-quiz.sty`): `\quiztf` true/false
  items to circle, a `quizmc` multiple-choice environment, and an `answers`
  option that turns the same source into an answer key. Worked example in
  `latex_templates/examples/quiz/`; the class loads the package
  under `technical-report`.
- A consumer `review-triage` skill (`skills/review-triage/SKILL.md`) for triaging
  external reviews of a rendered PDF against project source. `init` and
  `materialize` copy it to `<project>/.reportkit/skills/review-triage/`.
- An experimental `operator` theme for `technical-report` publications, with
  product identity and capability-grid primitives, breakable terminal and
  diff surfaces, Markdown line-macro rendering, accessible chart encodings,
  and a fictional canonical fixture. Pinned build and visual review remain
  release gates.
- Authors can now lock a publication's structure and look, recover that choice
  after a session reset, and build either Markdown or direct TeX through the
  same target gates. ReportKit saves the decision in `publication.yaml` and
  `.reportkit/intent.json`, scaffolds format-specific starters and composition
  briefs, and scopes authoring context to the selected target. The new
  `reportkit target` and `reportkit status` commands expose that saved state;
  `reportkit review` records page-level manual and visual review. Composition
  audits cover all six publication types, and the additive CLI contract is
  version 1.3.0.
- A Docker cross-host publication-build workflow, recommended on Windows and
  any host without a native TeX toolchain. `scripts/reportkit_container.py`
  is a stdlib-only host launcher (`scripts/rk_container/{staging,docker,results}.py`)
  that validates and streams a publication into the pinned toolchain image via
  `docker cp` (never a bind mount), runs it with no network access under a
  fixed non-root build user, and atomically installs the verified result;
  `toolchain/container_build.py` is the in-image entrypoint. Pipeline builds
  run the same check/build/render/inspect steps as a native build; the
  lower-level `--kind direct-tex` path compiles and diagnoses raw TeX with an
  optional legacy editorial audit. A gated release workflow
  (`.github/workflows/toolchain-release.yml`, `toolchain/release_gates.sh`,
  `scripts/image_release_manifest.py`) builds the image from a pinned Git
  context, runs in-image gates, pushes it under an immutable `sha-<commit>`
  tag, re-verifies the pushed digest on a clean runner, and only promotes the
  release tag once a human-run Windows gate
  (`scripts/cross_host_gate.py`) is uploaded and compared against the Linux
  result, behind a required-reviewers environment. New `.gitattributes` and
  `.dockerignore` keep engine text byte-stable across host checkouts and keep
  local/developer state out of the image build context. See
  [`references/docker-workflow.md`](references/docker-workflow.md).
- Fresh-clone agent instructions and a Debian/Ubuntu setup command that installs
  TeX and fonts and verifies both LuaLaTeX themes before drafting.
- `reportkit audit-editorial` compares a hand-authored feature article with
  a publication-specific visual brief. It detects a valid editorial class
  paired with missing columns, pull quotes, graphics, or exhibits, while
  explicitly leaving source fidelity and rendered-page review to the author.
  The feature authoring workflow now calls for this audit before delivery;
  the additive CLI contract is version 1.2.0.
- A new `featuretable` primitive (`reportkit-feature-article.sty`) for
  feature articles: wraps a hand-authored `tabularx`/`tabular` inside a
  `featureexhibit` and sets its font, color, row height and cell padding to
  new `\RKTokFeatureTableFont`/`Color`/`CellSep`/`RowStretch` theme tokens,
  so a table reads at the same proportion as its own `\imagecredit` line
  instead of at full body-text size. Feature articles have no other
  data-table primitive.
- A new `reportkit-algorithm-viz.sty` module (Phase 1 of the
  algorithm-visualization primitives spec): a shared nine-state algorithm
  vocabulary (`current`/`active`/`candidate`/`frontier`/`visited`/
  `resolved`/`discarded`/`blocked`/`unseen`) with theme-owned style tokens,
  plus `arraystate`, `windowstate`, and `algorithmtrace` for visualizing a
  data structure's state while an algorithm executes -- distinct from
  `algorithmblock`'s control-flow pseudocode.
- Phase 2 of the algorithm-visualization primitives spec, built on the above:
  `stackstate`/`queuestate` (`reportkit-algorithm-linear.sty`, sharing one
  internal linear-container renderer) and `graphstate`/`gridstate`
  (`reportkit-algorithm-graph.sty`).
- Phase 3 of the algorithm-visualization primitives spec: `intervalstate`/
  `heapstate` (`reportkit-algorithm-order.sty`, heapstate deriving its tree
  layout automatically from array index), `dptable`
  (`reportkit-algorithm-dp.sty`), and `dagstate` (appended to
  `reportkit-algorithm-graph.sty`, with an indegree badge and dependency
  edges reusing `reportnetwork`'s existing edge style).
- P3 algorithm-visualization extensions in `reportkit-algorithm-p3.sty`:
  `joinstate` for keyed/hash joins, `unionfindstate` for disjoint-set
  operations, `linkedliststate` for next-pointer traversal, and
  `recursiontree` for argument/return/memoization state.
- A new `algorithmblock` primitive (`reportkit-algorithms.sty`) for
  language-neutral algorithm/pseudocode, built on algorithmicx/algpseudocode
  (never the floating `algorithm` package) with ReportKit's own keyword
  palette and typography, plus `\AlgorithmInput`/`\AlgorithmOutput` metadata
  lines. Kept separate from `reportkit-code.sty`'s `codeblock` (executable
  source) and from `reportflow`/`reportstate` (process relationships).
- `reportkit init` now scaffolds a consumer publication project outside the
  engine clone, with optional bundled Libertinus font installation.
- The repository now includes the GPL-3.0-or-later license text.
- Dependabot, Ruff, and an advisory pip-audit gate now signal dependency and
  code-quality drift in CI.
- `reportkit build --mode sections` now accepts `--workers N` to build
  independent manuscript sections with a bounded thread pool instead of
  strictly serially (measured ~3.8x wall-clock speedup on 4 cores; see the
  tooling-hardening spec's F2 entry). `--workers 1` (the default) is
  unchanged serial behavior; `--workers 0` or negative is now a structured
  error instead of being silently accepted.
- `reportkit render` now supports selected page/range rendering with DPI
  control, atomic output replacement, a JSON manifest, toolchain fingerprint,
  and structured missing-PyMuPDF diagnostics for the authoring feedback loop.
- Semantic callouts now accept optional replacement headings in safe Markdown
  directives and retain the legacy braced suffix form for TeX authors; the
  generated contract records both forms.
- Markdown publications can declare local replaceable image slots in
  `image-slots.yaml`. Supplied assets render with captions and provenance,
  missing draft assets render as explicit placeholders, and unresolved slots
  are recorded in the build report and blocked by final/release profiles.
- Agents following SKILL.md now discover Markdown-only authoring forms:
  - `reportkit context --slice primitives` lists visual markers, image slots,
    directive fences, `links.yaml`, and `sources.yaml` under `markdown_forms`.
  - The new `references/markdown-authoring.md` documents these forms, project
    files, and brand overrides.
  - SKILL.md now covers photographs and image slots, a `doctor` preflight,
    `inspect` during review, and `diagnose` on build failure.
- `reportkit check` reports when no composition brief exists
  (`RK_COMPOSITION_BRIEF_MISSING`), and when a direct-TeX project uses
  Markdown-only image slots (`RK_IMAGE_SLOTS_TEX_MODE`). In TeX mode it no
  longer gives the misleading orphan-declaration errors.
- `reportkit status` returns `unresolved_images` and `image_caveat` from the
  latest build, so unfinished images are named at delivery.

### Changed
- Slide figures, images and algorithms now set their caption and source as
  one run-in line directly under the visual ("Figure n. caption · Source:
  text") instead of a caption line, a separate 6.4 pt source line and then
  the footline. Captions on slides use the 8.5 pt caption token, and visuals
  are centred without the `center` list spacing that opened a 5 mm gap above
  the caption. `fullvisual` and `architectureslide` place their visual at the
  top of the frame. A new renderer hook, `\RKDiagramCaptionEnd`, closes
  each visual's caption furniture (the paged renderer defines it empty).
- **Breaking (presentation):** working slides now start at a fixed header
  origin instead of being vertically centred. `assertionslide`,
  `evidenceslide`, `referenceslide` and titled plain frames place their header
  8 mm below the canvas top (`\RKTokPresentationHeaderTop`) and their body a
  fixed `\RKTokPresentationHeaderGap` below the header. The header reserves
  its measured height instead of the 24 mm maximum, which closes the 22 mm gap
  that one-line titles left above card rows. `evidenceslide` claims use the
  bounded assertion header (`Claim` kicker, standard or compact fit), not the
  hero message size, so an over-long claim now raises
  `PRESENTATION_ASSERTION_TOO_LONG`. Plain Beamer frame titles (Markdown
  `# Heading`) use the same header and warn with
  `PRESENTATION_FRAMETITLE_TOO_LONG` instead of failing. Message, title,
  divider, metric and closing slides keep their centred composition. A frame
  whose content only fitted because centring pushed it to the canvas top edge
  now overruns the bottom and fails the media-box gate; shorten its content or
  split the slide.
- The editorial theme's `\RKTokFeatureCreditFont` token is now 7.6pt/9.4pt
  (was 6.6pt/8.2pt): image and table credits were reading disproportionately
  small next to the exhibits they caption.
- The editorial feature article is now stable, with a reviewed six-page visual baseline from the pinned toolchain and Libertinus Sans in its charts.
- Venture presentation footers now keep source citations and slide numbers in
  separate layout regions, and section dividers accept an optional eyebrow for
  clearer narrative hierarchy.
- Pinned compatibility baselines for the career-guide and equity-research
  fixtures now record their PDF metadata, fonts, dimensions, hashes, and
  representative renders; the accessibility tagging record reflects the
  current pinned-format no-go result.
- Diagram/structure/process/spatial chrome (node, edge, edge-label, layer,
  matrix-axis, timeline appearance, and `reportkit-structure.sty`'s own
  card/title/muted/arrow chrome) now reads theme-owned style tokens instead
  of hardcoding colors, line weights, fonts, rounding, and padding (Phase
  A4's diagram work in the multi-format publication architecture). Every
  theme populates the new tokens with the exact pre-migration values, so
  output is unchanged: verified text- and pixel-identical against the
  default, institutional-research, and executive-theme fixtures.
- `reportkit-core.sty` split into an engine-neutral shared core and a new
  `reportkit-paged-core.sty` owning geometry/fancyhdr/titlesec/needspace/
  caption/hyperref (Phase A3 of the multi-format publication architecture).
  Semantic modules now reserve space and place/caption/source diagrams
  through renderer hooks (`RKReserveSpace`, `RKDiagramPlacementBegin`/`End`,
  `RKDiagramCaption`, `RKDiagramSource`) instead of calling those paged-only
  packages directly, so a future slide renderer can supply the same hooks
  without inheriting page furniture it has no use for. Output is unchanged:
  verified byte-identical against the default, institutional/equity, and
  long-form fixtures.
- Contributor workflow now documents automatic synchronization of implementation
  status with specs and the project work index when opening a pull request.
- The CLI contract is versioned at 1.1.0, and LaTeX text escaping is shared
  across publication and authoring generators.
- The setup documentation now explains the pinned Python environment needed
  for full publication builds.
- Consumer output configuration is honored, pipeline scripts use the
  consumer project's build environment, and direct script execution uses the
  shared ReportKit package bootstrap.
- Analytical visualization helpers now live under `reportkit.viz`, while the
  legacy `reportkit_viz.py` import remains compatible.
- Failed build stages now produce one consistent structured report shape, and
  the doctor includes actionable Python dependency remediation.

### For contributors
- Callout title forms and replaceable image slots now have focused contract,
  validation, mixed-pipeline, and build-report regression coverage.

### Fixed
- `reportkit diagnose` no longer fails a clean log because a loaded package's
  description mentions BibTeX. ReportKit's own bibliography package did,
  which failed direct-TeX container builds.
- `\RKCode` is readable on a filled band. In a `slidetable` header or inside
  `\RKKey` it printed dark text on the dark fill.
- Short Markdown tables (about 20 lines or fewer) stay on one page in paged
  documents, together with a heading directly above them.
- Markdown tables with a row longer than 72 characters no longer get equal
  column widths. Pandoc sizes those from the header dashes, and
  `table-widths.lua` took the usual `|---|---|` for an author's choice.
  Equal widths now follow the content; uneven dashes are still kept. A
  full-width grid table with exactly equal columns is resized too.
- `visualtext`, `chartslide` and `tableslide` frames start at the header
  origin. They have no header, so Beamer centred them vertically: a short
  visual dropped the text column down the slide (Week 3 pp. 4–13 of the
  course draft). Inside a header composition they now start where a
  paragraph would, instead of 1.4 mm higher.
- `agendaslide` sets its title as the frame header, at the header origin.
- A `release.forbid_text` pattern that starts with `-` (such as
  `--DRAFT`) reaches the PDF inspector as a value, not as an option, in
  both the build and `reportkit inspect`.
- Tabs in `slidecode` are set at stops of four, and the width check
  counts them the same way. fancyvrb had written each tab as a fixed run
  of eight spaces, so `abc<TAB>x` sat at column 11, not 4.
- `reportkit check` with an invalid `publication.yaml` reports
  `RK_CONFIG_INVALID` again instead of crashing in the speaker-notes
  check.
- A `\speakernote` on a frame with overlays no longer warns
  `PRESENTATION_NOTE_REPLACED`: Beamer typesets the body once per overlay
  page.
- Escaped braces and other escaped characters in speaker notes survive
  into the sidecar (`\{a,b\}` stays `{a,b}`).
- `reportkit inspect --profile release` applies the profile's
  `release.forbid_text` gate, as the build does.
- Venture footlines with a brand logo show the running title and profile
  status after the logo.
- `comparison` and `threepart` columns start where a paragraph would. They
  sat 3.2 mm high: Beamer's `[T]` columns raise their content by 1ex. On
  an `evidenceslide` the first heading printed over the EVIDENCE label.
- `fullvisual` and `architectureslide` place the visual at the theme's
  header origin instead of the canvas edge (about 2 mm from the top).
- The `executive-presentation` and `executive-presentation-density`
  examples build again:
  - an `evidenceslide` block used the old `claim` key, where it now takes
    `headline`;
  - a fragment had a local `\vspace`;
  - two assertions overflowed the header envelope.
- Two-column card grids no longer stack one card per row: the card width
  is truncated so a full row is not 1sp wider than the measure.
- Slide bullet lists rendered with no visible markers, and any `enumerate`
  list on a slide stopped the build with "TeX capacity exceeded": enumitem
  (loaded by `reportkit-core`) replaces Beamer's lists but read label macros
  Beamer leaves empty or self-referential. Both slides adapters now name
  every list level's marker.
- Wrapped `\referenceitem` lines now align under the first line's text; the
  bullet label was narrower than the 5 mm hanging indent.
- Publication type and theme choices now resolve their registered LuaLaTeX
  engine on the first build when `document.engine` is omitted.
- `reportkit doctor --require full-build` accepts a working host with version
  drift; `--require pinned-toolchain` still enforces the exact lock.
- Venture flow arrows now reach their target nodes in rendered slides, and the
  dark-frame decorative rule no longer crosses low-placed provenance text.
- Algorithm visualization annotations now support the documented `row=` target,
  and wide `algorithmtrace` snapshots are normalized to their allocated width;
  P3 primitives also have rendered-PDF regression coverage.
- `--mode sections` build IDs no longer collide when two sections resolve
  inside the same wall-clock second (always possible under the new
  `--workers` concurrency, and in principle even serially at sub-second
  build times) — build IDs are now keyed on the manuscript stem as well as
  the mode and timestamp, so one section's history entry can no longer
  silently overwrite another's.

### Removed
- The obsolete file-copying `shell_scripts/bootstrap.sh` workflow is retired
  in favor of `reportkit init` and `--source-root`.
- Obsolete shell wrappers and the duplicate career-guide figure generator are
  retired in favor of the Python CLI and shared pipeline entry points.

## [1.9.3] - 2026-09-11

### Added
- Hand-written LaTeX documents now use a generated publication registry and
  shared class-option parser, so unknown themes, unknown publication types,
  unsupported theme/publication pairs, and renderer mismatches fail with a
  class error instead of producing a plausible document under the wrong target.

### Changed
- Publication template staging and acceptance checks now include generated
  registry/parser inputs and the licensed Google Sans fixtures used by the
  institutional-research smoke test.

### For contributors
- Registry drift and compile coverage exercise the `technical` alias, supported
  publication pairs, and invalid selections.

## [1.9.2] - 2026-09-11

### Added
- Publication authors can now resolve the current paged publication matrix
  into one immutable build target, including the renderer, class, template,
  writer, engine, geometry, accessibility, and package choices.
- `reportkit context`, `check`, and `build` now share registry-backed target
  validation, including the `technical` compatibility alias, engine checks,
  candidate suggestions, and structured configuration diagnostics.

## [1.9.1] - 2026-09-10

### Fixed
- Dated roadmap milestone arrows follow wrapped period labels, diagram label
  validation ignores edge labels, and Pandoc figures preserve their aspect
  ratio.
- Publication builds stage project figures/assets with hashes, support
  per-project licensing and classification, and escape configured URLs safely
  in generated LaTeX.
- Visualization helpers now support pre-2.2 pandas month-end aliases and use
  marker shapes as a second encoding for grouped bubble matrices.

### For contributors
- Test collection now exposes scientific-stack import incompatibilities instead
  of hiding them behind an unrelated optional-package skip.

## [1.9.0] - 2026-09-10

### Added
- ReportKit v1.9.0 agent-contract foundations: capability and diagnostic schema
  1.0.0, balanced LaTeX/Python signature extraction with adjacent metadata,
  filtered `context` catalogs for the two current paged publication matrices,
  deterministic contract-derived documentation, `docs --write/--check`,
  contract-version negotiation on `check`/`build`, shared diagnostics and
  stable exit classes, JSON build output, pinned-toolchain doctor checks,
  build-report schema v3, a digest/snapshot/version/hash-pinned OCI toolchain,
  fingerprinted visual baselines, and pinned GitHub Actions gates. Existing
  flat context fields and raw LaTeX authoring remain supported through v1.x.
- Build security controls for converter/TeX time and address-space limits,
  restrictive TeX file access, disabled shell escape, source-path confinement,
  escaped Markdown content, and explicit trusted fragment/direct-TeX escape
  hatches. See `references/agent-contract.md`.
- Institutional-research theme fixtures, QA, and skill guidance: a
  fictional four-page equity-research example
  (`latex_templates/examples/equity-research/`, front page, analysis
  exhibits, risk/reward, financial model) built from only public
  ReportKit primitives, its financial figures reconciled to one
  internally-consistent model; a compact
  `institutional_equity_acceptance_test.tex` smoke fixture compiled by a
  new `lualatex` block in `scripts/acceptance_check.sh`;
  `scripts/visual_qa_equity_research.py` (compile, run
  `reportkit.diagnostics` log checks, render every page to PNG, and
  pixel-diff against a checked-in baseline); and a new
  `references/institutional-research-theme.md`, linked from `SKILL.md`,
  documenting the primitive reference, the `researchmain`/
  `researchsidebar` minipage-adjacency requirement, the `exhibitgrid`
  column-count limit, and `rkv.apply_theme`/`rkv.risk_reward_chart` usage.
  Fixed a `risk_reward_chart()` label-overlap bug found by actually
  rendering the new fixture's chart. Fifth and final step of the
  institutional-research theme + equity-research publication-type work;
  see
  `docs/superpowers/plans/2026-09-09-reportkit-institutional-theme-implementation-plan.md`.
- Theme-aware visualization layer: `reportkit_viz.apply_theme(name)` now
  actually switches theme at runtime (colors, `TEXT_WIDTH_IN`,
  `FIGURE_SIZES`, fonts, mathtext) via a new `reportkit.themes` Python
  package (`default`/`institutional-research`, mirroring the LaTeX theme
  names); `check-theme --theme institutional-research` is now genuinely
  synchronized instead of honestly failing against the wrong palette; new
  `risk_reward_chart()` for the bear/base/bull exhibit
  (`reportkit-equity-research.sty`'s `\bullcase`/`\basecase`/`\bearcase`
  expect its output). `FIGURE_SIZES` gains `dominant` (alias of `wide`,
  which stays) and `half` (sized for a half-width exhibit pane) for both
  themes. Fourth step of the institutional-research theme + equity-research
  publication-type work; see
  `docs/superpowers/plans/2026-09-09-reportkit-institutional-theme-implementation-plan.md`.
- Equity-research publication type (v1.8.0):
  `publication-type=equity-research`
  (`latex_templates/publication_types/reportkit-equity-research.sty`) adds
  the research front page (`researchfrontpage`/`researchkicker`/
  `researchheadline`/`researchdeck`), a rating strip, sidebar blocks
  (`analystblock`/`marketdatablock`/`estimatesblock`), a `whatschanged`
  primitive, the `exhibit` system with `fullwidthexhibit`/`exhibitgrid`/
  `exhibitpair` compositions, an institutional `financialtable` grammar, a
  dense `financialmodelpage` mode, and `\bullcase`/`\basecase`/`\bearcase`
  risk-reward primitives. Currently requires
  `theme=institutional-research` (checked at load time with a clear error).
  Third step of the institutional-research theme + equity-research
  publication-type work; see
  `docs/superpowers/plans/2026-09-09-reportkit-institutional-theme-implementation-plan.md`.
- Institutional-research theme (v1.7.0): `theme=institutional-research`
  (`latex_templates/themes/reportkit-theme-institutional-research.sty`) adds
  US Letter geometry, Google Sans resolution via `fontspec`
  (`theme.font_family`/`font_path`/`font_policy: strict`/`fallback` in
  `publication.yaml`, with an Inter → Noto Sans → TeX Gyre Heros fallback
  chain), the spec's full type scale, and quieter semantic callouts
  (`reportkit-boxes.sty` now themes its callout chrome). Requires
  `lualatex`; `reportkit check`/`build` and the theme file itself both
  refuse to build it under any other engine. Second step of the
  institutional-research theme + equity-research publication-type work; see
  `docs/superpowers/plans/2026-09-09-reportkit-institutional-theme-implementation-plan.md`.
- Theme architecture (v1.6.0): typography, geometry, palette, and running
  furniture moved out of `reportkit.cls` into a selected theme file under
  `latex_templates/themes/`. `\documentclass{reportkit}` (or
  `theme=default`) reproduces the pre-v1.6 design unchanged. `publication.yaml`'s
  `document` section gains `theme`, `publication_type`, and `paper`;
  `reportkit context`/`reportkit check`/`reportkit build` all resolve and
  validate them, refusing to build a theme against an engine that can't
  render it. First step of the institutional-research theme + equity-research
  publication-type work; see
  `docs/superpowers/plans/2026-09-09-reportkit-institutional-theme-implementation-plan.md`.
- PDF inspection now reports bookmarks, font metadata, page dimensions,
  blank pages, and near-margin content.
- Publications can validate optional source/manuscript and link registries;
  named links render through `\RKLink{key}` in generated documents.
- `reportkit analyse-history` summarizes recurring diagnostics and repeated
  allowlist entries from build history.
- `\rkcode{...}` for rendering identifier-like technical tokens, such as
  `event_date`, safely in direct semantic-diagram labels.
- Width-aware swimlanes: `columns=`, `node width=`, `column spacing=`, and
  `label gutter=` keep opted-in process nodes inside their declared width.
- Explicit state and flow branch layouts via `\stateat`, `\terminalstateat`,
  and `\stepat`, with straight, bent, and orthogonal routed edges plus label
  placement controls.
- `reportarchitecture` annotations at the top or bottom of the measured
  diagram, and positioned, width-constrained timeline watermark labels.

### Fixed
- The ReportKit acceptance fixture now exercises vertical `reportflow`
  layout.

## [1.5.0] - 2026-09-08

### Added
- `reportkit` now provides one stdlib command interface for environment
  checks, publication context, validation, builds, diagnostics, PDF inspection,
  and release packaging.
- Publication projects can use nested `publication.yaml` sections and named
  profiles while retaining the legacy flat format.
- Build diagnostics now report typed, severity-aware issues with ownership and
  authored-fragment locations, including wrapped TeX messages.
- Passing builds emit schema-v2 manifests with PDF hashes, provenance,
  figure/table counts, and unique history records.

### Changed
- The publication test suite is part of the acceptance gate, and the
  compatibility shell wrappers route through the CLI facade.
- Capability inventories are generated from the LaTeX primitives and checked
  against the documented visual and callout lists.

## [1.4.0] - 2026-09-04
### Added
- Semantic visual grammar over the existing native TikZ primitives:
  qualitative and point matrices, risk heatmaps, flows, swimlanes,
  architectures, roadmaps, capability maps, pillars, maturity models,
  continuums, trees, networks, causal loops, evidence stacks, cycles, and
  conceptual funnels. The low-level v1.2 APIs remain supported.
- `VISUAL_GRAMMAR_SPEC.md` — product contract for choosing, implementing,
  validating, documenting, and visually QA'ing the reporting-system visual
  grammar.
- Analytical treemap, waterfall, tornado, bubble-matrix, and timeline helpers
  in `reportkit_viz.py`, all using the existing ReportKit theme and vector
  export conventions.

### Changed
- `bootstrap.sh` now copies all semantic diagram modules into a report work
  directory, preserving the one-command setup path.

## [1.3.0] - 2026-09-04
### Added
- `SKILL.md` — Claude Skill entry point (frontmatter, quick start,
  capability pointers, non-negotiables) enabling this repo to be
  git-cloned directly into a Claude session (including from the Claude
  mobile app, via any claude.ai session with code execution) and used
  with no manual file copying.
- `references/{font-setup,known-fixes,troubleshooting}.md` — split from
  the former `docs/CLAUDE_EXECUTION.md`, loaded on demand rather than up
  front (progressive disclosure).
- `scripts/acceptance_check.sh` + `.githooks/pre-commit` — local, no-CI
  verification that compiles the primitive acceptance test and checks for
  known failure signatures before a commit touching `latex_templates/**`
  or `python_scripts/**`. See `CONTRIBUTING.md`.
- This `CHANGELOG.md`.
- `latex_templates/examples/primitive_acceptance_test.tex`: matrix and
  layered-architecture sections exercising `\RKMatrixCell` and `\RKLayer`
  (including the `accent` cell variant). The acceptance test previously
  only exercised the newer v1.2 primitives, so `scripts/acceptance_check.sh`
  could not have caught a regression of the v1.2.0 arithmetic bug (see
  `references/known-fixes.md`) even though guarding exactly that class of
  defect is the acceptance hook's purpose.

### Fixed
- `shell_scripts/bootstrap.sh`: core-file and font-bundle lookup paths
  corrected to match this repo's actual layout (`latex_templates/`,
  `python_scripts/`, `font_data/`) instead of assuming everything sits
  flat at the project directory's root. The script could not previously
  succeed against a real checkout of this repo.

### Changed
- Distribution model: this repo is cloned directly
  (`https://github.com/iancwm/report-kit`) rather than uploaded as Project
  files or a packaged zip.

## [1.2.1] - 2026-09-04
### Fixed
- `reportkit.cls`: legacy `libertinust1math` package load is now guarded
  behind `\ifPDFTeX`. Under lualatex it previously clobbered `\times`'s
  glyph mapping (silently rendered as `∝`); pdflatex output is unaffected
  (verified byte-identical).

## [1.2.0] - 2026-09-04
### Added
- `reportkit-diagrams.sty`: three new diagram primitives — `RKStack`
  (evidence/rigor tiers), `RKCycle` (non-terminating feedback loops),
  `RKFunnel` (staged conversion/narrowing) — plus the `deliverablenote`
  callout in `reportkit-boxes.sty`. See
  `latex_templates/examples/primitive_acceptance_test.tex` for usage.

### Fixed
- `reportkit-diagrams.sty`: 15 sites wrote a decimal coefficient directly
  against a length macro with no operator between them, e.g.
  `0.25\rk@matrixw`. pgfmath parsed the concatenated text as an invalid
  number ("Illegal unit of measure"). Any diagram using `RKMatrixCell` or
  `RKLayer` failed to compile. Fixed by inserting `*` (coordinate
  expressions) or precomputing via `\pgfmathsetlengthmacro` (`text width=`
  node keys, which don't auto-evaluate arithmetic).

## [1.1.0] and earlier
Pre-dates this changelog. See `latex_templates/reportkit-code.sty`'s
`\ProvidesPackage` line (`v1.1.0`) for the last version stamped before
tracking began here.
