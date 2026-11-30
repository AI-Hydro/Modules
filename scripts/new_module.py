#!/usr/bin/env python3
"""Start a new lesson from a skeleton that already has the structure the checks expect.

Creates modules/<module-id>/ with module.html, manifest.json and README.md: the shared theme, accessibility
and quiz code behind their markers, the embedded-manifest marker, one executable Python cell with its
static-output marker, a checkpoint of the required shape (3 choice items and 1 numeric item computed from
the cell), a Sources section and the footer with the version. The lesson is standalone (no courseId).

Every place you must write is marked `TODO(new_module)`; scripts/validate_manifests.py fails while one is
left, so a skeleton cannot be merged by accident. Nothing else is generated here: the script prints the
commands to run next, in the order that works.

Usage:  python scripts/new_module.py <module-id> --title "Lesson title" --author "Your Name, Your Institution"
                                      [--topic streamflow] [--level intro] [--minutes 15]
"""
from __future__ import annotations

import argparse
import datetime
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repo_lib import ROOT  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent / "templates" / "module.html.tmpl"
PLACEHOLDER = "TODO(new_module):"
MODULE_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LEVELS = ("intro", "intermediate", "advanced")


def scaffold(root: Path, module_id: str, title: str, author: str, topic: str = "streamflow", level: str = "intro",
             minutes: int = 15, today: str | None = None) -> Path:
    """Write the three files under root/modules/<module_id>/ and return that directory. Raises ValueError."""
    if not isinstance(module_id, str) or not MODULE_ID.fullmatch(module_id):
        raise ValueError(f"module id {module_id!r} must be lowercase letters, digits and single hyphens (for example 'unit-hydrograph')")
    d = root / "modules" / module_id
    if d.exists():
        raise ValueError(f"modules/{module_id}/ already exists; module ids are unique")
    name, _, affiliation = author.partition(",")
    if not name.strip() or not affiliation.strip():
        raise ValueError('--author must be "Your Name, Your Institution" (a person; AI tools are not authors)')
    if level not in LEVELS:
        raise ValueError(f"--level must be one of {', '.join(LEVELS)}")
    if minutes <= 0:
        raise ValueError("--minutes must be a positive integer")
    if not title.strip():
        raise ValueError("--title must not be empty")
    manifest = {
        "moduleId": module_id,
        "title": title.strip(),
        "description": f"{PLACEHOLDER} one or two sentences shown on the marketplace card.",
        "version": "0.1.0",
        "license": "CC-BY-4.0",
        "author": f"{name.strip()}, {affiliation.strip()}",
        "topic": topic,
        "level": level,
        "estimatedMinutes": minutes,
        "tags": [topic],
        "requires": {"executable": True, "python": []},
        "citation": {"text": f"{PLACEHOLDER} Author (Year). Title. Venue."},
        "createdAt": today or datetime.date.today().isoformat(),
    }
    page = TEMPLATE.read_text(encoding="utf-8")
    for key, value in {
        "{{TITLE}}": html.escape(title.strip()),
        "{{ID}}": module_id,
        "{{AUTHOR_NAME}}": html.escape(name.strip()),
        "{{AFFILIATION_SUFFIX}}": ", " + html.escape(affiliation.strip()),
        "{{PLACEHOLDER}}": PLACEHOLDER,
    }.items():
        page = page.replace(key, value)
    readme = (f"# {title.strip()}\n\n{PLACEHOLDER} what the lesson teaches, in a paragraph.\n\n"
              f"## Learning objectives\n- {PLACEHOLDER} first objective\n\n## Prerequisites\n{PLACEHOLDER} none, or the lessons to take first.\n")
    try:
        d.mkdir(parents=True)
    except FileExistsError:
        raise ValueError(f"modules/{module_id}/ already exists; module ids are unique") from None
    (d / "module.html").write_text(page, encoding="utf-8")
    (d / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (d / "README.md").write_text(readme, encoding="utf-8")
    return d


def next_steps(module_id: str) -> str:
    return f"""Created modules/{module_id}/ (module.html, manifest.json, README.md).

Next, in this order:
  1. Write the lesson: replace every '{PLACEHOLDER}' in the three files (keep the @@BEGIN/@@END markers).
  2. python scripts/render_static_outputs.py --only {module_id}   # runs each cell, stores its output in static/
       a cell that draws a figure also needs alt text in modules/{module_id}/static/alt.json: {{"<cell-id>": "..."}}
  3. python scripts/build_modules.py                              # inlines shared code, manifest and static outputs
  4. python tests/test_theme_ratchet.py --write                   # records the lesson's hard-coded colour count
  5. Add to CHANGELOG.md a heading:  ### {module_id} new → 0.1.0
  6. python scripts/gen_docs.py && python scripts/gen_contributors.py && python scripts/build_api.py
  7. Run the commands under "Checks" in CONTRIBUTING.md.
After any later edit of a cell repeat 2 and 3; after any other edit of module.html or manifest.json repeat 3; then 6."""


def main() -> int:
    ap = argparse.ArgumentParser(description="Create the skeleton of a new standalone lesson.")
    ap.add_argument("module_id", help="directory name and moduleId: lowercase, hyphens")
    ap.add_argument("--title", required=True)
    ap.add_argument("--author", required=True, help='"Your Name, Your Institution"')
    ap.add_argument("--topic", default="streamflow", help="see the suggested topics in CONTRIBUTING.md")
    ap.add_argument("--level", default="intro", choices=LEVELS)
    ap.add_argument("--minutes", type=int, default=15)
    a = ap.parse_args()
    try:
        scaffold(ROOT, a.module_id, a.title, a.author, a.topic, a.level, a.minutes)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(next_steps(a.module_id))
    return 0


if __name__ == "__main__":
    sys.exit(main())
