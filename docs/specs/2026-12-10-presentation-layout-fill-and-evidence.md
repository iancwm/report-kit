# Presentation layout: frame fill, equal cards, and evidence furniture

**Status:** Phases 1–3 implemented (header origin and top anchoring; run-in caption, references and lists; teaching roles, see D9 and §5.8; shipped in #89). Phases 4–7 are superseded by `docs/specs/2026-12-18-presentation-review-sprint-engine.md` (items A2, A5, A6, A8).
**Date:** 2026-12-10
**Scope:** `presentation` structure; `executive` slides adapter (tokens are
mirrored in `venture` so the shared token contract stays complete)
**Origin:** An external design critique of a rendered course deck
(`week-1-reproducible-workflow-entry-diagnostic-and-bridge.pdf`, 18 frames,
`presentation` × `executive`), plus a LaTeX "fix spec" written by an agent
that saw only the PDF. Per `skills/review-triage`, those findings are leads
to reproduce, not instructions. This spec keeps the findings that reproduce
against the engine, states their root causes in ReportKit's code, and
replaces the external spec's mechanics with ones that fit the build system.
Root causes were checked against the deck source in
`iancwm/quant-finance-data-engineering-course` (`publications/weeks/week-NN/deck/report.tex`,
direct TeX, `presentation` × `executive`); see Appendix A. Weeks 1, 4 and 6
were rebuilt and measured as a baseline (56 frames); see Appendix B. Where
the measurements contradict the critique, they win.

## 1. Problem

On the sample deck, the critique's main complaint holds: working frames are
underfilled and evidence looks like a small island. Each symptom we
reproduced has an engine-level cause. None of them is caused by deck content.

| # | Symptom in the PDF | Root cause in the engine |
| --- | --- | --- |
| S1 | Card frames (pp. 3, 4, 10–12, 14): the title sits at the top and the card row floats mid-slide. *Measured:* the empty space is **between title and cards** (22.5–22.7 mm on all 17 card slides), not below them; content already reaches 73–88% of the height. | These frames are `assertionslide` + `cardgrid[columns=3]` (83 assertion slides, 80 three-column grids across 12 weeks). `assertionslide` always reserves the full `\RKTokPresentationAssertionHeaderMaxHeight` (24 mm) even for a one-line title (about 8 mm of ink), which leaves a ~16 mm dead band between title and cards. Beamer's default `[c]` vertical centring (the adapter never makes frames top-aligned) then centres header and cards together. The same two causes affect plain Markdown frames, which also fall back to Beamer's default frametitle template. |
| S2 | Card bottoms are ragged (pp. 3, 4, 12, 14). | `\carditem` (`reportkit-presentation.sty`) sizes each card on its own: natural height, or `\RKTokPresentationCardMinHeight` (22 mm) if that is taller. Cards in a row are never measured together. |
| S3 | Claim/evidence frames (pp. 5–8, 13, 15): the claim is huge and wraps to 2 lines, and the `CLAIM` kicker sits about 2.5 mm from the canvas top, higher than every other title. | `evidenceslide` sets the claim in `\RKTokPresentationMessageFont` (23 pt, the *hero* role) instead of the working-slide assertion role. It also skips the measured header envelope that `assertionslide` uses, and since it does not reserve a header height, the frame's `[c]` centring moves it. |
| S4 | Evidence tables are narrow and centred; the gap from the `EVIDENCE` label to the table is large; numbers are left-aligned; header styles differ between decks. | Evidence tables are author `tabular`s inside a TikZ `\node` in a `diagram` (38 tables across 12 weeks, all `l` columns with `\hline`; 10 of them are `\scriptsize` with `\arraystretch` 0.84, emitted by `publications/figures/spec11-cases/render.py`). `diagram` and `fullvisual` both centre at natural width (`\RKDiagramPlacementBegin` = `center` in `reportkit-slides-core.sty`; `fullvisual` = `\vfill\centering`). No slide table primitive owns width, alignment, or header style. Pipe tables in Markdown decks go through `table-widths.lua`, which leaves `AlignDefault` (left) on numeric columns. |
| S5 | Caption, then a separate `Source:` line, then the footline: three stacked lines at the bottom (pp. 5–8, 13, 15). | `\RKDiagramCaption` and `\RKDiagramSource` each start their own paragraph. The theme's `\source` is hard-coded at 6.4 pt and the caption token is 7.5 pt, so both read as footnotes. |
| S6 | On reference and source slides, wrapped lines do not align under the first line's text. | `\referenceitem` sets `\hangindent=5mm` but builds the label as `\textbullet\hspace{2mm}`. Its width is not 5 mm, so line 2 starts at a different x than line 1. |
| S8 | *(Found in the baseline, not in the critique.)* On 9 of 14 evidence slides the `CLAIM` kicker sits 1.0–1.7 mm from the canvas top, inside the 8 mm safe margin; the rest sit at 3.2–8.4 mm. | The evidence column (kicker, 23 pt claim, rule, label, `diagram` with its `minspace`, caption, source) is about as tall as Beamer's text area. Beamer has no top margin without a headline, and `[c]` centring of a full-height column pins it to the edge. Fixed by D1/D3: a fixed 8 mm header origin, and a smaller claim. |
| S7 | The code line on p. 14 is bare monospace with no box. (The course decks contain no code blocks, only 39 inline `\texttt` uses, so this affects Markdown decks and future code slides, not this course.) Pandoc's highlight colours are the default Kate palette, not the theme's. | Pandoc `Highlighting`/`Shaded` (`reportkit-pandoc.sty`) has an empty `Shaded` environment and fixed RGB token colours. The slides renderer has no code-surface treatment. |

Findings that **did not** hold, and are rejected:

- *"Body copy is serif."* The executive theme loads `libertinus` and every
  composition sets `\sffamily`. The face is Libertinus Sans, a humanist sans.
  No font change.
- *"Caption grey fails contrast."* `Muted` (#566273) is 6.19:1 on white and
  5.66:1 on `Surface`. `Accent` (#0B7285) is 5.59:1 on white. All pass
  4.5:1. The problem is **size** (S5), not colour.
- *"Add one diagram per concept."* That is a content decision for deck
  authors (`references/presentation-authoring.md` already covers diagrams),
  not a template change. Out of scope.

## 2. Why the external fix spec cannot be applied as written

| External spec says | Conflict with ReportKit | This spec instead |
| --- | --- | --- |
| Edit `week-*/**/*.tex` and write the results to `fixed/`. | Publication content lives in consumer projects outside the engine (AGENTS.md, `references/repository-boundary.md`). Look and feel is owned by theme tokens, not by per-deck preambles. | Change the theme adapter and composition package once, so every deck gets the fix on rebuild. Deck-side changes are limited to an optional migration in §6. |
| 13.33 in × 7.5 in canvas; absolute sizes such as 32 pt title, 19 pt body, 16 pt table. | `reportkit-slides.cls` uses Beamer `aspectratio=169`: a **160 × 90 mm** canvas with 8 mm side margins (144 mm measure). At this scale the external sizes would *shrink* our type (19 pt × 0.47 ≈ 9 pt). | Keep the critique's *ratios and zones*, and re-derive tokens for 160 × 90 mm (§4). |
| `latexmk -pdf`, plus "no engine switch". | The executive theme requires LuaLaTeX (D9), and builds go through `reportkit build`. | Verify with `reportkit build` / `render` / `inspect` and the pytest geometry suite. |
| "Use `enumitem` for itemize." | Under Beamer, list appearance is owned by Beamer templates. Re-driving `itemize` through enumitem fights Beamer's overlay-aware lists. | Use Beamer `itemize item` templates and lengths (§5.6). |
| Shared preamble with a fixed colour list. | The palette is defined in `reportkit-theme-executive.sty` and is mirrored in `python_scripts/reportkit/themes/executive.py` (a palette parity test enforces this). | No new hues. One derived colour (`CodeRail` = `Muted`) is an alias only. |
| Content must fill 62–78% of the height on every slide. | Title, divider, message, closing, and metric frames are deliberately sparse (`presentation-authoring.md` composition roles). | The fill target applies only to frames whose surface role is `content` (§7, AC7). |

## 3. Decisions

- **D1 — Working frames are top-aligned with a fixed header origin.** Every
  frame with the `content` role starts its header at the same y. The body
  follows the header's measured height after a fixed gap, so frames with the
  same header shape share one body start. It is never centred. *(Revised in
  phase 1: a fixed two-step reservation left a ~13 mm void under one-line
  titles, the very gap this spec closes.)*
- **D2 — Plain Markdown frame titles use the assertion header.** (Not used by the course decks, which are direct TeX; it keeps Markdown decks consistent.) The
  adapter's Beamer `frametitle` template uses the same fonts, envelope, and
  fit logic as `assertionslide`. A Markdown `# Heading` and a TeX
  `assertionslide` then render identically.
- **D3 — `evidenceslide` is a working slide, not a hero slide.** The claim
  uses the assertion fit (standard/compact), and `CLAIM` becomes the
  envelope's kicker. The rule and the `EVIDENCE` label follow at fixed gaps.
- **D4 — Cards in a row share one height.** That height is the larger of the
  tallest card's natural height and the theme's row minimum.
- **D5 — Slide evidence tables get one theme-owned treatment:** full-measure
  and flush-left, an `Ink` header band with white bold labels, booktabs
  horizontal rules only, right-aligned tabular-figure numeric columns, and at
  most one `\RKKey` highlight per frame.
- **D6 — Caption and source are one run-in line** directly under the
  evidence, at a readable size. A slide never stacks a separate source line
  above the footline.
- **D7 — Code on slides sits in a code surface** that cannot be mistaken
  for a card. Syntax colours are restricted to the theme palette. Lines are
  never wrapped and the font is never shrunk to fit.
- **D8 — Sparse roles stay sparse.** `titleslide`, `sectiondivider`,
  `appendixdivider`, `messageslide`, `herometric`, and `closingslide` keep
  their centred composition and are exempt from the fill target.
- **D9 — An evidence slide's labels follow its teaching role.** `CLAIM`
  and `EVIDENCE` are right only for a slide that states something and
  proves it. In the course decks most of these slides do something else:
  28 of 59 headlines are questions, and most of the rest are instructions
  or answers (Appendix E). `evidenceslide` takes a `role` from a fixed list,
  and the role sets both labels. The layout, spacing and header fit from
  D3 do not change. A slide is a **question** only when it is truly a
  question-and-answer pair: the question frame withholds the answer, and
  the very next frame gives it. A question headline over a visual that
  answers it (for example, "What does the wrong rule cost?") is a
  `consequence`, not a `question`. *(Added after phase 2 at the course
  author's request; the reveal rule is the author's decision.)*

## 4. Tokens (160 × 90 mm canvas)

Every new token must be declared in `reportkit-core.sty`'s
presentation-token sentinels (`\rk@styletokenerror` default) and populated
by **both** `reportkit-theme-executive-slides.sty` and
`reportkit-theme-venture-slides.sty`, or
`test_slides_adapters_populate_every_presentation_token` fails. Venture may
reuse the executive values unless its own review says otherwise.

| Token | Current | New (executive) | Purpose |
| --- | --- | --- | --- |
| `\RKTokPresentationHeaderTop` *(new)* | — | `8mm` | Canvas top to the header's first line (kicker or title). Equals the side margin. |
| `\RKTokPresentationAssertionHeaderMaxHeight` | `24mm` | `24mm` | Upper bound for the header; selects the compact font and, past it, the too-long diagnostic. No longer reserved. |
| `\RKTokPresentationHeaderGap` *(new)* | 3 mm (hard-coded) | `4mm` | Envelope bottom to the first body line. |
| `\RKTokPresentationCardMinHeight` | `22mm` | `30mm` | Row minimum for 3- and 4-column grids. |
| `\RKTokPresentationCardMinHeightWide` *(new)* | — | `34mm` | Row minimum for 2-column grids. |
| `\RKTokPresentationCardHeadingFont` *(new)* | Annotation 8/9.5 bold | `10.5pt/13pt` | Card heading (bold is applied by the composition). |
| `\RKTokPresentationDenseBodyFont` | `10pt/12pt` | `11pt/14pt` | Card and dense body. |
| `\RKTokPresentationCardPadding` | `3.5mm` | `4mm` | Card inner padding. |
| `\RKTokPresentationTableFont` *(new)* | — | `10.5pt/13pt` | Slide table body. |
| `\RKTokPresentationTableHeadFont` *(new)* | — | `9pt/11pt` | Slide table header (bold, white on `Ink`). |
| `\RKTokPresentationTableRowStretch` *(new)* | — | `1.3` | `\arraystretch` inside slide tables. |
| `\RKTokPresentationTableColSep` *(new)* | — | `2.2mm` | `\tabcolsep` inside slide tables. |
| `\RKTokPresentationCodeFont` *(new)* | — | `9.5pt/12pt` | Mono code on slides; the floor, never shrunk. |
| `\RKTokPresentationCaptionFont` | `7.5pt/9pt` | `8.5pt/10.5pt` | Run-in caption + source line. |
| `\RKTokPresentationBodyFont` | `11.5pt/15pt` | unchanged | — |
| `\RKTokPresentationSourceFont` | `6.8pt/8.2pt` | unchanged | Footline and reference items only. |

Derived zones (executive), recorded here so tests can assert them:

- Header origin: y = 8 mm.
- Body start (measured in phase 1): about 18 mm under a one-line title,
  about 26 mm under a two-line title, about 39 mm on claim/evidence frames
  (evidence canvas, below the rule and `EVIDENCE` label).
- Footline band: the bottom 6 mm; the body must end by y = 82 mm.
- A 3-column card row at the phase-2 minimum (30 mm) under a one-line title
  ends at y ≈ 48 mm. Fill comes from the phase-2 card minimum and the phase-4
  table width, not from padding gaps.

## 5. Required changes

### 5.1 Frame alignment and the plain-frame title (S1; D1, D2)

File: `latex_templates/themes/reportkit-theme-executive-slides.sty` (and the
venture adapter).

1. *(As implemented.)* Beamer's frame default is unchanged. Working
   compositions end with third-order glue (`\vskip 0pt plus 1filll`), which
   dominates Beamer's first-order centring, so they anchor to the top while
   `\vfill`-centred sparse roles stay centred without any Beamer internals.
   The header is placed by `\vspace*` to `\RKTokPresentationHeaderTop`,
   measured from the canvas top and compensated for the `\vskip-\parskip`
   that Beamer inserts at the start of every frame body.
2. Set `\setbeamertemplate{frametitle}` to render the header envelope:
   - place the title at `\RKTokPresentationHeaderTop`;
   - use `\RKTokPresentationAssertionFont`, `\sffamily\bfseries`, `Ink`;
   - measure it with the same routine as `assertionslide`;
   - reserve its measured height, bounded by `HeaderMaxHeight`;
   - then add `\RKTokPresentationHeaderGap`.

   *(As implemented, the template lives in `reportkit-presentation.sty`, which
   owns structure, and zeroes Beamer's frame top skip from inside the title
   box, so titled plain frames anchor to the top too.)*

   An over-long plain frame title emits the **warning**
   `PRESENTATION_FRAMETITLE_TOO_LONG` (not an error: plain frames predate the
   header contract and must not stop existing decks from building).
3. Move the header-measuring routine
   (`\rkpresentation@measureheader` / `\rkpresentation@fitassertion`) into a
   reusable form, e.g. `\rkpresentation@header{<kicker>}{<title>}{<deck>}`,
   so that `assertionslide`, `evidenceslide`, and the frametitle template
   share one implementation. `assertionslide` keeps its current hard error
   for an over-long assertion.
4. Change `assertionslide` to reserve its measured header height instead of
   always reserving `HeaderMaxHeight`. *(Measured: the title-to-card gap
   falls from 22.7 mm to 4.1 mm.)*

### 5.2 `evidenceslide` (S3; D3)

File: `latex_templates/publication_types/reportkit-presentation.sty`.

The new order is:

1. header envelope with kicker `Claim` and the claim as title (assertion fit);
2. `\RKTokPresentationHeaderGap`;
3. `Hairline` rule at `\RKTokPresentationRuleWidth`;
4. 3 mm;
5. the `EVIDENCE` kicker;
6. 2 mm;
7. the evidence body, starting at the top. No `\vfill` and no centring.

The claim no longer uses `\RKTokPresentationMessageFont`. An over-long
claim raises `PRESENTATION_ASSERTION_TOO_LONG`, as assertions do. **This is
a behaviour change for existing decks.** List it in CHANGELOG under
"Breaking" with the remediation "shorten the claim or split the slide".

### 5.3 Equal-height card rows (S2; D4)

File: `reportkit-presentation.sty`.

1. Change `cardgrid` to collect its body (`+b`) and process it **twice**:
   - **Measure pass:** typeset each `\carditem` into a scratch box and
     record the natural inner height of the tallest card in each row (row
     index = card index ÷ columns), e.g. in an `l3prop` or a `\csname` per
     row. Save and restore the card counters so `numbered` ordinals are not
     advanced twice.
   - **Render pass:** typeset each card into
     `\parbox[t][<row height>][t]`, where row height = max(tallest natural
     inner height, row minimum − 2·padding − 2·rule).
2. Use `CardMinHeightWide` as the row minimum for `columns=2`, and
   `CardMinHeight` for 3 and 4.
3. Card heading uses `\RKTokPresentationCardHeadingFont`, bold, `Ink`.
   `numbered` and `accent-rail` prefixes keep their current form at the new
   size.
4. Card text stays top-aligned inside its card. The row is flush-left at
   full `\linewidth`; the existing gutter arithmetic is unchanged.
5. A grid whose tallest row would end below y = 82 mm emits
   `PRESENTATION_CARDGRID_OVERFLOW` (warning). Remediation: shorten the
   cards or split the slide. Never shrink type.

### 5.4 Slide table treatment (S4; D5)

New command primitive file or section: `slidetable` in
`reportkit-presentation.sty`, registered in the contract registry the same
way commit `b2eaca2` registered the quiz primitives, so the generated
contract in `references/presentation-authoring.md` lists it.

```latex
\begin{slidetable}[width=auto|full|prose]{l l r r}
Entity & Observation & Run A close & Run B close \\
E0004 & 2024-01-02 & \RKKey{97.52} & 98.52 \\
\end{slidetable}
```

- **Body:** the first row is the header. It is set in `TableHeadFont`,
  bold, white, on an `Ink` band (`\rowcolor` from colortbl; request
  `xcolor`'s `table` option before Beamer loads xcolor). Body rows are white,
  in `TableFont` and `Ink`, with booktabs `\midrule` between header and body
  and `\bottomrule` at the end. No vertical rules and no zebra striping.
- **Width:**
  - `auto` (default) is `full` for ≥ 3 columns and `prose` for 2 columns;
  - `full` is `\linewidth` (tabularx: `l` becomes `X`, `r` becomes a
    right-aligned `X`);
  - `prose` is `\RKTokPresentationProseWidth`.

  Always flush-left at the text margin, never centred.
- **Spacing:** `\arraystretch` = `TableRowStretch`, `\tabcolsep` =
  `TableColSep`.
- **Numbers:** inside `slidetable`, `\addfontfeatures{Numbers={Monospaced,Lining}}`
  gives tabular lining figures. First verify that the Libertinus Sans build
  shipped by TeX Live provides `tnum`. If it does not, record that in
  `references/font-setup.md` and accept proportional figures. Do not change
  the font.
- **Key:** `\RKKey{…}` is bold + `Accent`. It works in any slide text, not
  only tables. A per-frame counter (reset by `env/frame/before`) warns
  `PRESENTATION_KEY_MULTIPLE` when a frame uses more than one.
- **Overflow:** a table wider than its measure, or one that ends below
  y = 82 mm, emits `PRESENTATION_TABLE_OVERFLOW` (warning). The remediation
  says to split the rows across frames or cut columns. Never scale the table
  box (no `\resizebox`), and never go below `TableFont`.

**Markdown path.** Add a Beamer-only Lua filter,
`publication_pipeline/filters/slide-tables.lua`. Run it in `render_markdown()`
when `writer == "beamer"`, **instead of** `table-widths.lua`. It:

1. Converts each pipe or simple table into a `RawBlock` that emits
   `slidetable`. Column count and width mode are derived as above.
2. Sets a column to `r` when its alignment is `AlignDefault` and every
   non-empty body cell matches a numeric pattern: optional sign, digits with
   `,` groups, optional decimals, an optional `%` or `x` suffix, or a
   bracketed negative. Dates (`2024-01-01`), IDs (`E0004`), and booleans stay
   left-aligned. Explicit author alignment (`---:`, `:---`) always wins.
3. Maps a span `[97.52]{.key}` to `\RKKey{97.52}`.

**Caption and source.** A `slidetable` placed in `evidenceslide` or
`fullvisual` uses the run-in caption from §5.5. The `diagram` environment is
for TikZ figures. Tables should stop going through it, and §6 covers
migrating existing decks.

### 5.5 Run-in caption and source (S5; D6)

File: `latex_templates/reportkit-slides-core.sty` (slides renderer hooks
only; paged behaviour is unchanged).

- `\RKDiagramCaption{…}` steps the figure counter and **stores** the caption
  in a pending macro. It does not typeset.
- `\RKDiagramSource{…}` typesets one ragged-right paragraph in
  `\RKTokPresentationCaptionFont`, `Muted`:
  **Figure n.** caption · *Source:* text. If no caption is pending, it
  typesets just *Source:* text.
- A new flush hook typesets a still-pending caption alone. `diagram`'s end
  code and `rkpresentation@fullvisual@end` call it. Add the hook to
  `\RKAssertRendererHooks`, implement it as a no-op in
  `reportkit-paged-core.sty`, and extend
  `test_reportkit_slides_core_implements_every_renderer_hook`.
- 2 mm above the line and nothing below it, so the line sits directly under
  the evidence.
- In slides, the theme's stand-alone `\source{…}` also uses
  `\RKTokPresentationCaptionFont` instead of the hard-coded 6.4 pt. Override
  it in the slides adapter, not in `reportkit-theme-executive.sty`, which
  paged builds share.
- `fullvisual`/`architectureslide`: replace the top `\vfill` with nothing
  (top-aligned evidence). Keep `\centering` only for TikZ content. A
  `slidetable` inside is flush-left because it sets its own width.

### 5.6 Lists and references (S6)

- `\referenceitem`: set the label in a fixed box,
  `\makebox[5mm][l]{\color{Accent}\textbullet}`, matching `\hangindent=5mm`,
  so wrapped lines align under the first line's text.
- In the slides adapter, set the Beamer list templates:
  `itemize item` = a small `Ink` square (`\rule` about 0.4 em), with
  sub-items as an en dash in `Muted`. Set `\leftmargini` = 5 mm, and set
  `\labelsep` so wrapped lines align under the text. Item separation is
  2 pt; parskip inside items is 0.

### 5.7 Code surface (S7; D7)

Slides adapter, applied with `\AtBeginDocument`, because
`reportkit-pandoc.sty` is loaded after the theme by `slides-base.tex`:

- `\renewenvironment{Shaded}` becomes a full-`\linewidth` tcolorbox:
  - white fill, `Hairline` frame at `\RKTokPresentationCardRuleWidth`;
  - a 2 pt `Muted` left rail, and padding = `CardPadding`;
  - no shadow and no title bar.

  White plus a rail keeps it visibly unlike a `Surface` card.
- `Highlighting` uses `\RKTokPresentationCodeFont` in mono (Libertinus
  Mono, from the `libertinus` package). Wrap a bare `verbatim` code block
  from Pandoc in the same surface.
- Remap the Pandoc token macros to the palette:
  - `KeywordTok`, `ControlFlowTok`, `ImportTok`: `Accent`, bold;
  - `DecValTok`, `FloatTok`, `BaseNTok`: `Accent`;
  - `CommentTok`, `DocumentationTok`: `Muted`, italic;
  - all others: `Ink`;
  - `AlertTok` and `ErrorTok` keep `RedFlag`.
- No line wrapping. A line wider than the box produces an overfull hbox. The
  build's log scan should report it as `PRESENTATION_CODE_OVERFLOW`, with the
  remediation "shorten or split the line".
- Apply the same palette and the code font floor to the TeX `codeblock`
  primitive (`reportkit-code.sty`) when the renderer is slides.

### 5.8 Teaching roles on `evidenceslide` (D9)

File: `latex_templates/publication_types/reportkit-presentation.sty`.

The signature becomes `\begin{evidenceslide}[role=<role>]{<headline>}`. The
optional argument is a key–value list (l3keys); `role` is its only key in
this phase. Omitting it means `role=claim`, so existing decks build
unchanged.

| `role` | Header kicker | Label above the visual | Use |
|---|---|---|---|
| `claim` (default) | Claim | Evidence | A statement the visual proves |
| `question` | Question | Case | A prompt whose answer is withheld until the next frame |
| `answer` | Answer | Check | The frame that resolves the immediately preceding `question` |
| `worked` | Worked example | Steps | A method shown step by step, not tied to a question |
| `consequence` | Consequence | Evidence | The measured cost or effect of a rule; it may answer a `question` |

The kicker and label strings live in the presentation layer. The roles are
not theme tokens, so adapters do not change.

**Question–answer pairing.** The pairing rule needs no labels or aux file:

- A `question` slide sets a global pending flag at its end.
- Every presentation composition clears the flag when it starts; all of
  them already call `\RKTokPresentationSurface`, which is the hook point.
  If the flag is set and the new slide is not an `evidenceslide` with role
  `answer` or `consequence`, the build stops with
  `PRESENTATION_QUESTION_UNANSWERED`.
- A flag still set at `\end{document}` raises the same error.
- An `answer` slide with no pending question raises
  `PRESENTATION_ANSWER_WITHOUT_QUESTION`.

The reveal is a separate following frame, not Beamer overlays (`\pause`,
`\only<2>`). There are three reasons:

- PDF handouts and printed packs stay complete.
- Page count stays equal to frame count, so the AC10 invariant holds.
- The course decks already place every real answer on the next frame
  (Appendix E).

The engine cannot see whether a question frame's visual gives the answer
away; that stays an authoring rule. Add it to the review checklist and to
the generated authoring guide: on a `question` frame, the caption, table and
annotations must not state the answer.

**Advisories.** These are warnings, not errors; questions are judged by
wording, which the engine cannot fully check:

- `PRESENTATION_CLAIM_IS_QUESTION`: a `claim` headline ends with `?`. The
  message suggests `question` (if the next frame answers it) or
  `consequence`.
- `PRESENTATION_QUESTION_NOT_PHRASED`: a `question` headline does not end
  with `?`.

**Contract.** Update the `evidenceslide` contract JSON:

- add an optional `options` argument listing the five roles;
- add constraints `role_vocabulary` and `question_answered_next_frame`;
- add an example of a question/answer pair.

Then run `./reportkit docs --write`. `composition_audit.py` keeps counting
`evidenceslide` as one role regardless of `role`, so the presentation
`required_roles` check is unaffected.

**Out of this phase:**

- Markdown syntax for roles: no Lua filter emits `evidenceslide` today.
- Per-theme wording of the labels.
- A handout mode that merges a question with its answer.

## 6. Consumer-deck migration (separate session, outside this repo)

After the engine ships, the course decks improve on rebuild with no source
edits for S1–S3, S5 and S6. S4 needs a deck-side change because every
evidence table is a `tabular` inside a `diagram` node. Replace that
`diagram`+`\node`+`tabular` with `slidetable`, and pass the caption and
source through the run-in caption (a `fullvisual[caption][source]` around
the table, or new optional `caption`/`source` keys on `slidetable`; decide
in phase 5). Change the generator, not its output, for the 10 tables that
`publications/figures/spec11-cases/render.py` writes, and drop their local
`\scriptsize`/`\arraystretch`/`\tabcolsep` overrides. Bump the decks'
`reportkit.lock` to the engine release that ships these changes. Values, labels,
and row order stay byte-identical. Mark the one proving cell with
`\RKKey` (or `{.key}` in Markdown), and only where the deck's own text names
it. Do this one week per session, per AGENTS.md session discipline, and
verify with the invariants in AC10.

The teaching roles (§5.8) also need deck-side edits. Add `[role=…]` to each
`evidenceslide` from the classification in Appendix E. Confirm each one by
reading the slide, not from the heuristic. In particular:

- Check that each `question` frame's caption does not reveal the answer.
  Week 4's "Which folders can stay closed?" caption states the rule, so it
  is a `worked` slide or needs a new caption.
- Set the role in `publications/figures/spec11-cases/render.py` for the
  practice (`question`) and cost (`consequence`) slides it generates.
- Headlines stay word-for-word unless a slide is reclassified and the
  author approves new wording.

## 7. Acceptance criteria

Add a fixture deck under
`latex_templates/examples/executive-presentation-layout/`. It needs one
frame of each kind:

- a plain Markdown frame with a cardgrid of uneven card lengths (3-col and
  2-col);
- an `evidenceslide` with a numeric `slidetable` plus caption and source;
- a Markdown pipe table with numeric columns and a `{.key}` span;
- a fenced Python code block;
- a `referenceslide` with wrapping items;
- a `messageslide` and a `closingslide`.

Add `tests/test_presentation_layout.py`, which builds the fixture and
asserts the following with the PyMuPDF helpers in `tests/geometry.py`
(1 mm tolerance unless stated):

- **AC1 Header origin.** The header's TeX line box starts at 8 mm. Measured
  in the PDF (whose text boxes start at the font ascender, about 1.3 mm
  higher): title-led frames (assertion, plain frame title, references) share
  one first baseline within 0.2 mm, and kicker-led frames (kicker assertion,
  `CLAIM`) share another.
- **AC2 Body start.** Title-to-body gap ≤ 6 mm on every `content` frame
  (baseline: 22.5–22.7 mm on card slides). No text box on a working frame
  starts above 6 mm (baseline: 9 evidence slides at 1.0–1.7 mm). `messageslide`/`closingslide` headlines stay
  vertically centred (±3 mm of the canvas centre for a 1-line headline).
- **AC3 Equal cards.** All filled card rectangles in a row have equal height
  (< 0.5 pt difference), and no card is shorter than its row minimum.
- **AC4 Tables.**
  - `slidetable` left edge = text margin (8 mm).
  - Width = 144 mm (`full`) or 110 mm (`prose`).
  - The header band is filled `Ink` with white text.
  - Every numeric column's cells share a right edge (± 0.3 pt).
  - The `.key` cell is rendered bold in `Accent`.
- **AC5 Caption line.** Exactly one caption/source line sits under the
  evidence. Its baseline is 2–4 mm under the evidence bottom, and nothing
  else sits between it and the footline.
- **AC6 Code.** The code surface spans `\linewidth` from the text margin,
  the mono glyph size is ≥ 9.5 pt, keywords are `Accent`, and there are no
  wrapped lines.
- **AC7 Fill (content frames only).** The lowest content bottom on every
  `content`-role frame in the fixture is ≥ 60% of canvas height (y ≥ 54 mm).
  Also add a non-fatal `PRESENTATION_UNDERFILLED` warning to
  `reportkit inspect` for presentation targets. It fires when a `content`
  frame's lowest content ends above 50% of the height. Frames emit their
  role at shipout by `\typeout{REPORTKIT-FRAME-ROLE=<role>}` from the
  adapters' `\RKTokPresentationSurface`; plain frames default to `content`.
- **AC8 References.** On each wrapped `\referenceitem`, line 2's x0 equals
  line 1's text x0 (± 0.3 pt).
- **AC9 Contracts.**
  - Both adapters populate every new token.
  - The renderer-hook test covers the caption flush hook.
  - The generated contract in `presentation-authoring.md` lists `slidetable`
    and `RKKey`.
  - `pytest` passes in full.
  - `executive-presentation` and `executive-presentation-density` still
    build with no new warnings except intended `PRESENTATION_*` advisories.
- **AC10 Content invariants (regression on existing examples and the
  sample deck).**
  - Frame count is unchanged. (Page count equals frame count unless a
    frame uses overlays, such as an in-frame `answer`; amended by A4 of the
    2026-12-18 engine sprint.)
  - The `pdftotext` word sequence is unchanged, except that the caption and
    source now share a line (compare whitespace-normalised text).
  - Fonts are unchanged per `reportkit inspect`.
- **AC11 Visual review.** Render the fixture and the sample deck with
  `reportkit render`, and record a manual review with `reportkit review`. If
  page images cannot be viewed, record `--visual-review unavailable` and say
  so. Never claim a review that was not done.
- **AC12 Teaching roles.** The fixture has one `evidenceslide` of each
  role, with a `question` followed by its `answer`.
  - The tests read each role's kicker and visual label from the PDF text.
  - A role-less `evidenceslide` still renders `Claim`/`Evidence`.
  - The header and visual-label baselines match a `claim` slide's (± 0.2 mm).
  - Expected-failure fixtures check the errors:
    - a `question` followed by an `assertionslide` stops with
      `PRESENTATION_QUESTION_UNANSWERED`;
    - a `question` on the last frame stops the same way;
    - an `answer` after a `claim` stops with
      `PRESENTATION_ANSWER_WITHOUT_QUESTION`.
  - A `claim` ending in `?` logs `PRESENTATION_CLAIM_IS_QUESTION` and still
    builds.

## 8. Implementation order

Each phase is shippable alone with its tests. Run one phase per session.

1. **Tokens + header envelope + top alignment** (§4, §5.1, §5.2): AC1, AC2.
   *Done; see Appendix C.*
2. **Run-in caption/source, references, lists** (§5.5, §5.6): AC5, AC8.
   *Moved ahead of equal cards: it recovers the ~7 mm that Week 9 p. 5 needs
   to fit again (Appendix C).*
   *Done; see Appendix D.*
3. **Teaching roles on `evidenceslide`** (§5.8): AC12. Added after
   phase 2 because the course decks need it most and it is small: labels,
   one pairing flag, two advisories. It does not touch spacing.
   *Done; see Appendix F.*
4. **Equal-height cards** (§5.3): AC3.
5. **Slide tables + Markdown filter + `\RKKey`** (§5.4): AC4.
6. **Code surface** (§5.7): AC6.
7. **Fill audit, fixture completion, docs, CHANGELOG** (AC7, AC9–AC11).
   Update `references/presentation-authoring.md`: cardgrid row equalisation,
   `slidetable`, `\RKKey`, the run-in caption, and the new evidenceslide
   claim limit, and the teaching roles with the question–answer rule.

## 9. Out of scope

- Font family, palette hues, canvas size, and engine.
- New compositions beyond `slidetable`/`\RKKey`, such as diagrams per
  concept.
- Changing deck wording, slide count, evidence values, or ordering.
- Paged renderers: every hook change is slides-only, and paged hooks get
  no-ops.

## 10. Open questions

0. Should the course decks' `messageslide` frames that list sources
   ("Practice sources", "Editorial references") move to `referenceslide`?
   That is a deck-side authoring change, outside this spec.

1. Is the `evidenceslide` claim downgrade (hero 23 pt → assertion
   18.5/16.5 pt with a hard length limit) acceptable as a breaking change?
   The alternative is a softer `PRESENTATION_EVIDENCE_CLAIM_LONG` warning
   for one minor release.
2. Should `slidetable` also be offered to paged themes later? Here it is
   kept presentation-only on purpose.

## Appendix A. Course-source verification

Checked against `iancwm/quant-finance-data-engineering-course` at `5597739`.
The supplied PDF was built from a later revision (its footer reads "Draft
dated 10 December 2026"; HEAD still has "DRAFT for human verification"),
but its frame structure matches Week 1's `report.tex` frame for frame.

| PDF page | Frame label | Composition |
| --- | --- | --- |
| 1 | `cover` | `titleslide` |
| 2, 9, 16, 18 | `practice-objective`, `reflection`, `practice-credits`, `editorial-references` | `messageslide` |
| 3, 4, 10, 11, 12 | `course`, `reproduce`, `shell`, `connection`, `practice` | `assertionslide` + `cardgrid[columns=3]` |
| 5, 6, 15 | `teaching-prediction`, `teaching-example`, `practice-result` | `evidenceslide` + `diagram` + `tabular` |
| 7 | `spec11-case` | `evidenceslide` + `diagram` + `\scriptsize` `tabular` (generated) |
| 8 | `spec11-consequence` | `evidenceslide` + `diagram` + boxed node |
| 13 | `practice-path` | `evidenceslide` + `diagram` (3-node flow) |
| 14 | `practice-debrief` | `assertionslide` + `cardgrid` + `\texttt` line + text |
| 17 | `sources` | `closingslide` |

Primitive counts across the 12 deck sources: `assertionslide` 83,
`cardgrid[columns=3]` 80, `diagram` 65, `evidenceslide` 59,
`messageslide` 53, `tabular` 38, `closingslide` 12, `referenceslide` 3
(14 `\referenceitem`), `chartslide` 1, `tableslide` 1. There are no code
blocks. So phases 1–5 (§8) carry almost all of the visible improvement for
this course; phase 6 (code) can wait.

## Appendix B. Baseline measurements (weeks 1, 4, 6)

Built on 2026-12-10 with `reportkit build` at engine commit `b0a1275` (the
commit pinned in each deck's `reportkit.lock`), LuaLaTeX from
`scripts/setup_tex.sh`. The toolchain was **not** the pinned image: Ubuntu
24.04 with TeX Live 2023 (LuaHBTeX 1.17.0) rather than Debian 13 with TeX
Live 2025. Expect sub-millimetre differences, not structural ones; re-measure
in the pinned container (`scripts/reportkit_container.py`) before using these
numbers as hard test thresholds. All three builds passed. The only diagnostics were
5 hyperref "option already used" warnings per deck; there were no overfull
boxes apart from one 0.6 pt `\vbox` in Week 1. Geometry was measured with
PyMuPDF from the built PDFs. The footline band (bottom 6 mm) is excluded,
and so are canvas-sized drawings.

| Measure | Baseline | Target (this spec) |
| --- | --- | --- |
| Frames measured | 56: 17 `assertionslide` (all with `cardgrid`), 17 `messageslide`, 14 `evidenceslide`, 3 `titleslide`, 3 `closingslide`, 1 `visualtext`, 1 `referenceslide` | — |
| Title → card row gap | 22.5–22.7 mm on all 17 card slides | ≤ 6 mm (AC2) |
| Card slide content bottom | 73–88% of height | unchanged band; content moves up, gains height |
| Card height spread in a row | > 1 mm on 10 of 17 slides; max 5.0 mm | < 0.5 pt (AC3) |
| `CLAIM` kicker top | 1.0–1.7 mm on 9 of 14; 3.2–8.4 mm on the rest | 8 mm (AC1) |
| Evidence claims wrapping to 2 lines at 23 pt | 5 of 14 | assertion fit; compact state |
| Evidence table width | 40–62% of the 144 mm measure (8 tables) | 100% or 76% (AC4) |
| Evidence table left offset | 27.6–43.2 mm from the text margin (centred) | 0 mm (AC4) |
| `EVIDENCE` label → evidence gap | 9.1–11.9 mm | 2 mm + table header |
| Evidence diagrams width | 73–82% of measure | unchanged (TikZ stays centred) |
| Caption and source on separate lines | 15 of 15 frames with a figure | 0 (AC5) |
| Message/closing content bottom | 54–78% | exempt (D8) |

The Week 1 rebuild matches the critiqued PDF frame for frame. Week 4 is
mostly `messageslide` (9 of 16 frames, discussion prompts) and has no card
grids; it gains from S3/S4/S5/S8 but not from D4.

## Appendix C. Phase 1 results

Implemented in `reportkit-presentation.sty` (shared header routine, top
anchoring, frame-title template, bounded claim), `reportkit-core.sty` and
both slides adapters (`\RKTokPresentationHeaderTop` 8 mm,
`\RKTokPresentationHeaderGap` 4 mm). Tests:
`tests/test_presentation_layout.py` on
`latex_templates/examples/presentation_layout_acceptance_test.tex` (8 tests;
7 fail on the pre-change engine, as intended).

All 12 course decks were rebuilt (229 frames, same toolchain caveat as
Appendix B):

| Measure | Before | After phase 1 |
| --- | --- | --- |
| First text on working frames (ascender box) | 1.0–11.4 mm | 6.7–7.5 mm |
| Title → card row gap | 22.5–22.7 mm | 4.1 mm |
| Evidence claim size | 23 pt hero (5 of 14 sampled wrap) | 18.5 pt assertion; all 59 course claims fit the standard state |
| Frames within 3 mm of the footline | — | 0 |
| Deck builds passing | 12 of 12 | 11 of 12 |

**Known regression: Week 9 p. 5** (`teaching-question`). A two-line claim,
a 5-row table, a stacked caption and source, and a two-line prompt total
more than the 76 mm safe area. It fitted before only because centring placed
`CLAIM` 1 mm from the top edge (S8). Its last line now ends at 92.2 mm,
past the 90 mm canvas edge, and the build fails `RK_PDF_OUTSIDE_MEDIA_BOX`.
Phase 2's run-in caption/source line removes the 7.3 mm source line, which
puts the last line at about 85 mm, clear of the footline text at 86.7 mm but
inside the 6 mm footline band. Alternatively, the deck can move the prompt to the
next frame. Until one lands, do not bump Week 9's `reportkit.lock` to this
engine.

## Appendix D. Phase 2 results

Implemented in `reportkit-slides-core.sty` (stored caption, joined
caption/source line, `\RKDiagramCaptionEnd`, list-free centring),
`reportkit-core.sty` and `reportkit-paged-core.sty` (the new hook; paged is a
no-op), the four callers (`diagram`, image slots, `algorithmblock`,
`fullvisual`), `\referenceitem`, and both slides adapters (slide `\source`,
list markers, executive caption token 8.5/10.5 pt). Six tests were added to
`tests/test_presentation_layout.py` (14 in total); the renderer-hook test
now covers the new hook in both cores.

Deviations from §5.5–5.6, found while implementing:

- **Lists:** Beamer's list templates have no effect on slides, because
  `reportkit-core` loads enumitem after Beamer and enumitem replaces Beamer's
  `itemize`/`enumerate`. Its labels read `\labelitemi`/`\labelenumi`,
  which Beamer leaves empty or self-referential. Before this phase, bullets
  were **invisible** and any `enumerate` on a slide **stopped the build**
  ("TeX capacity exceeded"). The adapters now set every level's label with
  `\setlist`. Wrapped list lines already hung correctly (13.27 vs 13.39 mm),
  so no geometry change was needed.
- **Spacing:** slide visuals are now centred in a plain group instead of a
  `center` environment, whose list `\topsep` left 5.4 mm between a table and
  its caption line (now 2.2 mm).

All 12 course decks rebuilt (229 frames, same toolchain caveat as Appendix
B):

| Measure | After phase 1 | After phase 2 |
| --- | --- | --- |
| Deck builds passing | 11 of 12 (Week 9 p. 5 overflow) | 12 of 12 |
| Caption and source on separate lines | all 63 visuals that have both | 0 (6 joined lines wrap after " · " in narrow `visualtext`/`chartslide` columns) |
| `EVIDENCE` label → evidence | 9.1–11.9 mm (baseline) | 2.2–3.2 mm (59 frames) |
| Content lower than 84 mm | — | none |

Week 9 p. 5 fits again: its prompt ends above the footline.

## Appendix E. Evidence-slide roles in the course decks

The 12 course decks have 59 `evidenceslide` frames. A script classified
them from the headline, the caption and the next frame. These numbers are a
starting point for migration, not the final roles.

| Pattern | Count | Proposed role | Answer shown |
|---|---|---|---|
| Prediction prompt ("Predict which…", "Which receipt matches?", "Which key distinguishes…") | 8 | `question` | Next frame, already in every case |
| Practice case ("Which input changed?", "Format or contract change?") | 8 | `question` | Next frame: the cost slide |
| Cost slide ("What does the wrong rule cost?", "What if we skipped the input check?") | 10 | `consequence` | Its own visual (a question headline, not a Q&A slide) |
| Question headline with no answer frame (Week 1 "When does input order matter?", Week 4 "Which folders can stay closed?") | 2 | `worked`, or reword | Its own visual or caption |
| Frames that resolve a prediction ("Check the predicted distinct keys", "The month predicate narrows the candidate set") | 7 | `answer` | — |
| Other statements and instructions ("Compare the canonical and as-read outputs", "Counts can agree while the keys differ") | 24 | `claim` or `worked`; decide per slide | — |

Every truly Q&A pair already sits on adjacent frames, so the pairing rule in
§5.8 needs no reordering. Week 10's second prompt ("Which rows share the
full key?") is answered by a cost slide. That is why `consequence`
satisfies a pending question.

## Appendix F. Phase 3 results

**Implementation** (`reportkit-presentation.sty`):

- `evidenceslide` takes `[role=…]` through pgfkeys, like `assertionslide`
  and `cardgrid`. An unknown role stops the build with
  `PRESENTATION_EVIDENCE_ROLE`.
- The pairing check runs in the `shipout/before` hook and in
  `\AtEndDocument`. It compares Beamer's `framenumber` with the question's
  frame, so it also catches a plain frame (no composition) placed after a
  question. None of the other compositions changed.
- The `?` test is an expl3 last-token comparison (`\tl_item:nn {#1} {-1}`).
  A headline that ends inside a macro (for example `\emph{…?}`) is not
  detected. The test is an advisory only.

**Tests:** `tests/test_presentation_layout.py` now has 29 tests, all passing.

- Five fixture frames (11–15) cover each role and a question answered by a
  consequence.
- The kicker and visual-label baselines match the claim frame's
  (< 0.2 mm).
- Seven separate builds check the errors:
  - `PRESENTATION_QUESTION_UNANSWERED`: question then assertion, question
    then plain frame, question on the last frame, question then question;
  - `PRESENTATION_ANSWER_WITHOUT_QUESTION`: answer after a claim, answer on
    the first frame;
  - `PRESENTATION_EVIDENCE_ROLE`: unknown role.

**Related suites:** the presentation, slide-renderer, contract, primitive and
composition suites ran with 279 passed and 4 failed. All 4 failures are on
the pre-existing list (3 `test_agent_contract` tests and one pdfLaTeX font
case in `test_execution_primitives`).

**Course decks:** all 12 build unchanged, since every slide defaults to
`role=claim`. `PRESENTATION_CLAIM_IS_QUESTION` fires for exactly the 28
question headlines in Appendix E (84 log lines, one per LaTeX pass), and no
pairing error is raised. Assigning roles in the decks is the §6 migration;
it has not been done.
