# Changelog

All notable changes to the learning modules. Versions are per module (`manifest.json` and the manifest embedded in `module.html` carry the same number).

## 2026-12-08 — capstone-basin-story: the terrain step runs on a catchment, not a formula surface

Course audit of 2026-12-08, figure-realism item F9. Theme migration of this lesson is not part of this change.

### capstone-basin-story 0.4.0 → 0.4.1
- **Section 4 runs on the same SYNTHETIC catchment as Module 9 (dem-to-twi).** The 24×24 "hillslope" (a tilted plane with a meandering valley, drawn as a blocky heat map) is replaced by a 32×32 catchment built by the slope-area rule of river networks (Flint 1974; DOI gate passed, row in `CITATIONS.verified.md`): branching valleys, ridges between them, one outlet on the south edge. The real Fish River mesh of watershed-runoff was not used because this lesson lets the learner pick any of four basins and only one of them has a mesh; the terrain step is labelled as not being any of the four.
- **Cell code changed (`capstone-twi`).** It builds the catchment (seeded, heights rounded to a micrometre at every step so the page and the cell build the same surface), then runs the shared D8 pipeline as before. The figure has three panels: elevation with the D8 streams, TWI, and the TWI histogram. The outlet has no downslope cell, so its TWI is set by the slope floor; it is left out of the statistics, the colour scale and the histogram and drawn as a marker. Classes are thirds by rank (341 cells each, boundaries halfway between neighbouring cells of the sorted list). Line 2 is still `import numpy as np`.
- Printed numbers change with the surface (mean TWI 5.67, std 2.39, 1,023 cells; terciles 4.12 and 5.58); the story step, the checkpoint item and the figure description take them from the same computation.
- Flint (1974) added to the References; the provenance note describes the catchment.
- Tests: the page (JavaScript), the cell and the separate copy of the construction in `tests/test_dem_to_twi.py` give the same surface cell by cell; the three classes hold 341 cells each; the outlet is the only cell on the slope floor; the numbers in the figure description are recomputed.

### dem-to-twi 0.4.2 → 0.4.3
- The "Next step" note said the Capstone uses a different synthetic hillslope of 24×24 cells; it now says the Capstone runs the pipeline on this same SYNTHETIC 32×32 catchment. No other change.

### Course intro-to-hydrology 0.4.8 → 0.4.9
- Version follows the lessons above; no course content change.

## 2026-12-08 — dem-to-twi: a terrain that looks like terrain, and one coherent sketch

Course audit of 2026-12-08, figure-realism items F8 and F10. Theme migration of this lesson is not part of this change.

### dem-to-twi 0.4.1 → 0.4.2
- **The SYNTHETIC grid of sections 3b, 4 and 6 is a catchment, not a formula surface.** The 20×20 "hillslope" (a tilted plane with a sinusoidal valley) is replaced by a 32×32 catchment built by the slope-area rule of river networks, the construction watershed-runoff uses: each cell stands above the cell it drains to by distance × 0.45 × (its own seeded steepness factor, 0.4 to 1.6) × (cells draining through it)^−0.45, iterated 12 times with the shared D8 from a seeded start (Flint 1974 for the rule; DOI gate passed, row in `CITATIONS.verified.md`). The steepness factor keeps the hillslopes from being one slope: without it 635 cells had exactly the same TWI. Its TWI map shows the idea of the lesson directly: high along the branching valleys, low on the ridges. Heights are rounded to a micrometre at every step, so the page (JavaScript) and the Python cell build exactly the same surface (the test compares them cell by cell).
- **Section 3b shows that catchment in 3-D** instead of the 5×5 worked example (25 numbers are enough to follow the arithmetic, not to look like land). The surface spans the same scene extent as before; colours use the colour-vision-safe scale; the plain-browser fallback is a shaded-relief map with the D8 streams. The 5×5 grid stays where it belongs: the click-through worked example of section 3 and the wipe of section 7, with their numbers unchanged.
- **Section 6 cell (cell code changed).** It builds the catchment, then runs the same pipeline as before. The figure has three panels (elevation with D8 streams, TWI, histogram) in a light style. Line 2 is still `import numpy as np`. Printed numbers change with the surface (mean TWI 5.666 at 30 m and 7.184 after averaging to 60 m; tercile boundaries 4.12 and 5.58; wettest cell 14.31); the page text, the histogram, the point calculator's classes and checkpoint item 3 take them from the same computation.
- **The outlet is left out of the catchment's TWI statistics, colour scale and histograms** (sections 4 and 6) and drawn as a marker: it has no downslope cell, so its slope is the floor and its TWI is set by that choice. The printed wettest cell is a valley cell. The 60 m line says how many cells of the averaged surface are left flat and take the floor (6).
- **Classes are thirds by rank**: 341 of the 1,023 cells in each, with each boundary halfway between two neighbouring cells of the sorted list, so no cell's class depends on rounding. The text says that the lower two thirds share a narrow range.
- Section 3 deep dive: why the mean rises at 60 m on this surface (width doubles, ln 2; gentler slopes; the filled hollows), with the caveat that it belongs to this surface. Section 3b states the vertical exaggeration of the 3-D view (about 2.1, computed from the scene and the relief).
- **Section 1 sketch redrawn as one side view of a hillslope**, ridge to stream, with the water table and two marked cells: A on the steep upper slope (little ground above, drains, low TWI) and B at the gentle foot (a whole hillslope above, stays wet, high TWI). It replaces a free-hand profile with a pond in a hollow, animated dots and no labels for the two quantities the lesson is about.
- Tests: a separate copy of the construction in the test agrees with the cell and with the page, cell by cell; no two cells share a TWI, the three classes hold 341 cells each, and the outlet is the only 30 m cell on the slope floor; the numbers in the deep dive and the figure description are recomputed; the 3-D request carries the 32×32 grid.
- Not checked here: the 3-D view needs the AI-Hydro preview with WebGL.

### Course intro-to-hydrology 0.4.7 → 0.4.8
- Version follows the lesson above; no course content change.

## 2026-12-08 — baseflow-separation: the slider drives a chart you can read, in the reader's theme

Course audit of 2026-12-08 and the owner's rules of the same day (light theme first; no stored matplotlib figure where the page draws a themed chart of the same data).

### baseflow-separation 0.3.0 → 0.4.0
- **The live chart sits under the slider.** Dragging α already redrew the before/after picture, but that picture was two sections further down, had no axes, units or tick labels and filled the middle 60 % of its panel, and before Run the Python figure showed only its top 100 px. The chart is now directly under the slider in section 3, drawn to the width it is given, with round ticks from zero, labelled axes ("Flow (synthetic units)", "Day of the synthetic year"), the filter's baseflow, the quickflow hatched, and the **true baseflow of the formula as a dotted line**, so the reader sees where the filter departs from it. The wipe between total flow and its separation is kept (mouse, touch and keyboard).
- **Follows the host theme** through the shared tokens instead of being dark in every theme; light by default. Hard-coded colours 115 → 5.
- **Section 4 is "Run it yourself in Python"** with the cell (cell code changed: the figure is drawn in a light style with the true baseflow dotted, and its y-axis label no longer says "m³/s" for synthetic units). No stored matplotlib figure: the live chart is the only picture before Run; the stored text summary stays.
- The lesson's wipe no longer carries the class the preview auto-wires, so the preview does not lay a second, unlabeled slider over the axis title.
- **Checkpoint item 3:** the distractor "A steep mountain catchment dominated by snowmelt" is replaced by "A small, steep catchment on thin soils over solid rock". A smooth seasonal snowmelt hydrograph is classed largely as baseflow by this filter, so the old option was defensible as a right answer. The correct option and its position are unchanged.
- Wording for students: no `aihydro.rewriteCell`, "Run the kernel", "pure DOM" or file names; "α lower" names the slider's range instead of "α → 0"; the checkpoint is introduced as a practice quiz.
- `scripts/render_static_outputs.py`: a cell marked `data-static-figure="none"` stores its text but no figure (it is still run when outputs are rendered). CONTRIBUTING.md says when to use it.
- After review (2026-12-08): the marketplace description and the course page no longer talk about rewriting the live cell; the cell's printed lines are shorter and the stored text wraps, so nothing is cut off at 480 px; the wipe opens at 25 % so most of the chart shows the separation.
- Tests: wording pins, the wipe's class, no stored figure, the live chart is drawn on load and after a slider move.

