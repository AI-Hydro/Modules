# Contributing a Learning Module

## Start here

You need Python with `pytest numpy matplotlib pillow`, and Node (CI uses Python 3.12 and Node 22) for the JavaScript tests and for rendering cells; there is nothing else to install. Run every command from the repository root.

```bash
python -m pip install pytest numpy matplotlib pillow
python scripts/new_module.py my-lesson-id --title "My Lesson Title" --author "Your Name, Your Institution"
```

`scripts/new_module.py` writes `modules/my-lesson-id/` with a `module.html`, `manifest.json` and `README.md` that already have the structure the checks expect (shared theme, accessibility and quiz code behind their markers, one Python cell with its static-output marker, a checkpoint of the required shape, Sources, footer) and prints the commands to run next, in order. The lesson it writes is standalone. Every place you must write is marked `TODO(new_module)`; `validate_manifests.py` fails while one is left. You can also copy an existing lesson instead; the checklist below is the same either way.

To look at the lesson, open `modules/my-lesson-id/module.html` in a browser after `build_modules.py` has run: it renders with no server and no AI-Hydro (the Run buttons are disabled there and the pre-rendered outputs are shown).

## Quick checklist

A lesson can stand alone or belong to a course. **Course membership is not required**: a standalone lesson has no `courseId` or `courseOrder`, and no `course.json` lists it. Items with a bracket are enforced by CI (`.github/workflows/checks.yml`) through the named check; items marked **human review** are not machine-checked and are what the reviewer reads for.

Files
- [ ] `modules/<your-id>/module.html`: the self-contained lesson, under 250,000 bytes [`test_wave2_repo`]. The directory name is the `moduleId` (lowercase, hyphens)
- [ ] `modules/<your-id>/manifest.json`: metadata (fields below) [`validate_manifests.py`]
- [ ] `modules/<your-id>/README.md`: description, learning objectives, prerequisites (its presence is checked) [`validate_manifests.py`]
- [ ] `modules/<your-id>/thumbnail.png`: 640x360 screenshot (optional but recommended)
- [ ] `modules/<your-id>/data/` and `static/` if the lesson bundles data or pre-rendered outputs (see below)
- [ ] An entry in `CHANGELOG.md`, with a heading of the form `### <your-id> … → <version>` (for example `### <your-id> new → 0.1.0`; the id, an arrow and the manifest version are matched) [`tests/test_repo.py::test_changelog_records_each_version`]
- [ ] A baseline entry for the theme ratchet: run `python tests/test_theme_ratchet.py --write` once the page is final; it records your count of hard-coded colours in `tests/theme_hex_baseline.json`, and the count may only go down afterwards [`tests/test_theme_ratchet.py::test_every_module_has_a_baseline_and_none_is_over_it`]
- [ ] Every DOI the lesson cites has a `| <doi> | PASS |` row in `CITATIONS.verified.md` [`tests/test_repo.py::test_every_doi_in_the_modules_passed_the_gate`]. The test only finds the row; see "Data and citations" for what the row asserts and who runs the gate

Lesson
- [ ] Renders in a plain browser with no AI-Hydro bridge (standalone rule below); every executable cell has a pre-rendered output, with alt text for each figure [`test_wave2_repo`]
- [ ] Opens without CSP errors: `python scripts/check_csp.py` is clean (no external scripts; Google Fonts is the only external host, at most two font links)
- [ ] **Human review:** every control that works by dragging also works from the keyboard (see Accessibility rules). CI only checks the structural hygiene: no inline `onclick`/`oninput`/`onchange`/`onkeydown`, no `contenteditable`, no `postMessage` to `'*'`, nothing "locked" [`tests/test_wave2_repo.py::test_hygiene`]
- [ ] The checkpoint uses the shared quiz engine and has **at least 4 items, at least 3 of type `choice`, and at least 1 `numeric` item whose answer is a function computed from the lesson** (not a typed number). Every item has an `explain`, and each choice's `correct` index is in range [`tests/test_quiz_answers.py`]. The course certificate is the only lesson without a checkpoint
- [ ] **Human review:** data sources and citations in a Sources & Further Reading section; real data come from `scripts/extract_camels.py` with `data/PROVENANCE.json`; anything else is labelled SYNTHETIC (see "Data and citations"). Only the existing lessons' SYNTHETIC labels are tested; a new lesson's label is read by the reviewer
- [ ] **Human review:** Python cells have been read for risky calls: `python scripts/lint_cell_risk.py` (see "Security review")

