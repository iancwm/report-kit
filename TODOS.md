# ReportKit — Outstanding Work

**Last updated:** 2026-10-02 (`main` at `3c09cb3`)

This is the current-work index, not an audit. The front of the document contains
only work that is still actionable. Completed implementation records and dated
history are kept at the back. Each spec/plan remains the authoritative execution
record for its own scope; this file is the rollup. See
[docs/superpowers/specs/2026-09-07-documentation-and-status-tracking-cleanup-design.md](docs/superpowers/specs/2026-09-07-documentation-and-status-tracking-cleanup-design.md)
and [references/documentation-status.md](references/documentation-status.md).

## Outstanding documents

| Document | Current status | Priority |
|---|---|---|
| [2026-09-06-reportkit-vnext-ai-publication-system-spec.md](docs/superpowers/specs/2026-09-06-reportkit-vnext-ai-publication-system-spec.md) | Reconciled roadmap; implementation phases are complete in the companion plan. Only the deferred consumer-project template remains. | P3 |
| [2026-09-09-reportkit-institutional-theme-and-equity-profile-spec.md](docs/superpowers/specs/2026-09-09-reportkit-institutional-theme-and-equity-profile-spec.md) | Steps 1–5 and pinned visual baseline comparison passed; human §25 review remains. | P2 |
| [2026-09-09-reportkit-institutional-theme-implementation-plan.md](docs/superpowers/plans/2026-09-09-reportkit-institutional-theme-implementation-plan.md) | Same state: pinned baseline passed; human §25 visual release review remains. | P2 |
| [2026-09-09-reportkit-multi-format-publication-architecture-spec.md](docs/superpowers/specs/2026-09-09-reportkit-multi-format-publication-architecture-spec.md) | A0–A5, Phase B, constrained-authoring item C′1, and Phases C–F are implemented. Phase E is stable after pinned visual review; D/F1/F2 remain experimental pending that review. | P2 |
| [2026-09-10-reportkit-multi-format-publication-implementation-plan.md](docs/superpowers/plans/2026-09-10-reportkit-multi-format-publication-implementation-plan.md) | Same implementation state as the spec; Phase E's pinned baseline and review are complete. Pinned visual review for D/F1/F2 remains. | P2 |
| [2026-09-10-reportkit-agent-interface-and-platform-contract-spec.md](docs/superpowers/specs/2026-09-10-reportkit-agent-interface-and-platform-contract-spec.md) | A′/B′, constrained authoring, standalone render, progressive-disclosure budgets, the generated OpenAI adapter, and per-script font stacks/language-support truthfulness (D-prime 3) are implemented. Tagged-PDF remains deferred. | P2 |
| [2026-09-22-reportkit-presentation-typography-and-composition-refinement-spec.md](docs/superpowers/specs/2026-09-22-reportkit-presentation-typography-and-composition-refinement-spec.md) | Core implementation is merged; native density/canonical visual release validation remains. | P2 |
| [2026-09-22-reportkit-presentation-typography-and-composition-refinement.md](docs/superpowers/plans/2026-09-22-reportkit-presentation-typography-and-composition-refinement.md) | Workstreams A/B/D and the semantic fixture source are merged; dense/reference authoring expansion and native C/E release gates remain. | P2 |
| [2026-09-24-reportkit-callout-titles-and-image-slots-spec.md](docs/superpowers/specs/2026-09-24-reportkit-callout-titles-and-image-slots-spec.md) | Implementation merged in PR #54 at `f6293d4`; focused contract/validation tests and mixed supplied/missing-image pipeline coverage are green; native visual/release verification remains. | P2 |
| [2026-09-24-reportkit-callout-titles-and-image-slots-implementation-plan.md](docs/superpowers/plans/2026-09-24-reportkit-callout-titles-and-image-slots-implementation-plan.md) | Implementation complete in the merged mainline; focused tests and the docs/context checks are complete; full acceptance/build gates and visual review remain. | P2 |
| [2026-09-25-reportkit-multi-format-visual-review-plan.md](docs/superpowers/plans/2026-09-25-reportkit-multi-format-visual-review-plan.md) | Phase E editorial review complete; venture, executive-brief and book remain. | P2 |
| [2026-09-28-reportkit-docker-cross-host-workflow-spec.md](docs/superpowers/specs/2026-09-28-reportkit-docker-cross-host-workflow-spec.md) | Implementation is integrated in `main`; a real Windows digest gate remains required for each image release. | P2 |
| [2026-09-28-reportkit-docker-cross-host-workflow.md](docs/superpowers/plans/2026-09-28-reportkit-docker-cross-host-workflow.md) | Launcher, in-image build, CI/release workflow, and docs are integrated in `main`; release qualification remains operational work. | P2 |
| [2026-09-28-reportkit-agent-reasoning-loop-spec.md](docs/superpowers/specs/2026-09-28-reportkit-agent-reasoning-loop-spec.md) | Lanes A–F are merged to `main` via PR #77; Lane G and acceptance evidence remain open. | P2 |
| [2026-09-28-reportkit-agent-reasoning-loop-implementation-plan.md](docs/superpowers/plans/2026-09-28-reportkit-agent-reasoning-loop-implementation-plan.md) | Lanes A–F are merged to `main` via PR #77; Lane G and acceptance evidence remain open. | P2 |
| [2026-09-30-reportkit-operator-theme-spec.md](docs/superpowers/specs/2026-09-30-reportkit-operator-theme-spec.md) | Implementation is merged to `main` via PR #79, but the canonical fixture does not yet compile (identity-primitive, `tabularx` and `\headheight` defects, tracked as strict xfails); acceptance and pinned visual release gates remain. | P3 |
| [2026-09-30-reportkit-operator-theme-implementation-plan.md](docs/superpowers/plans/2026-09-30-reportkit-operator-theme-implementation-plan.md) | Implementation is merged to `main` via PR #79; fixture compile defects, the full acceptance matrix and visual review remain (Waves 2–3). | P3 |
| [2026-10-01-operator-sans-body-typography.md](docs/superpowers/specs/2026-10-01-operator-sans-body-typography.md) | Implemented in `main` (TeX/Python theme, docs, O2/AC3 revised). S1–S3 and S5 font-span and visual verification remain; blocked by the operator fixture compile defects. | P3 |
| [2026-09-28-reportkit-presentation-style-plan.md](docs/superpowers/plans/2026-09-28-reportkit-presentation-style-plan.md) | Proposed; not started. Adds venture explanatory patterns (before/after, funnel, connected framework) and an `analyst-briefing` slides theme. Re-scope step 3 against the merged venture polish work (`fix/venture-presentation-polish`, 2026-09-26). The spec it cites is not checked in. | P3 |
| [2026-10-03-reportkit-bibliography-and-contents-spec.md](docs/superpowers/specs/2026-10-03-reportkit-bibliography-and-contents-spec.md) | Implemented on branch; human visual review of the six skins remains. | P2 |
| [2026-10-03-reportkit-bibliography-and-contents.md](docs/superpowers/plans/2026-10-03-reportkit-bibliography-and-contents.md) | Implemented on branch; human visual review of the six skins remains. | P2 |
| [2026-12-25-release-gate-and-legibility-engine.md](docs/specs/2026-12-25-release-gate-and-legibility-engine.md) | E1–E6 implemented on branch, not released. The pinned-image build, refreshed executive baseline, clean-container set-up run and human visual review remain. The executive canonical and density examples fail a release build on real box overlaps that predate this work. | P1 |