### Course intro-to-hydrology 0.4.6 → 0.4.7
- Version follows the lesson above; no course content change.

## 2026-12-08 — water-cycle-in-motion: one coherent picture of the cycle, in the reader's theme

Owner review 2026-12-08 (pictures that mix views or do not look like the thing; light theme first) and the course audit of the same day.

### water-cycle-in-motion 0.3.0 → 0.4.0
- **The film (cell code changed).** The old scene drew the land over the whole width of the sea, so there was no ocean; evaporation rose from the ground, and in the last frame the title sat on "Evaporation" and "Infiltration" on the evaporation arrows. The scene is rewritten as one side view: ocean on the left, land rising to a mountain on the right, a dashed water table in the cut ground. Evaporation rises from the ocean, transpiration from trees, moist air is carried inland to the cloud, rain falls on the slope, infiltration goes down to the water table, and runoff returns to the ocean in a stream and, slowly, through the ground. Labels sit on their own backing and do not overlap. Light background, so the stored frame reads in both themes. The first line of the cell is still `from manim import *`; the full film was rendered once (about 15 s) and the stored last frame re-rendered.
- **The step-through diagram of section 4** is redrawn in the same composition (it had no ocean either: evaporation left bare ground, runoff ended on land, the cloud carried the word "condensation" twice, and the idle caption said "Hover to begin" although nothing responds to hover). Stage 0 now shows the whole cycle at full strength; each later stage keeps its own path bright and dims the rest. Colours are theme tokens with a light and a dark set.
- **Follows the host theme** (light, dark, high contrast) through the shared tokens instead of being dark in every theme; the page is light by default. The bucket is drawn with token colours and redraws on a theme change. Hard-coded colours 144 → 55 (the rest are the film's own colours and the two scene palettes).
- **Bucket (section 3).** The text now says how the bucket works (outlet at 80 mm, outflow 0.3 per day times the depth above it, full at 100 mm; the three numbers are read from the model), the drawing shows the outlet and the level marks, its labels are readable, and "Advance 10 days" is a styled button. Title: "The bucket" (it said "bathtub" above a paragraph about a bucket).
- **Flux cards.** "Plants pump water" is replaced: evaporation from the leaf pulls the water up. Precipitation mentions ice crystals. Runoff says which part is quick and which is baseflow. The lines that only said "not quoted here" now say what sets the size of each flux; still no magnitudes.
- Narrow panels: the cell header wraps and the film output no longer widens the page (277 px of sideways scroll at 480 px before).
- Wording for students: no "kernel environment", "bridge" or "falls back gracefully"; the checkpoint is introduced as a practice quiz; the "Your path" strip is no longer a heading out of order.
- `scripts/render_static_outputs.py`: the note stored with the film frame is reworded.
- Tests: the two pictures have an ocean, a water table and all six paths; the diagram uses no colour literals; wording pins; the bucket text agrees with the model.

### Course intro-to-hydrology 0.4.5 → 0.4.6
- Version follows the lesson above; no course content change.

## 2026-12-08 — watershed-runoff: figures that look like the thing they describe

Owner review 2026-12-08: the section 1 schematic mixed a valley cross-section with a plan-view stream network that ended at an "outlet" below ground, and the synthetic terrain was a smooth bowl whose D8 streams formed a U. The two Python cells are unchanged.

### watershed-runoff 0.5.0 → 0.5.1
- **Section 1 shows a real watershed in one view.** The hand-drawn schematic is replaced by the plan view of the Fish River basin (the baked image of section 5, drawn again on a canvas, so the page holds one copy), with the divide, the streams and the outlet named on it. The points the leaders touch are read from the scene data (outlet cell, basin mask, channel lines). The elevation credit is the one already in Sources.
- **The SYNTHETIC terrain is a landscape.** `makeDEM` no longer evaluates a bowl formula. It builds the surface from the slope-area rule of river networks: each cell stands above the cell it drains to by distance × 0.45 × (cells draining through it)^−0.45; starting from a cone around the outlet plus seeded noise, the page routes it with the shared D8, rebuilds the heights from that network and repeats 12 times. The result has branching valleys and ridges, no pits, and all 1,024 cells still drain to the one outlet on the south edge, so the area used by the design cells (92.16 ha) and the checkpoint is unchanged. Deterministic (fixed seed); still labelled SYNTHETIC, synthetic metres, 30 m cells.
- **Maps of that terrain.** The drop-rain map of section 4 is drawn as shaded relief on the colour-vision-safe scale (it was a faint teal ramp), at 640 px instead of 360, with the streams as connected lines that widen downstream instead of dots; the plain-browser relief map of section 2 draws the same lines, and the 3-D surface takes the same colour scale. The stream threshold is 25 cells (was 60) and the text and legend read it from the code.
- **The Fish River channels drained the wrong way (present since 0.4.0).** In the baked plan view and in the scene data every DEM-derived channel ended at the northern tip of the basin, uphill, while the stream gauge (and the outlet the drop-rain map routes to) is on the north-western edge. Cause, in `tools/build_scene3d.py`: the sink beside the outlet was walled in, so pysheds filled it as a pit, and the only exit left was where the basin touches row 0 of the array. The builder now pads the array with one ring of wall and opens a straight sink corridor from the outlet to the array edge; it refuses to write a network whose largest accumulation is not at the outlet (the real guard; every step is downhill on the filled surface by construction, which the builder also asserts but which is not separate evidence). Measured on the coarser 510 m block-mean mesh, 14 of the 55 polylines have a net rise from their first to their last vertex, at most 16.8 m; that mesh averages 17 × 17 cells, valley sides included, so it does not follow a 90 m channel. Scene JSON, poster and provenance sidecar rebuilt from the same DEMO-1 inputs (55 polylines, one terminal node, at the outlet; 99.7 % of the basin area drains through it). The gauge position was checked against the evidence record (47.2375, −68.5828: 0.44 km from the nearest vertex of the basin polygon, mesh cell column 34, row 30). The elevation mesh, the outline, the outlet cell and the drop-rain routing are unchanged, so checkpoint item 6 is unchanged.
- **Section 3 diagram.** The 3 × 3 window is drawn from its elevations by the page: each neighbour shows its drop divided by the distance (2.1, 10.0, 4.2; "uphill" for the rest), the steepest one is outlined and the arrow points to it; the explanation sits under the grid instead of across it, and the cells follow the theme.
- Synthetic terrain: until the last pass the edge cells are held 8 m high, so no stream settles on the edge of the model.
- The stored figures of the two design cells are no longer cut by the preview's 320 px output cap.
- Wording: "Every point on land belongs to exactly one watershed" now says "once the outlet is chosen"; the sections that described a horseshoe and a central channel describe what is drawn; the Dependencies line no longer lists library versions and internals; the handbook reference no longer points at a repository file.
- Tests: no stream cell lies on the edge of the synthetic model except the outlet; the terrain has no pits and one outlet and filling still removes a pit dug into it; the stream network has several heads and junctions, and channel slopes are less than half the hillslope slopes.
- Not checked here: the 3-D view of section 2 needs the AI-Hydro preview with WebGL; only its vertex colours changed.

### Course intro-to-hydrology 0.4.4 → 0.4.5
- Version follows the lesson above; no course content change.

## 2026-12-08 — reading-a-hydrograph: figures that show what they say

Found by rendering the lesson as the Studio preview shows it (light first, then dark) and reading it as an instructor would, plus owner review of sections 2 and 6 on 2026-12-08. The five DOIs of the reference list were run through the citation gate again (all pass on three indexes); the list is unchanged apart from one note.

### reading-a-hydrograph 0.5.0 → 0.5.1
- **Section 2 drew baseflow above total flow.** The "recession inflection" was taken as the first hour, at least 4 h after the peak, whose second difference was below 0.02; that is true at once near the crest, so the straight line ended 4 h after the peak and a second segment joined it to the last hour of the record, above the hydrograph. The separation is now one function of the page's model (`straightLineBaseflow`): a straight line from the start of the rise to the inflection point of the recession (the first hour after the peak where the second difference turns positive), never above the hydrograph; before the rise and after the inflection all flow is baseflow. The quickflow area, the inflection point and the two components are labelled, the falling-limb marker covers the whole recession (it was a 4-hour stub), and the text says what the line is and that it is a convention.
- **Rain on the time axis.** The rain of the synthetic event was a small glyph floating at the top left. It is now an inverted hyetograph: one bar per hour, hanging from the top axis over hours 4 to 8, with its own scale in mm/h on the right (the page already treated the relative rain shape as ×10 mm/h in its tooltip; that factor is now a named constant), and a bracket marks the lag from the centre of the rain to the peak. The two storm panels of section 4 draw their rain pulse the same way, on one intensity scale, and the section 1 silhouette is drawn from the same event instead of a free-hand curve.
- **Round axis ticks from zero.** Tick values were quarters of 1.08 × the maximum (1.9, 3.8, 5.7, 7.6). Every chart of the lesson now uses `niceAxis`: steps of 1, 2 or 5 times a power of ten, starting at 0. Time axes are labelled "Time (hours)".
- **Cut-off corners in the synthetic hydrographs.** The gamma response of the 96-hour event stopped at 60 h while it still held about a tenth of its peak, and the unit hydrograph of the storm pair stopped at 36 h; both recessions ended in a corner. The event's response now spans the record, and the storm window is 72 h with a 64 h unit hydrograph (volume still conserved; the ratio between the two storms is unchanged, the displayed peaks are recomputed by the page).
- **A storm that looks like a storm.** The synthetic event sat on a 4.5 m³/s baseflow with a peak of 7; it is now 1.5 m³/s with a peak near 8.8 (SYNTHETIC parameters; every number shown is recomputed by the page, the filter demo of section 3 now separates a visible amount of quickflow).
- **Section 6 has a themed chart of the real water year.** Drawn by the page from the bundled CAMELS-US record in the lesson's own chart style, in both themes: streamflow in mm/day (discharge divided by the CAMELS basin area, so it shares a unit with the rain), precipitation as bars hanging from the top on the same time axis, month ticks (Oct to Sep), the Lyne–Hollick baseflow, the peak labelled with its date, and the days USGS marks as estimated. A summary in plain words follows (gauge, period, mean and peak flow, Q/P, the baseflow index of this year beside the CAMELS value with the reason they differ, the quality flags), and the file name and sha256 are in a closed "Data details" element.
- **The Python cell of section 6 (cell code changed).** Its figure has the rain panel on top, streamflow in mm/day with m³/s on a right-hand axis, month ticks, larger text and a frameless legend; the printout no longer lists the source file and checksum (they stay as constants in the code) and gives the peak with its date and in mm/day.
- **No stored matplotlib figure in section 6** (owner decision 2026-12-08). The themed chart is the only figure before Run; the cell keeps its plotting code, so a learner who runs it gets the chart their own code computed. The stored text summary stays, with one line saying so. The cell is marked `data-static-figure="none"`, which `scripts/render_static_outputs.py` now honours (the cell is still run when the outputs are rendered, so its text is real).
- A cell output that holds a stored figure is no longer capped at 320 px by the preview (rule kept for lessons that store one).
- After review (2026-12-08): the summary and the cell's printout no longer state why this year's baseflow index differs from the CAMELS value (one water year cannot test a cause; they say a different period and different filter settings can both move it); the precipitation is described as Daymet's estimate for the basin, and a Q/P above 0.9 (Siletz River) carries one hedged sentence; the section 2 chart is sized to its panel, so its text stays readable at 480 px (secondary labels shortened there, the rain total moves to the legend); the section 2 text says the line starts at the first hour of rain and that this convention counts the slow tail as baseflow.
- Section 3 chart: axis text enlarged (it rendered at about 7 px).
- Wording: "For flood design, the peak is everything" and "Damped = large / forested / dry" replaced; the chat callout no longer lists tool names; the handbook reference no longer points at a repository file.
- Tests: the separation never exceeds the hydrograph and ends at the inflection; both synthetic responses end smoothly; ticks are round and start at zero; the rain sits on hours 4 to 8 and precedes the peak; the summary of section 6 (JavaScript) agrees with the cell's printout (Python) for all three gauges; wording and the figure rule are pinned.

### Course intro-to-hydrology 0.4.3 → 0.4.4
- Version follows the lesson above; no course content change.

## 2026-11-30 — Contributor path tested end to end

A new standalone lesson was written as an outside contributor would, by following CONTRIBUTING.md literally in a scratch copy (the test lesson is not in the repository). What that found, and what changed. No lesson content changed; module versions are unchanged.
- **A standalone lesson could not pass the tests.** `tests/test_wave2_repo.py` required every module to appear on the flagship course page. It now requires the course's own members there; every module is still required in the README table.
- **The API check failed on a correctly built new lesson.** `createdAt` fell back to a git date, which is empty before the first commit and differs between the contributor's commit, the merge commit and `main`. `createdAt` (YYYY-MM-DD) is now a required manifest field (`scripts/validate_manifests.py`; all 11 lessons already had it) and a test pins that the API copies it.
- **`scripts/new_module.py`** (new, with `scripts/templates/module.html.tmpl`): writes the skeleton of a standalone lesson that has the structure the checks expect and prints the next commands in the order that works. Its `TODO(new_module)` placeholders fail `validate_manifests.py` until they are written. `tests/test_new_module.py` takes a skeleton through render, build, validation, the CSP check and the checkpoint shape in a scratch directory.
- **CONTRIBUTING.md:** a "Start here" section (what to install, the scaffold, how to look at the page); the generated-files order corrected (render the cells before `build_modules.py`); the markup of an executable cell; what the citation gate is and that its tool is not in this repository; `createdAt`; what the usual failing checks mean.
- **Failure messages** of the checks a new lesson usually trips now say what to do (CHANGELOG heading, theme-ratchet baseline, checkpoint shape, typed numeric answer). No check was loosened: unique ids, `downloadUrl`, per-file hashes, CSP and the 250,000-byte page cap are unchanged.

## 2026-11-30 — Author link corrected

Owner request (2026-11-30): "fix the author link". No lesson content changed; module versions are unchanged.

### Course intro-to-hydrology 0.4.2 → 0.4.3
- The author's GitHub handle and links in `course.json` (`authors[0].github`, `authors[0].profileUrl`, `authorUrl`) pointed to an unrelated account; they now point to `galib9690` (`https://github.com/galib9690`). `api/courses.json` regenerated (the `course.json` sha256 and the course `content_sha256` change).
- `tests/test_repo.py`: fails if a link or handle of the wrong account reappears in any tracked file, and if a course author's `profileUrl` or the course `authorUrl` disagrees with the `github` handle.

## 2026-11-30 — Contribution-ready (licences, standalone lessons, credit)

No lesson content changed; module versions are unchanged. Owner approval: "go ahead with the fixes" (2026-11-30), covering CC BY 4.0 for lesson content and MIT for code.
- `LICENSE` (CC BY 4.0, lesson content) and `LICENSE-CODE` (MIT, 2026, "AI-Hydro contributors"; scripts, tests, shared and tools code, and the code inside lessons). README and CONTRIBUTING gain a Licence section; bundled data keeps its source licences (`PROVENANCE.json`). Every manifest and the course already say `CC-BY-4.0`: no conflict.
- A lesson may be standalone: `tests/test_repo.py` no longer requires every module to be in the flagship course. Kept: valid manifest, unique `moduleId`, course members exist with matching `courseId`/`courseOrder`. `validate_manifests.py` now also rejects a `courseId`/`courseOrder` on a module no course lists.
- `tests/test_wave2_repo.py`: the total page-growth budget (1.5 MB over the Wave 1 baseline, 1.13 MB already used) is removed so new lessons can be added; the 250,000-byte cap per page stays.
- CONTRIBUTING: complete checklist against the actual checks (CHANGELOG heading, theme-ratchet baseline, quiz shape, DOI gate, page cap, generated files), a Licence and a Credit section; optional manifest `contributors`.
- `CITATION.cff`, `CONTRIBUTORS.md` generated by `scripts/gen_contributors.py` (`--check` runs in `checks.yml`). Humans only; an entry naming an AI tool goes to an "AI assistance" note.
- Reaction counts: the `refresh-reactions` job and the manual dispatch are removed from `build-api.yml` (Discussions are disabled on this repository, so every count was 0). `githubReactions` stays in the API because the extension reads it; it is documented as not refreshed.

## 2026-11-30 — Trust anchor (ADR-010 Amendment 1, step 1)

No lesson content changed; module versions are unchanged.
- `api/modules.json` and `api/courses.json`: every entry carries `files` (path + sha256 of each file Studio downloads: `module.html`; for a course `course.json` plus each member's `module.html`) and `content_sha256`. Schema in `api/README.md`. Generated by `scripts/build_api.py`; `tests/test_trust_anchor.py` checks the committed hashes equal the files.
- `scripts/lint_cell_risk.py`: reviewer aid listing risky calls in cell code (warnings, not a sandbox). Non-blocking PR step. Today: 1 finding (the optional NWIS cell of real-streamflow-data imports `dataretrieval`, as documented in the lesson).
- `.github/workflows/build-api.yml` no longer commits to `main`: on push it only verifies the committed API (`build_api.py --check`); the cosmetic reaction-count refresh runs on manual dispatch and pushes a `bot/api-refresh-*` branch for a reviewed PR. This lets `main` require review with no bot bypass (deploy keys are disabled for the organisation and GitHub refused a GitHub Actions bypass).
- `.github/CODEOWNERS` (`@galib9690`) and a "Security review" section in CONTRIBUTING.md, including that `trustLevel` is a publisher label, not a scientific review.

## 2026-11-24 — Light theme fast-track (shared theme tokens, two pilot lessons)

Owner approved the fast-track of docs/vision-2040/findings/module-theme-study-2026-11-24.md. Text, numbers and claims are unchanged; only colours and styles moved.

### Shared theme (new)
- `shared/theme.css`: `--hy-*` colour tokens for four themes (light, dark, hc-dark, hc-light) and the precedence `html[data-aihydro-theme]` (set by the Studio host) > `forced-colors` > `prefers-color-scheme` > light. Light is the default when nothing signals a theme. Also: dark "plate" tokens for maps, 3-D stages and diagram panels, a paper card for every matplotlib figure (`.aihydro-output img`), token versions of the quiz and focus-ring colours, and a light `@media print` sheet.
- `shared/theme.js`: `HydroTheme.kind() / color(name) / series(i) / dash(i) / onChange(cb)` so SVG, canvas, three.js and Plotly code read the same tokens and redraw on a theme change.
- Tests: `tests/test_theme_tokens.py` (contrast, tinted-panel contrast, colour-vision separation, print block, plate), `tests/js/theme.test.js` (HydroTheme), `tests/test_theme_ratchet.py` + `tests/theme_hex_baseline.json` (hard-coded colour count per lesson only goes down).

### reading-a-hydrograph 0.4.0 → 0.5.0
- Fully on the tokens: prose, cards, callouts, the scrolly tour, the three SVG charts (grid, axes and ticks now `--hy-grid`/`--hy-axis`), controls, quiz, buttons and the gradient headings (a solid fallback colour in every theme and in forced-colors). Inactive tour steps are no longer dimmed with `opacity` (that put their text below 4.5:1); the active step is marked by its border.
- The python cell draws its figure in a light "paper" style (white figure, series colours of the shared palette) and the static output was re-rendered; the figure sits on a paper card in all themes. Same data, same plot.

### watershed-runoff 0.4.0 → 0.5.0
- Prose, cards, callouts, controls and the quiz on the tokens. The two pre-rendered chart PNGs (white) sit on the paper card; their dots and lines now use colours that read on white (the rational-method worked-example dot is orange, the alt text says so; it was cyan on white).
- Maps (routing canvas, Fish River drop-rain map), both 3-D stages, the poster and the two diagrams stay on a dark plate (`--hy-plate*`) in every theme. See DECISIONS.md.
- The horseshoe scene's blue ambient and cyan key lights are replaced by white lights (the elevation colours were tinted), as the Fish River scene already did; the horseshoe scene sets its own plate-coloured background; both scenes read their line, marker and light colours from the tokens. A test pins white lights and the plate stage for both scenes; the plate is put back after each theme switch in case the host bridge repaints the stage colour.
- Page size 228,789 B → 246,682 B (hard cap 250,000 kept; the added-bytes budget in `tests/test_scene3d.py` 130,000 → 140,000 for the 15 KB of shared theme code).

### evapotranspiration-budyko 0.1.0 → 0.1.1
- P0 contrast fix: axis strokes `#475569` (2.6:1 on the page) and the matplotlib `axes.edgecolor` `#334155` (1.8:1) become `#8b949e` (6.4:1), above the 3:1 needed for axes. Static outputs re-rendered (axis colour only).

### Course intro-to-hydrology 0.4.1 → 0.4.2
- Version follows the three lessons above; no course content change.

### Not changed (known, queued)
- The other eight lessons are untouched and stay dark-only until the follow-up migration. `#475569` / `#334155` still appear in capstone-basin-story, dem-to-twi, precipitation-point-to-basin, real-streamflow-data and runoff-generation (same P0 defect, outside this change).

## 2026-11-17 — dem-to-twi forward claims

### dem-to-twi 0.4.0 → 0.4.1
- The 3-D view note no longer says the same pipeline runs in `scene3d` for a TWI heatmap in the Capstone: the view shows elevation only, and the Capstone (Module 10) runs the same steps (fill, D8, accumulation, slope, TWI) in a Python cell on its own 24×24 SYNTHETIC hillslope, with no 3-D scene. The "Next step" note says the same. Checked against `capstone-basin-story` and the course order (dem-to-twi 9, capstone 10).
- Bridge wait reviewed: the lesson already inlines `shared/ready.js` (one shared promise, one 50 ms poll, gives up after ~10 s) and requests the scene once; no defect found, no code change. Tests now pin this (page-level poll count, single `scene3d` request, text of the claims).

## 2026-11-17 — Real-basin 3-D scene (pilot P1) in watershed-runoff

Owner-approved pilot of docs/vision-2040/findings/threejs-studio-feasibility-2026-11-17.md (P1). Owner ruling: the Copernicus DEM credit goes in the lesson's References, not in the scene.

### watershed-runoff 0.3.0 → 0.4.0
- New section 5, "A real basin: the Fish River, Maine (USGS 01013500)": an orbitable 3-D surface of the Copernicus GLO-30 DEM (510 m block-mean mesh, 116 × 153 cells, vertical exaggeration 10× printed in the scene), the divide outline and DEM-derived channels (pysheds 0.5, threshold 25 km², labelled as derived), and a "drop rain here" map that traces the D8 path to the outlet with the shared `shared/d8.js` on the same mesh (mouse, touch and keyboard; readout in a live region; the 3-D scene shows the path too). Caveats on the page: exaggeration, block-mean smoothing, derived channels, lakes flat in the DEM (counted from the data: 9 patches of at least 1 km², 110.8 km²), the DEM cut to the divide (the scene is an island) and map orientation. One checkpoint item (question 6): the D8 path length from the highest mesh cell to the outlet, computed from the scene data.
- The scene works without the 3-D bridge: a plan-view poster and a status message are in the markup, the drop-rain map is plain 2-D canvas, and the poster is replaced by the live canvas only after the bridge's `scene3d` has drawn a frame (two animation frames after it resolves). With the released bridge or the hardened one (AI-Hydro PR 181) the same markup applies; `data-fallback="#fishPoster"` lets the hardened bridge hide the poster itself.
- The synthetic sections (2, 3, 4 and the two design calculations) are unchanged; only their numbers moved (rain to runoff is now section 6, the checkpoint 7). The synthetic 3-D horseshoe is kept: it shows D8 on a terrain whose answer is known, which the real basin cannot.
- Sources & Further Reading: Copernicus DEM (ESA & Airbus, 2022, doi:10.5270/ESA-c5d3d65) with the licence wording from the DEM's manifest.
- Page size 109 KB → 229 KB after the review fixes (hard cap 250 KB): payload 31.3 KB, poster 42.0 KB (as base64 56.0 KB), code, markup and licence text about 31 KB.

### Review fixes (same day)
- Licence: the References entry now carries the Copernicus Article 6(b) notice and the Article 6(c) disclaimer verbatim, the licence's title ("Licence for the use of the Copernicus WorldDEM-30") and a link to its PDF; the page's License line says the §5 elevation data and poster are under that licence, not CC-BY (README and CITATIONS likewise).
- Numbers: the drop message and the explanations give the straight-line distance to the outlet, the count of near-flat steps and that a D8 grid path is not a river length; new checkpoint item q7 (why the path from the highest cell, 171 steps and 101.4 km, is about 1.9 times the straight line). One announcement only: the stat chips are no longer a second live region.
- Builder: the pysheds run walls the exterior (sink at the outlet, zero weights), so no accumulation leaks across the divide; outlet accumulation is 0.9991 of basin_ref (sidecar). Channels: 51 → 49 polylines; payload 31,817 → 31,316 B, poster 41,697 → 42,023 B.
- Live state: poster, 10× label and status are set after every setup and undone on `webglcontextlost`; a bridge that gives up never leaves the label on screen.
- `img:` marker accepts only id, class, width, height, alt and data-* attributes.
- estimatedMinutes 40 → 50; course `estimatedHours` 7 → 8 (430 min), the lesson's course abstract mentions the Fish River scene; course-certificate 0.1.3 → 0.1.4 ("~8 Hours").

### Course intro-to-hydrology 0.4.0 → 0.4.1
- `estimatedHours` 7 → 8 (watershed-runoff 40 → 50 min, course total 430 min); the watershed-runoff abstract mentions the real Fish River 3-D scene.

### course-certificate 0.1.3 → 0.1.4
- Hours text "~7 Hours" → "~8 Hours" (course total 430 min). Wording, signature block and completion check unchanged.

### Repository
- `tools/build_scene3d.py` builds the scene deterministically from the DEMO-1 evidence (polygon and DEM verified by sha256) into `modules/watershed-runoff/data/`: `fish-river-scene.json` (the payload, inlined as a `json:` blob), `fish-river-poster.png` and `.attrs.json` (inlined by the new `img:` marker), and `fish-river-scene.provenance.json` (hydrofigs.provenance/2 style; repository-relative paths; no paths, hashes or provenance footers in the page or on the poster).
- `scripts/build_modules.py`: new `img:<name>` marker, an `<img>` from `data/<name>.png` and `data/<name>.attrs.json`.
- `tests/js/fakedom.js`: the fake `setInterval` returns a positive id like a real timer (id 0 made `shared/ready.js` arm a second poll when two handlers call `whenReady`).

## 2026-11-17 — Wave 3: precipitation, evapotranspiration and runoff generation

Owner request, 2026-11-17: add the precipitation, evapotranspiration and runoff-generation lessons to the course. Everything in the Wave 2 changelog below is unchanged; certificate wording, signature and completion logic stay owner decisions.

### Course intro-to-hydrology 0.3.0 → 0.4.0
- Three lessons added after the water cycle: precipitation-point-to-basin (order 2), evapotranspiration-budyko (3), runoff-generation (4). Prerequisites: precipitation needs water-cycle-in-motion; evapotranspiration-budyko and runoff-generation need precipitation; watershed-runoff now needs runoff-generation. Course abstract says ten learning modules; estimatedHours 5 → 7 (420 min of lessons); new tags precipitation, evapotranspiration, Budyko, runoff-generation, infiltration.
- `courseOrder` in the manifests: watershed-runoff 5, reading-a-hydrograph 6, baseflow-separation 7, real-streamflow-data 8, dem-to-twi 9, capstone-basin-story 10, course-certificate 11. Numbered cross-references in the older lessons ("Module 5", "M6", "Modules 5 and 7") follow the new numbers; water-cycle-in-motion says "the next nine modules".

### course-certificate 0.1.2 → 0.1.3
- Counts follow the course: "All ten learning modules done", "10 Learning Modules · ~7 Hours", "Requires completion of all 10 course modules", share text "10 modules". Institution wording, signature block and completion check are unchanged and still owner decisions.

### Review fixes (same day)
- precipitation-point-to-basin: figure alt text now describes the one map the cell draws; gauge labels near the right edge no longer clip; one quiz hint and the reproduction note reworded. runoff-generation and evapotranspiration-budyko: hints reworded to point at where to look; a neutral note of possible reasons next to events with RC above 1 and points outside the Budyko limits.

### Repository
- `test_every_doi_in_the_modules_passed_the_gate` now matches DOIs that contain `<`, `>`, `(`, `)`, `;` in full (SICI-style, e.g. Thiessen 1911, Priestley & Taylor 1972), after normalising HTML entities and percent-encoding; regression test added. The two lessons that worked around the old pattern show those DOIs as written.
- Module set must equal the course's module set and the manifests' `courseOrder` must equal the position in `course.json`; the SYNTHETIC-label test covers the new lessons.


### precipitation-point-to-basin new → 0.1.0
- New lesson, "Rain and Snow: From Gauge to Basin" (topic precipitation, 35 min). A gauge is a point (a computed funnel-to-basin ratio); a SYNTHETIC 60 × 60 km storm field with six gauges G1 to G6 (toggle buttons with `aria-pressed`, IDW power slider, map radio group) compares the arithmetic mean, Thiessen polygons and inverse-distance weighting against a known true mean, with a Thiessen raster labelled by region and a weights table; four real CAMELS-US basins (basin cards) show the daily exceedance curve, wet-day share, high-precipitation days, longest dry spell and largest day for water years 1996 to 2000, the 20-water-year monthly regime with DJF and JJA shares, and the snow fraction against a rain/snow temperature threshold (−2 to +3 °C) with CAMELS `frac_snow` beside it as a reference; a reproduction check recomputes CAMELS `p_mean` from 20 years of monthly totals and `high_prec_freq` from five years of daily values and says what differs (the period).
- Two executable cells with pre-rendered outputs and alt text: `areal-precip` (SYNTHETIC, rebuilt from the gauge set and IDW power) and `precip-climate` (REAL, rebuilt from the basin and threshold). Seven-item checkpoint (four choices, three numeric) whose answers are computed from the page's own model and data and recomputed independently in the tests.
- Data: `data/precip-data.json` (about 37 KB; daily precipitation in integer hundredths of a mm and the half-degree temperature bin on wet days for WY1996–2000, monthly totals for WY1990–2009, four basins) with `data/PROVENANCE.json` (source member paths, sha256). Extractor: `extract_precipitation_point_to_basin` in `scripts/extract_camels.py`. The temperature is stored as the bin floor(tmax + tmin) so that "mean temperature < T" is exactly "bin < 2 T" for the 0.5 °C thresholds the lesson uses.
- Citations (all pass the gate, see `CITATIONS.verified.md`): Thiessen 1911, Shepard 1968, Thornton et al. 1997, Jennings et al. 2018, with Newman et al. 2015 and Addor et al. 2017 for the data.

### evapotranspiration-budyko new → 0.1.0
- New lesson "The Return Flow: Evapotranspiration and the Budyko Curve" (topic evapotranspiration, ~40 min, course order 3).
- Real data: Daymet water year 1997 (dayl, srad, tmax, tmin, vp) for four CAMELS basins, and aridity / runoff_ratio / frac_snow for 671 gauges (`data/et-budyko.json`, 64.8 KB with provenance; extractor `--only evapotranspiration-budyko`).
- PET two ways (Hargreaves–Samani; Priestley–Taylor with the net-radiation budget shown step by step, α slider), checked against the tabulated `pet_mean` as a reproduction check with the period/method differences stated.
- Long-term AET from E = P − Q; Budyko space with 670 basins, both limits, a Fu curve with an ω slider and an in-lesson least-squares fit; points outside the limits are read as assumptions that do not hold, not as data problems.
- Page size is about 221 KB, over the 200 KB target and under the 250 KB cap; it was not trimmed because it carries the inlined 670-basin table, the forcing blob and two figures.
- Two executable cells (`pet-two-ways`, `budyko-camels`) with pre-rendered outputs; seven-item checkpoint with computed answers; five DOIs gate-verified, two handbooks without DOI marked pending the owner's decision.

### runoff-generation new → 0.1.0
- New lesson, "Runoff Generation: Infiltration Excess and Saturation Excess" (course order 4, about 40 min, prerequisite: the precipitation lesson). Seven sections plus references and provenance: the two mechanisms; a SYNTHETIC Green–Ampt column (ponding time from Mein & Larson, cumulative infiltration from the implicit Green–Ampt equation, rain-intensity and duration sliders); a finite storage deficit with a mass-balance readout P = F + R_IE + R_SE; a keyboard-operable mechanism map over intensity × deficit computed by the same model (text labels plus fill and hatching in three classes); a SYNTHETIC 20-column hillslope whose saturated area grows with storm depth (wetter-start toggle); real events; and a seven-item checkpoint.
- Real part (§6): CAMELS-US v1.2 daily USGS discharge and Daymet basin-mean rain for water years 1996–2000, three basins (Siletz, Leaf, Sabino). Events are days with at least 10 mm after two days under 1 mm, a window of up to 10 days, event rain and quickflow both summed over that same window, quickflow from the shared Lyne–Hollick filter (α = 0.925), event runoff coefficient and 7-day antecedent rain; the thresholds are stated as teaching choices and the median RC is shown for 5, 10 and 20 mm. The antecedent-wetness wording is generated from the computed medians and rank correlation, not typed. Fish River is left out with its CAMELS `frac_snow` as the stated reason. The largest daily rain (as a 24-hour mean) is set beside the CAMELS `soil_conductivity` (cm/hr) and the lesson says only what that computation shows. CAMELS `runoff_ratio` is shown as context for a different period, not as a one-to-one check.
- Two executable cells with pre-rendered output: `column-hillslope` (the two SYNTHETIC models in one cell, kept in one to stay under the 200 KB page budget) and `event-runoff-ratios` (REAL; Lyne–Hollick inlined from `shared/lyne_hollick.py`). The JS models and the cells agree to 1e-6 and are recomputed independently in `tests/test_runoff_generation.py` (including explicit time stepping of the column, an independent event detector and the quiz answers).
- Data: `data/runoff-events.json` (blob, about 40 KB) and `data/PROVENANCE.json` (source members and sha256), written by the `runoff-generation` extractor in `scripts/extract_camels.py`.
- Citations (all pass the gate, see CITATIONS.verified.md): Horton 1933, Dunne & Black 1970, Green & Ampt 1911, Mein & Larson 1973, Merz et al. 2006, Blume et al. 2007, Cosby et al. 1984, Thornton et al. 1997. The DOI first planned for Merz et al. (10.1016/j.jhydrol.2006.03.006) resolves to a different paper and was replaced by 10.1016/j.jhydrol.2006.06.008.

## 2026-11-17 — Wave 2: function, accessibility, repository

Source: `docs/vision-2040/findings/modules-audit-2026-11-17.md` (Wave 2). Content questions from Wave 1 are unchanged; nothing about the certificate's institution wording, signature or completion logic, NEH-4 or the course name was touched.

### Cross-cutting

- **One bridge-ready promise.** `shared/ready.js` replaces the per-call `setInterval` in every module: `whenReady()` calls share one promise, at most one 50 ms poll exists per page (none when the bridge is already there) and it stops after about 10 s outside the preview. The dead `bindParam(...)` calls (wrong signature, they never did anything) were removed with it.
- **One quiz engine.** `shared/quiz.js` + `shared/quiz.css` replace three engines (radio + submit that revealed the answer, one-shot buttons that locked after one try, bridge-wired blocks). Retry is always possible; nothing about the answer is in the DOM before the first attempt; a wrong answer gets feedback for that choice without naming the right one; "Show explanation" appears after two misses and never counts as correct; native radios / text field + Check button (Enter checks a numeric answer), `fieldset`/`legend`, `role=status` live regions. Completion is posted as `artifact/quizComplete` (the exact message the extension handles) with an explicit target origin taken from `location.ancestorOrigins` (the extension listens on `event.source` and does no origin check, and the iframe is sandboxed without `allow-same-origin`); `'*'` is never used and nothing is posted when the origin cannot be determined or the page is standalone. Every module with a checkpoint keeps its existing questions and gains numeric or interpretive items whose answers are computed from the page's own data or code and recomputed independently in the tests.
- **Standalone rendering.** Each executable cell ships a pre-rendered output (`modules/<id>/static/`, produced by `scripts/render_static_outputs.py` with `python -s -E`; stored stdout plus a palette-quantised PNG, with alt text) inlined into the cell's `.aihydro-output` and replaced by the bridge on a real run. The Manim cell shows the final frame rendered with Manim; the NWIS cell says plainly it needs the network. Code panes already followed the controls without the bridge (tested). Where a map or 3-D view needs the bridge, a plain-canvas/SVG fallback is shown outside the preview (shaded relief from the DEM, a longitude/latitude sketch of the gauges and catchment, a plain-SVG flow-duration curve); no geometry is invented.
- **Accessibility.** `shared/a11y.js`: keyboard sliders (WAI-ARIA keys) for the tangle numbers (reading-a-hydrograph) and both compare wipes; roving-tabindex grid with Enter/Space and a text list of upstream and path cells (dem-to-twi SVG cells; the `role="img"` parent that hid them is now a labelled group); keyboard cursor, text readout and `role=application` for the watershed canvas; polite live regions for readouts in every module (the bathtub readout no longer rewrites a live region every frame; a calm spoken summary follows the slider); the bathtub re-steps under reduced motion (each slider change runs 30 days, plus an "Advance 10 days" button), SMIL animation is paused, the capstone auto-play is hidden, smooth scrolling is off; visible focus rings; WCAG AA contrast fixes (axis labels, dimmed flux labels, certificate placeholder).
- **Non-colour-only encodings.** The red/amber/green TWI map is now viridis (`shared/cmap.js`, 17 anchors sampled from matplotlib's viridis) with the value printed in each cell and the outlet outlined; flood days in the matplotlib plots are amber *and* hatched; quickflow is hatched in the baseflow plots; flux arrows differ by dash pattern as well as colour and keep their text labels; the upstream/path overlays have dashed/solid outlines and a text list.
- **Hygiene.** The dead Leaflet normaliser (it only acts on `.folium-map`, which no module has) is gone from every module; baseflow-separation no longer ships the saved preview/editor styles, `contenteditable` cards and bridge-generated compare nodes; all inline `onclick` handlers became `addEventListener`/`data-scroll`; the double-firing print button of the certificate fires once; "unlock the next module" text is gone (nothing is gated); fonts keep the existing Google Fonts link as the only external host with system fallbacks; three.js still loads through the bridge.
- **Repository.** `license` is in every `manifest.json`; the embedded manifest is generated from it (`build_modules.py`, one field mapping) and a test compares them; `updatedAt` is no longer hand-kept in manifests (the API takes it from git). `scripts/gen_docs.py` generates the README module table and the course page (table + prerequisite graph) with a `--check` mode; `scripts/build_api.py` builds `api/modules.json` and `api/courses.json` (from `course.json`) with git-derived `updatedAt`; the API workflow triggers on `modules/**`, `courses/**`, `shared/**` and runs it; `.github/workflows/checks.yml` runs the tests, `build_modules.py --check`, the static-output, docs and API checks, manifest validation and `scripts/check_csp.py` (only the Google Fonts hosts are allowed) on every pull request. The "certified" badge is replaced by `metadata_complete` (what the checker looks at) and `scientific_review` (`null` until a human records one); schema in `api/README.md`.

Size: the eight pages grew from 671 451 to about 1.04 MB in total (the shared engine, accessibility code, pre-rendered outputs and figures; baseflow-separation also lost the saved preview styles).

### baseflow-separation 0.2.0 → 0.3.0
- Shared quiz (5 items: the three content questions, a numeric BFI at α = 0.98, and an interpretive item choosing the α whose BFI is closest to the synthetic series' known true share), keyboard compare divider, hatched quickflow with a legend, live BFI readout and meter, pre-rendered cell output.
- The wipe layout bug (labels and divider stretched over the whole panel) is fixed.

### reading-a-hydrograph 0.3.0 → 0.4.0
- Tangle numbers are keyboard sliders (`role=slider`, arrows/Page/Home/End) wired to the range inputs; direct labels for the rising and falling limbs; hatched quickflow; live readouts; shared quiz with computed prompt for Q3, a numeric curve-number item and a numeric item on the §6 gauge BFI; pre-rendered CAMELS figure.

### watershed-runoff 0.2.0 → 0.3.0
- The routing canvas is operable by keyboard (arrow keys, Shift for four cells, Enter/Space to drop a raindrop) with a text readout of the cursor cell and the traced path; shaded-relief fallback for the 3-D terrain outside AI-Hydro; shared quiz with numeric area and rational-method items computed from the DEM and the cell's own constants; pre-rendered outputs for both design cells.

### water-cycle-in-motion 0.2.0 → 0.3.0
- Bathtub re-steps under reduced motion and no longer floods a live region; flux arrows differ by dash pattern; labelled stage slider with spoken stage text; shared quiz with a numeric condensation height computed from the dew-point cell's constants and a numeric steady-state runoff computed by running the bucket; pre-rendered dew-point output and the Manim final frame.

### real-streamflow-data 0.3.0 → 0.4.0
- Gauge cards are keyboard buttons with `aria-pressed`; flood days hatched; plain longitude/latitude sketch of the four gauges where there is no Leaflet bridge; shared quiz with a numeric P95 threshold and a data question on the largest daily flow, both computed from the bundled records; pre-rendered snapshot output.

### dem-to-twi 0.3.0 → 0.4.0
- TWI map is viridis with values in the cells and the outlet outlined (the red/green map is gone), also in the Python cell; the DEM cells form a keyboard grid (arrows, Enter/Space) with text lists of upstream and path cells; keyboard compare divider; shaded-relief and catchment-outline fallbacks; concept animation pauses under reduced motion; shared quiz whose Q3 numbers are computed by re-running the §6 pipeline in the page, plus numeric TWI items; pre-rendered outputs.

### capstone-basin-story 0.3.0 → 0.4.0
- Gauge cards are keyboard buttons; plain-SVG flow-duration curve and gauge sketch outside AI-Hydro; auto-play hidden under reduced motion, stage text announced; flood days hatched; shared quiz with prompts computed from the records (flashiness values, TWI example), a numeric Leaf River BFI and a numeric mean TWI of the synthetic hillslope; pre-rendered outputs for all four cells.

### course-certificate 0.1.1 → 0.1.2
- Print button no longer prints twice; the name preview is a polite live region; placeholder contrast raised; focus styles. Institution wording, signature and completion logic unchanged (owner decisions).

## 2026-11-17 — Wave 1: science and data honesty

Source: `docs/vision-2040/findings/modules-audit-2026-11-17.md` (Wave 1 items and the cross-cutting items).

### Cross-cutting

- **One Lyne–Hollick filter.** `shared/lyne_hollick.js` and `shared/lyne_hollick.py` implement the standard multi-pass form: three passes (forward, backward, forward), each pass filtering the baseflow of the *previous* pass, with the series reflected 30 steps at both ends. They replace six copy-pasted variants, are inlined by `scripts/build_modules.py` (modules stay single self-contained HTML files with no new script hosts) and agree to 1e-9 (tests).
- **One D8.** `shared/d8.js` / `shared/d8.py`: priority-flood depression filling seeded at the outlet, steepest descent by drop/distance, flow accumulation, slope with an explicit floor, TWI.
- **Real data.** `scripts/extract_camels.py` extracts small slices of CAMELS-US v1.2 (read-only) into `modules/<id>/data/` with `PROVENANCE.json` (source member, sha256, period, units, USGS QC flags, extraction script, citations). Used by real-streamflow-data, capstone-basin-story, reading-a-hydrograph and dem-to-twi.
- **Tests.** `tests/` (pytest + node) assert the claims the lessons make.
- **Citations.** Every reference went through the cite-verify gate; failures were removed with their claims. See `CITATIONS.verified.md`.
- Gauge identities corrected from CAMELS: 01031500 is the Piscataquis River near Dover-Foxcroft, ME; 02472000 is the Leaf River near Collins, MS; 09484000 is Sabino Creek near Tucson, AZ; 14305500 is the Siletz River at Siletz, OR (rain-dominated).

### baseflow-separation 0.1.x → 0.2.0
- BFI is computed live by the shared filter (the invented `estimateBFI` formula and the stated "BFI ≈ 0.55" are gone; at α = 0.925 the series gives 0.742).
- The compare wipe and the Python cell use the same deterministic SYNTHETIC series (no random numbers, no second hand-typed JS hydrograph); the known true baseflow share is printed for comparison.
- Cascade bug fixed (passes re-filtered raw Q); reflection at both ends added.
- "Lower α for sub-daily" removed (α is per time step; the equivalent hourly α is α^(1/24)); unsourced "BFI 0.4–0.8 typical" removed; caveat that BFI is a filter output.
- Duplicate font link removed; manifest.json (0.1.0) and embedded (0.1.1) versions reconciled.

### reading-a-hydrograph 0.2.0 → 0.3.0
- SCS-CN storm pair is no longer degenerate (25 mm and 50 mm at CN 75 both exceed Ia = 16.9 mm); P, Ia and S shown in mm; peak ratio shown only when both storms produce runoff; formula typo fixed; catchment area stated; routed volume equals depth × area.
- Quiz Q3 rewritten (the "already-wet catchment" claim was wrong).
- §6 now plots a real CAMELS water year (observed flow and Daymet basin precipitation) for three correctly named gauges; fabricated rain removed; BFI compared with the CAMELS signature.
- "Published Lyne–Hollick default" corrected (Nathan & McMahon 1990; Ladson et al. 2013).

### real-streamflow-data 0.2.0 → 0.3.0
- Silent fallback to synthetic data removed. The cell holds a real, offline CAMELS-US snapshot (5 water years, 4 gauges) and prints site, parameter 00060, period, snapshot date and approval status. A separate optional cell requests NWIS live and reports failures instead of substituting data.
- Gauge metadata, map coordinates and card facts come from CAMELS; descriptions are derived from the data (e.g. 704 zero-flow days at Sabino Creek).
- Return period uses Weibull plotting positions on annual maxima with a short-record caveat; month binning uses real dates; custom gauge ids are validated (8–15 digits).
- Removed the suspicious "Moore et al. 2019" and unused Pettitt references.

### capstone-basin-story 0.2.0 → 0.3.0
- Real CAMELS observed flow replaces seeded synthetic series under real gauge names; BFI, flashiness (Richards–Baker, Baker et al. 2004), flow-duration percentiles and the story text are computed, never asserted. Percentile labels fixed (Q90 is the *low* flow). Mean Q is converted to mm/day with the CAMELS area.
- TWI step now runs the shared D8 pipeline on a SYNTHETIC hillslope and says so; the forced mean (`twi - twi.mean() + twiMean`) is gone and the per-gauge TWI claims were removed.
- Quiz rewritten to match the data (the "BFI 0.08 for an arid basin" claim contradicted the module's own cell).
- Custom-gauge option removed (no data can be produced for it offline).

### watershed-runoff 0.1.x → 0.2.0
- D8 fixed: outlet is the lowest edge cell, depressions filled (priority-flood), steepest drop **per unit distance**; every cell now reaches the outlet (was 0 of 1024); path walks are guarded.
- Stream network derived from flow accumulation; invented metre units replaced by an explicit synthetic-metres convention; contributing area shown for every click.
- New executable rational-method cell and SCS curve-number cell (both labelled SYNTHETIC); "Original D8" re-attributed to O'Callaghan & Mark (1984).

### water-cycle-in-motion 0.1.x → 0.2.0
- Unsourced global magnitudes removed (land precipitation ≈ 1000 mm/yr, T ≈ 40 % of ET, river discharge, infiltration range); Trenberth et al. (2007) is cited as the place to find them.
- Dew-point lapse corrected: computed from physical constants in a new cell (dry adiabatic 9.76 K/km, dew point 1.75 K/km).
- ΔS → 0 stated as a long-term-average property; bathtub is mass-conserving (storage in mm, ΔS = P − ET − R by construction); unused snowpack store removed from the list; scrubber has an `<input type=range>` fallback.

### dem-to-twi 0.2.0 → 0.3.0
- Flow directions are computed (the hand-typed `FLOW_TO` disagreed with drop/distance D8 at four cells) and tested against a brute-force reference.
- New compute-from-DEM cell (fill → D8 → accumulation → slope → TWI) that also repeats the computation at 60 m; the invented area/slope grids are gone.
- Slope floor stated (tan β ≥ 0.001) with its effect; class thresholds replaced by relative terciles; the Sørensen resolution claim removed; a = A/w explained.
- Map marker moved to the CAMELS outlet (45.17501, −69.3147), name corrected, and the fake "simulated wetness" overlay removed.

### course-certificate 0.1.0 → 0.1.1
- `acquireVsCodeApi()` is called once; "open in browser" is a button instead of firing on load; module counts agree (seven learning modules plus the certificate). Institution wording, signature and completion logic unchanged (owner decisions).

### course intro-to-hydrology 0.2.0 → 0.3.0
- Abstract and module abstracts updated to match the modules; "eight modules" corrected to seven learning modules plus the certificate.

### Not changed (Wave 2)
Accessibility, quiz-engine unification, CSP/hygiene, CI and API generation (`api/` is regenerated by `build-api.yml`).

### 2026-11-17 review fixes
- capstone: the 5-year vs CAMELS BFI difference is no longer given a cause; both values are shown for all four gauges.
- Softened unconfirmed attributions (alpha = 0.925, Ladson et al. 2013 procedure, CAMELS filter); filter headers now read "multi-pass with reflection; initial quickflow 0 for each pass"; Eckhardt is 2005 everywhere.
