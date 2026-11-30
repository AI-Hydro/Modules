"""Trust anchor (ADR-010 Amendment 1): the committed API carries the sha256 of every file Studio
downloads, and the hashes equal the files; the risky-call lint flags what it should."""
import hashlib
import json
import sys

import pytest

from helpers import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import lint_cell_risk  # noqa: E402

RAW = "https://raw.githubusercontent.com/AI-Hydro/Modules/main/"
MODULES_API = json.loads((ROOT / "api/modules.json").read_text(encoding="utf-8"))
COURSES_API = json.loads((ROOT / "api/courses.json").read_text(encoding="utf-8"))


def digest(files):
    return hashlib.sha256("".join(f"{f['sha256']}  {f['path']}\n" for f in files).encode()).hexdigest()


def check_entry(entry):
    files = entry["files"]
    assert files, entry
    assert [f["path"] for f in files] == sorted({f["path"] for f in files})
    for f in files:
        assert hashlib.sha256((ROOT / f["path"]).read_bytes()).hexdigest() == f["sha256"], f["path"]
    assert entry["content_sha256"] == digest(files)


@pytest.mark.parametrize("entry", MODULES_API, ids=lambda e: e["moduleId"])
def test_module_hashes_equal_the_files(entry):
    check_entry(entry)
    # exactly what installModule fetches: the downloadUrl
    assert [RAW + f["path"] for f in entry["files"]] == [entry["downloadUrl"]]


@pytest.mark.parametrize("entry", COURSES_API, ids=lambda e: e["courseId"])
def test_course_hashes_equal_the_files(entry):
    check_entry(entry)
    urls = {RAW + f["path"] for f in entry["files"]}
    assert entry["manifestUrl"] in urls
    course = next(json.loads(p.read_text()) for p in sorted((ROOT / "courses").glob("*/course.json"))
                  if json.loads(p.read_text())["courseId"] == entry["courseId"])
    for m in course["modules"]:
        assert m["downloadUrl"] in urls, m["id"]
    assert len(entry["files"]) == len(course["modules"]) + 1


def test_lint_flags_risky_calls_and_passes_plain_code():
    risky = (
        "import subprocess\nimport requests\nfrom urllib.request import urlopen\nimport os, shutil\n"
        "os.system('ls')\neval('1')\nshutil.rmtree('d')\nopen('/tmp/x', 'w')\nplt.savefig('../a.png')\n"
        "from pathlib import Path\nPath('~/a').write_text('x')\n"
    )
    msgs = " | ".join(m for _, m in lint_cell_risk.lint_source(risky)[0])
    for needle in ("subprocess", "requests", "urllib.request", "os.system", "eval", "shutil.rmtree",
                   "absolute or home path '/tmp/x'", "'..'", "write_text"):
        assert needle in msgs, needle
    plain = "import numpy as np\nimport matplotlib.pyplot as plt\nx = np.arange(5)\nplt.plot(x)\nplt.savefig('fig.png')\nopen('out.txt','w')\n"
    assert lint_cell_risk.lint_source(plain) == ([], True)


def lint_msgs(src):
    return " | ".join(m for _, m in lint_cell_risk.lint_source(src)[0])


def test_lint_resolves_aliases_and_new_calls():
    msgs = lint_msgs("import os as o\nimport shutil as sh\nfrom os import system as run\nimport builtins\nimport asyncio\n"
                     "o.system('x')\nsh.rmtree('d')\nrun('y')\no.kill(1, 9)\nbuiltins.exec('1')\nasyncio.create_subprocess_exec('ls')\n")
    for needle in ("os.system(): runs", "shutil.rmtree", "os.system", "os.kill", "builtins.exec", "asyncio.create_subprocess_"):
        assert needle in msgs, (needle, msgs)


def test_lint_urllib_only_network_submodules():
    assert lint_cell_risk.lint_source("from urllib import parse\nimport urllib.parse\nparse.quote('a')\n") == ([], True)
    assert "network" in lint_msgs("from urllib import request\n")
    assert "network" in lint_msgs("import urllib.request as ur\nur.urlopen('http://x')\n")