## Open work

- **Presentation refinement — native visual release gate.** The assertion hierarchy, dense compositions, references composition, constrained-authoring preflight, and density fixture source are merged. Complete the target-aware native build of both canonical and density executive fixtures, 140-DPI visual review, mechanical envelope/safe-area checks, grayscale review, and canonical hero-closing regression. Do not claim release completion from static tests alone.

- **Callout titles and image slots — native verification and release gate.** PR
  #54 merged the optional replacement/legacy callout heading forms, safe
  Markdown directives, declared local image slots, supplied-image rendering,
  draft placeholders, and build-report state. Focused contract/validation and
  mixed supplied/missing-image pipeline tests now pass. Complete the pinned
  default and institutional visual review, native PDF text/placement checks,
  and final/release-profile acceptance run.

### P2

- **Bibliography and contents — human visual review of the six skins.** The
  BibTeX pipeline, per-type reference/contents skins, `agendaslide`, doctor
  bibtex gate, and guides are implemented on the feature branch with focused
  tests green. Render each skin fixture (see
  `tests/test_bibliography_skins.py`), review the six reference lists and
  contents elements page by page, and promote pixel baselines through the
  existing per-format visual-review process before release.

- **Agent reasoning loop — acceptance and evaluation.** Wave 0 is merged and
  lanes A–F are merged to `main` in [PR #77](https://github.com/iancwm/report-kit/pull/77).
  The Lane G oracle harness and four §4.9 scenarios remain. Run the pytest and
  Ruff suites, record AC1–AC12 evidence, build each target from a fresh project,
  and compare the legacy fixture before treating the plan's acceptance gates
  as complete.

- **Institutional theme — human visual release review.** The four-page equity
  fixture and checked-in baseline passed the pinned OCI comparison on
  2026-09-19 with zero diagnostics. Complete the spec §25 human visual review;
  do not update expected pixels from a non-pinned host.

- **Multi-format Phases D/F1/F2 — pinned-toolchain visual review.** Venture,
  executive-brief, and book remain experimental. Each needs a pinned render,
  checked-in pixel baseline and human review before promotion. Phase E's
  editorial feature completed this gate on 2026-09-26. A concrete execution plan for
  closing this gap — one workstream per format, each needing a dedicated
  `scripts/visual_qa_<format>.py` with a checked-in `expected/` baseline,
  a pinned-toolchain render, and a per-format human review checklist — is
  drafted in
  [2026-09-25-reportkit-multi-format-visual-review-plan.md](docs/superpowers/plans/2026-09-25-reportkit-multi-format-visual-review-plan.md);
  the remaining formats is linked above.

- **Docker workflow — release qualification.** The host launcher, in-image
  build, Linux CI gate, and digest-bound release workflow are integrated in
  `main`. A release still requires the repository's `toolchain-release`
  environment and GHCR package permissions, followed by the real Windows /
  Docker Desktop gate described in [docker-workflow.md](references/docker-workflow.md).

### P3

- **Operator theme — fix fixture compile defects (blocks every gate below).**
  The merged theme does not yet compile its canonical fixture. Strict xfails
  in the new operator tests document the open defects: `reportkit-identity.sty`
  uses multi-word TikZ keys inside `\ExplSyntaxOn` (spaces dropped), so
  `\pricepill`, `\statusdot`, `\productavatar` and `\capunestablished`
  fail; diff context lines with leading spaces render as `~~`; a minimal
  operator document logs `\headheight is too small` (AC2); and the fixture
  reports `tabularx` undefined. Fix these and remove the xfail markers.

- **Operator theme — sans-serif body verification.** The change
  ([2026-10-01 spec](docs/superpowers/specs/2026-10-01-operator-sans-body-typography.md))
  is implemented in `main`. No fixture has been rebuilt or rendered with it.
  Verify S1–S3 on actual prose spans (not just a font inventory), S5 build
  logs and pagination, and S6 non-operator baselines unchanged.

- **Operator theme — acceptance and visual release gates.** Implementation
  merged in [PR #79](https://github.com/iancwm/report-kit/pull/79); automated
  tests for AC5, AC6, AC9 and AC10 were added on 2026-10-01. AC1–AC4, AC7 and
  AC11 need the pinned OCI toolchain (`scripts/visual_qa_operator.py`, no
  `expected/` baseline exists yet); AC12 needs a human page-by-page review.
  Do not promote the experimental theme until these are recorded.

- **Presentation style — venture patterns and analyst-briefing theme.**
  [Plan](docs/superpowers/plans/2026-09-28-reportkit-presentation-style-plan.md)
  is proposed and untouched. Its premises still hold on `main`: the
  `assertionslide`, `reportcompare`, `reportfunnel` and `reportnetwork`
  primitives exist, shared presentation compositions still force `\sffamily`
  (blocking a serif analyst headline), and no `analyst-briefing` theme or
  registry entry exists. Before starting: re-scope the venture step against
  the merged venture polish commits, and either check in the source spec or
  record that the reference deck is unavailable.

- **Agent contract — tagged-PDF spike.** Revisit tagged PDF only through the
  separate toolchain-gated `\DocumentMetadata` investigation; the current
  contract must continue to state that tagging is unsupported.

- **vNext consumer-project template.** Add a Copier template only after
  `publication.yaml` settles and there is more than one consumer content
  repository to keep synchronized.

## Completed work

The following records are complete. Their implementation details and dated
verification notes are retained in `History` below.

### Completed specifications and plans

| Document | Status |
|---|---|
| [2026-09-06-reportkit-tooling-hardening-design.md](docs/superpowers/specs/2026-09-06-reportkit-tooling-hardening-design.md) | Implementation slice, `algorithmblock`, B4 contrast/grayscale audit, and F2 bounded parallel workers complete. |
| [2026-09-07-reportkit-vnext-implementation-plan.md](docs/superpowers/plans/2026-09-07-reportkit-vnext-implementation-plan.md) | Phase 1 and additive Phases 2–4 complete. |
| [2026-09-07-documentation-and-status-tracking-cleanup-design.md](docs/superpowers/specs/2026-09-07-documentation-and-status-tracking-cleanup-design.md) | Approved design implemented by the companion plan. |
| [2026-09-07-documentation-and-status-tracking-cleanup.md](docs/superpowers/plans/2026-09-07-documentation-and-status-tracking-cleanup.md) | Done and merged to `main`. |
| [2026-09-09-reportkit-fix-post-implementation-findings.md](docs/superpowers/plans/2026-09-09-reportkit-fix-post-implementation-findings.md) | All eight tasks complete and reviewed clean. |
| [2026-09-10-reportkit-fork-port-fixes-spec.md](docs/superpowers/specs/2026-09-10-reportkit-fork-port-fixes-spec.md) | All 11 applicable fixes landed and covered. |
| [2026-09-12-reportkit-code-quality-and-dependency-remediation-spec.md](docs/superpowers/specs/2026-09-12-reportkit-code-quality-and-dependency-remediation-spec.md) | Phases 0–2 and all three open questions complete. |
| [2026-09-16-reportkit-algorithm-visualization-primitives-spec.md](docs/superpowers/specs/2026-09-16-reportkit-algorithm-visualization-primitives-spec.md) | Full P0–P3 algorithm-visualization scope complete. |
| [2026-09-18-algorithm-visuals-fix-sprint-spec.md](docs/superpowers/specs/2026-09-18-algorithm-visuals-fix-sprint-spec.md) | Tasks 1–4 complete; the dedicated visual gate and pinned current-target acceptance run pass. |
| [2026-09-18-algorithm-visuals-fix-sprint.md](docs/superpowers/plans/2026-09-18-algorithm-visuals-fix-sprint.md) | Tasks 1–4 complete and synchronized with the sprint spec. |
| [2026-09-24-reportkit-code-quality-review-spec.md](docs/superpowers/specs/2026-09-24-reportkit-code-quality-review-spec.md) | All five items (§A–§E) landed; §C/§D/§E closed 2026-09-25. |

### Completed implementation slices

- Tooling hardening, the vNext CLI/diagnostics/registry phases, source/link
  validation, PDF inspection, `\RKLink`, history analysis, `algorithmblock`,
  and bounded parallel section builds are shipped.
- The documentation/status-tracking cleanup is shipped; specs and plans are
  tracked, status headers exist, and `TODOS.md` is an index rather than an
  audit.
- Institutional theme and equity-research Steps 1–5 are implemented and the
  local LuaLaTeX fixtures compile. The pinned visual gate is listed above.
- The fork-port fixes, code-quality/dependency remediation, and all applicable
  structural follow-up are shipped.
- Algorithm visualization primitives P0–P3 are implemented, documented, and
  covered by generated-contract and regression tests.
- The algorithm visuals fix sprint is implemented: repaired linear-state
  geometry, readable traces, dependency-layout/ready-queue rendering,
  code-unit pagination protection, the four-page guide fixture, acceptance
  wiring, and default/grayscale/institutional-research visual review are
  complete. The dedicated gate and the pinned current-target acceptance run
  pass; the merged runner result is recorded in History below.
- Multi-format A0–A5, Phase B, and constrained-authoring C′1 are implemented
  for the currently registered targets. The pinned current-target gate is
  green; future visual phases are listed above.
- Multi-format Phase C is implemented: the executive theme has a reviewed
  consulting/strategy token system, a fictional 10-slide direct/pipeline
  fixture, shared primitive coverage, and a render-and-review QA helper. The
  presentation-refinement follow-on is also merged: hero-versus-standard
  assertion roles, bounded measured `assertionslide` fitting, dense
  `cardgrid`/`carditem` compositions, `referenceslide`, constrained-authoring
  preflight, and the native density fixture source/tests are present. Native
  visual release gates remain open (see above).
- The agent-facing A′/B′ contract, constrained Markdown/typed-IR authoring
  path, standalone render loop, progressive-disclosure budget slices, and
  generated OpenAI adapter are implemented. Tagged-PDF remains listed above.
- The target-aware reasoning-loop implementation for lanes A–F is merged in
  PR #77. Lane G's oracle harness and full acceptance matrix remain open
  (listed above).
- The operator theme implementation is merged in PR #79, including its
  experimental registration, identity/execution primitives, chart encodings,
  canonical fixture, visual-QA tooling, and authoring guide. The fixture does
  not yet compile (see Open work), and pinned acceptance and visual release
  gates remain open. A sans-serif body default (2026-10-01 spec) is also in
  `main`, unverified on rendered pages.
- The editorial composition gate (PR #66) is merged: a brief-driven editorial
  composition audit, with two-column text as the standard reading measure.
- The digest-pinned Docker cross-host workflow is implemented: the launcher,
  in-image build entrypoint, result verification, Linux CI gate, release
  workflow, and consumer guidance are integrated. Its release process still
  requires the real Windows gate for each published image digest (listed above).
- **Multi-format Phase D — venture theme and controlled branding** is
  implemented as experimental: the venture paged/slides theme, a
  theme-neutral light/dark frame-role hook shared with executive (no venture
  copy of `reportkit-presentation.sty` and no venture-only composition
  names), stricter D6 four-key brand parsing with hashed/staged logos, a
  shared effective-theme record feeding both TeX and charts, and a fictional
  12-slide pitch fixture. The critical smoke gate (one presentation compiled
  under executive and venture with materially different, and reviewed,
  pixels) passes on this host. Pinned-toolchain visual review remains (see
  above).
- **Multi-format Phase E — editorial feature article** is stable after pinned
  visual review: the editorial theme, the `feature-article` publication type
  with 13 registered semantic primitives (headline, deck, byline, opening
  visual, drop cap, pull quote, sidebar, feature exhibit, section opener,
  image credit, and more), a closed one-column/two-column/full-width rhythm
  with no feature-specific positioning API, and a 6-page fictional fixture.
  The theme-swap gate (the same document recompiles unchanged under a test
  theme) passes. Six reviewed page PNGs and the pinned baseline are checked in.
- **Multi-format Phase F1 — executive brief** is implemented as experimental:
  the `executive-brief` publication type is registered for the executive and
  institutional-research themes, reuses the exhibit system (now shared as
  `reportkit-exhibits.sty`, also used by equity-research) plus the existing
  metric/decisionpoint/redflag/source components, and ships a 3-page fixture
  that compiles under both themes and through the pipeline. Pinned-toolchain
  visual review remains (see above).
- **Multi-format Phase F2 — book** is implemented as experimental: the `book`
  publication type (part dividers, imprint page, numbered chapter openers,
  lettered appendices, references, glossary) is registered for default,
  technical, and editorial, reusing `reportkit-longform.sty`'s title
  page/contents/front-matter machinery with no separate book class and none
  of the deferred production features (recto/verso, signatures, indexing,
  trim/bleed). An 11-page fictional fixture compiles cleanly under all three
  themes. Pinned-toolchain visual review remains (see above).
- **Multi-format Phase F3 — combination coverage** is implemented: tests
  derive the full publication-type × theme pair set from the registry at
  collection time, split into five explicit showcase fixtures, dedicated
  per-type test modules, and registry-generated minimal compile smoke tests
  for every other registered pair; a pair with neither a showcase nor a
  generated case fails collection.
- **Agent contract — language and script truthfulness** is implemented: every
  `Theme` declares script coverage, per-script font stacks, and
  verified/metadata-only languages; locale typography loads only for verified
  languages; missing glyphs are fatal under the strict font policy; RTL is
  rejected before TeX runs; and `reportkit context` exposes
  renderer/theme language compatibility in its `selection` slice within the
  2,000-token quickstart ceiling. Vietnamese stays metadata-only and `en-GB`
  falls back to US hyphenation pending a real typography fixture.
- The standalone `reportkit render` authoring-loop command is implemented with
  page/range selection, DPI control, atomic output, a JSON manifest, a
  toolchain fingerprint, structured missing-PyMuPDF failure, focused tests,
  and contract/skill documentation.
- **Callout titles and image slots** are implemented in PR #54: semantic
  callouts support replacement headings and legacy suffixes, safe directives
  validate the distinction, Markdown image slots render supplied assets or
  explicit draft placeholders, and build reports record image state and
  unresolved slots. Focused and native release verification remains open.


## Environment notes

Sessions run in fresh, ephemeral containers — what's pre-installed (TinyTeX
vs. system TeX Live, whether poppler-utils/pandoc/pytest/matplotlib are
already present, network egress policy) varies session to session and is
not itself durable information. What is durable: a from-scratch Ubuntu/
Debian-family container with outbound network access can reliably reach a
fully working toolchain (real `lualatex`/`pdflatex` compiles, the full
pytest suite, and a clean `acceptance_check.sh --require-tex`) with:

- `apt-get install -y --no-install-recommends texlive-luatex
  texlive-latex-extra texlive-latex-recommended texlive-fonts-recommended
  texlive-science texlive-plain-generic pandoc poppler-utils` (add
  `texlive-fonts-extra` too if Libertinus doesn't already resolve via
  `kpsewhich libertinus.sty`).
- The documented `LinBiolinum_K.otf` stub
  (`font_data/LinBiolinum_K_stub_README.md`) — `libertinus-otf.sty`
  unconditionally requires it under `lualatex`, and Debian's TeX Live
  packaging doesn't ship it.
- `python3 -m venv build/.venv-tests && build/.venv-tests/bin/pip install -r
  tests/requirements.txt -r publication_pipeline/requirements.txt
  matplotlib numpy pandas` for the pytest suite (`build/.venv-tests` is the
  path `acceptance_check.sh` auto-detects). `jsonschema` is used by some
  tests via `importorskip` but isn't in `tests/requirements.txt`; install it
  too (venv or system) to stop those tests from skipping.
- `acceptance_check.sh`'s own `python_scripts/` import check
  (`reportkit_viz`/`reportkit_doctor`) runs under plain system `python3`,
  not the venv — `pip install matplotlib numpy pandas pymupdf` there too
  (`--break-system-packages` on Debian-family systems) or that one check
  fails even with a correct venv.

Verified end-to-end this way on 2026-09-15: `python -m pytest tests
publication_pipeline/tests` — 233 passed, 12 skipped, zero failures (no
`pdflatex`/`microtype` font-expansion failures either, unlike every prior
session recorded in this file — apparently an artifact of an
incompletely-provisioned host, not something inherent to the suite).
Ambient system-font fallback lookup and the pinned visual-comparison
toolchain (exact byte/pixel-hash baselines) remain a separate concern this
recipe does not address — a freshly-`apt`-installed TeX Live is not the
pinned CI toolchain, so treat any hash-level (not just text/render-level)
comparison against a checked-in baseline as informative, not authoritative,
from a session provisioned this way.

- 2026-09-23: synchronized the presentation-refinement documentation after
  PRs #47–#50 merged to `main` at `37093f8`. The assertion hierarchy,
  bounded measured `assertionslide`, dense card/reference compositions,
  constrained-authoring preflight, authoring guidance, and density fixture
  source are now recorded as implemented. Pinned CI [run 77](https://github.com/iancwm/report-kit/actions/runs/35718890321)
  is green. The native target-aware density/canonical builds, mechanical PDF
  envelope checks, 140-DPI visual review, and hero-closing regression remain
  explicitly open; no baseline pixels were changed.

## History

- 2026-12-26: implemented the six release-gate and legibility units (overlap lint, font maps,
  executive amber, contrast lint, placeholder gate, accessibility note). The spec's
  section 6 records the checks and the pre-existing example overlaps found on the way.
- 2026-12-25: added the proposed release-gate and legibility engine spec, which
  comes from three reviews of the ten-week course PDFs. No unit has started, and
  no engine code changed.
- 2026-10-02: synchronized this index against every spec and plan dated on or
  after 2026-09-22. All were already indexed except the 2026-09-28
  presentation-style plan, now added as P3 (checked: its primitives and the
  forced `\sffamily` still match `main`; the venture polish branch merged
  2026-09-26 and overlaps its step 3). Operator spec and plan status lines now
  record the fixture compile defects. Added the editorial composition gate
  (PR #66), previously unrecorded, to the completed slices. A fixer agent for
  the operator compile defects stopped before committing; its partial work is
  only in a local worktree and nothing from it is on `main`.

- 2026-10-01: farmed out operator-theme work to parallel agents. Added the
  sans-body typography change, six operator test files, and the check-theme
  fix (`\providecommand` hooks are optional). Repaired 16 failures that
  already existed on `main` after PR #79 (stale registry/contract counts,
  authoring templates, context filtering, audit/build facade bugs) and made
  the pre-commit hook pass again; `acceptance_check.sh` now unsets `GIT_*`
  variables. Audit finding: the operator fixture does not compile (see Open
  work); AC1–AC4, AC7, AC11 and AC12 were not run. Host is TinyTeX, not the
  pinned toolchain.

- 2026-09-30: synchronized this index against `main` at `ebb285b`. Operator
  theme implementation merged in PR #79; the theme remains experimental until
  its pinned acceptance and visual release gates are recorded. The target-aware
  reasoning loop merged in PR #77; Lane G and its acceptance matrix remain
  open. The Docker cross-host workflow implementation is integrated in `main`;
  its release process still requires repository setup and the real Windows
  gate.

- 2026-09-29: opened PR #77 for the target-aware agent reasoning loop. Lanes
  A–F add persisted target selection, scoped context, direct-TeX gates,
  composition audits/review, and target-specific authoring guidance; the
  contract is 1.3.0. Compileall, `docs --check`, JSON syntax, and diff checks
  pass. Pytest/Ruff, the AC1–AC12 matrix, fresh-target PDF builds, and the
  legacy build comparison were not run. Lane G's oracle eval harness remains
  open and is tracked above.

- 2026-09-25: closed out the code-quality-review spec's §C, §D, and §E on
  `claude/todos-workstream-delegation-7kqaze`, on top of `main` at `8c74016`.
  These three were unrelated, independently-scoped, non-toolchain-blocked
  workstreams (different files, "pick up opportunistically" per the prior
  entry), so §C and §D were farmed out to two parallel background agents in
  isolated worktrees while §E was done directly. **§E**: removed the inert
  `line-length = 120` from `[tool.ruff]` (E501 is globally ignored and no
  `ruff format` step exists) and documented that width is deliberately
  unenforced. **§C**: split `publication_build.build()` (424 lines) into
  `_preflight()` (validate -> config -> resolve target, no subprocess) plus
  `_stage_build_directory`/`_render_manuscript_bodies`/`_compile_tex_passes`/
  `_run_log_gate`/`_render_pdf_pages_stage`/`_inspect_pdf_stage`; `build()`
  itself is now 199 lines. New `publication_pipeline/tests/test_preflight.py`
  (23 tests) exercises every preflight failure branch directly in ~1.3s with
  no Pandoc/TeX involved, covering all eight multi-format targets registered
  since the 2026-09-12 baseline — the specific gap the original item named.
  Verified with a freshly-provisioned (not pinned-CI) toolchain: 550 passed,
  4 failed, the same 4 failures confirmed present on unmodified `HEAD` too
  (toolchain-version drift, not a regression). **§D**: `viz/core.py` dropped
  from 1512 to 226 lines; the thirteen chart constructors moved into
  `viz/charts/{timeseries,relationships,composition}.py` plus a shared
  `_shared.py`, grouped by which helpers they share exactly as the spec
  suggested; `validate_palette_against_latex`/
  `validate_theme_contract_against_latex` moved to `viz/palette.py` and
  `build_demo` to `viz/demo.py`; `registry.py`'s contract scanner now globs
  `viz/charts/*.py`. Verified behavior-preserving: all public import paths
  resolve identically, `apply_theme()` runtime switching still works (moved
  functions do a deferred `from .. import core` for live module-global
  reads, matching the pre-existing `figure.py`/`theme.py` pattern), all 12
  `build_demo()` figures are byte-identical before/after, and AST
  signatures/contract metadata are unchanged for all 13 functions. Both
  workstreams merged cleanly (no file overlap) and the combined tree passes
  `ruff check .` with zero violations; full-suite results after both merges:
  512 passed / 4 failed / 15 skipped on the orchestrating session's own
  from-scratch toolchain, same 4 pre-existing failures. See the spec's own
  §C/§D/§E sections for exact commits and full verification detail. Not
  farmed out: the visual-review-gated P2 items (institutional-theme human
  §25 review, multi-format Phases D–F pinned-toolchain visual review,
  presentation-refinement native gate, callout-titles native verification)
  and the P3 tagged-PDF spike/consumer-template — these require either a
  human looking at rendered pixels or the actual pinned CI toolchain
  specifically (this container has neither pre-installed), and TODOS.md's
  own environment notes already caution that a freshly-provisioned host's
  renders are informative, not authoritative, for pixel-level baselines.

- 2026-09-24: synchronized the post-merge documentation after PR #54 landed on
  `main` at `f6293d4`. The callout-title and image-slot implementation is now
  recorded in the spec, plan, README, changelog, and this work index. The docs
  drift gate passes, but the feature remains verification-pending: focused
  contract/validation tests, mixed supplied/missing-image pipeline coverage,
  native visual review, and final/release image-slot gates are still open.

- 2026-09-21: synchronized the post-merge implementation records after runner
  fix PR #44 landed on `main` at `f5f5a6b`. Pinned workflow run 65 for the
  implementation head passed with 374 pytest cases and 1 skip; Ruff, contract
  acceptance, dependency audit, acceptance fixtures, and equity visual QA all
  completed successfully. The algorithm visuals sprint and the current-target
  multi-format acceptance gate are now recorded as green; human institutional
  visual review and Phases D–F remain open. Also restored the multi-format
  implementation plan after the executive-theme merge had left its Markdown
  path unreadable as binary data.

- 2026-09-20: completed multi-format Phase C on the executive-theme branch.
  Promoted `slides`, `presentation`, and `executive` to stable; retuned the
  navy/teal strategy palette, evidence typography, card and diagram tokens;
  added the fictional NexaGrid 10-slide fixture in both direct-TeX and typed
  Markdown directive forms; generated a public waterfall figure; added static
  and compiled fixture coverage plus `scripts/visual_qa_executive.py`; and
  synchronized the skill/spec/plan status. Visual review is performed from
  the rendered page PNGs before the PR is opened; tagged PDF remains deferred.

- 2026-09-19: split the active P2 work across four parallel implementation
  tracks. The standalone `reportkit render` command is now implemented with
  selected-page/DPI rendering, atomic output, a JSON manifest, a toolchain
  fingerprint, and structured missing-PyMuPDF handling; its focused tests pass
  in both the host and pinned environments. The institutional four-page visual
  baseline comparison passed in the pinned OCI toolchain (human §25 review is
  still open). Focused pinned A3/A4 checks passed; the broader acceptance
  suite was subsequently completed by runner fix PR #44. Phase C remains
  intentionally open in this historical entry because the executive fixture
  had not yet landed on that date.

- 2026-09-19: implemented the agent-contract progressive-disclosure and
  neutrality slices. `reportkit context --slice` now serves a compact
  quickstart plus on-demand selection, primitive, authoring, command, and
  toolchain slices with deterministic UTF-8-bytes/4 costs and an enforced
  2,000-token always-loaded ceiling. Added the generated OpenAI-style adapter
  under `adapters/openai/`; its smoke proof authors and validates a minimal
  publication using only stable CLI JSON and published schemas, without
  reading `SKILL.md`. The remaining agent-contract work is i18n, tagged-PDF,
  and the explicitly deferred consumer template.

- 2026-09-19: reorganized this index so only active, scoped work appears before the completed implementation record; synchronized the document rows with the current spec and plan status lines.

- 2026-09-19: completed the algorithm visuals and cheat-sheet fix sprint.
  Merged Task 1's nine-commit implementation, added the four-page integration
  guide and mechanical release gate, wired it into acceptance compilation, and
  completed default/grayscale/institutional-research 140-DPI visual review.
  The dedicated gate passed; the later pinned runner pass is recorded in the
  2026-09-21 synchronization entry above.

- 2026-09-16: fixed a real documentation/reality mismatch found while doing a
  status-report pass on the repo: `SKILL.md`'s frontmatter `description` and
  opening paragraph still told callers not to use ReportKit "for ... a
  presentation," left over from before Phase B/A5 landed the experimental
  slides renderer. Updated the description, removed the stale prohibition,
  and added a "Presentations (experimental)" subsection covering
  `publication_type: presentation`/`theme: executive`, the Beamer
  `--slide-level=1` heading-to-frame conversion, the thirteen named slide
  compositions, and the caveats already recorded elsewhere in this file
  (only `executive` has a slide adapter; it's a placeholder-font theme;
  tagged PDF is unsupported). `reportkit docs --check --json` still passes
  (prose-only change, no primitive-contract drift). No code changes; this is
  a documentation-only entry, not a new History checkpoint for the
  multi-format work itself.

- 2026-09-15: closed out P1-1, the tooling-hardening spec's last open item
  (B4 contrast/grayscale audit, then F2's measure-before-optimising), on
  `claude/todos-outstanding-work-dwlrpl`, on top of `main` at `7ba4f55`.
  **B4** (`references`/spec §B4): computed WCAG contrast ratios for all
  three themes' `Muted` header/footer and `codeblock`/`outputblock` syntax
  colors against their actual backgrounds, plus a grayscale-luminance
  redundancy check — all pairs pass AA (4.5:1), two margins are thin enough
  to flag (default `Muted`/`Surface` 4.51:1, institutional-research
  `LinkBlue`/`Surface` 4.62:1) but not failing, and no code change was
  needed. **F2**: built an 8-section synthetic fixture and measured
  `publication_build.py --mode sections` — serial ~25.2s (~3.1s/section,
  confirmed strictly sequential from each section's own timestamps),
  matching finding 10's hypothesis that section builds are dominated by
  external subprocess time (Pandoc, TeX ×2, PDF render, PDF inspect), not
  interpreter CPU. Implemented bounded parallel workers on that basis:
  `--workers` (declared since vNext Phase 1 but previously inert) now
  bounds a `ThreadPoolExecutor` over the sections loop, wired through the
  public `reportkit build --mode sections --workers N` CLI (registry/
  contract updated to match) as well as the internal script; `--workers 1`
  (default) is byte-for-byte the prior serial path; `--workers 0`/negative
  is now a structured `exit 2`. Measured parallel wall time with
  `--workers 4` on the same 8-section fixture: ~6.6s (~3.8x speedup,
  matching the 4-core host). Making sections concurrent surfaced a real
  latent bug along the way, not just new code: build IDs keyed on
  mode+timestamp alone collide when two sections resolve within the same
  wall-clock second (routine under concurrency, latent but possible even
  serially) — fixed by keying on the manuscript stem too, which one-shot
  wires up this item's own "deterministic aggregate reporting" requirement
  (a `REPORTKIT-SECTION <entry>: exit <code>` summary printed in manuscript
  order via `ThreadPoolExecutor.map`, which preserves submission order
  regardless of completion order). Input-hash incremental builds (F2's other
  half) were not implemented — the measured ~4x parallelism win covers the
  motivating case with no correctness risk, and every section already
  builds into its own isolated output directory, so there was no
  fresh-vs-stale input tracking to reuse; left open for a future pass.
  New `publication_pipeline/tests/test_sections_parallel_build.py` verifies
  serial and `--workers 3` runs on a 3-section fixture produce identical
  pass/fail outcomes with no history-file (build-ID) collisions, and that
  the parallel run's printed summary is in manuscript order regardless of
  completion order. Verified in a from-scratch toolchain built this session
  (`apt-get install texlive-luatex texlive-latex-extra
  texlive-latex-recommended texlive-fonts-recommended texlive-science
  texlive-plain-generic pandoc poppler-utils`, the documented
  `LinBiolinum_K.otf` stub, and a fresh `build/.venv-tests` plus
  matplotlib/numpy/pandas/pymupdf/jsonschema on the system Python for
  `acceptance_check.sh`'s own import check): `python -m pytest tests
  publication_pipeline/tests` — 233 passed, 12 skipped (all
  `jsonschema`-optional), zero failures — better than every previously
  recorded baseline in this file, which always carried two pre-existing
  `pdflatex`/`microtype` font-expansion failures; those don't reproduce in
  this fully-provisioned environment. `bash scripts/acceptance_check.sh
  --require-tex`, `reportkit docs --check --json`, and `scripts/
  contract_acceptance.py --json` all pass. See the spec's own B4/F2 sections
  for the full record, including the exact contrast/grayscale figures.
  Removed P1-1 and the now-empty P1 heading from the open-work list.

- 2026-09-15: synchronized this index against `main` at `1ec3918` (this
  local checkout's `main` ref was stale at `3cdbb47`/PR #11; `origin/main`
  was already 21 merges ahead, through PR #32). Two documentation-only
  corrections, no code changes:
  - **P0-1 (delete `tooling`) is done.** `origin/tooling` and
    `origin/backup/pre-split` no longer exist on the remote — already
    deleted, presumably by the same PR-time cleanup that removed
    `shell_scripts/`. Removed from the P0 open-work list.
  - **The code-quality-and-dependency-remediation spec (P1-2) was already
    fully implemented and merged** via PR #25 (`7c5fafc`, closed
    2026-09-12) — every Phase 0/1/2 item (§A–§Q) and all three open
    questions, not just the "Phase 0 + concrete Phase 1" this index
    previously credited. Verified by direct file inspection in this
    session (no pinned toolchain available here to re-run PR #25's own
    186-test verification): `LICENSE` and `pyproject.toml` exist;
    `shell_scripts/` and the four pipeline `.sh` wrappers are gone;
    `toolchain/requirements.in` is gone; `python_scripts/reportkit/viz/`
    exists with `reportkit_viz.py` reduced to a 21-line re-exporting shim;
    `publication_pipeline/scripts/_bootstrap.py` provides the shared
    import helper standalone scripts use (resolving open question 2);
    `reportkit init --install-fonts` is a separate opt-in flag from
    `reportkit init` (open question 1); `CONTRACT_VERSION = "1.1.0"` (open
    question 3); the duplicate `career_guide_en_make_figures.py` and the
    dead `_declared_python_primitives` are both gone;
    `.github/workflows/contract-ci.yml` runs a non-blocking `pip-audit`
    step alongside the existing Dependabot config. The spec's own
    `**Status:**` line and open questions are updated to record this;
    it is now a closed execution record. Removed P1-2 from the open-work
    list.

- 2026-09-15: added the standalone `algorithmblock` language-neutral
  pseudocode primitive in `reportkit-algorithms.sty`, with
  `\AlgorithmInput`/`\AlgorithmOutput`, optional captions/labels and opt-in
  line numbers. The primitive is deliberately separate from executable
  `codeblock` and process diagrams, remains non-floating, uses the renderer
  hook contract, and is loaded by the paged `reportkit.cls`. A dedicated
  acceptance fixture is wired into `scripts/acceptance_check.sh`, rendered
  regressions live in `tests/test_algorithmblock.py`, and the generated
  primitive references and agent-contract counts are synchronized. This is an
  additive primitive; it does not claim slide-renderer availability. See the
  tooling-hardening and agent-interface specs for the status records.

- 2026-09-15: multi-format Phase A4's remaining diagram work (theme-populated
  TikZ styles across `reportkit-diagrams.sty`, `reportkit-structure.sty`,
  `reportkit-process.sty` and `reportkit-spatial.sty`) implemented on
  `claude/multi-format-framework-oqereh`, on top of `main` at `74197e6`
  (Phase A5 and the algorithm-block primitive both merged). ~90 new
  `RKTokDiagram...` style tokens added to `reportkit-core.sty`'s contract
  and populated identically (pre-migration values, appearance unchanged) by
  the default, institutional-research and executive themes; new `rk edge`,
  `rk matrix axis`/`rk matrix axis label`/`rk matrix cell` and `rk timeline`
  tikz styles, matching the plan's own naming; `reportkit-structure.sty`'s
  own `rk structure card`/`title`/`muted`/`arrow` tikzset migrated too
  (`reportarchitecture`/`reportroadmap`, the plan's motivating examples,
  are built on it). A real risk (whether a TikZ color option correctly
  macro-expands a token standing in for a color name) was resolved with a
  standalone probe before applying the pattern ~90 times, not assumed.
  `python -m pytest tests publication_pipeline/tests`: 225 passed, 2 failed
  (the same two pre-existing, environment-specific `pdflatex`/`microtype`
  font-expansion failures, confirmed identical before/after via `git
  stash`). Direct visual-identity verification: `career_guide_en`,
  `equity-research`, and `presentation_acceptance_test` compiled with
  `lualatex` before and after are text- and pixel-identical on every page.
  `bash scripts/acceptance_check.sh --require-tex`, `reportkit docs --check
  --json` and `scripts/contract_acceptance.py --json` show the same
  pre-existing failure and nothing new. See the plan's A4 section for the
  full record. Not attempted: the Python/theme-contract extension (a
  separately-scoped remaining piece of A4), the strategicpillars/
  maturitymodel/continuum/riskheatmap accent literals left un-tokenized
  (outside the plan's explicitly named styles), and A0/the equity pipeline
  acceptance sub-item.

- 2026-09-16: reconciled the retained multi-format follow-up with `main` at
  `f45ab86` and rebased the branch cleanly. Kept the target-aware entrypoint,
  writer, engine, and class-option staging; the equity-research Markdown and
  trusted-fragment acceptance fixture; and the automated B4 slide PDF
  accessibility profile and gate. Mainline tooling-hardening changes,
  including bounded parallel section builds, remain in the rebased base.
  Focused post-rebase checks and the documentation/status records were
  refreshed; the pinned full-build gate remains open because this host lacks
  `algorithmicx.sty`.

- 2026-09-15: completed multi-format Phase A4's Python/theme-contract slice.
  Theme now exposes explicit typography, geometry, spacing, rule, table, chart,
  diagram and script-coverage records while preserving the existing
  compatibility views. The visualization adapter consumes chart tokens, and
  check-theme validates Python records, palette synchronization, semantic
  LaTeX token population, and common/renderer-adapter package presence.
  Focused pure-Python validation and bytecode compilation pass; pytest,
  Matplotlib, and pandas are unavailable on the host, so runtime and
  pinned-toolchain verification remain outstanding.

- 2026-09-15: completed the deferred equity-research pipeline acceptance
  slice from Phase A5. The existing equity publication now includes
  `manuscript/order.txt`, ordinary Markdown source, and three trusted
  `diagram` fragments that embed its generated exhibits. The pipeline
  entrypoints now expose explicit theme/publication/class placeholders and
  `publication_build.py` stages them from the resolved `BuildTarget`, closing
  the previous default-theme leakage risk. Static `reportkit check` and
  publication validation pass; a local LuaLaTeX compile produced a six-page
  PDF using a disposable stub only because this host lacks `algorithmicx.sty`,
  which is supplied by the pinned `texlive-science` toolchain. The pinned
  full-build gate remains outstanding.

- 2026-09-15: automated Phase B4's slide accessibility findings. The
  canonical presentation fixture now carries explicit subject/keyword
  metadata and a visible-text external link; `inspect_pdf.py` exposes a
  reusable slide-accessibility profile that verifies metadata, catalog
  language, outline entries, meaningful links, decompressed diagram
  `/ActualText`, and the registry's explicitly unsupported tagged-PDF status.
  `tests/test_slide_accessibility.py` and `scripts/acceptance_check.sh` run
  the profile against the compiled fixture. The tagging spike itself remains
  out of scope until the TeX format supports `\DocumentMetadata`.

- 2026-09-14: multi-format Phase A5 (make the pipeline target-aware)
  implemented on `claude/multi-format-publication-ur4n82`, on top of the
  Phase B commit, following Phase B at explicit request (the plan's own
  recommended order puts A5 first). `publication_build.py` now resolves
  and uses a real `BuildTarget` instead of a hardcoded `TEMPLATE` constant;
  stages/compiles a stable `publication.tex`/`publication.pdf` regardless
  of which entrypoint was selected; records the full resolved selection in
  `build-report.json` and a log-visible marker. `reportkit build` can now
  build a presentation end to end for the first time — verified with a
  real build using Pandoc's Beamer writer (`--slide-level=1`) against
  plain Markdown headings, compiling through `reportkit-slides.cls` at the
  declared 160mm x 90mm canvas (verified via PyMuPDF). New
  `publication_pipeline/tests/test_build_target_selection.py` (6 tests,
  including two real end-to-end builds). `python -m pytest tests
  publication_pipeline/tests`: 222 passed, 2 pre-existing/environment-
  dependent failures (unchanged from the prior checkpoint).
  `bash scripts/acceptance_check.sh --require-tex` (both compile blocks
  exit 0), `reportkit docs --check --json`, and
  `scripts/contract_acceptance.py --json` all pass. Not attempted: the
  equity-research pipeline-acceptance fixture, the full D7 paged-base.tex
  split (judged too high-risk given existing pipeline-test dependence on
  `publication-template.tex`'s current combined/section/cover-page
  branching), and directive/fragment-based presentation authoring from
  Markdown. See the plan's A5 section for the full record.

- 2026-09-14: multi-format Phase B (slide renderer and presentation
  semantics) implemented on `claude/multi-format-publication-ur4n82`, on top
  of the A4 commit, at the user's explicit request to work Phase B next
  (out of the plan's own recommended sequence, which puts A5 first — noted
  plainly in the plan rather than silently reordered). `reportkit-slides.cls`
  + `reportkit-slides-core.sty` + `reportkit-presentation.sty` (B1/B2, all
  thirteen named compositions) + an experimental `executive` theme + B3's
  slide-figure-size Python extension + B4 verified by direct PDF inspection;
  the reusable B4 accessibility gate was added on 2026-09-15.
  Two real pre-existing/found-along-the-way bugs fixed: `reportkit-code.sty`
  still called `\Needspace` directly (A3 had missed it); Beamer's frame
  environment cannot be opened/closed across a custom environment's
  start/end code (composition design corrected to content-only, wrapped by
  an explicit author-written frame) — both documented at length in the
  plan's Phase B section so they don't get rediscovered. A real (not
  slides-specific) correctness fix landed in `config.py`'s paper-defaulting
  and `resolve_build_target()`'s D5 enforcement. `python -m pytest tests
  publication_pipeline/tests`: 216 passed, 2 pre-existing/environment-
  dependent failures (confirmed against the unmodified prior commit with
  matching `PATH`). `bash scripts/acceptance_check.sh --require-tex`,
  `reportkit docs --check --json`, `scripts/contract_acceptance.py --json`
  all pass. `reportkit build` now produces a presentation through A5's
  target-aware path; directive/fragment-based composition authoring from
  Markdown remains open. See the plan's Phase B section for the full record.

- 2026-09-13: multi-format A4's theme/adapter split (decision D11) and
  callout/metric style-token work (decision D2) implemented on
  `claude/multi-format-publication-ur4n82`, on top of `main` at `70f0aba`
  (A3 merged via PR #27). New `tests/test_theme_contract.py`; updated
  `tests/test_agent_contract.py` and `tests/test_reportkit_vnext.py` for the
  new adapter package names and the removed `\rk@theme` branch. Verified in
  a local (non-pinned, but this session's sandbox has direct network access,
  unlike the session that wrote A3's own verification) toolchain: the
  default fixture is PDF-hash-identical before/after; the institutional/
  equity fixture is verified by identical text and pixel-identical renders
  instead, because this toolchain's LuaLaTeX turned out not to be
  byte-reproducible even baseline-to-baseline (a toolchain quirk unrelated
  to this change, confirmed before concluding that). `python -m pytest
  tests publication_pipeline/tests`: 195 passed, 2 failed (both pre-existing
  and environment-specific, confirmed against the unmodified tree in the
  same venv). `bash scripts/acceptance_check.sh --require-tex`, `reportkit
  docs --check --json`, and `scripts/contract_acceptance.py --json` all
  pass. Diagram-token work and the Python `Theme` contract extension (the
  rest of A4) remain open; see the plan's A4 section.

- 2026-09-13: synchronized this index against `main` at `bb15d05`. Since the
  previous checkpoint, `911db87` cleaned empty title-page metadata and added
  regression coverage, `e1d55be` made publication dates configurable as
  literal or build-time values, and `bb15d05` made `acceptance_check.sh`
  auto-detect `build/.venv-tests` with regression coverage. The focused
  registry/LaTeX/pipeline checks pass (50 tests), and
  `bash scripts/acceptance_check.sh --require-tex` passes. Multi-format A1/A2
  remain complete; A0 and A3–A5, plus the slide phases, remain open.

- 2026-09-12: synchronized this index with the post-v1.9.3 tree. The
  code-quality remediation's user-facing Phase 0 and concrete Phase 1 changes
  are landed; its dependency-audit and structural follow-up remain open. The
  local `tooling` branch still has no commits unique to it and is now 107
  commits behind `main`. The multi-format registry remains paged-PDF-only;
  the planned slide renderer has not started.

- 2026-09-11: synchronized this index with the v1.9.2 publication-registry
  commits and shipped Phase A2 in v1.9.3: a generated LaTeX compatibility
  registry plus hard-failing theme/publication class-option validation. The
  `technical` compatibility alias is documented in the contract and README;
  A0 and Phase A3–A5 remain open.

- 2026-09-10: fixed the contract acceptance gate. Diagram metadata now expands
  empty PGF-stored options before testing them, preventing duplicate empty
  labels; the continuum's default natural width now includes its endpoint
  labels. The gate passes with zero blocking diagnostics, and the full suite is
  green at 129 passed, 12 skipped.
- 2026-09-10: synchronized this index with `main` at v1.9.1. The v1.9.0
  agent contract and v1.9.1 fork-port fixes are merged; strict acceptance and
  the full equity fixture compile locally. Pinned visual QA remains blocked by
  the locked toolchain fingerprint.
- 2026-09-09: institutional-theme spec's Step 5 (fixtures, QA, skill
  guidance) implemented on `claude/institutional-theme-step-5-gi0ptf` --
  the four-page `examples/equity-research/` fixture (financial figures
  reconciled per open question 6), a compact lualatex acceptance-test
  fixture wired into `scripts/acceptance_check.sh`, `scripts/
  visual_qa_equity_research.py` (spec §25's compile/diagnose/render/
  pixel-diff tooling), and `references/institutional-research-theme.md`.
  `figures.py`'s four charts were actually rendered and inspected this
  step (matplotlib/numpy/pandas/PyMuPDF installed), which caught and fixed
  a real `risk_reward_chart()` label-overlap bug; the LaTeX compile itself
  still was not, and neither could `scripts/visual_qa_equity_research.py`
  actually run its render/compare path -- no TeX Live in this session
  either. See the plan's own Step 5 section for exactly what was and
  wasn't run.
- 2026-09-09: institutional-theme spec's Step 4 (visualization integration)
  implemented on `claude/institutional-template-spec-m6imf7` -- a new
  `reportkit.themes` Python package, a genuinely theme-switching
  `reportkit_viz.apply_theme(name)`, a theme-aware `check-theme` CLI, and a
  new `risk_reward_chart()`. Actually executed and tested in this session
  (matplotlib/numpy/pandas installed) -- unlike Steps 1-3, not blind. See
  the plan's own Step 4 section for what was run.
- 2026-09-09: institutional-theme spec's Step 3 (equity publication profile)
  implemented on `claude/institutional-template-spec-m6imf7` -- front page,
  rating strip, sidebar, what's-changed, exhibit system, table grammar,
  dense financial-model mode, and bull/base/bear risk-reward primitives.
  Not compiled -- no TeX Live in the implementing session; see the P2 entry
  above and the plan's own verification section.
- 2026-09-09: institutional-theme spec's Step 2 (institutional theme)
  implemented on `claude/institutional-template-spec-m6imf7` -- Letter
  geometry, Google Sans resolution, the spec's §5 type scale, and quieter
  semantic callouts. Not compiled -- no TeX Live in the implementing
  session either; see the P2 entry above and the plan's own verification
  section.
- 2026-09-09: institutional-theme spec's Step 1 (theme infrastructure)
  implemented on `claude/vnext-spec-execution-wppmkl`, with the spec's eight
  open questions resolved in a companion implementation plan first, as the
  spec itself required. Not compiled — no TeX Live in the implementing
  session; see the P2 entry above.
- 2026-09-08: vNext Phase 1 implemented on `feat/reportkit-vnext-phase1` —
  W1–W7 delivered the package/CLI, nested config, diagnostics attribution,
  capability registry, manifest history, and test wiring. Phases 2–4 were
  deferred to the additive follow-up recorded below.
- 2026-09-09: PR #9 was aligned with merged PR #10; duplicate Phase 1 files
  were removed from its effective diff, and the additive Phase 2–4 capabilities
  were completed on `vnext-release`.
- 2026-09-07: docs-cleanup plan completed and merged to `main` via PR #7 (`965443b`); status flipped to Done per the plan's own completion rule (none of its 26 checklist items were ever checked off inline, but the doc's explicit "Flips to Done when this branch merges" criterion was satisfied).
- 2026-09-06: five stale spec/plan documents verified implemented and deleted (four untracked, one tracked — recoverable from git history at the parent of `49af053`).
- `docs/tooling-improvement-spec-draft.md` was lost permanently in 2026-09-06 while `docs/` was gitignored and untracked — the reason specs/plans are tracked in git from 2026-09-07 onward.
