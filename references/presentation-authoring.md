# Presentation authoring

> Scope: `presentation` structure × `executive` or `venture` look. TeX and Markdown are supported. Both themes use LuaLaTeX; the venture theme is experimental.

The publication type supplies slide compositions; the theme owns typography, spacing, gutters, density, and color. The [canonical example](../latex_templates/examples/executive-presentation/) shows the executive theme. Use the target-scoped context slice and generated contract for the current composition vocabulary.

## Composition roles

Choose by rhetorical role, not by visual size:

| Role | Use |
| --- | --- |
| `titleslide` | Establish the deck's identity and orientation. |
| `assertionslide` | Orient a working slide with one decision-relevant claim and evidence. |
| `evidenceslide` | Separate an explicit claim from its supporting evidence. |
| `messageslide` | Give one sparse hero message room to dominate. |
| `sectiondivider` / `appendixdivider` | Mark a deliberate transition. |
| `closingslide` | Deliver a conclusion, implication, or action. |
| `referenceslide` | Present readable full references and optional usage notes. |

Keep compositions inside author-owned Beamer frames. A slide assertion should state one claim: one line is ideal, two lines can use the compact treatment, and longer claims should be rewritten or split. Keep evidence as the dominant canvas. Theme-owned density roles set text sizes and card spacing; if content does not fit, shorten it or split the slide.

## Evidence layouts and sources

Use a card grid for a small set of comparable points, equal-weight options, or ordered steps. Use a semantic process diagram when relationships, branches, or ownership matter more than card text. The context and generated contract provide current layout options and constraints. Preserve meaning in grayscale and keep labels concise.

Use a short source line for the visual on the slide and full citations on a references slide. Continue a source list when needed so that references remain readable. Review rendered slides for clipped content, header/body overlap, safe margins, broken diagrams, missing sources, and meaning that depends on color.

`reportkit check --source-root <project> --json` runs the target's source checks. Build through ReportKit, render the relevant slides, then record the manual review with `reportkit review`. See [charts](charts.md), [visual grammar](visual-grammar.md), and [repository-boundary.md](repository-boundary.md) for topic guidance.

## Photographs and illustrations

