# ReportKit

A publication toolkit for producing polished PDFs across technical reports,
equity research, executive briefs, features, books, and presentations. It has a
versioned host-neutral CLI contract and a Claude Skill adapter.

**`AGENTS.md` is the coding-agent entry point** for a fresh clone; it points
to `SKILL.md` for the full authoring workflow. This file is the human-facing
overview.

## Repository boundary

This repository is a reusable **publication engine** — LaTeX classes/styles,
Python tooling, shell scripts, docs, and small generic examples. It does not
contain any actual publication. A publication's manuscript, figures, assets,
`publication.yaml`, build output, QA logs, and final PDF live in a **separate
consumer project**, built against a clone of this repo.

| report-kit (this repo) | Consumer publication project |
|---|---|
| `latex_templates/`, `python_scripts/`, `publication_pipeline/` | `manuscript/`, `fragments/`, `assets/`, `figures/` |
| `scripts/`, `references/` | `publication.yaml`, `build/`, `output/`, `reportkit.lock` |

Full guardrails and the recommended consumer project structure are in
[`references/repository-boundary.md`](references/repository-boundary.md).
Migrating an existing content branch out of this repo is covered in
[`references/migrating-content-branches.md`](references/migrating-content-branches.md).

## 1. latex_templates/
- `reportkit.cls` (v1.11.0), `reportkit-core.sty`, `reportkit-boxes.sty`,
  `reportkit-code.sty`, `reportkit-diagrams.sty`, `reportkit-grammar.sty`,
  `reportkit-pandoc.sty`, and `reportkit-longform.sty` — the core document
  class and style files. The public diagram DSL covers positioning, risk,
  process, architecture, hierarchy, planning, strategy, state, comparison,
  and timeline visuals; semantic callouts support default, replacement, and
  legacy suffix headings; existing low-level primitives remain available for
  custom composition.
- `themes/` — visual identity (typography, geometry, palette, running
  furniture), selected via `\documentclass[theme=<name>]{reportkit}`.
  `reportkit-theme-default.sty` reproduces ReportKit's original design
  exactly. `reportkit-theme-institutional-research.sty`
  (`theme=institutional-research`, requires `lualatex`) is a Letter-geometry,
  Google-Sans institutional research theme.
  `reportkit-theme-editorial.sty` (`theme=editorial`, requires `lualatex`,
  stable) is an A4 magazine/thought-leadership theme with a Libertinus
  Serif body and Libertinus Sans metadata.
- `publication_types/` — structural primitives layered on top of a theme,
  selected via `\documentclass[publication-type=<name>]{reportkit}`.
  `reportkit-equity-research.sty` (`publication-type=equity-research`,
  currently requires `theme=institutional-research`) adds a research front
  page, rating strip, sidebar blocks, an exhibit system, table grammar, a
  dense financial-model mode, and risk/reward primitives; see
  `docs/superpowers/specs/2026-09-09-reportkit-institutional-theme-and-equity-profile-spec.md`
  for the architecture and current verification record; pinned visual QA
  remains a release-gate concern. Its exhibit system and table grammar live
  in the shared `reportkit-exhibits.sty`, which `reportkit-executive-brief.sty`
  (`publication-type=executive-brief`, experimental, `theme=executive` or
  `theme=institutional-research`) also loads for its short decision-brief
  masthead, action list, and source list.
  `reportkit-feature-article.sty` (`publication-type=feature-article`,
  stable, currently requires `theme=editorial`) adds headline, deck,
  byline, opening visual, drop cap, section opener, two-column prose, pull
  quote, sidebar, feature exhibit, image credit, and references primitives;
  see `references/feature-article-authoring.md` and
  `latex_templates/examples/editorial-feature/` (6-page fictional feature).
  For a hand-authored article, declare its visual reference and intended
  composition in a `composition-brief.json`, then run `reportkit audit
  report.tex --brief composition-brief.json` before compiling. The
  `audit-editorial` command remains an alias. The audit checks source
  structure; review the rendered pages separately.
  `reportkit-book.sty` (`publication-type=book`, experimental, `theme=default`,
  `theme=technical` or `theme=editorial`) builds a multi-chapter book on the
  same paged class and long-form helpers: numbered chapter openers, part
  openers, a publication-details page, appendices, a reference list and a
  glossary; see `examples/book/` (11-page fictional handbook).