Generated files (regenerate, do not edit; run them in this order)
- [ ] `python scripts/render_static_outputs.py --only <your-id>` first: it runs each cell and stores the output in `static/`. `build_modules.py` stops with "no static output for cell" if a cell has none yet
- [ ] `python scripts/build_modules.py` (inlines shared code, data, manifest and static outputs)
- [ ] `python scripts/gen_docs.py` (README module table; course page)
- [ ] `python scripts/gen_contributors.py` (CONTRIBUTORS.md)
- [ ] `python scripts/build_api.py` (api/*.json with the per-file sha256)
- [ ] Every command in "Checks" below passes locally

## Licence of what you contribute

By opening a pull request you agree to license your contribution as follows (full texts: `LICENSE`, `LICENSE-CODE`):

- **Lesson content** (the text, figures, diagrams and course materials in `module.html`, `README.md` and `courses/`) is **CC BY 4.0**. The manifest `license` field is the **content** licence and `tests/test_wave2_repo.py` requires exactly `CC-BY-4.0`. Code copied out of a lesson is MIT (see `LICENSE-CODE`).
- **Code** (`scripts/`, `tests/`, `shared/`, `tools/`, and the Python and JavaScript in lessons) is **MIT**.
- **Data files** may carry their own source licences (CAMELS-US and USGS NWIS, Daymet, Copernicus and others). Keep the notice in `data/PROVENANCE.json` (`licence_note`), cite the source, and do not bundle data whose licence forbids redistribution.
- Only submit work you have the right to license. Say in the pull-request description if AI tools helped; they are not listed as authors.

Attribution expected from reuse of a lesson: the author(s) named in its `manifest.json` (`CONTRIBUTORS.md` lists everyone), the lesson title, the repository URL and the licence (see `CITATION.cff`).

## Credit

`author` is a person, written `"Name, Institution"`. People who helped but are not the lead author go in the optional `contributors` list of the same strings. `CONTRIBUTORS.md` is generated from these fields by `python scripts/gen_contributors.py`; CI fails if it is stale. AI tools are not authors: an entry that names one is moved to the "AI assistance" note of that file.

## Required manifest fields

```json
{
  "moduleId": "your-unique-id",
  "title": "Human-readable title",
  "description": "One or two sentences shown in the marketplace card",
  "version": "0.1.0",
  "license": "CC-BY-4.0",
  "author": "Your Name, Your Institution",
  "topic": "terrain-analysis",
  "level": "intro",
  "estimatedMinutes": 15,
  "tags": ["keyword1", "keyword2"],
  "requires": {
    "executable": true,
    "python": ["numpy"]
  },
  "citation": { "text": "Author (Year). Title. Venue.", "doi": "10.xxxx/xxxx" },
  "createdAt": "2026-11-30"
}
```

`citation.doi` is optional (a book may have none); `citation.text` is needed for `certification.metadata_complete`. Optional: `"contributors": ["Name, Institution"]`. `courseId` and `courseOrder` are set only by a lesson that a `courses/<dir>/course.json` lists, and must then match it; a standalone lesson has neither. `moduleId` equals the directory name, `version` is `major.minor.patch` and the page footer shows `v<version>`.

**Valid levels:** `intro`, `intermediate`, `advanced`. **Suggested topics:** `terrain-analysis`, `streamflow`, `hydrograph`, `water-quality`, `modelling`, `remote-sensing`, `data-access`.
`updatedAt` is not kept in the manifest: the API takes it from the last git commit that touched the module, and `build_api.py --check` ignores it. `createdAt` is required, written `YYYY-MM-DD`: the day the lesson is first proposed. It is not taken from git, because a git date differs between your commit, the pull-request merge commit and `main`, and the API check would then fail on a file you built correctly.

## One manifest, two naming schemes

`manifest.json` is what the marketplace API reads. The preview reads a block embedded in `module.html` with different field names. **Do not edit the embedded block**: put a marker pair where it goes and run the build, which generates it from `manifest.json`:

```html
<!--@@BEGIN manifest:module@@--><!--@@END manifest:module@@-->
```

| `manifest.json` | embedded block |
|---|---|
| `moduleId` | `id` |
| `estimatedMinutes` | `estimated_minutes` |
| `author` (`"Name, Institution"`) | `authors: [{name, affiliation}]` |
| `title`, `version`, `license`, `topic`, `level`, `requires`, `citation` | same names |

The embedded block also carries `ai_hydro_preview_min_version`. `scripts/validate_manifests.py` and the tests fail if the two ever disagree.

## Branding contract

Every module must follow the [AI-Hydro brand guide](https://github.com/AI-Hydro/AI-Hydro/blob/main/branding.md):
- Themeable: colours come from the shared `--hy-*` tokens (`shared/theme.css`); light by default, dark and high contrast follow the host (`html[data-aihydro-theme]`) or `prefers-color-scheme`. New lessons use the tokens; the brand look (cyan on dark) is the dark theme
- Cyan/blue accent palette (`#00A3FF`, `#00DDFF`)
- Quicksand (display), Poppins (headings), Nunito (body), JetBrains Mono (code), loaded from the Google Fonts link with system-font fallbacks; that link is the **only** external host a module may reference
- AI-Hydro logo in the module header

## Standalone rendering rule

Without the `window.aihydro` bridge (a plain browser tab) a module must still be meaningful:

- **Code panes update.** Controls that rewrite a cell's source must do it themselves, then ask the bridge to mirror it (`aihydro.rewriteCell`) only if it is present.
- **An executable cell has this structure** (the checks and the bridge look for these class names and attributes; the cell id is unique on the page):

  ```html
  <div class="aihydro-cell" data-aihydro-cell-id="my-cell" data-language="python">
    <div class="aihydro-cell-header">
      <span class="aihydro-cell-lang">Python</span>
      <span class="aihydro-cell-desc">What the cell does</span>
      <button class="run-btn aihydro-run" type="button">Run ▶</button>
    </div>
    <pre class="aihydro-source">print("the code the learner sees")</pre>
    <div class="aihydro-output" aria-live="polite"><!--@@BEGIN static:my-cell@@--><!--@@END static:my-cell@@--></div>
  </div>
  ```

- **Every executable cell shows a pre-rendered output.** Put `<!--@@BEGIN static:<cell-id>@@--><!--@@END static:<cell-id>@@-->` inside the cell's `.aihydro-output`, then run `python scripts/render_static_outputs.py` (it runs each cell headless with `python -s -E` and stores text plus a PNG in `modules/<id>/static/`; add alt text for each figure to `static/alt.json`). The bridge replaces the static block when the learner runs the cell. A cell that cannot run headless (network, a long render) gets an authored note saying so, never made-up output. Where the page already draws a themed chart of the same data, put `data-static-figure="none"` on the cell's `<div class="aihydro-cell">`: the cell's matplotlib figure is then not stored, the stored text stays, and the learner gets the figure by running the cell.
- **Interactive widgets work in plain JavaScript.** Where a map or 3-D view needs the bridge, draw a plain fallback in a *separate* element, only when `window.parent === window` and there is no bridge (`shared/cmap.js` has a shaded-relief renderer, `shared/geosketch.js` a longitude/latitude sketch). Never invent geometry.
- **Run buttons** show "Open in AI-Hydro to run" outside the preview.
- Keep three.js, Plotly and Leaflet loading through the bridge; do not add a CDN.

## Shared code

Code used by more than one module lives in `shared/` and is inlined between `@@BEGIN`/`@@END` markers by `python scripts/build_modules.py` (run it after editing `shared/`, `modules/<id>/data/`, `modules/<id>/static/` or a manifest; `--check` fails if a module is stale). Marker kinds: `js:`, `css:`, `pyjs:`, `pypre:`, `json:`, `img:`, `manifest:` and `static:` (see the docstring of the script).

| File | What it is |
|---|---|
| `shared/ready.js` | one shared promise behind `whenReady()`; never write your own `setInterval` poll |
| `shared/quiz.js`, `quiz.css` | the checkpoint engine |
| `shared/a11y.js`, `a11y.css` | keyboard sliders, `activatable`, `data-scroll` navigation, live regions, reduced-motion helper, focus styles |
| `shared/theme.css`, `theme.js` | colour tokens for light, dark and high contrast, the dark "plate" for maps and 3-D stages, the paper card for matplotlib figures, print sheet; `HydroTheme` reads them from script (canvas, three.js, Plotly) and fires `onChange`. No new hard-coded colours: `tests/test_theme_ratchet.py` counts them |
| `shared/cmap.js` | viridis colour map and shaded-relief renderer (use it instead of red-green scales) |
| `shared/geosketch.js` | longitude/latitude SVG sketch of points and polygons |
| `shared/lyne_hollick.*`, `shared/d8.*` | the one baseflow filter and D8 pipeline (JS and Python twins) |

### 3-D scenes on real data

`tools/build_scene3d.py` builds the Fish River scene of `watershed-runoff` (payload `data/fish-river-scene.json`, poster `data/fish-river-poster.png`, provenance sidecar) from the DEMO-1 evidence; it is deterministic and refuses inputs whose sha256 differs (`--check` compares the files on disk with a fresh build; CI cannot, the evidence is not in this repository, so the tests check the committed files against each other and against the page). Rules for a scene of this kind:

- The page must stay under the 250 KB cap; a heightfield (Uint16 grid plus polylines) rather than glTF, built by a function of the payload so it can be rebuilt after a lost WebGL context.
- The poster `<img>` (the `img:` marker) and a visible message are in the markup, never created by script; the live canvas replaces the poster only after the bridge's `scene3d` has drawn a frame. Anything interactive (here the drop-rain map) must also work on the poster, without the bridge.
- Print the vertical exaggeration and the threshold of any derived channel in the scene; say what is smoothed, flat or cut off. No paths, hashes or provenance footers in the page or on the image; the sidecar carries them (repository-relative paths only). Data credits go in Sources & Further Reading.

### Checkpoints

```js
HydroQuiz.mount(document.getElementById('quiz'), {
  quizId: '<module-id>-checkpoint', moduleId: '<module-id>',
  items: [
    { id: 'q1', type: 'choice', prompt: '…', options: ['…', '…', '…'], correct: 1,
      feedback: ['why option 0 is wrong', null, 'why option 2 is wrong'], explain: 'shown when correct' },
    { id: 'q2', type: 'numeric', unit: 'mm', prompt: '…', answer: function () { return STORM.runoff(40); },
      tol: { abs: 0.02 }, hint: '…', explain: function (a) { return '… = ' + a.toFixed(2); } }
  ]
});
```

Rules: no hand-typed answers (use a function over the page's data or code, `HydroQuiz.sourceConstant(cellId, 'NAME')` reads a constant from a cell's source); a wrong-answer message must not name the right answer; no inline handlers; do not use the class names `aihydro-quiz`, `aihydro-quiz-submit` or ids ending in `SubmitBtn` (the bridge auto-wires those with its own engine). Completion is posted to the host as `artifact/quizComplete` with an explicit target origin, never `'*'`.

### Accessibility rules

Every control that works by dragging also works from the keyboard (`HydroA11y.slider`); every dynamic readout is in a polite live region; no information is carried by colour alone (labels, patterns, values in cells); text contrast is at least AA; with `prefers-reduced-motion` nothing auto-animates and the widgets still update; no inline `onclick` (use `addEventListener` or `data-scroll`).

## Data and citations

- Real-data slices come from CAMELS-US via `scripts/extract_camels.py` and ship with `data/PROVENANCE.json` (source member, sha256, period, units, QC flags, citations). Label anything else SYNTHETIC; do not give synthetic series real gauge ids.
- Every number a lesson states must come from a cell or from a cited, verified source, recorded in `CITATIONS.verified.md`.
- **The citation gate.** A reference with a DOI is kept only if two or more of Crossref, OpenAlex and Semantic Scholar resolve that DOI to the same work (title, authors, year). The tool the maintainers use for this (`cite-verify`) is not in this repository, so as a contributor: look the DOI up yourself (for example at `https://doi.org/<doi>` and in Crossref), check that title, authors and year match what you cite, and add the row to `CITATIONS.verified.md` with the indexes you checked. **Human review:** the automated test only finds the row; the reviewer re-runs the gate before merging and removes a reference that fails. A book or handbook with no DOI goes in the "Books and handbooks without a DOI" table and is cited without chapter or page numbers you have not checked.

## Checks

These run on every pull request (`.github/workflows/checks.yml`) and are the same commands you run locally:

```bash
python scripts/build_modules.py --check          # shared code, data, manifests and static outputs are inlined
python scripts/render_static_outputs.py --check  # a cell's pre-rendered output matches its current source
python scripts/gen_docs.py --check               # README table and course page match the manifests
python scripts/gen_contributors.py --check       # CONTRIBUTORS.md matches the manifests
python scripts/validate_manifests.py             # manifests valid; embedded block agrees; course graph valid
python scripts/check_csp.py                      # no external hosts except Google Fonts, no eval/fetch/WebSocket
python scripts/build_api.py --check              # api/*.json are current (including the per-file sha256)
python scripts/lint_cell_risk.py                 # reviewer aid: risky calls in cell code (warnings; not a sandbox)
python -m pytest tests -q                        # maintainers, in the AI-Hydro workspace: /opt/miniconda3/bin/python -s -E
node --test tests/js/*.test.js
```

Regenerate instead of editing by hand: `render_static_outputs.py` (after a cell changes), `build_modules.py`, `gen_docs.py`, `gen_contributors.py`, `build_api.py`. `build_api.py --check` compares everything except `updatedAt`, so the API you build before committing stays valid after you commit.

A failing check names the lesson and what to do. The usual ones for a new lesson: "CHANGELOG.md needs a heading" (add `### <your-id> new → <version>`), "modules without a baseline" (run `python tests/test_theme_ratchet.py --write`), "static output missing or stale" (run `render_static_outputs.py --only <your-id>`, then `build_modules.py`), "stale: api/modules.json" (run `build_api.py` again after the last edit).

## PR review

Automated: the checks above. Human review checks branding compliance, accuracy of the hydrology, and originality. The API's `certification.metadata_complete` only says the manifest is complete; `certification.scientific_review` stays `null` until a reviewer records a review.

## Security review

A module is Python that AI-Hydro Studio runs **on the learner's computer, with the learner's permissions**. Merging a pull request here is therefore the safety control for that code; there is no sandbox behind it. `.github/CODEOWNERS` names the owner who must review every change.

Reviewers, in addition to branding, hydrology and originality:

1. **Read what each Python cell does**, not only what the prose says it does. Run `python scripts/lint_cell_risk.py` (the PR check runs it too and shows warnings). It flags `subprocess`, `os.system`, `socket`, `requests`/`urllib`/`http.client`, `shutil.rmtree`, `eval`/`exec`, environment reads, and writes to absolute, `~` or `..` paths. It lints only the Python cells (page JavaScript is covered by `check_csp.py`) and does not detect reads of absolute paths. It is a pointer for human reading: it misses obfuscated code and flags harmless code, so a clean run is not approval.
2. **No network, no subprocess, no file writes outside the working directory** unless the lesson has a stated teaching reason, written in the PR description and in the cell's own description line. Today the one flagged cell is the optional NWIS request in `real-streamflow-data`, which says it needs the internet. A cell may read its own bundled `data/` and compute.
3. **Check the diff of `module.html`, not the sources alone.** Studio downloads the built `module.html`, so review that file (the `build_modules.py --check` gate keeps it equal to the sources).
4. **Regenerate the API in the same PR** (`python scripts/build_api.py`). The index carries a sha256 of every file Studio downloads for each module and course (see `api/README.md`); the PR check fails if they do not match the files.

What Studio is designed to do with this: verify the published sha256 of what it downloads before running it and ask the learner again when a module's content changes (ADR-010 Amendment 1, step 2). That is **not released yet: today nothing verifies the hash**, so review here is the only control.

The owner is asked to review every change through `.github/CODEOWNERS`, which takes effect once the required-review rule of the `main` ruleset is enabled (pending).

**`trustLevel` is a publisher label, not a scientific review.** A course marked `official` was published by the AI-Hydro maintainers; it does not mean the hydrology was independently reviewed. Studio shows such content as "Draft — AI-assisted review only" unless `certification.scientific_review` records a human review.