In a Markdown deck, place a photograph with an image slot and a diagram or
chart with a visual marker; both are listed under `markdown_forms` in the
primitives slice. See [Markdown authoring](markdown-authoring.md). The
`venture` theme also accepts organisation colours and a logo through
[brand overrides](markdown-authoring.md#brand-overrides).

## References and contents

Decks default to numeric citations with a References list that paginates at
eight entries per frame (with a `(cont.)` continuation title), while
`\RKContents` emits an agenda frame listing every `sectiondivider` title.
Declare `bibliography.file` in `publication.yaml` and use `\RKBibliography`
outside any frame; for a hand-written agenda, wrap `agendaslide` in a frame.
Without a `.bib` file, use the manual `referenceslide` with `\referenceitem`
entries instead. See [bibliography and
contents](bibliography-and-contents.md).

## Slide tables

Use `slidetable` for any table on a slide, inside `evidenceslide`, `fullvisual` or a plain frame. The first row is the header; the second argument gives one role letter per column:

```latex
\begin{slidetable}[caption={Closes by entity.},source={Synthetic record.}]{i t n n}
Entity & Name & Run A & Run B \\
E0004 & Alpha Corp & 98.26 & \RKKey{99.26} \\
\end{slidetable}
```

- `t` text (left), `n` numeric (right; Libertinus figures are already tabular), `i` identifier (monospace, so `b0`/`bo` and `E0004` cannot be misread), `c` centred. `l` and `r` are accepted as `t` and `n`; any other letter stops the build with `PRESENTATION_TABLE_COLUMN`.
- The header sits on an Ink band in bold white; body rows have no rules or striping, and a hairline closes the table. Tables with three or more columns take the full measure, two-column tables the prose measure (`width=full|prose` overrides). Tables are always flush left.
- The table font is a floor, not a starting point: nothing scales a table down. A table wider than its measure, or one whose bottom (with its caption line) falls below the body area, stops the build with `PRESENTATION_TABLE_OVERFLOW`, naming how many rows fit. The height check needs the second TeX pass, which every ReportKit build runs. Split the rows across frames or reshape the table (for example one row per entity rather than one row per field).
- `\RKKey{…}` marks the one cell the slide is about with a filled Accent band and bold white text, so the emphasis does not rely on colour. A second key on the same page logs `PRESENTATION_KEY_MULTIPLE`.
- `note={…}` (or `\RKKeyNote{…}` before any caption) adds a run-in annotation such as `Highlighted: the edited close` to the caption line: `Highlighted: the edited close · Table 1. Closes by entity. · Source: Synthetic record.`
- `groups={…}` splits the columns into spans, in order: `groups={1, 3=2024-01-01, 3=2024-01-02}` puts the labels `2024-01-01` and `2024-01-02` in a row above the header, inside the band, each centred over its three columns. The entity column gets no label. A hairline separates the groups through every row. Unlabelled spans (`groups={3,3}`) give the separator alone, for one series set down two blocks. The spans must add up to the column count, or the build stops with `PRESENTATION_TABLE_GROUPS`. A label row takes one row of height, so one fewer body row fits.

## Takeaway and prompt bar

`assertionslide` and `evidenceslide` take one bar for the point the audience should leave with, or for what they should do next:

```latex
\begin{evidenceslide}[takeaway={Only the edited close moved; every other return is unchanged.}]{The edited close moves one return}
\begin{evidenceslide}[role=question,prompt={Which run uses the edited close?}]{Which input changed?}
```

- `takeaway={…}` is labelled "Takeaway". `prompt={…}` is labelled "Predict" on `role=question` frames and "Your turn" elsewhere.
- The bar is one or two lines on a Surface band. Its bottom sits on the body bottom (82 mm) on every frame, so a one-line bar's baseline never moves, and it fills the lower part of a top-anchored frame. Use it to fold a prompt-only message slide into the evidence slide it belongs to.
- One bar per frame: both keys stop the build with `PRESENTATION_BAR_CONFLICT`, and a bar longer than two lines with `PRESENTATION_BAR_TOO_LONG`. Content that reaches into the bar (or the 2 mm gap above it) stops the second TeX pass with `PRESENTATION_BAR_COLLISION`, which gives the overlap in mm.
- The bar is chrome, not evidence. Each bar logs `REPORTKIT-PRESENTATION-BAR=page N; top …mm; bottom 82mm` so fill checks can leave it out.

## Code on slides

Use `slidecode` for a short code artifact. Its body is verbatim, so the frame needs `[fragile]`, and Beamer then needs `\end{frame}` at the start of its own line:

```latex
\begin{frame}[fragile]
\begin{evidenceslide}{The check fails on the edited close}
\begin{slidecode}[language=Python,command={python check.py --run B},output={exit 1},caption={The reconciliation check.}]
for entity, close in rows:
    assert close == expected[entity], entity
\end{slidecode}
\end{evidenceslide}
\end{frame}
```

- The code sits in a white box across the measure with a hairline frame and a Muted left rail, in mono at the theme's code size (11 pt nominal; Libertinus Mono renders at about 9.7 pt). Keywords are Accent and comments Muted. The mono face has no bold or italic, so emphasis is colour only.
- `command={…}` adds a "Run:" line above the code and `output={…}` an "Expected:" line below it. `caption`/`source` give the run-in "Listing N." line.
- Code never wraps and never shrinks. A line wider than the box stops the build with `PRESENTATION_CODE_OVERFLOW`, naming the line and how many characters fit (about 66 on the executive measure). A block whose bottom falls below the body area stops the second TeX pass with the same code. More than eight lines logs `PRESENTATION_CODE_TOO_LONG`.
- The indentation every non-blank line shares is stripped, so a few lines quoted from inside a function start at the box's edge and keep their relative indentation. The width check counts the stripped lines. With tabs in the block, only whole tab stops are stripped. `dedent=false` keeps the indentation as written.
- `\RKCode{…}` sets a path, identifier or keyword in mono inside running text or a TikZ node.
- Markdown code blocks (Pandoc's `Shaded`) and the TeX `codeblock` primitive use the same font and palette on slides.

## In-frame answers and handouts

A question frame can reveal its own answer instead of handing it to the next frame:

```latex
\begin{frame}
\begin{evidenceslide}[role=question]{Which input changed?}
The case: two runs, one edited close.
\begin{answer}
Only the edited close for E0004.
\end{answer}
\end{evidenceslide}
\end{frame}
```

- The live PDF shows the frame twice: the question, then the same page with the answer. The answer's space is reserved on the first page, so nothing moves, and the footer shows the same frame number on both pages.
- An in-frame answer satisfies the question–answer rule. Following it with an `answer` or `consequence` frame stops the build with `PRESENTATION_QUESTION_ANSWERED_TWICE`; `answer` outside a question frame stops it with `PRESENTATION_ANSWER_OUTSIDE_QUESTION`.
- A profile with `presentation.mode: handout` builds with Beamer's `handout` option: overlays collapse and each frame prints once, with its answer. The handout is the revision copy, from the same source:

```yaml
profiles:
  handout:
    presentation:
      mode: handout
    output:
      directory: build/handout
```

Give the handout profile its own `output.directory` so it does not replace the live PDF. With overlays, page count can exceed frame count; regression checks compare frame counts.

## Speaker notes

Put presenter notes in the frame they belong to. Nothing is drawn on the slide:

```latex
\begin{frame}
\begin{evidenceslide}[role=question]{Which input changed?}
\speakernote[answer={Run B}, failure={Students pick run A because it is listed first.}, command={python check.py}]{Pause for predictions before the reveal.}
...
\end{evidenceslide}
\end{frame}
```

- The keys are `answer`, `failure`, `command` and `handout`; the mandatory argument is free text. One note per frame; a second replaces the first with the warning `PRESENTATION_NOTE_REPLACED`.
- The build writes `<slug>-notes.json` beside the PDF: one entry per frame with its pages, title, role, surface and note. Overlay pages of one frame are one entry. The PDF is unchanged by notes.
- `reportkit notes --source-root <project>` prints the notes as Markdown (`--out notes.md` writes a file).
- `presentation.require_notes: true` reports each content frame without a note as `RK_NOTES_MISSING` in the build and in `reportkit check` (which reads the last build's sidecar): a warning, or an error under the `release` and `final` profiles. Title, divider, closing, metric and reference frames are exempt.

## Card rows

Cards in one `cardgrid` row share the height of the row's tallest card, and no card is shorter than the theme minimum (22 mm). Row heights settle on the second TeX pass, which every ReportKit build runs. A grid that ends below the body area logs `PRESENTATION_CARDGRID_OVERFLOW`: shorten the cards or split the slide; card type is never reduced.

## Render-QA lints

`reportkit inspect` and every build run these checks on a slide deck. They run when the build log names the presentation type; use `--slide-lints on|off` to force them.

| Code | Check | Severity |
|---|---|---|
| `RK_SLIDE_TEXT_OUTSIDE` | Text past the side margins, or text that starts in the body and sets its baseline below the body bottom (82 mm) | error |
| `RK_SLIDE_BOX_OVERLAP` | Two boxes that cross without one containing the other, or a label whose letters cross a box edge | warning; error on `release` and `final` |
| `RK_SLIDE_SPARSE` | A content page whose lowest content ends above 55 mm with no bar, or which has fewer than 30 words and no visual | warning |
| `RK_SLIDE_UNREADABLE_TEXT` | Body text below 6 pt; runs of one or two characters, such as math scripts, and text inside an imported figure only warn | error |
| `RK_SLIDE_SMALL_TEXT` | Body text below 8 pt | warning |
| `RK_SLIDE_LOW_CONTRAST` | Text below 4.5:1 against the colour behind it, or below 3:1 from 14 pt up; text inside an imported figure is skipped | warning; error on `release` and `final` |
| `RK_SLIDE_DUPLICATE_TEXT` | A sentence of four or more words that appears twice on one page | info |

- The theme sets the thresholds as tokens (`LintSparseBottom`, `LintSparseWords`, `LintMinTextSize`, `LintUnreadableTextSize`, `LintMinContrast`) and logs them with its margins.
- The footer, the opening slide and divider slides are excluded from the checks that do not apply to them.
- A bar counts as filling the bottom of the page.
- Chart hatching drawn under a clip is not a box.
- The overlap check measures letters, from the baseline to the cap height, plus the descender when a letter has one. A tight one-line label inside a thin bar is fine.
- The contrast check takes the most common pixel in the text's box as its background, so treat it as a screen, not an accessibility audit.
- `RK_SLIDE_UNREADABLE_TEXT` usually means the slide body was scaled to fit (`\resizebox`, `adjustbox`). Remove the scaling and split the slide.
- Slide tables still have their own 9 pt floor, checked when TeX runs (see [Slide tables](#slide-tables)). The 8 pt lint catches anything smaller elsewhere, such as code or diagram labels.

`reportkit render --contact-sheet --scale 0.5` tiles every rendered page on one `contact-sheet.png` at half size, for the "read it at 50% zoom" check. The sheet is an aid; `reportkit review` still records the visual review.

## Footer, draft status, and release

The slide footline reads, left to right: the `\setreportkitfooter` text, an
optional running title, the status, and the page number. Set the running
title and status per profile in `publication.yaml`, not in the deck source:

```yaml
release:
  forbid_text:          # regular expressions; single-quote any backslash
    - "DRAFT"
    - '\[T\]'
  forbid_placeholders: true
profiles:
  draft:
    publication:
      status: "DRAFT for human verification"
      running_title: "Week 1 · Reproducible workflow"
  release:
    publication:
      status: ""        # an empty status shows nothing
      running_title: "Week 1 · Reproducible workflow"
```

- The build writes the selected profile's values to `reportkit-profile.tex`,
  which is read at `\begin{document}`. A profile's status therefore replaces
  a `\setreportkitversion` that a direct-TeX preamble sets.
- Without a profile status, the executive footline keeps showing the
  version, as before; the venture footline never shows the version.
- `reportkit check` reports `RK_STATUS_IN_SOURCE` (info) when a direct-TeX
  source hard-codes a draft marker in `\setreportkitversion` and the profile
  sets no status.
- After every build, each `forbid_text` pattern is searched for in the page
  text, the diagram descriptions and the document metadata (title, author,
  subject, keywords). A match is `RK_RELEASE_FORBIDDEN_TEXT`: an error that fails the
  build under the `release` and `final` profiles, and information in the
  build report otherwise. The engine has no default patterns.
- `forbid_placeholders: true` searches the same places for unfinished text:
  `TBC`, `TBD`, `TODO`, `FIXME`, "to be confirmed", "to be added",
  "[fill in …]" and "lorem ipsum". A match is `RK_RELEASE_PLACEHOLDER`, with
  the same severities. `reportkit init` turns it on for new projects; an
  existing project without the key is not checked.

<!-- REPORTKIT-CONTRACT:START -->
## Generated primitive contract

This section is generated from source-adjacent and explicit virtual contract metadata. Do not edit it by hand.

### Composition primitives

| Name | Signature | Arguments | Constraints | Stability | Canonical example |
| --- | --- | --- | --- | --- | --- |
| `agendaslide` | `O{}` | `title` (text, optional=) — Heading; defaults to Agenda. | Content only; wrap in \begin{frame}...\end{frame}.<br>The title is set as the frame's header, at the theme's header origin. | experimental since 1.11.0 | <code>\begin{frame}&lt;br&gt;\begin{agendaslide}&lt;br&gt;\end{agendaslide}&lt;br&gt;\end{frame}</code> |
| `answer` | `` | — | Valid only inside evidenceslide with role=question; elsewhere it emits PRESENTATION_ANSWER_OUTSIDE_QUESTION.<br>The answer is uncovered on the frame's second overlay page with its space reserved on the first, so the layout does not move. In handout mode (presentation.mode: handout) the frame prints once with the answer.<br>An in-frame answer satisfies the question-answer rule; following it with an answer or consequence frame emits PRESENTATION_QUESTION_ANSWERED_TWICE. | experimental since 1.11.0 | <code>\begin{frame}&lt;br&gt;\begin{evidenceslide}[role=question]{Which input changed?}&lt;br&gt;The case.&lt;br&gt;\begin{answer}&lt;br&gt;Only the edited close.&lt;br&gt;\end{answer}&lt;br&gt;\end{evidenceslide}&lt;br&gt;\end{frame}</code> |
| `appendixdivider` | `m` | `title` (text, required) — Appendix title, also registered as a \section (prefixed Appendix:) for the PDF outline/bookmarks. | Content only; wrap in \begin{frame}[plain]...\end{frame}. | stable since 1.9.3 | <code>\begin{frame}[plain]&lt;br&gt;\begin{appendixdivider}{Example}&lt;br&gt;\end{appendixdivider}&lt;br&gt;\end{frame}</code> |
| `architectureslide` | `O{} O{}` | `caption` (text, optional=) — Optional caption, typeset the same way a diagram's is.<br>`source` (text, optional=) — Optional source line. | Same layout as fullvisual; named separately so an author or agent authoring an architecture slide finds it directly.<br>Content only; wrap in \begin{frame}...\end{frame}. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{architectureslide}[][]&lt;br&gt;Example content.&lt;br&gt;\end{architectureslide}&lt;br&gt;\end{frame}</code> |
| `assertionslide` | `O{} m O{}` | `options` (options, optional=) — Optional key list: kicker={...}; takeaway={...} for a Takeaway bar or prompt={...} for a Your turn bar (one of the two).<br>`assertion` (text, required) — The single working-slide assertion.<br>`deck` (text, optional=) — Optional short supporting sentence in the deck hierarchy. | Content only; wrap in \begin{frame}...\end{frame}.<br>The header starts at the theme's fixed header origin, is bounded by the theme's maximum header height, and is followed by the theme's header gap; body typography is not reduced to rescue an invalid assertion.<br>The assertion resolves to standard, compact, or invalid; invalid emits PRESENTATION_ASSERTION_TOO_LONG.<br>takeaway={...} or prompt={...} adds one bar (one or two lines) whose bottom sits on the body bottom. Both keys emit PRESENTATION_BAR_CONFLICT; more than two lines emits PRESENTATION_BAR_TOO_LONG; content reaching into the bar or its gap emits PRESENTATION_BAR_COLLISION on the second TeX pass. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{assertionslide}[kicker={Parenting constitution}]{Six household rules prevent most major unforced errors.}[Agree on these before you are tired.]&lt;br&gt;Evidence body.&lt;br&gt;\end{assertionslide}&lt;br&gt;\end{frame}</code> |
| `cardgrid` | `O{}` | `options` (options, optional=) — columns=2, 3, or 4; optional default card variant. | Only columns=2, columns=3, and columns=4 are supported; invalid values emit a hard diagnostic.<br>Gutters, padding, minimum height, rule weight, and text roles come from presentation tokens.<br>Variants use borders, rails, ordinals, or rule weight in addition to fill.<br>Content only; wrap in \begin{frame}...\end{frame}.<br>Every card in a row takes the height of the row's tallest card (and at least the theme minimum); the row heights are settled on the second TeX pass, so card bodies run once per pass.<br>A grid whose bottom falls below the body area emits the PRESENTATION_CARDGRID_OVERFLOW warning; card type is never reduced. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{cardgrid}[columns=2,variant=surface]&lt;br&gt;\carditem[numbered]{Rule one}{Short evidence.}&lt;br&gt;\carditem[accent-rail]{Rule two}{Short evidence.}&lt;br&gt;\end{cardgrid}&lt;br&gt;\end{frame}</code> |
| `chartslide` | `O{right} m m` | `position` (options, optional=right) — left or right: which side the chart (this environment's content) renders on. Default right.<br>`heading` (text, required) — Heading for the text column.<br>`body` (text, required) — Supporting insight text for the text column. | Same layout as visualtext; named separately so an author or agent authoring a chart slide finds it directly.<br>Content only; wrap in \begin{frame}...\end{frame}.<br>With no header on the frame, the columns start at the theme's header origin and the frame is anchored to the top, whatever the visual's height; inside a header composition they start where a paragraph would. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{chartslide}[right]{Example}{Example}&lt;br&gt;Example content.&lt;br&gt;\end{chartslide}&lt;br&gt;\end{frame}</code> |
| `closingslide` | `m` | `headline` (text, required) — Closing statement or call to action. | Content only; wrap in \begin{frame}[plain]...\end{frame}. | stable since 1.9.3 | <code>\begin{frame}[plain]&lt;br&gt;\begin{closingslide}{Example}&lt;br&gt;Example content.&lt;br&gt;\end{closingslide}&lt;br&gt;\end{frame}</code> |
| `comparison` | `` | — | Content must be exactly two \comparisoncolumn calls.<br>Content only; wrap in \begin{frame}...\end{frame}. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{comparison}&lt;br&gt;\comparisoncolumn{Example}{Example}&lt;br&gt;\comparisoncolumn{Example}{Example}&lt;br&gt;\end{comparison}&lt;br&gt;\end{frame}</code> |
| `evidenceslide` | `O{} m` | `options` (options, optional=) — Optional key list: role=claim (default), question, answer, worked, or consequence, which sets the header kicker and the label above the visual; takeaway={...} for a Takeaway bar or prompt={...} for a prompt bar labelled Predict on question frames and Your turn otherwise (one of the two).<br>`headline` (text, required) — The claim, question, or instruction; content is the visual, separated from it by a rule and the role's label. | Content only; wrap in \begin{frame}...\end{frame}.<br>The headline uses the assertion header (kicker from the role, standard or compact fit); a headline that fits neither emits PRESENTATION_ASSERTION_TOO_LONG.<br>role is one of claim (Claim/Evidence), question (Question/Case), answer (Answer/Check), worked (Worked example/Steps), consequence (Consequence/Evidence); any other value emits PRESENTATION_EVIDENCE_ROLE.<br>A question frame withholds its answer, and the very next frame must be an evidenceslide with role=answer or role=consequence; otherwise PRESENTATION_QUESTION_UNANSWERED. An answer frame that does not directly follow a question emits PRESENTATION_ANSWER_WITHOUT_QUESTION.<br>Advisories: a claim headline ending in ? emits PRESENTATION_CLAIM_IS_QUESTION; a question headline not ending in ? emits PRESENTATION_QUESTION_NOT_PHRASED.<br>takeaway={...} or prompt={...} adds one bar (one or two lines) whose bottom sits on the body bottom. Both keys emit PRESENTATION_BAR_CONFLICT; more than two lines emits PRESENTATION_BAR_TOO_LONG; content reaching into the bar or its gap emits PRESENTATION_BAR_COLLISION on the second TeX pass. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{evidenceslide}[role=question]{Which input changed?}&lt;br&gt;The case, without its answer.&lt;br&gt;\end{evidenceslide}&lt;br&gt;\end{frame}&lt;br&gt;\begin{frame}&lt;br&gt;\begin{evidenceslide}[role=answer]{Only the edited close changed the output}&lt;br&gt;The resolved case.&lt;br&gt;\end{evidenceslide}&lt;br&gt;\end{frame}</code> |
| `fullvisual` | `O{} O{}` | `caption` (text, optional=) — Optional caption, typeset the same way a diagram's is.<br>`source` (text, optional=) — Optional source line. | Content only; wrap in \begin{frame}...\end{frame}. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{fullvisual}[][]&lt;br&gt;Example content.&lt;br&gt;\end{fullvisual}&lt;br&gt;\end{frame}</code> |
| `herometric` | `m m` | `value` (text, required) — The number, dominating the frame.<br>`label` (text, required) — What the number is. | Content only; wrap in \begin{frame}...\end{frame}. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{herometric}{Example}{Example}&lt;br&gt;Example content.&lt;br&gt;\end{herometric}&lt;br&gt;\end{frame}</code> |
| `messageslide` | `m` | `headline` (text, required) — The one assertion this slide makes. | Content only; wrap in \begin{frame}...\end{frame}. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{messageslide}{Example}&lt;br&gt;Example content.&lt;br&gt;\end{messageslide}&lt;br&gt;\end{frame}</code> |
| `referenceslide` | `m O{}` | `title` (text, required) — Compact heading for the references frame.<br>`note` (text, optional=) — Optional usage or limitation note. | Content only; wrap in \begin{frame}...\end{frame}.<br>Use 3–8 referenceitem calls; more than eight emits a hard overflow diagnostic and should continue on another slide.<br>Reference items use the theme-owned source font and are never silently shrunk below it. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{referenceslide}{Sources and use}[Short usage note.]&lt;br&gt;\referenceitem{Author (2026), Title. \\url{https://example.com}}&lt;br&gt;\end{referenceslide}&lt;br&gt;\end{frame}</code> |
| `sectiondivider` | `O{Section} m` | `eyebrow` (text, optional=Section) — Optional small label above the section title; defaults to Section.<br>`title` (text, required) — Section title, also registered as a \section for the PDF outline/bookmarks. | Content only; wrap in \begin{frame}[plain]...\end{frame}. | stable since 1.9.3 | <code>\begin{frame}[plain]&lt;br&gt;\begin{sectiondivider}[Section 01]{Example}&lt;br&gt;\end{sectiondivider}&lt;br&gt;\end{frame}</code> |
| `slidecode` | `` | — | The body is verbatim: the enclosing frame needs [fragile].<br>Code is set at the theme's code font and never wrapped or scaled. A line wider than the box emits PRESENTATION_CODE_OVERFLOW naming the line and the characters that fit; a block whose bottom falls below the body area emits PRESENTATION_CODE_OVERFLOW on the second TeX pass.<br>More than eight lines emits the PRESENTATION_CODE_TOO_LONG warning: show the lines that matter and leave the rest to the handout.<br>The indentation every non-blank line shares is stripped, so an excerpt from inside a function starts at the box's edge; relative indentation is kept, and with tabs in the block only whole stops of four are stripped. The width check counts the stripped lines. | experimental since 1.11.0 | <code>\begin{frame}[fragile]&lt;br&gt;\begin{evidenceslide}{The check fails on the edited close}&lt;br&gt;\begin{slidecode}[language=Python,command={python check.py},output={exit 1}]&lt;br&gt;assert closes == expected&lt;br&gt;\end{slidecode}&lt;br&gt;\end{evidenceslide}&lt;br&gt;\end{frame}</code> |
| `slidetable` | `O{} m +b` | `options` (options, optional=) — Optional keys: width=auto&#124;full&#124;prose (auto is full for three or more columns, prose for two), caption={...}, source={...}, note={...} (a run-in annotation before the caption, as \RKKeyNote), groups={1, 3=2024-01-01, 3=2024-01-02} (column spans in order, each optionally labelled).<br>`columns` (text, required) — One role letter per column: t text, n numeric (right-aligned), i identifier (monospace), c centred; l and r are accepted as t and n. | Content only; place it in a frame or a composition such as evidenceslide or fullvisual.<br>The first row is the header: bold, white on the Ink band. Body rows follow without vertical rules or striping, closed by a hairline.<br>Cells use the theme's table font and are never scaled; there is no resizebox path.<br>A table wider than its measure, or whose bottom (with its caption line) falls below the body area, emits PRESENTATION_TABLE_OVERFLOW naming the rows that fit; the check runs on the second TeX pass.<br>caption and source keys produce the run-in line 'Table N. caption · Source: ...' under the table.<br>groups= splits the columns into spans that must cover every column, or PRESENTATION_TABLE_GROUPS. A hairline separates the groups through every row; labels form a row above the header, inside the band, centred over their spans. Use labels for a table pivoted by date, and unlabelled spans for one series set down two blocks. | experimental since 1.11.0 | <code>\begin{frame}&lt;br&gt;\begin{evidenceslide}{The edited close moves one return}&lt;br&gt;\begin{slidetable}[caption={Closes by entity.},source={Synthetic record.}]{i n n}&lt;br&gt;Entity &amp; Run A &amp; Run B \\&lt;br&gt;E0004 &amp; 98.26 &amp; \RKKey{99.26} \\&lt;br&gt;\end{slidetable}&lt;br&gt;\end{evidenceslide}&lt;br&gt;\end{frame}</code> |
| `tableslide` | `O{right} m m` | `position` (options, optional=right) — left or right: which side the table (this environment's content) renders on. Default right.<br>`heading` (text, required) — Heading for the text column.<br>`body` (text, required) — Supporting insight text for the text column. | Same layout as visualtext; named separately so an author or agent authoring a table slide finds it directly.<br>Content only; wrap in \begin{frame}...\end{frame}.<br>With no header on the frame, the columns start at the theme's header origin and the frame is anchored to the top, whatever the visual's height; inside a header composition they start where a paragraph would. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{tableslide}[right]{Example}{Example}&lt;br&gt;Example content.&lt;br&gt;\end{tableslide}&lt;br&gt;\end{frame}</code> |
| `threepart` | `` | — | Content must be exactly three \threepartcolumn calls.<br>Content only; wrap in \begin{frame}...\end{frame}. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{threepart}&lt;br&gt;\threepartcolumn{Example}{Example}&lt;br&gt;\threepartcolumn{Example}{Example}&lt;br&gt;\threepartcolumn{Example}{Example}&lt;br&gt;\end{threepart}&lt;br&gt;\end{frame}</code> |
| `titleslide` | `` | — | Content only; wrap in \begin{frame}[plain]...\end{frame}.<br>Reads \title/\subtitle/\author/\date and reportkit-core's \rk@leftheader (set with \setreportkitleftheader); set those before use, as with the paged renderer's \maketitle. | stable since 1.9.3 | <code>\begin{frame}[plain]&lt;br&gt;\begin{titleslide}&lt;br&gt;\end{titleslide}&lt;br&gt;\end{frame}</code> |
| `visualtext` | `O{right} m m` | `position` (options, optional=right) — left or right: which side the visual (this environment's content) renders on. Default right.<br>`heading` (text, required) — Heading for the text column.<br>`body` (text, required) — Supporting text for the text column. | Content only; wrap in \begin{frame}...\end{frame}.<br>With no header on the frame, the columns start at the theme's header origin and the frame is anchored to the top, whatever the visual's height; inside a header composition they start where a paragraph would. | stable since 1.9.3 | <code>\begin{frame}&lt;br&gt;\begin{visualtext}[right]{Example}{Example}&lt;br&gt;Example content.&lt;br&gt;\end{visualtext}&lt;br&gt;\end{frame}</code> |

### Command primitives

| Name | Signature | Arguments | Constraints | Stability | Canonical example |
| --- | --- | --- | --- | --- | --- |
| `RKBibliography` | `O{}` | `title` (text, optional=) — Optional heading; defaults to bibliography.title or the publication type's references title. | publication.yaml must declare bibliography.file; otherwise RK_BIBLIOGRAPHY_UNCONFIGURED.<br>Cite only entries that exist in the .bib file. | experimental since 1.11.0 | <code>\RKBibliography</code> |
| `RKCode` | `m` | `code` (text, required) — A path, identifier, command or SQL keyword set inline in monospace. | Monospace in the theme's code colour at the surrounding size; for multi-line code use slidecode. | experimental since 1.11.0 | <code>Run \RKCode{make check} before the build.</code> |
| `RKContents` | `O{}` | `title` (text, optional=) — Optional heading; defaults to the publication type's contents title. | Call at most once; it reads the contents file. | experimental since 1.11.0 | <code>\RKContents</code> |
| `RKKey` | `m` | `value` (text, required) — The one cell, figure or phrase the slide is about. | One key per frame; a second \RKKey on the same page emits the PRESENTATION_KEY_MULTIPLE warning.<br>Marks with a filled Accent band and bold white text, so the emphasis survives greyscale and colour-vision differences; identifiers in monospace stay regular weight. | experimental since 1.11.0 | <code>E0004 &amp; 98.26 &amp; \RKKey{99.26} \\</code> |
| `RKKeyNote` | `m` | `note` (text, required) — Short annotation naming what the key shows, for example 'Highlighted: the edited close'. | Set as a run-in prefix on the next caption line ('note · Table N. caption'); with no caption it stands alone in the caption style. | experimental since 1.11.0 | <code>\RKKeyNote{Highlighted: the edited close}</code> |
| `carditem` | `O{} m m` | `variant` (options, optional=) — plain, surface, accent-rail, numbered, or emphasis; defaults to the parent grid variant.<br>`heading` (text, required) — Card heading.<br>`body` (text, required) — Dense evidence text. | Use inside cardgrid.<br>Only plain, surface, accent-rail, numbered, and emphasis are supported. | stable since 1.9.3 | <code>\carditem[accent-rail]{Heading}{Evidence}</code> |
| `comparisoncolumn` | `m m` | `heading` (text, required) — Column heading.<br>`body` (text, required) — Column content. | Only valid inside a comparison environment. | stable since 1.9.3 | <code>\comparisoncolumn{Example}{Example}</code> |
| `referenceitem` | `m` | `reference` (text, required) — One short source or reference entry. | Only valid inside referenceslide. | stable since 1.9.3 | <code>\referenceitem{Author (2026), Title.}</code> |
| `speakernote` | `O{} +m` | `fields` (options, optional=) — Optional keys: answer={...} (the expected answer), failure={...} (the common wrong answer or failure mode), command={...} (what to run live), handout={...} (text for the handout copy).<br>`text` (text, required) — Free-text presenter notes for this frame. | Nothing is drawn on the slide: the PDF is unchanged. The fields go to &lt;slug&gt;-notes.json beside the PDF, one entry per frame.<br>A second \speakernote in the same frame replaces the first and emits the PRESENTATION_NOTE_REPLACED warning.<br>With presentation.require_notes: true, each content frame without a note is RK_NOTES_MISSING: a warning, or an error under the release and final profiles. | experimental since 1.11.0 | <code>\speakernote[answer={Run B}, failure={Students pick run A because it is first.}]{Pause for predictions before revealing the answer.}</code> |
| `threepartcolumn` | `m m` | `heading` (text, required) — Column heading.<br>`body` (text, required) — Column content. | Only valid inside a threepart environment. | stable since 1.9.3 | <code>\threepartcolumn{Example}{Example}</code> |

<!-- REPORTKIT-CONTRACT:END -->
