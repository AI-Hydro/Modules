"""scripts/new_module.py: the skeleton it writes passes the same checks a contributed lesson must pass.

The scaffold is run in a scratch copy of scripts/, shared/ and tests/js/ (never in this repository), then taken
through the commands the script prints: render the cell, build, validate, CSP, and the checkpoint shape."""
import json
import re
import shutil
import subprocess
import sys

import pytest

from helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import new_module  # noqa: E402
import validate_manifests  # noqa: E402

MOD = "unit-hydrograph-basics"


def run(root, *args):
    return subprocess.run([sys.executable, "-s", "-E", *args], capture_output=True, text=True, cwd=root)


@pytest.fixture(scope="module")
def scratch(tmp_path_factory):
    root = tmp_path_factory.mktemp("scaffold")
    ignore = shutil.ignore_patterns("__pycache__")
    shutil.copytree(ROOT / "scripts", root / "scripts", ignore=ignore)
    shutil.copytree(ROOT / "shared", root / "shared", ignore=ignore)
    shutil.copytree(ROOT / "tests" / "js", root / "tests" / "js", ignore=ignore)
    (root / "modules").mkdir()
    r = run(root, "scripts/new_module.py", MOD, "--title", "Unit Hydrograph <Basics>", "--author", "Ada Lovelace, Analytical Society")
    assert r.returncode == 0, r.stderr
    return root, r.stdout


def test_the_skeleton_is_standalone_dated_and_marked(scratch):
    root, out = scratch
    d = root / "modules" / MOD
    assert sorted(p.name for p in d.iterdir()) == ["README.md", "manifest.json", "module.html"]
    man = json.loads((d / "manifest.json").read_text())
    assert man["moduleId"] == MOD and man["license"] == "CC-BY-4.0" and man["version"] == "0.1.0"
    assert man["author"] == "Ada Lovelace, Analytical Society"
    assert "courseId" not in man and "courseOrder" not in man
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", man["createdAt"])
    page = (d / "module.html").read_text()
    assert "Unit Hydrograph &lt;Basics&gt;" in page and "<Basics>" not in page     # the title is escaped
    assert "{{" not in page and new_module.PLACEHOLDER in page
    # the printed steps name the commands in the order that works: render before build
    assert out.index("render_static_outputs.py --only " + MOD) < out.index("build_modules.py") < out.index("build_api.py")
    assert f"### {MOD} new → 0.1.0" in out


def test_the_skeleton_passes_the_checks_once_the_placeholders_are_written(scratch):
    root, _ = scratch
    d = root / "modules" / MOD
    r = run(root, "scripts/build_modules.py")
    assert r.returncode != 0 and "render_static_outputs.py" in r.stdout + r.stderr     # build before render says what to run
    for cmd in (["scripts/render_static_outputs.py", "--only", MOD], ["scripts/build_modules.py"],
                ["scripts/build_modules.py", "--check"], ["scripts/render_static_outputs.py", "--check"], ["scripts/check_csp.py"]):
        r = run(root, *cmd)
        assert r.returncode == 0, (cmd, r.stdout + r.stderr)
    assert (d / "static" / "example.txt").read_text() == "A + B = 5.50\n"
    # the only complaint left is the unwritten text
    errs = validate_manifests.check_module(d)
    assert len(errs) == 3 and all("scaffold placeholder" in e for e in errs), errs
    r = run(root, "scripts/validate_manifests.py")
    assert r.returncode == 1 and "scaffold placeholder" in r.stdout + r.stderr
    for f in ("module.html", "manifest.json", "README.md"):
        (d / f).write_text((d / f).read_text().replace(new_module.PLACEHOLDER, "Written"))
    for cmd in (["scripts/build_modules.py"], ["scripts/validate_manifests.py"], ["scripts/check_csp.py"], ["scripts/build_modules.py", "--check"]):
        r = run(root, *cmd)
        assert r.returncode == 0, (cmd, r.stdout + r.stderr)
    page = (d / "module.html").read_text()
    assert len(page.encode()) < 250_000
    m = re.search(r"<!--@@BEGIN static:example@@-->(.*?)<!--@@END static:example@@-->", page, re.S)
    assert 'data-static-output="prerendered"' in m[1] and "A + B = 5.50" in m[1]
    assert page[:m.start()].rstrip().endswith('aria-live="polite">')
    assert not re.search(r"\son(click|change|input|keydown)=", page) and not re.search(r"\bunlock\b", page, re.I)
    assert "SYNTHETIC" in page and "v0.1.0" in page
    # the checkpoint has the required shape, and its numeric answer is computed from the cell
    q = subprocess.run(["node", "tests/js/dump_quiz.js"], capture_output=True, text=True, cwd=root)
    assert q.returncode == 0, q.stderr
    items = json.loads(q.stdout)[MOD]["items"]
    kinds = [i["type"] for i in items]
    assert len(items) >= 4 and kinds.count("choice") >= 3 and kinds.count("numeric") >= 1
    assert next(i for i in items if i["type"] == "numeric")["expected"] == pytest.approx(5.5)
    assert all(i["explain"] for i in items)


@pytest.mark.parametrize("args,needle", [
    (("Bad_Id", "T", "A B, C"), "lowercase"),
    (("ok-id\n", "T", "A B, C"), "lowercase"),
    (("ok-id", "T", "Only Name"), "Your Name, Your Institution"),
    (("ok-id", " ", "A B, C"), "--title"),
])
def test_bad_input_is_refused_with_a_reason_and_writes_nothing(tmp_path, args, needle):
    with pytest.raises(ValueError, match=re.escape(needle)):
        new_module.scaffold(tmp_path, *args)
    assert not (tmp_path / "modules").exists()


def test_an_existing_module_id_is_never_overwritten(tmp_path):
    d = new_module.scaffold(tmp_path, "ok-id", "T", "A B, C", today="2026-01-02")
    before = (d / "module.html").read_bytes()
    assert json.loads((d / "manifest.json").read_text())["createdAt"] == "2026-01-02"
    with pytest.raises(ValueError, match="already exists"):
        new_module.scaffold(tmp_path, "ok-id", "Other", "A B, C")
    assert (d / "module.html").read_bytes() == before
