# Progress

## 2026-10-02 — Repository synchronization verification

Workflow YAML and embedded Python compile; shared certification tests pass. Reviewed existing changes before committing to the existing remote.
No credentials or private research artifacts included.

## 2026-11-17 — Wave 1: science and data honesty

Implemented Wave 1 of `docs/vision-2040/findings/modules-audit-2026-11-17.md` for all eight modules (see CHANGELOG.md).
Verification: `/opt/miniconda3/bin/python -s -E -m pytest tests` and `node --test tests/js/*.test.js` (no network); `python scripts/build_modules.py --check`
confirms every module carries the shared Lyne-Hollick / D8 text and the bundled CAMELS data verbatim. Citations: CITATIONS.verified.md.
Not done (Wave 2): accessibility, quiz-engine unification, CSP/hygiene, CI/API, README module table.


## 2026-11-17 — Pilot P1: real-basin 3-D scene in watershed-runoff (0.4.0)

Implemented pilot P1 of `docs/vision-2040/findings/threejs-studio-feasibility-2026-11-17.md` (see CHANGELOG.md and DECISIONS.md): `tools/build_scene3d.py`, the `img:` marker, section 5 of watershed-runoff, `tests/test_scene3d.py`, `tests/js/scene3d.test.js`.
Verification (no network): the gate commands of CONTRIBUTING.md, run one by one; the builder run twice gives identical sha256 for all four outputs; the page loads in the Browser pane with the poster visible (no bridge); with a local stand-in for the released bridge and WebGL the live canvas replaces the poster and shows the drop path.
Not done: frame rate on the M2 at device pixel ratio 2; a pack-mode run with 0 network requests and a non-blank canvas in the installed build; the owner's side-by-side with the 2-D V1 figure; the extension-side hardening (PR 181) was read, not run.

## 2026-11-17 — Wave 2: function, accessibility, repository

Implemented Wave 2 of `docs/vision-2040/findings/modules-audit-2026-11-17.md` (see CHANGELOG.md and DECISIONS.md).
Verification (no network): `/opt/miniconda3/bin/python -s -E -m pytest tests`, `node --test tests/js/*.test.js`, and the scripts the PR workflow runs:
`build_modules.py --check`, `render_static_outputs.py --check`, `gen_docs.py --check`, `validate_manifests.py`, `check_csp.py`, `build_api.py --check`.
Rendering was also checked by hand in a browser pane over a local static server (quiz states, keyboard sliders, DEM grid, canvas cursor, fallbacks).
Not done: a check inside the installed AI-Hydro build (the quiz completion message depends on `location.ancestorOrigins`); Wave 3 of the audit.

## 2026-11-17 — Wave 3: three new lessons

Merged the three lesson packets (precipitation-point-to-basin, evapotranspiration-budyko, runoff-generation) into `feat/modules-wave3-lessons` after the phase-A generic data-blob and per-lesson extractor work; the combined extraction reproduces every bundled `data/` directory byte for byte (`extract_camels.py --extracted-on 2026-11-17`, `git diff --exit-code modules/*/data`).
Phase B: course 0.4.0 (eleven modules, ten learning modules plus the certificate, estimatedHours 7), certificate 0.1.3 (counts), renumbered cross-references, DOI scan fixed for SICI-style DOIs, tests tightened (module set equals course set; SYNTHETIC labelling covers the new lessons), generated README/course page/API rebuilt.
Verification (no network): `build_modules.py --check`, `render_static_outputs.py --check`, `gen_docs.py --check`, `validate_manifests.py`, `check_csp.py`, `build_api.py --check`, `/opt/miniconda3/bin/python -s -E -m pytest tests -q` (with and without `CAMELS_ROOT`), `node --test tests/js/*.test.js`.
Not done: rendering the three new lessons inside the installed AI-Hydro build; owner decisions on the references without DOI (FAO-56, Budyko 1974, NEH-4).

## 2026-11-24 — Light theme fast-track (Modules side)

Branch `feat/light-theme-fasttrack`. Shared `theme.css`/`theme.js`; reading-a-hydrograph 0.5.0 and watershed-runoff 0.5.0 on the tokens; evapotranspiration-budyko 0.1.1 axis contrast fix; course 0.4.2; catalog regenerated. Tests: T1 (tokens), T2 (ratchet), T3 (HydroTheme) added; the existing suites pass (see the PR for the commands and counts).
Not done: the other eight lessons; the extension side that sets `data-aihydro-theme` (separate PR); a check in the installed AI-Hydro build (owner's T5); a light stage for the Fish River scene.

## 2026-11-30 — Trust anchor (ADR-010 Amendment 1, step 1)

Added per-file sha256 and `content_sha256` to the generated API, the risky-call lint, CODEOWNERS and the CONTRIBUTING security-review section (see CHANGELOG.md).
Verification: `/opt/miniconda3/bin/python -s -E -m pytest tests`, `node --test tests/js/*.test.js` and the scripts of the PR workflow.
Not done: the ruleset's required-review rule (owner setting; blocked by the `build-api.yml` push to `main`), and Studio-side verification of the hashes (step 2, extension repository).

## 2026-11-30 — Contribution-ready (branch feat/contrib-ready, stacked on PR #8)

Implemented the pre-AGU contribution fixes of `docs/vision-2040/findings/skills-community-scout-2026-11-30.md` (see CHANGELOG.md): licences, standalone lessons, CITATION.cff and CONTRIBUTORS.md, reactions job removed, complete CONTRIBUTING checklist.
Verification: the commands of CONTRIBUTING.md "Checks" plus `gen_contributors.py --check`; real counts in the hand-off report.
Not done: the Skills-repo and extension-side authoring-skill fixes of the same scout report; a branch-protection setting for `main`; a DOI for CITATION.cff.

## 2026-11-30 — Author link, and the contributor path tested as an outside contributor

Owner request: fix the author link; test and improve the contribution path. Course `intro-to-hydrology` 0.4.3 points to `galib9690` (regression test in `tests/test_repo.py`).
A standalone "Rational Method peak discharge" lesson was written twice in a scratch clone by following CONTRIBUTING.md literally (once by hand, once from the new scaffold) and removed; findings and fixes are in CHANGELOG.md ("Contributor path tested end to end") and DECISIONS.md.
Verification: the commands of CONTRIBUTING.md "Checks" on this branch, and on the scratch clone with the test lesson committed; real counts in the hand-off report.
Not done: the page was not opened in a browser or in Studio (the node smoke and standalone tests ran on it); the citation-gate tool is still not in this repository (documented, owner decision); `build_api.py` keeps its now-unused git fallback for `createdAt`.