- `REPORT_TEMPLATE.tex` — minimal report skeleton.
- `examples/{primitive_acceptance_test,visual_grammar_acceptance_test}.tex` —
  compile the legacy and v1.4 public APIs respectively; use the acceptance
  check after any core-file change.
- `examples/institutional_equity_acceptance_test.tex` — compact LuaLaTeX
  coverage for the institutional-research/equity-research pair; the acceptance
  check stages the licensed Google Sans fixtures from `font_data/`.
- `examples/career_guide_en/` — full 7-page worked example (pdflatex).
- `examples/career_guide_vi/` — full 4-page worked example with Vietnamese content
  (lualatex; see `references/font-setup.md` for the extra setup this needs).

## 2. python_scripts/
- `reportkit` (from the repository root) — stdlib CLI facade for doctor,
  init, target, status, context, check, build, audit, review, diagnose,
  inspect, render, docs, analyse-history, and package; its importable
  implementation lives under `python_scripts/reportkit/`, including
  `reportkit/themes/` — per-theme Python tokens (`default`,
  `institutional-research`) plus the `technical` compatibility alias for
  `default` that `reportkit_viz.py` and the publication context resolve by name.
- `reportkit/viz/` — the packaged Matplotlib analytical chart implementation,
  split into theme, figure, formatter, chart, and CLI concerns. The
  `reportkit_viz.py` compatibility facade remains switchable at runtime via
  `apply_theme(name)` (palette/geometry/fonts synced with the matching
  `latex_templates/themes/*.sty` file; `check-theme --theme <name>` verifies
  the sync), including treemap, waterfall, tornado, bubble-matrix,
  risk/reward, and dated timeline figures alongside standard analytical
  charts.
- `reportkit_doctor.py` — environment check (FULL BUILD / SOURCE BUILD detection).
- `publication_config.py` — compatibility import for the nested or legacy
  consumer `publication.yaml` loader;
  `license_metadata.py` — reads this repo's own `metadata/licenses.yml`.

## 3. publication_pipeline/
Reusable build/validate/inspect harness for a consumer publication project —
Pandoc → LaTeX compilation, the strict diagnostic gate, page rendering, and
PDF inspection. Takes no fixed publication as input: point it at any project
with `--source-root`/`--output-root`. Use `./reportkit` as the stable command
interface; `example_publication/` is a small generic fixture used only by
this repo's own tests, not a real publication. Markdown publications may also
declare local, replaceable image slots in `image-slots.yaml`; supplied assets
render as captioned image units and missing draft assets render as explicit
placeholders. See [`references/callouts-and-image-slots.md`](references/callouts-and-image-slots.md).
See [`publication_pipeline/README.md`](publication_pipeline/README.md).

## 4. font_data/
- `reportkit-libertinus-fonts.tar.gz` — the ~26MB Libertinus font subset harvested
  from `texlive-fonts-extra` (a 1.7GB package), for `reportkit init --install-fonts`.
- `GoogleSans-{Regular,Medium,Bold}.ttf` — licensed fixtures for the
  institutional-research theme's local `font_path` and acceptance smoke test;
  see `GOOGLE_SANS_LICENSE.md`.
- `LinBiolinum_K.otf` + `LinBiolinum_K_stub_README.md` — stub font and explanation
  for the lualatex-only upstream packaging gap in `libertinus-otf.sty`.

## 5. references/
- [`repository-boundary.md`](references/repository-boundary.md),
  [`migrating-content-branches.md`](references/migrating-content-branches.md) —
  the engine/publication boundary and how to move existing content out of this
  repo.
- [`font-setup.md`](references/font-setup.md),
  [`known-fixes.md`](references/known-fixes.md),
  [`troubleshooting.md`](references/troubleshooting.md),
  [`accessibility-tagging.md`](references/accessibility-tagging.md), and
  [`licensing.md`](references/licensing.md) — operational, accessibility, and
  licensing guidance, linked from `SKILL.md` or the relevant entry points on
  demand.
- [`agent-contract.md`](references/agent-contract.md) — the v1.9 contract
  versioning policy, diagnostic exits, pinned toolchain, and security/trust
  boundary.
- [`primitive-contract.md`](references/primitive-contract.md) — generated
  primitive signatures, arguments, examples, and source metadata.
- [`callouts-and-image-slots.md`](references/callouts-and-image-slots.md) —
  semantic callout selection and replacement-image authoring guidance.
- [`visual-grammar.md`](references/visual-grammar.md),
  [`diagrams-and-algorithms.md`](references/diagrams-and-algorithms.md), and
  [`charts.md`](references/charts.md) — visual selection and authoring by
  publication target.
- [`feature-article-authoring.md`](references/feature-article-authoring.md),
  [`institutional-research-theme.md`](references/institutional-research-theme.md),
  [`executive-brief-authoring.md`](references/executive-brief-authoring.md),
  [`book-authoring.md`](references/book-authoring.md), and
  [`presentation-authoring.md`](references/presentation-authoring.md) —
  format-specific authoring references.
- [`documentation-status.md`](references/documentation-status.md) — the
  required PR-time workflow for keeping specs, plans, and the work index current.

## Licensing scope

| Scope | Default licence |
|---|---|
| Source code and build tooling | GPL-3.0-or-later (`LICENSE`) |
| Original publication prose and diagrams | CC BY 4.0 ([`CONTENT-LICENSE.md`](CONTENT-LICENSE.md)) |
| Code examples and third-party assets | Separately licensed; see [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md) |

The machine-readable defaults are in `metadata/licenses.yml`; contributor
requirements are documented in [`CONTRIBUTING.md`](CONTRIBUTING.md) and
[`references/licensing.md`](references/licensing.md).

## 6. scripts/ and .githooks/
- `scripts/acceptance_check.sh` — compiles the legacy and visual-grammar
  acceptance tests and checks for known failure signatures; run by hand, or
  automatically via `.githooks/pre-commit` once enabled (see
  [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Setup

### Docker (recommended, cross-host)

Build inside the pinned toolchain image instead of installing TeX natively.
This is the recommended path on Windows and on any host without a working
native LuaLaTeX install, and it needs only Python 3.11+ and the Docker CLI:

```bash
python3 scripts/reportkit_container.py build \
  --image ghcr.io/iancwm/report-kit@sha256:<digest> \
  --source-root <publication-project> --output-root <publication-project>/output \
  --kind pipeline
```

See [`references/docker-workflow.md`](references/docker-workflow.md) for the
full flag reference, staging rules, result layout, image pinning, and the
release procedure for operators qualifying a new image.

### Native Debian/Ubuntu

On a fresh Debian/Ubuntu clone, install and verify LuaLaTeX and the bundled
fonts before building:

```bash
./scripts/setup_tex.sh
```

For example, scaffold a generic technical report with:

```bash
reportkit init <publication-project> --publication-type technical-report \
  --theme default --source-mode markdown
```

Choose the flags for the publication you intend to create. Install its pinned
Python dependencies into the build environment:

```bash
python3 -m venv <publication-project>/build/.venv
<publication-project>/build/.venv/bin/python -m pip install --require-hashes \
  --requirement toolchain/requirements.lock
```

Use `reportkit init --install-fonts <publication-project>` when the bundled
Libertinus subset is needed. Then run `reportkit doctor --require full-build`
from the consumer environment before building. See [`SKILL.md`](SKILL.md) and
[`references/troubleshooting.md`](references/troubleshooting.md) for the full
setup and build flow.

## Versioning

Releases are git tags (for example `v1.11.0`) on this repo, not a zip or package
registry. The ReportKit release version and machine-contract version are
independent; see [`references/agent-contract.md`](references/agent-contract.md)
and `CHANGELOG.md`.

## Visual grammar

Use a native semantic diagram for qualitative reasoning (such as a strategy
matrix, risk heatmap, process, architecture, roadmap, or capability map). Use
`reportkit_viz.py` for figures whose geometry represents measured values. The
full interfaces, constraints, and acceptance requirements are in
[`references/visual-grammar.md`](references/visual-grammar.md).
